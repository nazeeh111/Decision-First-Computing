"""Reproducible vectors, specified winners and independent prefix lower bounds."""
from pathlib import Path
import sys, json, gzip, random, collections, hashlib, math, struct
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from bank import Bank, exact_stop
from common import init, save_json, sha

SEED=0xDAC025
NOISE=(0.25,0.50,1.00,2.00,4.00)


def tx(a,idx):
    return [1 if a.masks[idx]>>j & 1 else -1 for j in range(a.n)]


def rf(a):
    rng=random.Random(SEED)
    hist=json.loads(Path('data/capture.json').read_text())['psdu_symbols']
    seq=[i for i,n in enumerate(hist) for _ in range(n)]
    rng.shuffle(seq)
    assert len(seq)==3500
    A=1<<(a.b-2)
    def adc(v):
        return max(-2*A,min(2*A-1,round(A*v)))
    z=[[rng.gauss(0,1) for _ in range(a.n)] for _ in seq]
    for sigma in NOISE:
        # Paired noise draws. Fixed gain and saturation, with no receive adaptation.
        label='noise'+str(round(sigma*100))
        yield label,[(i,[adc(v+sigma*g) for v,g in zip(tx(a,i),r)]) for i,r in zip(seq,z)]
    yield "faded",[(i,[adc(0.10*(v+0.50*g)) for v,g in zip(tx(a,i),r)]) for i,r in zip(seq,z)]
    yield "uniform",[(-1,[rng.randrange(-2*A,2*A) for _ in range(a.n)]) for _ in range(2048)]
    # Near a decision boundary, late ties and overflow traps.
    yield "tie",[(-1,[rng.randrange(-2*A,2*A)]*a.n) for _ in range(256)]
    yield "lsb",[(-1,[rng.randint(0,1) for _ in range(a.n)]) for _ in range(512)]
    yield "collision", [(-1,[adc(0.75*(xi+yi)+0.015*g) for xi,yi,g in
                       zip(tx(a,i),tx(a,(i+9)%16),r)]) for i,r in zip(seq[:1024],z)]
    yield "biased",[(-1,[rng.choice((2*A-1,-2*A,0,1,-1)) for _ in range(a.n)]) for _ in range(512)]
    yield "clean",[(i,[adc(v) for v in tx(a,i)]) for i in range(a.k) for _ in range(8)]
    # Every single-coordinate impulse, both extrema, every pair's exact midpoint,
    # then either side at one unit of amplitude on one exclusive chip.
    edges=[(-1,[t]*a.n) for t in (0,-1,1,-2*A,2*A-1)]
    for j in range(a.n):
        for v in (1,-1,-2*A,2*A-1):
            x=[0]*a.n
            x[j]=v
            edges.append((-1,x))
    for i in range(a.k):
        for j in range(i):
            x=[(u+v)*(A-1) for u,v in zip(tx(a,i),tx(a,j))]
            t=x.index(0)
            for dv in (0,1,-1):
                y=x.copy()
                y[t]=dv
                edges.append((-1,y))
    yield "directed",edges


def digits():
    assert sha('data/digits.csv.gz')=='09f66e6debdee2cd2b5ae59e0d6abbb73fc2b0e0185d2e1957e9ebb51e23aa22'
    raw=[list(map(int,line.split(','))) for line in gzip.open('data/digits.csv.gz','rt')]
    assert len(raw)==1797
    masks=[]
    for d in range(10):
        v=[r[:-1] for r in raw[:900] if r[-1]==d]
        # Prototype = 20 brightest class-mean pixels, stable order.
        ids=sorted(range(64),key=lambda i:-sum(r[i] for r in v))[:20]
        masks.append(''.join('1' if j in ids else '0' for j in range(64)))
    assert masks==json.loads(Path('specs/digits.json').read_text())['rows']
    yield "digits",[(r[-1],[x-8 for x in r[:-1]]) for r in raw[900:]]


