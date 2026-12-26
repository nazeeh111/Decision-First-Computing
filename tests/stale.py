"""Ensure table generation rejects a changed simulator, model or trace generator."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bench'))
from report import init, get, validate_implementation, save_json

init()
checked=[]
for kind in ('chips','libmap'):
    record=get('results/activity/'+kind+'/fast.json')
    validate_implementation(record)
    for key in ('code','model','trace_code'):
        for fault in ('missing','altered'):
            other=dict(record)
            if fault=='missing':
                del other[key]
            else:
                other[key]='0'*64
            try:
                validate_implementation(other)
            except ValueError as err:
                assert key in str(err)
                checked.append([kind,key,fault])
            else:
                raise AssertionError([kind,key,fault])
save_json('results/stale.json',dict(status='PASS',rejected=checked))
print(f'Rejected {len(checked)} missing or mismatched dependencies')
