"""Re-derive every radio winner and earliest safe depth in the signed domain.
Independently schedule stress tests of ordered retirement and ID reuse.
"""
import collections,hashlib,itertools,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,run,ivl,sha,save_json
if not __debug__:raise RuntimeError('enable Python assertions')
get=lambda p:json.loads(Path(p).read_text())
tb=Path('examples/throughput/contexts.sv')
hdl=Path('rtl/ordered.v')


def check_queries():
    spec=get('specs/radio.json')
    rows=spec['rows']
    masks=[int(t[::-1],2) for t in rows]
    assert len(rows)==16 and len(set(masks))==16 and all(m.bit_count()==16 for m in masks)
    summary=get('results/radio.json')
    path=Path('work/radio/cases.txt')
    assert summary['cases_sha256']==sha(path)
    col=2+summary['columns'].index('pair')
    # Pack 16 unsigned counts in independent 17-bit fields. Iterating over
    # literal chip positions here deliberately avoids the hardware count layout.
    tab=[]
    for block in range(4):
        bits=[sum(int(row[block*8+j])<<(17*i) for i,row in enumerate(rows)) for j in range(8)]
        tab.append([sum(v for j,v in enumerate(bits) if byte>>j&1) for byte in range(256)])
    def sums(word):
        return tab[0][word&255]+tab[1][word>>8&255]+tab[2][word>>16&255]+tab[3][word>>24]
    def split(x):return [(x>>(17*i))&131071 for i in range(16)]
    # Add 2048 to every signed sample by toggling only its leading bit.
    # All field values remain below 16*4096, so no field can carry.
    dist=[[(m&~a).bit_count() for m in masks] for a in masks]
    totals=collections.Counter()
    for line in path.open():
        fields=line.split()
        winner=int(fields[1]);p=int(fields[col])
        assert 1<=p<=12 and 0<=winner<16
        words=[int(w,16) for w in fields[-12:]]
        assert all(w<=0xffffffff for w in words)
        words[0]^=0xffffffff
        total=0;previous=0;stop=0
        for t,word in enumerate(words,1):
            total=2*total+sums(word)
            if t==p-1:previous=total
            if t==p:stop=total
        completed=split(total)
        assert completed.index(max(completed))==winner
        def failures(packed,t):
            v=split(packed);D=1<<(12-t)
            for i,cost in enumerate(v):
                margin=D*(v[winner]-cost)-(D-1)*dist[winner][i]
                if margin<int(i<winner):yield i
        assert next(failures(stop,p),None) is None
        if p>1:
            rival=next(failures(previous,p-1),None)
            assert rival is not None
            # Complete every unseen plane with a feasible word that defeats
            # the final winner. No sign bit changes in this construction.
            alternative=previous
            suffix=sums(masks[rival]&~masks[winner])
            for _ in range(13-p):alternative=2*alternative+suffix
            vector=split(alternative)
            assert vector.index(max(vector))!=winner
            totals['witnesses']+=1
        else:totals['one_plane']+=1
        totals['ties']+=completed.count(completed[winner])>1
        totals['queries']+=1
        totals['planes']+=p
    assert totals['queries']==25973 and totals['witnesses']+totals['one_plane']==25973
    return dict(totals)


def make_stress():
    masks=[int(row[::-1],2) for row in get('specs/radio.json')['rows']]
    # A flat vector takes 12 planes and returns 0. The signed endpoints
    # with a perfect sign pattern take one plane and return that mask.
    long=([0]*12,12,0)
    short=[([0xffffffff^m]+[m]*11,1,j) for j,m in enumerate(masks)]
    mixes=[short,[long]+short[1:],short[:11]+[long]+short[12:],
           [short[i] if i%2 else long for i in range(16)],[long]*16]
    events=[];returned=reads=pauses=wraps=0;worst=waiting=0
    def edge(r=0,w=0,step=1,loop=1,a=0,data=0,req=None,ans=None):
        nonlocal returned,reads,pauses
        row=0
        for value,width in ((r,1),(w,1),(step,1),(loop,1),(a,8),(data,32),
                            (req is not None,1),(req or 0,8),(ans is not None,1),(ans or 0,10)):
            assert 0<=value<1<<width
            row=(row<<width)|value
        events.append(f'{row:016x}\n')
        returned+=int(ans is not None); reads+=int(req is not None)
        pauses+=int(not step)
    for batch in mixes:
        for i,(words,_,_) in enumerate(batch):
            for x,v in enumerate(words):edge(1,1,a=16*i+x,data=v)
        # Compute a static timetable by list scheduling D=5 independent
        # servers and imposing the earliest possible in-order release.
        for cutoff in (4,5,6,20,63,65,1010):
            edge(r=1)
            clock=list(range(5))
            rd={};done={};ready={};last=-1;j=0
            while min(clock)<cutoff:
                launch=min(clock);lane=clock.index(launch)
                page=j%16
                _,p,y=batch[page]
                clock[lane]+=5*p
                for plane in range(p):
                    t=launch+5*plane
                    assert t not in rd
                    rd[t]=16*page+plane
                ready[j]=clock[lane]-1
                last=max(last+1,ready[j]+2)
                done[last]=(j%64)*16+y
                assert last-launch+1<=62
                if last<cutoff:worst=max(worst,last-launch+1)
                j+=1
            wraps+=j//64
            backlog=0
            arrivals=set(ready.values())
            for t in range(cutoff):
                if t%19==7 or t-1 in arrivals:
                    edge(step=0)
                    if t%3==1:edge(step=0)
                edge(req=rd[t],ans=done.get(t))
                backlog+=int(t in arrivals)-int(t in done)
                waiting=max(waiting,backlog)
            edge(r=1,step=0)
    assert wraps>=20 and worst==62 and waiting>32 and returned>1000
    return ''.join(events),dict(answers=returned,reads=reads,edges=len(events),pauses=pauses,
       wraps=wraps,max_latency=worst,max_waiting=waiting,reset_boundaries=35)


def main(verify=False):
    init()
    base=Path('work/queue')
    pattern,counts=make_stress()
    query=check_queries()
    console='VERIFIED {answers} {reads} {edges}'.format(**counts)
    info=dict(status='PASS',source=sha(__file__),rtl=sha(hdl),harness=sha(tb),
              pattern=hashlib.sha256(pattern.encode()).hexdigest(),response=console,
              schedule=counts,cases=sha('work/radio/cases.txt'),objective=sha('specs/radio.json'),checked=query)
    output=Path('results/schedules.json')
    if verify:
        r=get(output);del r['seconds']
        assert r==info
    else:
        base.mkdir(parents=True,exist_ok=True)
        path=base/'queue.hex';path.write_text(pattern)
        run(ivl()+['-s','tb',f"-Ptb.N={counts['edges']}",'-o',base/'simulate',tb,hdl],base/'compile.log')
        sec=run(['vvp',base/'simulate','+INPUT='+str(path)],base/'out.log',timeout=3600)
        assert console in (base/'out.log').read_text()
        save_json(output,dict(info,seconds=sec))
    print('Signed checks',query,'ordered stress',counts,flush=True)


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--verify'])
    main('--verify' in sys.argv)
