"""Post-hoc plateau challenge. Check exact word counts through mapped cells."""
from pathlib import Path
import sys,random,json
from activity import to_network
from common import init,save_json,sha,run
from bank import Bank
from vectors import prefixes,stop_lengths,tx
from collections import Counter
init()
r=Path('work/offset')
r.mkdir(exist_ok=True,parents=True)
a=Bank.read('specs/radio.json')
d=a.dist
rad=a.radius
pos=a.pos
w=a.w
rng=random.Random(0xDECA)
sets={
    'unit_boundary':[[1024 if t>0 else 1023 for t in tx(a,i)] for i in range(16)],
    'aligned':[[((1<<j) if t>0 else (1<<j)-1) + offset for t in tx(a,i)]
               for j in range(11) for offset in (0,-2048) for i in range(16)],
    'misaligned':[[1024+round(40*(v+rng.gauss(0,0.65))) for v in tx(a,i)]
                  for i in range(16) for _ in range(32)],
    'unstructured':[[rng.randrange(1008,1040) for _ in range(32)] for _ in range(512)]}
cases=[]
for g,vs in sets.items():
    for vector in vs:
        scores=a.scores(vector)
        ans=scores.index(max(scores))
        words=a.planes(vector)
        p=prefixes(a,words,pos,d)
        lengths=stop_lengths(a,p,d,rad,w)
        lengths['fast']=lengths['fold']
        lengths['lift']=lengths['fast']
        # The first varying digit can play the role of the sign digit.
        for j,x in enumerate(words):
            if x not in (0,2**32-1):
                if ((~x if j==0 else x)&a.active) in pos:
                    lengths['lift']=min(lengths['lift'],j+1)
                break
        if g=='unit_boundary':
            assert lengths['fast']==12 and lengths['lift']==lengths['pair']==2
        assert lengths['pair']<=lengths['lift']<=lengths['fast']
        cases.append((g,ans,lengths,words))
results={}
for design,key in [('fast','fast'),('lift','lift'),('rtmin','q1'),('rtpair','pair')]:
    net=Path(f'work/chips/{design}/net.json')
    assert sha(net)==json.loads(Path(f'results/chips/{design}/map.json').read_text())['sha256']
    to_network(net,None,r/'network')
    counts=Counter()
    with (r/'stim').open('w') as f:
        print('-1 1 0 0 0 0 0 0',file=f)
        due=0
        for g,ans,lengths,words in cases:
            group=list(sets).index(g)
            for j,word in enumerate(words[:lengths[key]]):
                print(group,0,1,format(word,'x'),1,j,0,0,file=f)
            print(group,0,1,format(word,'x'),0,0,1,ans,file=f)
            counts[g]+=lengths[key]
        print('-1 0 0 0 1 0 0 0',file=f)
    run(['work/netsim',r/'network',r/'stim'],r/(design+'.log'))
    lines=(r/(design+'.log')).read_text().splitlines()
    assert lines[-1].startswith('PASS ') and int(lines[-1].split()[2])==len(cases)
    assert [int(l.split()[2]) for l in lines[:-1]]==[counts[g] for g in sets]
    results[design]=dict(n=len(cases),net=sha(net),reads=dict(counts),
        per_query={g:counts[g]/len(vs) for g,vs in sets.items()})
    print(design,results[design]['per_query'])
save_json('results/offset.json',dict(designs=results,groups={g:len(vs) for g,vs in sets.items()}))
