"""Reject unresolved nets or constants in the observable BLIF cones.

ABC can warn about undriven aliases of unused upper carry bits. A warning
outside every output's transitive fan-in is harmless for this comparison.
"""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,sha,save_json


def cones(path):
    cells={}
    for line in path.read_text().splitlines():
        if not line.startswith('.'):
            continue
        op,*v=line.split()
        if op=='.inputs': inputs=set(v)
        elif op=='.outputs': outputs=set(v)
        elif op=='.names':
            assert v[-1] not in cells
            cells[v[-1]]=v[:-1]
        else:
            assert op in ('.model','.end')
    all_inputs={v for group in cells.values() for v in group}
    dangling=all_inputs-inputs-set(cells)
    visited=set()
    remaining=list(outputs)
    while remaining:
        w=remaining.pop()
        if w in visited: continue
        assert w not in dangling and w!='$undef',w
        visited.add(w)
        if w not in inputs:
            assert w in cells,w
            remaining.extend(cells[w])
    return dict(blif=sha(path),outputs=len(outputs),inputs=len(inputs),reachable=len(visited),
                all_undriven_aliases=len(dangling),reachable_undriven=0)


if __name__=='__main__':
    init()
    for name in sys.argv[1:] or ['fast','rtmin','boundpair']:
        stats={tag:cones(Path('work/cec',name,tag+'.blif')) for tag in ('rtl','device')}
        rec=Path('results/equivalence')/(name+'.json')
        if rec.exists():
            r=json.loads(rec.read_text())
            assert all(r['stages'][k]['blif']==v['blif'] for k,v in stats.items())
            save_json(f'results/cones/{name}.json',dict(status='PASS',checker=sha(__file__),records=stats))
        print(name,stats)
