"""Independent, bit-parallel truth table of the flattened tiny miter.
Every bit position in a Python integer is one complete signed input vector.
Each wire is a (may_be_zero, may_be_one) pair with unknown power-on flops.
"""
from pathlib import Path
from graphlib import TopologicalSorter
import sys, json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init, run, save_json, sha
if not __debug__:
    raise RuntimeError('enable assertions')
init()
root=Path('work/small')
root.mkdir(parents=True,exist_ok=True)
path=Path('proof/tiny_miter.sv')
cmd=f'read_verilog -formal -sv {path}; prep -top miter -flatten; memory_map; techmap; opt; dffunmap; simplemap; opt_clean; stat; write_json {root}/net.json'
sec=run(['yosys','-Q','-p',cmd],root/'map.log')
m=json.loads((root/'net.json').read_text())['modules']['miter']
N=1<<18
F=(1<<N)-1
truth={'0':(F,0),'1':(0,F)}
clk=m['ports']['clk']['bits'][0]
assert len(m['netnames']['x']['bits'])==18
for j,b in enumerate(m['netnames']['x']['bits']):
    span=1<<j
    word=((1<<span)-1)<<span
    length=2*span
    while length<N:
        word|=word<<length
        length*=2
    truth[b]=F^word,word
links={}
flops={}
for c in m['cells'].values():
    t=c['type']
    pins=c['connections']
    if t=='$scopeinfo':
        continue
    if t=='$anyconst':
        assert pins['Y']==m['netnames']['x']['bits']
        continue
    assert all(len(v)==1 for v in pins.values())
    i={p:v[0] for p,v in pins.items()}
    if t=='$_DFF_P_':
        assert i['C']==clk
        flops[i['Q']]=i['D']
        truth[i['Q']]=F,F
    else:
        assert t in ('$_MUX_','$_AND_','$_XOR_','$_NOT_','$_OR_')
        links[i.pop('Y')]=t,i
for n in m['netnames'].values():
    if 'init' in n['attributes']:
        for b,v in zip(n['bits'],reversed(n['attributes']['init'])):
            assert b in flops and v in '01'
            truth[b]=truth[v]
order=list(TopologicalSorter({n:list(i.values()) for n,(t,i) in links.items()}).static_order())
for tick in range(6):
    for n in order:
        if n not in links:
            assert n in truth
            continue
        t,p=links[n]
        a,A=truth[p['A']]
        if t=='$_NOT_':
            truth[n]=A,a
            continue
        b,B=truth[p['B']]
        if t=='$_AND_':
            truth[n]=a|b,A&B
        elif t=='$_OR_':
            truth[n]=a&b,A|B
        elif t=='$_XOR_':
            truth[n]=(a&b)|(A&B),(a&B)|(A&b)
        else:
            z,s=truth[p['S']]
            truth[n]=(z&a)|(s&b),(z&A)|(s&B)
    if tick<5:
        truth.update({q:truth[d] for q,d in flops.items()})
ok=truth[m['ports']['ok']['bits'][0]]
assert ok==(0,F),f'{ok[0].bit_count()} non-certified cases'
counts=[]
l,h=(truth[b] for b in m['netnames']['truth']['bits'])
for i in range(4):
    counts.append((l[i&1]&h[i>>1]).bit_count())
assert sum(counts)==N and min(counts)>0
save_json('results/proof/tiny_truth.json',dict(status="PASS",miter_sha256=sha(path),
    checker_sha256=sha(__file__),gates=len(links),flops=len(flops),assignments=N,
    winner_counts=counts,unknown_initial_state=True,yosys_command=cmd,netlist_sha256=sha(root/'net.json')))
print(N,'universal miter cases passed, winner counts',counts)
