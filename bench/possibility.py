"""Measure exact possible winners independently of either hardware stopping rule."""
from pathlib import Path
from collections import Counter,defaultdict
import sys,json,csv,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,save_json,sha
from report import save,get


def study(key):
    doc=get('specs/'+key+'.json')
    book=get(f'results/{key}.json')
    w=doc['bits']
    rows=[int(s[::-1],2) for s in doc['rows']]
    n,k=len(doc['rows'][0]),len(rows)
    assert len(set(m.bit_count() for m in rows))==1
    assert len(set(map(len,doc['rows'])))==1 and len(set(rows))==k
    # Bucket occupancy depends on the origin. Match the compiler's removal
    # of common coordinates, even though this cannot change a decision.
    active=0
    for m in rows: active|=m^rows[0]
    rows=[m&active for m in rows]
    pairs=[[(i,(v&~u).bit_count(),int(i<j)) for i,v in enumerate(rows) if i!=j]
           for j,u in enumerate(rows)]
    H=max(t[1] for p in pairs for t in p)
    groups={d['group']:g for g,d in book['groups'].items()}
    path=Path(f'work/{key}/cases.txt')
    assert sha(path)==book['cases_sha256']
    cols={name:2+book['columns'].index(name) for name in ['fold','pair','q1']}
    hist=defaultdict(Counter)
    stage=defaultdict(Counter)
    for line in path.open():
        fields=line.split()
        group=groups[int(fields[0])]
        answer=int(fields[1])
        words=[int(x,16) for x in fields[-w:]]
        lengths={m:int(fields[q]) for m,q in cols.items()}
        g=hist[group]
        g['n']+=1
        p=[0]*k
        best=None
        possible=set(range(k))
        kept=set(range(k))
        stop=None
        first=None
        for t in range(w+1):
            a=stage[group,t]
            a['possible']+=len(possible)
            a['min_needed']+=int(len(possible)>1)
            a['kept_next']+=len(kept)*int(stop is None)
            a['bucket_needed']+=int(stop is None)
            if len(possible)>1:
                g['possible_updates']+=len(possible)
            if stop is None:
                g['live_updates']+=len(kept)
            if t==w: break
            val=words[t] if t==0 else words[t]^((1<<n)-1)
            p=[2*v+(val&m).bit_count() for v,m in zip(p,rows)]
            d=1<<(w-1-t)
            if len(possible)>1:
                # Favor j and evaluate its best simultaneous margin. A row
                # already ruled out can never reappear under restriction.
                possible={j for j in possible if all(
                    d*(p[i]-p[j])+h*(d-1)>=bias for i,h,bias in pairs[j])}
            low=min(p)
            origin=low-low%4
            kept={j for j in kept if p[j]-origin<H+3}
            assert answer in possible and possible<=kept
            if len(possible)==1 and best is None:
                best=t+1
            hit=t==0 and any(not ((v^~val)&active) for v in rows)
            if stop is None and (len(kept)==1 or hit or t==w-1): stop=t+1
            if first is None and (sum(1 for u in p if u-low<H)==1 or hit or t==w-1): first=t+1
        assert possible=={answer} and p.index(min(p))==answer
        assert lengths==dict(pair=best,fold=stop,q1=first),(key,group,lengths,best,stop,first)
        assert best<=first<=stop
        g['tight']+=best
        g['exact_min']+=first
        g['bucket']+=stop
        g['same']+=int(best==stop)
        g['extra_max']=max(g['extra_max'],stop-best)
        g['q1_max']=max(g['q1_max'],first-best)
    records=[]
    summaries={}
    for group,g in sorted(hist.items()):
        num=g['n']
        assert num==book['groups'][group]['n']
        assert sum(stage[group,t]['bucket_needed'] for t in range(w+1))==g['bucket']
        assert sum(stage[group,t]['min_needed'] for t in range(w+1))==g['tight']
        summaries[group]=dict(n=num,mean_first=g['tight']/num,mean_bucket=g['bucket']/num,
            mean_exact_min=g['exact_min']/num,same=g['same']/num,
            worst_extra=g['extra_max'],worst_extra_min=g['q1_max'],
            dense_terms=k*w,active_if_only_possible=g['possible_updates']/num,
            bucket_live=g['live_updates']/num,bucket_broadcast=k*g['bucket']/num)
        for t in range(w+1):
            h=stage[group,t]
            records.append(dict(dataset=key,group=group,planes_seen=t,n=num,
                 possible_mean=h['possible']/num,need_next=h['min_needed']/num,
                 bucket_reads_next=h['bucket_needed']/num,
                 kept_per_issued_word=h['kept_next']/h['bucket_needed'] if h['bucket_needed'] else None))
    return records,summaries


if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    init()
    book={}; items=[]
    for key in ['radio','digits']:
        records,results=study(key)
        items+=records
        book[key]=dict(groups=results,source=sha('specs/'+key+'.json'),cases=sha('work/'+key+'/cases.txt'))
        print(key,results['noise100' if key=='radio' else 'digits'],flush=True)
    save('results/possibility.csv',items)
    save_json('results/possibility.json',dict(status='PASS',model=sha(__file__),data=book))
