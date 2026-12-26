"""Simulate actual mapped cells and weight transitions by fanout or Liberty input capacitance."""
import ast
import argparse, collections, functools, json, os, sys
from pathlib import Path
from graphlib import TopologicalSorter
from concurrent.futures import ThreadPoolExecutor
from sim import warm_trace,dataid
from asic import library, DEFAULT
from common import init, run, sha, save_json, jobs
from designs import emit, PRIMARY


@functools.lru_cache(None)
def table(expr,pins):
    # Parse only the Boolean grammar in the pinned library, never eval().
    node=ast.parse(expr.replace('!','~'),mode='eval')
    def ev(n,values):
        if isinstance(n,ast.Name):
            return values[n.id]
        if isinstance(n,ast.Constant) and n.value in (0,1):
            return n.value
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Invert):
            return 1-ev(n.operand,values)
        if isinstance(n,ast.BinOp):
            a,b=ev(n.left,values),ev(n.right,values)
            return {ast.BitAnd:a&b,ast.BitOr:a|b,ast.BitXor:a^b}[type(n.op)]
        raise ValueError(expr)
    return sum(ev(node.body,{p:(i>>j)&1 for j,p in enumerate(pins)})<<i
               for i in range(1<<len(pins)))


def to_network(net,lib,file):
    m=json.loads(net.read_text())['modules']['core']
    def wire(x):
        if x in ['0','1']:
            return int(x)
        if type(x)!=int or x<=1:
            raise ValueError(f'unresolved bit {x}')
        return x
    ports={p:[wire(x) for x in desc['bits']] for p,desc in m['ports'].items()}
    rst,va,ready,done,clk=[ports[p][0] for p in ('rst','valid','ready','done','clk')]
    word,addr,idx=ports['word'],ports['addr'],ports['winner']
    defined={0,1,rst,va,clk,*word}
    gates={}
    flops=[]
    loads=collections.Counter()
    fan=collections.Counter()
    for c in m['cells'].values():
        t=c['type']
        if t=='$scopeinfo':
            continue
        assert all(len(p)==1 for p in c['connections'].values())
        pins={p:wire(bits[0]) for p,bits in c['connections'].items()}
        if lib:
            entry=lib[t]
            inputs=tuple(entry['loads'])
            assert set(pins)==set(inputs)|set(entry['outputs']), (t,pins,entry)
            for p in inputs:
                fan[pins[p]]+=1
                loads[pins[p]]+=entry['loads'][p]
            if t=='DFF_X1':
                assert pins['CK']==clk
                flops.append((pins['Q'],pins['QN'],pins['D'],1,0,0))
                defined.update([pins['Q'],pins['QN']])
                continue
            for p,expr in entry['outputs'].items():
                assert pins[p] not in gates
                gates[pins[p]]=(table(expr,inputs),[pins[k] for k in inputs])
        else:
            fan.update(pins[p] for p,d in c['port_directions'].items() if d=='input')
            if t=='SB_CARRY':
                dest,term,args=pins['CO'],0xe8,['I0','I1','CI']
            elif t=='SB_LUT4':
                dest,term,args=pins['O'],int(c['parameters']['LUT_INIT'],2),['I0','I1','I2','I3']
            elif t in ('SB_DFF','SB_DFFE','SB_DFFSR','SB_DFFESR','SB_DFFSS','SB_DFFESS'):
                assert pins['C']==clk
                flops.append((pins['Q'],-1,pins['D'],pins.get('E',1),pins.get('R',0),pins.get('S',0)))
                defined.add(pins['Q'])
                continue
            else:
                raise ValueError(t)
            assert dest not in gates
            gates[dest]=(term,[pins[k] for k in args])
    assert not set(gates)&defined
    ordered=[]
    for i in TopologicalSorter({n:g[1] for n,g in gates.items()}).static_order():
        if i in defined:
            continue
        term,args=gates[i]
        assert len(args)<=6 and all(x in defined for x in args)
        assert term>=0 and term<1<<64
        ordered.append([term,i,*args,*([0]*(6-len(args)))])
        defined.add(i)
    assert set(fan)<=defined and {ready,done,*addr,*idx}<=defined
    assert fan[clk]==len(flops)
    num=max(defined)+1
    with file.open('w') as out:
        print(num,len(ordered),len(flops),len(word),len(addr),len(idx),rst,va,ready,done,clk,file=out)
        print(*word,*addr,*idx,file=out)
        for row in ordered+flops:
            print(*row,file=out)
        for n in range(num):
            print(fan[n],loads[n],file=out)
    return len(gates),len(flops)


