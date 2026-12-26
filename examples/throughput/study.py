"""Run the deeper conventional reference on exactly the main radio traces."""
import collections,json,math,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'bench'))
from sim import trace
from activity import to_network
from asic import library
from common import init,run,sha,save_json,ivl

if not __debug__: raise RuntimeError('checks require Python assertions')
out=Path('results/deep')
scratch=Path('work/deep')
tb=Path('examples/throughput/tb.sv')
rtl=Path('rtl/deep.v')
get=lambda p: json.loads(Path(p).read_text())


def inputs(limit,stalls=False):
    # Full evaluation in the original fixed interface answers one edge after
    # the last plane. This reference answers eight edges after the last plane.
    empty=(0,0)
    delay=collections.deque([empty]*7)
    for g,r,v,w,ready,a,d,y in trace('fixed',limit,stalls):
        if r:delay=collections.deque([empty]*7)
        delay.append((d,y))
        yield g,r,v,w,ready,a,*delay.popleft()
    while delay:
        yield -1,0,0,w,1,0,*delay.popleft()


def aborts():
    # Flush the pending result on each of the eight edges up to retirement.
    for extra in range(8):
        yield -1,1,0,0,0,0,0,0
        for i in range(12+extra):
            yield -1,0,1,0,1,i%12,0,0
        yield -1,1,1,0xffffffff,0,0,0,0
        for i in range(10):
            yield -1,0,0,0,1,0,0,0


def identity():
    assert sha('work/radio/cases.txt')==get('results/radio.json')['cases_sha256']
    files=[rtl,__file__,tb,'bench/sim.py','bench/activity.py','bench/netsim.cpp',
           'work/radio/cases.txt','specs/radio.json','src/deep.py','results/deep/layout.json']
    return {Path(f).name:sha(f) for f in files}


def simulation():
    n=answers=0
    with (scratch/'rtl.mem').open('w') as stream:
        for rows in [aborts(),inputs(24),inputs(24,True)]:
            for _,r,v,w,er,a,d,y in rows:
                bits=r
                for x,width in ((v,1),(w,32),(er,1),(a,4),(d,1),(y,4)):
                    assert 0<=x<1<<width
                    bits=(bits<<width)|x
                stream.write(f'{bits:011x}\n')
                n+=1
                answers+=d
    assert answers==1093
    c=ivl()+['-s','tb',f'-Ptb.N={n}','-o',scratch/'tb',tb,rtl]
    run(c,scratch/'compile.log')
    t=run(['vvp',scratch/'tb'],scratch/'rtl.log',timeout=3600)
    success=f'VERIFIED {answers} {n}'
    assert success in (scratch/'rtl.log').read_text()
    save_json(out/'simulation.json',dict(status='PASS',sources=identity(),tag=success,flushes=8,
              pattern=sha(scratch/'rtl.mem'),elapsed=t))
    print(success,flush=True)


def stimulus():
    stim=scratch/'stim.txt'
    with stim.open('w') as stream:
        for g,r,v,w,er,a,d,y in inputs(0):
            stream.write(f'{g} {r} {v} {w:x} {er} {a} {d} {y}\n')
    return stim


def network(kind):
    record=get('results/libmap/deep.json' if kind=='libmap' else 'results/chips/deep/map.json')
    assert record['rtl']==sha(rtl)
    return record['net' if kind=='libmap' else 'sha256']


def measure(kind,stim,replay):
    model=out/(kind+'.cells')
    origin=network(kind)
    if not replay:
        net=Path('work',kind,'deep','net.json')
        assert sha(net)==origin
        _,nf=to_network(net,library() if kind=='libmap' else None,model)
        assert nf==819
    log=scratch/(kind+'.log')
    sec=run([scratch/'eval',model,stim],log,timeout=5400)
    rows=log.read_text().splitlines()
    tag,ticks,answers=rows[-1].split()
    assert (tag,int(ticks),int(answers))==('PASS',25973*12+10,25973),rows[-1]
    groups={row['group']:(key,row['n']) for key,row in get('results/radio.json')['groups'].items()}
    result={}
    for line in rows[:-1]:
        g,c,r,t,s,k,load,clock=line.split()
        key,n=groups[int(g)]
        assert key not in result and int(c)==int(r)==12*n and int(k)==2*819*12*n
        assert (kind=='libmap')==(float(load)>0 and float(clock)>0)
        result[key]=dict(queries=n,cycles=int(c),net=int(t),sinks=int(s),clock_edges=int(k),
                         signal_fF_events=float(load),clock_fF_events=float(clock))
    assert len(result)==len(groups)
    info=dict(sources=identity(),model=sha(model),trace=sha(stim),mapping=origin,
              groups=result,status='PASS',edges=int(ticks),answers=int(answers))
    target=out/(kind+'.json')
    if replay:
        copy=get(target)
        del copy['seconds']
        assert copy==info
    else:save_json(target,dict(info,seconds=sec))
    print(kind,answers,'answers',result['noise100'],flush=True)


if __name__=='__main__':
    init()
    scratch.mkdir(exist_ok=True)
    operation=sys.argv[1] if len(sys.argv)>1 else 'simulate'
    if operation=='simulate':simulation()
    elif operation in ('measure','replay'):
        run([os.environ.get('CXX','c++'),'-std=c++17','-O3','bench/netsim.cpp','-o',scratch/'eval'],scratch/'build.log')
        stim=stimulus()
        for kind in ('chips','libmap'):measure(kind,stim,operation=='replay')
    else:raise ValueError('use simulate, measure or replay')
