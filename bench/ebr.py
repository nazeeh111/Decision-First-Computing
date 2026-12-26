"""Bit-parallel zero-delay simulation of complete mapped memory-backed circuits.

One Python bit per 16-page experiment. Check both physical RAMs on every edge
and every answer. Count settled transitions at all mapped FPGA sinks, including
RAM pins. No estimates of capacitance or energy inside the physical memories.
"""
import sys,json,time,collections,functools
from graphlib import TopologicalSorter
from pathlib import Path
from resident import DESIGNS,paths,FIXED_DELAY
from sim import readcases
from common import init,sha,save_json

if not __debug__:
    raise RuntimeError('assertions required')


def packed(items,nbits):
    return [sum(((x>>j)&1)<<i for i,x in enumerate(items)) for j in range(nbits)]


def batches(core,demand):
    group=json.loads(Path('results/radio.json').read_text())['groups']['noise100']['group']
    qs=[(ans,p,words) for g,ans,p,words in readcases('fixed' if core in FIXED_DELAY else core,0) if g==group]
    assert len(qs)==3500
    # Whole laps only. Four copies align every input exactly 4 times to
    # a 16-page boundary, keeping the original 3,500-vector distribution.
    all_inputs=qs*4
    packs=[all_inputs[i:i+16] for i in range(0,len(all_inputs),16)]
    mem={16*page+j: packed([pack[page][2][j] for pack in packs],32)
         for page in range(16) for j in range(12)}
    laps=[]
    for pack in packs:
        addresses=[]
        due={}
        for i,(answer,p,words) in enumerate(pack):
            page=16*i
            for j in range(p):
                addresses.append(page+j)
                if demand:
                    addresses.append(None)
            if not demand and core not in FIXED_DELAY:
                addresses.append(page+p if p<12 else None)
            due[len(addresses)+FIXED_DELAY.get(core,0)]=answer
        assert len(due)==16
        laps.append((addresses,due))
    return mem,laps


@functools.lru_cache(maxsize=None)
def muxes(key):
    # Reduced Shannon tree for a four-input truth table, constants 0 and 1.
    # Inputs are ordered I0 (low address bit) through I3 (high).
    ops=[]
    index={}
    for depth in range(4):
        n=1<<depth
        width=2*n
        for i in range(0,16,width):
            part=(key>>i)&((1<<width)-1)
            if depth==0:
                x,y=part&1,part>>1
            else:
                x,y=index[depth-1,i],index[depth-1,i+n]
            if x!=y:
                ops.append((depth,x,y))
                x=1+len(ops)
            index[depth,i]=x
    return tuple(ops),index[3,0]


def lut(mask,pattern,x):
    ops,last=pattern
    vals=[0,mask]
    for d,a,b in ops:
        vals.append(vals[a]^((vals[a]^vals[b])&x[d]))
    return vals[last]


def network(net):
    m=json.loads(net.read_text())['modules']['resident']
    ports={p:d['bits'] for p,d in m['ports'].items()}
    clk=ports['clk'][0]
    fan=collections.Counter()
    initial={0,1}
    wait={}
    ops={}
    regs=[]
    ram=[]
    for p,d in m['ports'].items():
        if d['direction']=='input':
            initial.update(d['bits'])
    for c in m['cells'].values():
        kind=c['type']
        if kind=='$scopeinfo': continue
        pins={k:[int(i) for i in v] for k,v in c['connections'].items()}
        for k,v in pins.items():
            if c['port_directions'][k]=='input': fan.update(v)
        if kind=='SB_RAM40_4K':
            assert all(int(c['parameters'][k],2)==0 for k in ('READ_MODE','WRITE_MODE'))
            assert pins['RCLK']==pins['WCLK']==[clk]
            assert pins['RE']==pins['WE']==[1]
            assert pins['RADDR'][8:]==pins['WADDR'][8:]==[0,0,0]
            assert pins['WADDR'][:8]==ports['waddr']
            initial.update(pins['RDATA'])
            ram.append(pins)
            continue
        assert all(len(v)==1 for v in pins.values())
        p={k:v[0] for k,v in pins.items()}
        if kind in ('SB_DFF','SB_DFFSR','SB_DFFE','SB_DFFESR','SB_DFFSS','SB_DFFESS'):
            assert p['C']==clk
            initial.add(p['Q'])
            regs.append((p['Q'],p['D'],p.get('E',1),p.get('R',0),p.get('S',0)))
        elif kind=='SB_CARRY':
            wait[p['CO']]=[p[k] for k in ['I0','I1','CI']]
            ops[p['CO']]=None
        elif kind=='SB_LUT4':
            wait[p['O']]=[p[k] for k in ['I0','I1','I2','I3']]
            ops[p['O']]=muxes(int(c['parameters']['LUT_INIT'],2))
        else:
            raise ValueError(kind)
    assert len(ram)==2 and fan[clk]==len(regs)+4
    assert sorted(ram[0]['WDATA']+ram[1]['WDATA'])==ports['wdata']
    assert not set(ops)&initial
    assert set(fan)<=set(ops)|initial
    gates=[(n,ops[n],wait[n]) for n in TopologicalSorter(wait).static_order() if n in ops]
    return ports,fan,regs,ram,gates,max(set(ops)|initial)+1