def measure(name,kind,limit):
    source=dataid(name)
    summary=json.loads(Path('results/'+source+'.json').read_text())
    groups={v['group']:k for k,v in summary['groups'].items()}
    rtl=Path(f'rtl/{name}.v')
    net=Path('work')/kind/name/'net.json'
    root=Path('work/activity')/kind/name
    root.mkdir(exist_ok=True,parents=True)
    result=Path('results/activity')/kind/(name+'.json')
    mapped=json.loads((Path('results/libmap/'+name+'.json') if kind=='libmap' else
                       Path('results/chips',name,'map.json')).read_text())
    assert mapped['rtl']==sha(rtl) and mapped['net' if kind=='libmap' else 'sha256']==sha(net)
    info=dict(limit=limit,net=sha(net),cases=summary['cases_sha256'],model=sha(__file__),
              trace_code=sha('bench/sim.py'),code=sha('bench/netsim.cpp'))
    if result.exists():
        old=json.loads(result.read_text())
        if all(old.get(k)==v for k,v in info.items()) and old['status']=='PASS':
            print(name,kind,'cached',flush=True)
            return
    info['logic'],info['flops']=to_network(net,LIB if kind=='libmap' else None,root/'cells')
    info['network_sha256']=sha(root/'cells')
    expected=warm_trace(name,limit,root/'stim')
    info['trace_sha256']=sha(root/'stim')
    log=root/'activity.log'
    sec=run(['work/netsim',root/'cells',root/'stim'],log,timeout=2400)
    rows=log.read_text().splitlines()
    status,edges,n=rows[-1].split()
    assert status=='PASS' and int(n)==expected['queries']
    data={}
    for row in rows[:-1]:
        g,c,rd,t,s,ck,load,clock=map(float,row.split())
        assert c==expected['cycles'][g] and rd==expected['reads'][g]
        group=groups[g]
        count=summary['groups'][group]['n']
        if limit:
            count=min(count,limit)
        data[group]=dict(n=count,slots=int(c),reads=int(rd),net_toggles=int(t),
                         sink_toggles=int(s),clock_pin_edges=int(ck))
        if kind=='libmap':
            data[group].update(signal_ff_transitions=load,clock_ff_transitions=clock,
               signal_pj=0.5*1.1**2*load/1000,clock_pj=0.5*1.1**2*clock/1000)
    assert len(data)==len(groups) and sum(x['n'] for x in data.values())==int(n)
    save_json(result,dict(info,groups=data,answers=int(n),status=status,seconds=sec,edges=int(edges)))
    print(name,kind,n,'answers',sec,'seconds',flush=True)


if __name__=='__main__':
    init()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*')
    p.add_argument('--kind',choices=['chips','libmap'],default='chips')
    p.add_argument('--limit',type=int,default=0,help='0 for all or a prefix per group')
    args=p.parse_args()
    if not Path('work/netsim').exists() or Path('bench/netsim.cpp').stat().st_mtime>Path('work/netsim').stat().st_mtime:
        run([os.environ.get('CXX','c++'),'-std=c++17','-O3','bench/netsim.cpp','-o','work/netsim'],'work/cxx.log')
    LIB=library() if args.kind=='libmap' else None
    names=args.names or (PRIMARY if not LIB else DEFAULT)
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        list(pool.map(lambda n:measure(n,args.kind,args.limit),names))
