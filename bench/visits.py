"""Independent transaction schedules for the memory-backed retimed designs."""
import collections,sys,random,math
from statistics import median
from pathlib import Path
from sim import readcases
from supplier import cadence
from report import get
from common import init,sha,save_json,run,ivl
if not __debug__: raise RuntimeError('checks require assertions')

# The stopping oracles predate the interleaved RTL. A pair is (slot count,
# reference schedule). The inputs, temporal offsets and outputs are observed.
MODES={'interleaved':(4,'fast'),'refined':(5,'boundpair'),
       'normalized':(4,'boundpair'),'wide':(5,'boundpair'),'ordered':(5,'boundpair')}
TB=Path('examples/throughput/contexts.sv')


def groups(name,limit=0):
    info=get('results/radio.json')
    assert info['cases_sha256']==sha('work/radio/cases.txt')
    keys={row['group']:label for label,row in info['groups'].items()}
    cases=collections.defaultdict(list)
    for g,y,p,words in readcases(MODES[name][1],limit):
        assert 1<=p<=12
        cases[keys[g]].append((y,p,words))
    assert set(cases)==set(keys.values())
    return cases


def schedule(name,batch,continuous=0):
    """Compute the read and response on each enabled edge, using lengths only."""
    if name=='ordered':
        # An in-order response is eligible two enabled edges after the core
        # finishes. Earlier IDs block a response until the following edge.
        # Model absolute launch numbers, independent of the RTL present bitmap.
        raw=schedule('refined',batch,continuous)
        releases={}; launch=[]; cursor=0
        results=[]
        for t in range(len(raw)+(0 if continuous else 64)):
            addr,early=raw[t] if t<len(raw) else (None,None)
            if addr is not None and addr%16==0:
                assert addr//16==len(launch)%16
                launch.append(t)
            if early is not None:
                number=cursor+(early//16-cursor)%64
                assert number<len(launch) and number not in releases
                assert early%16==batch[number%16][0]
                releases[number]=t+2
            ret=None
            if cursor in releases and releases[cursor]<=t:
                assert t-launch[cursor]+1<=62
                ret=(cursor%64)*16+batch[cursor%16][0]
                del releases[cursor]
                cursor+=1
            results.append((addr,ret))
            if not continuous and cursor==16: break
        if continuous: assert len(results)==continuous
        else: assert cursor==len(launch)==16 and not releases
        return results
    D=MODES[name][0]
    assert len(batch)==16
    slots=[None]*D
    future={};live={}
    cursor=0
    events=[]
    for t in range(continuous or 12*16*D):
        j=t%D
        item=slots[j]
        if item is None and (continuous or cursor<16):
            item=cursor,0
            assert cursor%64 not in live
            live[cursor%64]=t
            cursor+=1
        request=None
        if item is not None:
            num,offset=item
            page=num%16
            request=16*page+offset
            answer,planes,_=batch[page]
            if offset+1==planes:
                assert t+D-1 not in future
                future[t+D-1]=num%64,answer,planes
                slots[j]=None
            else:
                slots[j]=num,offset+1
        response=None
        if t in future:
            tag,y,p=future.pop(t)
            assert t-live.pop(tag)+1==D*p
            response=tag*16+y
        events.append((request,response))
        if not continuous and cursor==16 and not live:break
    if continuous:
        assert len(events)==continuous and all(e[0] is not None for e in events)
    else:
        assert not live and cursor==16 and not future
        assert sum(a is not None for a,_ in events)==sum(p for _,p,_ in batch)
        assert sorted(r for _,r in events if r is not None)==[16*i+row[0] for i,row in enumerate(batch)]
    return events


def pattern(name,speed=None):
    """A finite lap per group, plus reset/step stress and ID wrap when uncapped."""
    pulses=cadence(192,speed,30) if speed else [True]*192
    data=[]; n=reads=stalls=wraps=0
    rng=random.Random(0x154C)
    def drive(rst=0,wr=0,step=1,loop=0,address=0,word=0,req=None,ret=None):
        nonlocal n,reads
        v=0
        for z,b in [(rst,1),(wr,1),(step,1),(loop,1),(address,8),(word,32),
                    (int(req is not None),1),(req or 0,8),(int(ret is not None),1),(ret or 0,10)]:
            assert 0<=z<1<<b
            v=(v<<b)|z
        data.append(f'{v:016x}\n')
        n+=int(ret is not None)
        reads+=int(req is not None)
    for group,batch in groups(name,16).items():
        assert len(batch)==16
        pos=wa=wd=0
        for valid in pulses:
            if valid:
                page,j=divmod(pos,12)
                wa=page*16+j
                wd=batch[page][2][j]
                pos+=1
            drive(1,int(valid),1,0,wa,wd)
        assert pos==192
        for req,resp in schedule(name,batch): drive(req=req,ret=resp)
        for _ in range(3):drive()
        if speed:continue
        # Reset aborts the occupied slots, leaving RAM intact.
        for cycles in (27,6*sum(q[1] for q in batch)+12*MODES[name][0]):
            drive(rst=1)
            ids=[]
            for req,resp in schedule(name,batch,cycles):
                while rng.random()<0.21:
                    drive(step=0,loop=1)
                    stalls+=1
                drive(loop=1,req=req,ret=resp)
                if req%16==0:ids.append(req//16)
            if cycles>27:
                assert len(ids)>=80 and all(t%16==p for t,p in enumerate(ids))
                wraps+=len(ids)//64
    rec=dict(answers=n,reads=reads,slots=len(data),stalls=stalls,wraps=wraps,load=len(pulses))
    assert (n==208 if speed else n>13*80 and stalls>1000 and wraps>=13)
    return ''.join(data),rec


def metadata(name):
    files=['rtl/'+name+'.v',TB,__file__,'bench/sim.py','bench/supplier.py','specs/radio.json','work/radio/cases.txt']
    return {Path(p).name:sha(p) for p in files}


def simulate(name,cap=False):
    sub=Path('results/resident',name)
    sub.mkdir(parents=True,exist_ok=True)
    scratch=Path('work/source',name)
    scratch.mkdir(exist_ok=True,parents=True)
    f=median(get(sub/f'route{i}.json')['mhz'] for i in (1,2,3)) if cap else None
    key='limited' if cap else 'test'
    pat=scratch/(key+'.hex')
    data,result=pattern(name,f)
    pat.write_text(data)
    exe=scratch/(key+'.run')
    cmd=ivl()+['-s','tb',f"-Ptb.N={result['slots']}",'-o',exe,TB,f'rtl/{name}.v']
    run(cmd,scratch/(key+'.compile'))
    log=scratch/(key+'.log')
    sec=run(['vvp',exe,'+INPUT='+str(pat)],log,timeout=3600)
    summary="VERIFIED {answers} {reads} {slots}".format(**result)
    assert summary in log.read_text()
    result.update(status='PASS',sources=metadata(name),pattern=sha(pat),seconds=sec,frequency=f,
                  cap=30 if cap else None)
    save_json(sub/(key+'.json'),result)
    print(name,key,summary,'write slots',result['load'],flush=True)


if __name__=='__main__':
    init()
    limited='--limited' in sys.argv
    for n in [w for w in sys.argv[1:] if w!='--limited'] or MODES: simulate(n,limited)