def check(name):
    start=time.monotonic()
    source,core=paths(name)
    out=Path('results/resident')/name
    net=Path('work/source')/name/'net.json'
    meta=json.loads((out/'map.json').read_text())
    assert meta['net']==sha(net) and meta['core']==sha('rtl/'+core+'.v') and meta['source']==sha(source)
    ports,fan,regs,ram,gates,nwires=network(net)
    assert len(regs)+len(ram)+len(gates)==sum(meta['cells'].values())
    payload,laps=batches(core,core!=name)
    full=(1<<len(laps))-1
    def bits(i): return full if i else 0
    v=[0]*nwires
    v[1]=full
    clk=ports['clk'][0]
    sinks=[(w,f) for w,f in fan.items() if w>1 and w!=clk]
    last=[0]*nwires
    metrics={name:collections.Counter() for name in ('load','cold','steady')}
    total_answers=0
    previous_done=0
    expected=[0]*4
    mem=[{},{}]
    def edge(phases,reads,answers,addr=None):
        nonlocal previous_done,expected,total_answers
        loading=addr is not None
        v[ports['rst'][0]]=v[ports['wr'][0]]=bits(loading)
        for i,w in enumerate(ports['waddr']): v[w]=bits(((addr or 0)>>i)&1)
        for i,w in enumerate(ports['wdata']): v[w]=payload[addr][i] if loading else 0
        for n,fn,src in gates:
            if fn is None:
                a,b,c=src
                v[n]=(v[a]&v[b])|((v[a]^v[b])&v[c])
            else:
                a,b,c,d=src
                v[n]=lut(full,fn,(v[a],v[b],v[c],v[d]))
        active=sum(phases.values())
        assert ((v[ports['done'][0]]^previous_done)&check_previous[0])==0, ('done',name)
        for bit,w in enumerate(ports['winner']):
            assert not ((v[w]^expected[bit])&previous_done), ('winner',name,bit)
        previous_done=sum(answers.values())
        total_answers+=previous_done.bit_count()
        expected=[sum(mask for ans,mask in answers.items() if (ans>>b)&1) for b in range(4)]
        check_previous[0]=active
        # Inputs for each distinct read address have already been packed.
        # Verify hardware addresses and enables before performing any lookup.
        rd=sum(reads.values())
        expected_addr=[sum(mask for a,mask in reads.items() if (a>>b)&1) for b in range(8)]
        for r in ram:
            assert not ((v[r['RCLKE'][0]]^rd)&active), ('read enable',name)
            assert v[r['WCLKE'][0]]==bits(loading), ('write enable',name)
            if loading:
                assert all(v[w]==0 for w in r['MASK'])
            for b,w in enumerate(r['RADDR'][:8]):
                assert not ((v[w]^expected_addr[b])&rd), ('RAM address',name,b)
        for phase,en in phases.items():
            if not en: continue
            cnt=metrics[phase]
            cnt['slots']+=en.bit_count()
            cnt['clock_pin_edges']+=2*fan[clk]*en.bit_count()
            cnt['answers']+=(en&previous_done).bit_count()
            cnt['reads']+=(en&rd).bit_count()
            cnt['writes']+=en.bit_count()*int(loading)
            for w,f in sinks:
                changes=((v[w]^last[w])&en).bit_count()
                cnt['net_toggles']+=changes
                cnt['sink_toggles']+=f*changes
        last[:]=v
        nxt=[(q,(v[q]&~v[e])|(v[e]&((v[d]&~v[r])|v[s]))) for q,d,e,r,s in regs]
        for j,port in enumerate(ram):
            if loading:
                mem[j][addr]=[v[w] for w in port['WDATA']]
            if rd:
                updated=[0]*16
                for a,mask in reads.items():
                    for k,x in enumerate(mem[j][a]): updated[k]|=x&mask
                for w,x in zip(port['RDATA'],updated):
                    v[w]=(v[w]&~rd)|x
        for q,x in nxt: v[q]=x
    check_previous=[0]
    for address in payload:
        edge({'load':full},{},{},address)
    tail=FIXED_DELAY.get(core,0)
    for t in range(max(len(s) for s,_ in laps)*2+tail+1):
        phases={'cold':0,'steady':0}
        reads=collections.Counter()
        answers=collections.Counter()
        for j,(s,d) in enumerate(laps):
            L=len(s)
            if t>2*L+tail: continue
            bit=1<<j
            phase='cold' if t<=L+tail else 'steady'
            phases[phase]|=bit
            request=s[t%L]
            if request is not None: reads[request]|=bit
            if t in d or t-L in d: answers[d[t] if t in d else d[t-L]]|=bit
        edge(phases,reads,answers)
    # The final registered response is visible before the next edge.
    edge({}, {}, {})
    assert total_answers==2*len(laps)*16
    assert metrics['load']['writes']==len(laps)*192
    assert metrics['cold']['answers']==metrics['steady']['answers']==len(laps)*16
    assert metrics['cold']['reads']==metrics['steady']['reads']+(tail+1)*len(laps)
    rec=dict(status='PASS',net=sha(net),cases=sha('work/radio/cases.txt'),model=sha(__file__),schedule=sha('bench/resident.py'),
             stimulus=sha('bench/sim.py'),pages=16,batches=len(laps),distinct=3500,
             copies=4,metrics=metrics,clock_pins=fan[clk],seconds=round(time.monotonic()-start,3))
    save_json(out/'mapped.json',rec)
    print(name,rec['seconds'],{key:round(v/(16*len(laps)),4) for key,v in metrics['steady'].items()},flush=True)


if __name__=='__main__':
    init()
    for name in sys.argv[1:] or DESIGNS:
        check(name)
