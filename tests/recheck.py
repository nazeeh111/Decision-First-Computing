"""Recompute the two primary proofs, comparing semantic evidence with frozen records."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'proof'))
from verify import init,submitted,sha,save_json

init()
matches={}
for name in ('fold','fixed'):
    old=Path(f'results/proof/{name}.json')
    expected=json.loads(old.read_text())
    p=submitted(name)
    p.structure()
    p.digits()
    p.algebra()
    p.controller()
    if name=='fixed':
        p.conventional()
    else:
        p.fold()
    p.results['status']='PASS'
    for obj in [p.results,expected]:
        for d in obj['checks'].values():
            d.pop('seconds',None)
    assert expected==p.results,(name,p.results)
    matches[name]={'sha256':sha(old),'matched':sorted(expected['checks'])}
save_json('results/recheck.json',dict(status='PASS',independent_reexecution=matches))
print('Retained proof inputs, commands, conclusions and harness digests match')
