"""Check the constructive state lower bound, count signatures and test the exact theorem."""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
from itertools import product
import json,sys,os,subprocess,time,random
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,save_json,run,ENV,sha
if not __debug__: raise RuntimeError('assertions required')


def spec(name):
    doc=json.loads(Path('specs/'+name+'.json').read_text())
    a=[[int(v) for v in r] for r in doc['rows']]
    assert doc['tie']=='lowest_index' and doc['objective']=='argmax_bipolar'
    assert len(set(map(sum,a)))==1
    d=[[sum(x and not y for x,y in zip(s,t)) for s in a] for t in a]
    return doc['bits'],a,d


def mv(m,v):
    return [sum(a*b for a,b in zip(row,v,strict=True)) for row in m]


def inverse(a):
    n=len(a)
    x=[[F(z) for z in row]+[F(i==j) for j in range(n)] for i,row in enumerate(a)]
    for i in range(n):
        p=next(j for j in range(i,n) if x[j][i])
        x[i],x[p]=x[p],x[i]
        x[i]=[z/x[i][i] for z in x[i]]
        for j in range(n):
            if j!=i:
                x[j]=[z-x[j][i]*y for z,y in zip(x[j],x[i])]
    return [row[n:] for row in x]


def active(p,h,d):
    # Exact favorable extremum, stable priorities included.
    keep=[j for j,v in enumerate(p) if all(
        (w-v)*d+h[i][j]*(d-1)>=int(i<j) for i,w in enumerate(p))]
    assert min(p[j] for j in keep)==min(p)
    return tuple((j,p[j]-min(p)) for j in keep)


def tiny():
    bits,a,h=spec('tiny')
    assert bits==3 and len(a)==4 and len(a[0])==6
    def word(k):
        return [(k>>i)&1 for i in range(6)]
    digits=[word(w) for w in range(64)]
    # Lexicographic suffix order. Compute all original signed scores directly.
    coeff=[[2*x-1 for x in row] for row in a]
    truth=bytearray()
    for u,v,w in product(digits,repeat=3):
        x=[3-4*j-2*k-l for j,k,l in zip(u,v,w)]
        y=mv(coeff,x)
        truth.append(y.index(max(y)))
    counts=[truth.count(i) for i in range(4)]
    assert counts==json.loads(Path('results/proof/tiny_truth.json').read_text())['winner_counts']
    stages=[]
    for depth in (0,1,2):
        stride=64**(bits-depth)
        image={}; reverse={}
        for i in range(64**depth):
            prefix=[sum((1<<r)*digits[(i>>(6*r))&63][k] for r in range(depth)) for k in range(6)]
            sig=active(mv(a,prefix),h,1<<(bits-depth))
            f=bytes(truth[i*stride:(i+1)*stride])
            # Equality of signatures iff equality of the complete answer vectors.
            assert set(f)=={j for j,_ in sig}
            assert image.setdefault(sig,f)==f
            assert reverse.setdefault(f,sig)==sig
        stages.append(dict(depth=depth,prefixes=64**depth,classes=len(image),
                           undecided=sum(len(s)>1 for s in image)))
    stages.append(dict(depth=3,prefixes=len(truth),classes=len(counts),undecided=0))
    return stages


def certify_matrix(a):
    # Check the linear right inverse on a generating set for every
    # admissible integral completed gap vector, using exact rationals.
    for column in zip(*a):
        assert sum(column[:8])==sum(column[8:])==4
        assert len({x^y for x,y in zip(column[:8],column[8:])})==1
    mat=[[x-y for x,y in zip(row,a[0])] for row in a]
    inv=inverse([row[:14] for row in mat[1:15]])
    # The matrix below acts directly on all 16 row values.
    proj=[[-sum(row)]+row+[F(0)] for row in inv]
    for k in range(16):
        e=[int(i==k) for i in range(16)]
        # u0..6, m, delta, l0..6 are 16 independent integer parameters.
        u=e[:7]+[4*e[7]-sum(e[:7])]
        delta=e[8]
        l=e[9:]+[-4*delta-sum(e[9:])]
        v=[x+delta+2*t for x,t in zip(u,l)]
        g=u+v
        sol=mv(proj,g)
        assert all(x.denominator==1 for x in sol)
        assert mv(mat,sol+[0]*18)==[x-g[0] for x in g]
    # Each half of the extended vector is nonnegative and has the same
    # sum S <=88. These row extrema bound the recovered chip prefixes.
    exposure=[max(-min(r[:8])-min(r[8:]),max(r[:8])+max(r[8:])) for r in proj]
    assert max(exposure)<=1
    assert 0<=128-88 and 128+88<=255
    assert all((4*y).denominator==1 for row in proj for y in row)
    return [[int(y*4) for y in row] for row in proj]


