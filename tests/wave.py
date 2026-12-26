"""A small reproducible trace and a direct check of the exact signed result."""
import csv,sys,re,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,ivl,run
init()
run(ivl()+['-s','wave_tb','-o','work/wave','rtl/fast.v','tests/wave_tb.sv'],'work/wave_compile.log')
run(['vvp','work/wave'],'work/wave.log')
text=Path('work/wave.log').read_text()
assert 'PASS 3 words' in text
rows=json.loads(Path('specs/radio.json').read_text())['rows']
x=json.loads(re.search(r'const examples=(.*);',Path('demo/index.html').read_text())[1])['noise100']
assert len(x)==32
s=[sum(t if v=='1' else -t for t,v in zip(x,m)) for m in rows]
assert s.index(max(s))==3 and max(s)==23443 and sorted(s)[-2]==11133
with Path('results/worked.csv').open() as f:
    records=list(csv.DictReader(f))
assert len(records)==3
for i,r in enumerate(records):
    assert int(r['word_hex'],16)==sum(((t>>(11-i))&1)<<j for j,t in enumerate(x))
    h=[int(r['row_'+str(u)]) for u in range(16)]
    assert sum(v<15 for v in h)==[16,7,1][i]
    assert h[3]==[3,3,2][i]
print(text)