def prefixes(a, planes, pos, d):
    p=[0]*a.k
    fullmask=(1<<a.n)-1
    results=[]
    for t,raw in enumerate(planes,1):
        value=raw if t==1 else fullmask^raw
        p=[v*2+(m&value).bit_count() for m,v in zip(pos,p)]
        results.append(p)
    return results


def stop_lengths(a,hist,d,radius,w):
    # Seen-prefix calculations use complete *unbounded* scores.
    lengths={}
    for step,p in enumerate(hist,1):
        ordered=sorted(p)
        gap=ordered[1]-ordered[0]
        if step==a.b or gap>=w:
            lengths.setdefault('interval',step)
        if step==a.b or gap>=radius:
            lengths.setdefault('gap',step)
        if 'pair' not in lengths and exact_stop(p,d,a.b-step):
            lengths['pair']=step
    lengths['fixed']=lengths['pipe']=a.b
    # Independent specification for translated buckets. The absolute offset
    # remains a multiple of q. Dead rows need no explicit tracking here:
    # a dead prefix can never return to the true lead.
    for q in (1,2,4,8,16):
        kept=set(range(a.k))
        for step,p in enumerate(hist,1):
            hi=(min(p)//q+1)*q-1
            kept={i for i in kept if p[i]-hi<radius}
            if len(kept)==1 or step==a.b:
                lengths[f'q{q}']=step
                break
    lengths['plain']=lengths['q4']
    lengths['fold']=lengths['q4']
    # A perfect sign pattern is sufficient. For this bank it matches
    # the necessary first-plane test as well.
    lengths['sign']=a.b
    return lengths


def examples(a,sets,base):
    target=Path('work')/base
    target.mkdir(parents=True,exist_ok=True)
    pos,d,radius,w=a.pos,a.dist,a.radius,a.w
    modes='fixed pipe sign interval gap pair q1 q2 fold q8 q16 plain'.split()
    report={}
    with (target/'cases.txt').open('w') as f:
        for gid,(group,vs) in enumerate(sets):
            stats={name:collections.Counter() for name in modes}
            stats.update({'labelled':0,'correct':0,'ties':0,'n':len(vs),'group':gid})
            for label,x in vs:
                scores=a.scores(x)
                ans=scores.index(max(scores))
                if label>=0:
                    stats['labelled']+=1
                    stats['correct']+=int(label==ans)
                stats['ties']+=scores.count(scores[ans])>1
                planes=a.planes(x)
                hist=prefixes(a,planes,pos,d)
                assert ans==hist[-1].index(min(hist[-1]))
                assert all(2*(hist[-1][i]-hist[-1][ans])==scores[ans]-v for i,v in enumerate(scores))
                lengths=stop_lengths(a,hist,d,radius,w)
                if (a.active & ~planes[0]) in pos:
                    for key in modes:
                        if key not in ('pipe','fixed','plain'):
                            lengths[key]=1
                assert min(lengths.values())==lengths['pair']
                for name in modes:
                    stats[name][lengths[name]]+=1
                fields=[gid,ans]+[lengths[name] for name in modes]
                f.write(' '.join(map(str,fields))+' '+' '.join(f'{u:x}' for u in planes)+'\n')
            report[group]=stats
            print(base,group,len(vs),{n:round(sum(t*c for t,c in stats[n].items())/len(vs),3)
                                     for n in ('sign','gap','pair','fold')},flush=True)
    save_json('results/'+base+'.json',dict(seed=SEED,columns=modes,bits=a.b,n=a.n,
               groups=report,cases_sha256=sha(target/'cases.txt')))


if __name__=='__main__':
    init()
    for key in sys.argv[1:] or ['radio','digits','b8','b16']:
        if key=='digits':
            a=Bank.read('specs/digits.json')
            examples(a,digits(),key)
        else:
            a=Bank.read('specs/radio.json',int(key[1:]) if key.startswith('b') else None)
            examples(a,rf(a),key)
