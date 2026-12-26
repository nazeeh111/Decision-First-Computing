"""Small stand-alone compiler and numerical checks beyond the two applications."""
from pathlib import Path
import json,sys,random,itertools,collections
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from bank import Bank,exact_stop
from generate import generate
from retime import retimed
from common import init,run,save_json
if not __debug__:
    raise RuntimeError('assertions required')
init()
root=Path('work/spec')
root.mkdir(exist_ok=True)
path=root/'custom.json'
def write(masks,b=3,**extra):
    spec=dict(objective='argmax_bipolar',tie='lowest_index',bits=b,rows=masks)
    spec.update(extra)
    path.write_text(json.dumps(spec)+'\n')
    return Bank.read(path)


invalid=[(['010','111'],3,{}),(['101','101'],3,{}),(['110','0X1'],3,{}),
         (['1','01'],3,{}),(['10','01'],1,{}),(['10','01'],True,{}),
         (['10','01'],3,{'tie':'highest'}),(['10','01'],3,{'clip':True})]
for args in invalid:
    try:
        write(args[0],args[1],**args[2])
    except ValueError:
        continue
    raise AssertionError('invalid objective was accepted')
# Six chips with a common positive and a common negative, an odd-size
# tournament and a non-radio dyadic bucket. Send both actual files to Yosys.
a=write(['101100','110010','110100'],7)
assert a.w==2 and a.choose()==2
for name in ['fold','fixed']:
    rtl=root/(name+'.v')
    rtl.write_text(generate(a,name,a.choose()))
    run([sys.executable,'proof/check_file.py',path,rtl,'--mode',name],root/(name+'.log'))
    assert json.loads(Path('results/proof/user_'+name+'.json').read_text())['status']=='PASS'
# Check direct whole-plane decision lower bounds by enumerating all suffixes.
tiny=Bank.read('specs/tiny.json')
assert tiny.n==6 and tiny.b==3
d=tiny.dist
hits=collections.defaultdict(set)
for x in itertools.product(range(-4,4),repeat=6):
    s=tiny.scores(x)
    ans=s.index(max(s))
    u=[3-y for y in x]
    for seen in (1,2):
        hits[tuple(t>>(3-seen) for t in u),seen].add(ans)
for (prefix,t),answers in hits.items():
    p=[sum(v for j,v in enumerate(prefix) if m>>j&1) for m in tiny.masks]
    assert exact_stop(p,d,3-t)==(len(answers)==1)
assert len(hits)==64+4096
# Inspect the instance-selection rule against all implementable dyadic buckets.
rng=random.Random(42)
for _ in range(160):
    n=rng.randrange(7,50); w=rng.randrange(1,n)
    rows=set()
    while len(rows)<6:
        positions=rng.sample(range(n),w)
        rows.add(sum(1<<i for i in positions))
    bank=Bank(tuple(sorted(rows)),n,rng.randrange(2,33))
    candidates=[bank.parameters(1<<j) for j in range(7)]
    selected=bank.parameters(bank.choose())
    assert (selected['state'],selected['buckets'])==min((v['state'],v['buckets']) for v in candidates)
    assert 'module core(' in retimed(bank,bank.choose())
save_json('results/spec_tests.json',dict(status='PASS',invalid=len(invalid),random_banks=160,
        checked_prefixes=len(hits),exhaustive_inputs=8**6,custom_q=a.choose(),common_erased=2))
print('PASS compiler, custom proof, 4,160 prefix classes, 160 bank layouts')
