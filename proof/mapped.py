"""Combinational equivalence of every next-state bit and interface output.

Match only named registers, require a bijection covering all flops, expose
their Qs as primary inputs and Ds (with enable/reset/hold) as outputs.
The other FPGA primitives are elaborated from the OSS CAD Suite's own models.
"""
from pathlib import Path
from collections import Counter
import json,sys,os,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,run,save_json,sha,ice_model

if not __debug__: raise RuntimeError('assertions required')


def lower(name,root,doc,is_gate):
    tag='device' if is_gate else 'rtl'
    m=doc['modules']['core']
    ports=m['ports']
    wires=m['netnames']
    assert {k:(p['direction'],len(p['bits'])) for k,p in ports.items()}=={
        'clk':('input',1),'rst':('input',1),'valid':('input',1),'word':('input',32),
        'ready':('output',1),'addr':('output',4),'done':('output',1),'winner':('output',4)}
    layout={'count':4,'raw':96}
    if name!='boundpair': layout['match']=16
    layout.update(done=1,winner=4)
    clk=ports['clk']['bits']
    qs=[]
    for key,size in layout.items():
        q=wires[key]['bits']
        assert len(q)==size
        if key in ports: assert q==ports[key]['bits']
        qs.extend(q)
    assert all(type(x)==int for x in qs) and len(set(qs))==len(qs)
    d={}
    primitives=Counter()
    for cell in list(m['cells']):
        desc=m['cells'][cell]
        kind=desc['type']
        pins=desc['connections']
        primitives[kind]+=1
        if kind=='$scopeinfo':
            del m['cells'][cell]
            continue
        if is_gate:
            if kind in ('SB_LUT4','SB_CARRY'):
                continue
            assert kind in ('SB_DFF','SB_DFFSR','SB_DFFE','SB_DFFESR'),kind
            assert pins['C']==clk and set(pins)==set('CDQ'+('E' if 'E' in kind else '')+('R' if 'R' in kind else ''))
            assert all(len(p)==1 for p in pins.values())
            q=pins['Q'][0]
            assert q not in d
            d[q]=(pins['D'][0],pins.get('E',['1'])[0],pins.get('R',['0'])[0])
        else:
            if kind!='$dff':
                assert kind.startswith('$') and not re.search(r'dff|latch|mem',kind)
                continue
            assert pins['CLK']==clk and int(desc['parameters']['CLK_POLARITY'],2)==1
            for q,n in zip(pins['Q'],pins['D'],strict=True):
                assert q not in d
                d[q]=(n,'1','0')
        del m['cells'][cell]
    assert set(qs)==set(d)
    # Keep numeric bit identifiers. Each distinct input Q appears once.
    ports['state']={'direction':'input','bits':qs}
    for i,port in enumerate(('data','en','clear')):
        ports[port]={'direction':'output','bits':[d[q][i] for q in qs]}
    m['netnames']={k:{'hide_name':0,'bits':v['bits'],'attributes':{}} for k,v in ports.items()}
    m['attributes']={}
    cut=root/(tag+'.json')
    save_json(cut,dict(modules={'core':m}))
    size=len(qs)
    wrap=root/(tag+'.v')
    wrap.write_text(f"""module transition(input clk, rst, valid, input [31:0] word,
 input [{size-1}:0] state, output [{size-1}:0] successor,
 output ready, output [3:0] addr, output done, output [3:0] winner);
 wire [{size-1}:0] data, en, clear;
 core n(.clk(clk),.rst(rst),.valid(valid),.word(word),.state(state),
  .data(data),.en(en),.clear(clear),.ready(ready),.addr(addr),.done(done),.winner(winner));
 assign successor = (state & ~en) | (data & en & ~clear);
endmodule
""")
    blif=root/(tag+'.blif')
    lib='read_verilog -defer -DNO_ICE40_DEFAULT_ASSIGNMENTS +/ice40/cells_sim.v; ' if is_gate else ''
    y=(f'{lib}read_json {cut}; read_verilog {wrap}; hierarchy -check -top transition; '
       'proc; flatten; opt; techmap; opt -full; aigmap; clean; check -assert; '
       f'write_blif {blif}')
    sec=run(['yosys','-Q','-p',y],root/(tag+'_blif.log'))
    text=blif.read_text()
    assert text.count('.model ')==1
    assert not any(k in text for k in ('.latch ','.subckt ','.blackbox','.gate '))
    # Validate every CI/CO and bit number before invoking the checker.
    for kind,groups in [('inputs',dict(clk=1,rst=1,valid=1,word=32,state=size)),
                        ('outputs',dict(successor=size,ready=1,addr=4,done=1,winner=4))]:
        actual=[l.split()[1:] for l in text.splitlines() if l.startswith('.'+kind+' ')]
        expect={k if n==1 else f'{k}[{i}]' for k,n in groups.items() for i in range(n)}
        assert len(actual)==1 and len(actual[0])==len(expect) and set(actual[0])==expect
    return dict(blif=sha(blif),json=sha(cut),wrapper=sha(wrap),layout=layout,seconds=sec,
                cells=primitives,command=y)


def check(name):
    assert name in ('fast','rtmin','boundpair')
    root=Path('work/cec')/name
    root.mkdir(exist_ok=True,parents=True)
    rtl=Path('rtl/'+name+'.v')
    node=Path('work/chips')/name/'net.json'
    record=json.loads(Path('results/chips',name,'map.json').read_text())
    theorem=json.loads(Path('results/proof',name+'.json').read_text())
    assert theorem['status']=='PASS' and theorem['rtl_sha256']==sha(rtl)
    assert record['rtl']==sha(rtl) and record['sha256']==sha(node)
    y=f'read_verilog {rtl}; hierarchy -top core; proc; flatten; opt_clean; check -assert; write_json {root}/gold.json'
    run(['yosys','-Q','-p',y],root/'rtl.log')
    info={}
    for key,path,gate in [('rtl',root/'gold.json',False),('device',node,True)]:
        info[key]=lower(name,root,json.loads(path.read_text()),gate)
    assert info['rtl']['layout']==info['device']['layout']
    width=sum(info['rtl']['layout'].values())
    assert width==record['ff']
    cmd=f'cec -T 1800 -C 1000000 {root}/rtl.blif {root}/device.blif'
    elapsed=run(['yosys-abc','-c',cmd],root/'result.log',timeout=3600)
    res=(root/'result.log').read_text()
    assert re.search(r'Networks are equivalent[\s.]',res),res[-800:]
    save_json(f'results/equivalence/{name}.json',dict(status='PASS',form='universal transition',
        width=width,inputs=width+35,outputs=width+10,checker=sha(__file__),artifact=sha(node),
        source=sha(rtl),proof=sha('results/proof/'+name+'.json'),model=sha(ice_model()),
        stages=info,command=cmd,frontend=y,result=res,seconds=elapsed))
    print(name,'equivalent',width,'registers',elapsed,flush=True)


if __name__=='__main__':
    init()
    for name in sys.argv[1:] or ['fast','boundpair','rtmin']:
        check(name)