def examples(a,h,mat):
    rng=random.Random(44)
    tried=0; selected=[]
    for _ in range(5000):
        delta=rng.randrange(2)
        options=[(x,y) for x,y in product(range(-1,6),repeat=2)
                 if min(x,y)<0 or (x-y)%2==delta]
        xs,ys=map(list,zip(*(rng.choice(options) for _ in range(8))))
        if -1 not in xs or -1 not in ys or not any(min(x,y)>=0 for x,y in zip(xs,ys)): continue
        if 0 not in xs+ys: continue
        sig=tuple((i,z) for i,z in enumerate(xs+ys) if z>=0)
        gaps=[xs.index(-1),ys.index(-1)]
        extra=None
        for i,(x,y) in enumerate(zip(xs,ys)):
            if x==y==-1:
                extra=i
                xs[i],ys[i]=10,10+delta
            elif x==-1:
                xs[i]=10+(y+delta)%2
            elif y==-1:
                ys[i]=10+(x+delta)%2
        if sum(xs)%2:
            if extra is None: continue
            xs[extra]^=1; ys[extra]^=1
        target=((max(sum(xs),sum(ys))+3)//4)*4
        assert target<=88
        for row,gap in zip((xs,ys),gaps):
            change=target-sum(row)
            assert change%2==0 and change>=0
            row[gap]+=change
        projected=mv(mat,xs+ys)
        assert all(x%4==0 for x in projected)
        u=[128+x//4 for x in projected]+[128]*18
        actual=active(mv(a,u),h,16)
        assert sig==actual
        tried+=1
        if len(selected)<2:
            selected.append(dict(filled=xs+ys,signature=sig,prefix=u))
    assert tried>100
    return dict(checked=tried,examples=selected)


def count(h):
    assert all(h[i][j]==h[(i+1)%8+8*(i//8)][(j+1)%8+8*(j//8)]==h[i^8][j^8]
               for i,j in product(range(16),repeat=2))
    root=Path('work/state')
    root.mkdir(exist_ok=True)
    cpp=Path('proof/state_count.cpp')
    run([os.environ.get('CXX','c++'),'-std=c++17','-O3',cpp,'-o',root/'counter'],root/'compile.log')
    data='\n'.join(' '.join(map(str,row)) for row in h)+'\n'
    with (root/'info').open('w') as fd:
        result=subprocess.run([root/'counter'],env=ENV,timeout=2400,check=True,text=True,
                              input=data,stdout=subprocess.PIPE,stderr=fd)
    (root/'out').write_text(result.stdout)
    records=[list(map(int,s.split())) for s in result.stdout.splitlines()]
    assert [r[:2] for r in records]==[list(t) for t in product(range(2),range(1,17))]
    values=[]
    for parity in (0,1):
        totals=[sum(F(16*r[col],r[1]) for r in records if r[0]==parity) for col in (2,3)]
        assert all(x.denominator==1 for x in totals)
        values.append([int(x) for x in totals])
    lower,upper=map(sum,zip(*values))
    assert 2**43<lower<=upper<=2**44
    return dict(lower=lower,upper=upper,bits=44,by_parity=values,anchored=records,counter=sha(cpp))


if __name__=='__main__':
    init()
    start=time.monotonic()
    bits,a,h=spec('radio')
    assert bits==12 and max(map(max,h))==10 and min(d for row in h for d in row if d)==6
    proj=certify_matrix(a)
    joined=examples(a,h,proj)
    print('16 integral basis images, max displacement 88, sample count',joined['checked'],flush=True)
    totals=count(h)
    print('proved bounds',totals['lower'],totals['upper'],totals['bits'],flush=True)
    small=tiny()
    print('exhaustive tiny partitions',small,flush=True)
    save_json('results/states.json',dict(**totals,status='PASS',spec=sha('specs/radio.json'),
        checker=sha(__file__),tiny=small,samples=joined,projection_times_four=proj,
        seconds=round(time.monotonic()-start,3)))
