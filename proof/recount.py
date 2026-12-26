"""Independent count using compatibility sets. No rotations or anchoring at row 0.

Each pair has a finite alphabet, including a distinct symbol for absent rows.
A prefix of pair labels narrows the remaining alphabets by pairwise compatibility.
The cache merges partial assignments only when those alphabets and all terminal
conditions agree. Unlike state_count.cpp, count all 16 possible zero locations.
"""
from pathlib import Path
import itertools,functools,sys,time,json,subprocess,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,save_json,sha,run,ENV


def count(rows,delta,limit=9,native=False):
    n=len(rows)//2
    def h(i,j):
        return sum(a!=b for a,b in zip(rows[i],rows[j]))//2
    # Cardinalities of the exclusive sets are symmetric for this codebook.
    alphabet=[(a,b) for a,b in itertools.product([None]+list(range(limit+1)),repeat=2)
              if a is None or b is None or ((a^b)&1==delta and abs(a-b)<h(0,n))]
    assert all(h(i,i+n)==h(0,n) for i in range(n))
    full=(1<<len(alphabet))-1
    edge={}
    for i in range(n):
        for j in range(i+1,n):
            sep=[[h(i+u*n,j+v*n) for v in (0,1)] for u in (0,1)]
            edge[i,j]=[sum(1<<m for m,other in enumerate(alphabet) if all(
                a is None or b is None or abs(a-b)<sep[r][s]
                for r,a in enumerate(pair) for s,b in enumerate(other))) for pair in alphabet]

    # Each complete half tracks its sum mod 4. In a half with a missing
    # element, 4 or 5 means it can attain any sufficiently large integer
    # of that parity. 6 admits either parity through a wholly missing pair.
    def extend(state,x,y):
        if state==6 or (x is None and y is None): return 6
        if x is None:
            return 4+(state+y+delta)%2
        if state>=4:
            return 4+(state+x)%2
        return (state+x)%4
    # Track the presence of a complete pair and a normalized zero.
    transition={}
    for a,b,tag in itertools.product(range(7),range(7),range(4)):
        transition[a,b,tag]=[(extend(a,x,y),extend(b,y,x),
            tag|int(0 in (x,y))|2*int(x is not None and y is not None)) for x,y in alphabet]

    if native:
        # Reversing pair order preserves the residues. Each full sum is
        # additive mod 4 until an absence, then mod 2 with partner parity.
        # A wholly absent pair is absorbing. Both flags use commutative OR.
        states=list(itertools.product(range(7),range(7),range(4)))
        number={s:i for i,s in enumerate(states)}
        data=[f'{n} {len(alphabet)}']
        for masks in edge.values():
            data.extend(f'{mask>>64} {mask&((1<<64)-1)}' for mask in masks)
        data.extend(' '.join(str(number[m]) for m in transition[s]) for s in states)
        query='\n'.join(data)+'\n'
        suffix=f'{delta}-{limit}'
        root=Path('work/state')
        (root/f'compatibility-{suffix}.txt').write_text(query)
        proc=subprocess.run([root/'compatibility'],input=query,text=True,capture_output=True,
                            timeout=3000,check=True,env=ENV)
        print(proc.stderr.strip(),flush=True)
        (root/f'histogram-{suffix}.txt').write_text(proc.stdout)
        low=high=total=0
        seen=set()
        for line in proc.stdout.splitlines():
            k,v=map(int,line.split())
            assert k not in seen and 0<=k<len(states) and v>0
            seen.add(k); total+=v
            a,b,tag=states[k]
            if tag&1 and a in (0,4,6) and b in (0,4,6):
                high+=v
                if tag==3 and min(a,b)>=4:low+=v
        assert low<=high<=total<=len(alphabet)**n
        print('parity',delta,'maximum label',limit,(low,high),flush=True)
        return low,high

    # Cache compatibility updates separately from the terminal conditions.
    # Fixed coefficient operations are independent of the row-order DP in C++.
    @functools.lru_cache(maxsize=40000)
    def continuations(allowed):
        i=n-len(allowed)
        masks=allowed[0]
        alternatives=[]
        while masks:
            bit=masks&-masks
            m=bit.bit_length()-1
            masks^=bit
            alternatives.append((m,tuple(v&edge[i,j][m] for j,v in enumerate(allowed[1:],i+1))))
        return alternatives

    @functools.lru_cache(maxsize=500000)
    def visit(allowed,a,b,tag):
        if not allowed:
            valid=(tag&1 and a in (0,4,6) and b in (0,4,6))
            return int(valid and tag==3 and min(a,b)>=4),int(valid)
        low=high=0
        table=transition[a,b,tag]
        for m,tail in continuations(allowed):
            u,v=visit(tail,*table[m])
            low+=u
            high+=v
        return low,high
    result=visit((full,)*n,0,0,0)
    print('parity',delta,result,visit.cache_info(),flush=True)
    visit.cache_clear()
    continuations.cache_clear()
    return result


if __name__=='__main__':
    init()
    start=time.monotonic()
    spec=Path('specs/radio.json')
    rows=json.loads(spec.read_text())['rows']
    if not __debug__:raise RuntimeError('enable assertions')
    cpp=Path('proof/compatibility.cpp')
    root=Path('work/state')
    root.mkdir(exist_ok=True,parents=True)
    run([os.environ.get('CXX','c++'),'-O3','-std=c++17',cpp,'-o',root/'compatibility'],root/'compatibility.log')
    smaller=[]
    for d in (0,1):
        check=count(rows,d,2,native=True)
        assert count(rows,d,2)==check
        smaller.append(check)
    totals=[count(rows,d,native=True) for d in (0,1)]
    low,high=map(sum,zip(*totals))
    bits=high.bit_length() if high&(high-1) else high.bit_length()-1
    assert 2**(bits-1)<low<=high<=2**bits
    save_json('results/recount.json',dict(status='PASS',lower=low,upper=high,bits=bits,
        spec=sha(spec),checker=sha(__file__),kernel=sha(cpp),reduced=smaller,by_parity=totals,seconds=round(time.monotonic()-start,3)))
    print('bounds',low,high,bits)
