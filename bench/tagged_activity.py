"""Verify and count activity on the two complete, tagged systems.

Parallel lanes in each Python integer represent independent RAM images.
Only active lanes contribute to an observation. Both BRAMs' address, write,
read and data signals participate. Checks include the six completion ID bits.
"""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
import inspect,sys,time
from visits import MODES,groups,schedule,metadata,get,init,sha,save_json
from ebr import network,lut,muxes,packed


def identity(name):
    # Pin the exact functions shared with the six original memory models.
    common=sha256(''.join(inspect.getsource(f) for f in (network,lut,muxes,packed)).encode()).hexdigest()
    return dict(metadata(name),simulator=sha(__file__),shared=common)


def inputs(name):
    data=groups(name)
    main=data['noise100']
    all_cases=sum(data.values(),[])
    assert (len(main),len(all_cases))==(3500,25973)
    def split(a):
        return [a[i:i+16] for i in range(0,len(a),16)]
    primary=split(main*4)
    stress=split(all_cases+all_cases[:(-len(all_cases))%16])
    assert len(stress)==1624 and len(primary)==875
    patches=primary+primary+stress
    payload={16*p+k:packed([batch[p][2][k] for batch in patches],32) for p in range(16) for k in range(12)}
    masks=[];traces=[]
    for i,batch in enumerate(patches):
        looping=875<=i<1750
        span=sum(p for _,p,_ in batch) if looping else 0
        events=schedule(name,batch,2*span)
        traces.append((events,span))
        if looping:masks.append(1<<i)
    return payload,traces,sum(masks)


def measure(name):
    begin=time.monotonic()
    root=Path('results/resident',name)
    net=Path('work/source',name,'net.json')
    origin=get(root/'map.json')
    assert origin['core']==sha('rtl/'+name+'.v') and origin['net']==sha(net)
    ports,fan,flops,brams,gates,nwires=network(net)
    payload,traces,loop=inputs(name)
    full=(1<<len(traces))-1
    load=(1<<875)-1
    signal=[0]*nwires
    previous=signal.copy()
    signal[1]=full
    clock=ports['clk'][0]
    pins=[(w,f) for w,f in fan.items() if w>1 and w!=clock]
    assert len(flops)+4==fan[clock]
    signal[ports['step'][0]]=full
    signal[ports['looping'][0]]=loop
    output=ports['winner']+ports['tag']
    assert len(output)==10
    memories=[{},{}]
    metrics=defaultdict(Counter)
    valid=prior=0
    result=[0]*10
    def edge(check,phases,reads,due,address=None):
        nonlocal valid,prior,result
        writing=address is not None
        signal[ports['rst'][0]]=signal[ports['wr'][0]]=full if writing else 0
        for b,w in enumerate(ports['waddr']): signal[w]=full if writing and address>>b&1 else 0
        for b,w in enumerate(ports['wdata']): signal[w]=payload[address][b] if writing else 0
        for w,fn,src in gates:
            if fn is None:
                a,b,c=src
                signal[w]=(signal[a]&signal[b])|((signal[a]^signal[b])&signal[c])
            else:
                a,b,c,d=src
                signal[w]=lut(full,fn,(signal[a],signal[b],signal[c],signal[d]))
        assert not ((signal[ports['done'][0]]^valid)&prior),'wrong cycle'
        for k,w in enumerate(output):
            assert not ((signal[w]^result[k])&valid),('winner or tag',k)
        valid=sum(due.values())
        result=[sum(mask for x,mask in due.items() if x>>k&1) for k in range(10)]
        prior=check
        rd=sum(reads.values())
        assert not (rd&~check or valid&~check)
        requested=[sum(mask for a,mask in reads.items() if a>>k&1) for k in range(8)]
        for b in brams:
            assert not ((signal[b['RCLKE'][0]]^rd)&check),'read strobe'
            assert signal[b['WCLKE'][0]]==(full if writing else 0)
            if writing: assert not any(signal[w] for w in b['MASK'])
            for k,w in enumerate(b['RADDR'][:8]):
                assert not ((signal[w]^requested[k])&rd),('read address',k)
        for key,mask in phases.items():
            if not mask: continue
            r=metrics[key]; ticks=mask.bit_count()
            r['slots']+=ticks
            r['answers']+=(mask&valid).bit_count()
            r['reads']+=(mask&rd).bit_count()
            r['writes']+=ticks*int(writing)
            r['clock_pin_edges']+=2*fan[clock]*ticks
            # Treat constituent nets as steady during the final pre-edge instant.
            nets=sinks=0
            for w,f in pins:
                flips=((signal[w]^previous[w])&mask).bit_count()
                nets+=flips
                sinks+=flips*f
            r['net_toggles']+=nets
            r['sink_toggles']+=sinks
        previous[:]=signal
        nxt=[(q,(signal[q]&~signal[e])|(signal[e]&((signal[d]&~signal[r])|signal[s]))) for q,d,e,r,s in flops]
        for j,b in enumerate(brams):
            if writing:memories[j][address]=[signal[w] for w in b['WDATA']]
            if rd:
                value=[0]*16
                for a,mask in reads.items():
                    for k,x in enumerate(memories[j][a]):value[k]|=x&mask
                for w,x in zip(b['RDATA'],value):signal[w]=(signal[w]&~rd)|x
        for w,x in nxt:signal[w]=x

    for a in payload:edge(full,{'load':load},{},{},a)
    print(name,'checked 192 writes in each of',len(traces),'images',flush=True)
    for t in range(max(len(events) for events,_ in traces)):
        masks=defaultdict(int);reads=defaultdict(int);due=defaultdict(int)
        for i,(events,span) in enumerate(traces):
            if t>=len(events):continue
            bit=1<<i
            key=('warm' if t<span else 'steady') if span else ('cold' if i<875 else 'stress')
            masks[key]|=bit
            a,r=events[t]
            if a is not None:reads[a]|=bit
            if r is not None:due[r]|=bit
        edge(sum(masks.values()),masks,reads,due)
    edge(0,{},{},{})
    m=metrics
    assert m['load']['writes']==875*192 and not m['load']['reads']
    assert m['cold']['answers']==14000 and m['stress']['answers']==1624*16
    assert m['cold']['reads']==m['steady']['reads']==m['steady']['slots']==m['warm']['slots']
    assert not m['cold']['writes'] and not m['steady']['writes']
    assert m['steady']['reads']==4*(10576 if name=='interleaved' else 8025)
    rec=dict(status='PASS',sources=identity(name),net=sha(net),metrics=metrics,clock_pins=fan[clock],
             workload_queries=3500,copies=4,batches=875,stress_queries=25973,stress_pad=11,
             seconds=round(time.monotonic()-begin,3))
    save_json(root/'mapped.json',rec)
    for k in ('cold','steady','stress'):print(name,k,m[k],flush=True)


if __name__=='__main__':
    init()
    for name in sys.argv[1:] or MODES:measure(name)
