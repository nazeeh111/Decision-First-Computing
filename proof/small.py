"""Whole-transaction RTL miter for the 4 x 6 x 3 instance. Includes both cores."""
from pathlib import Path
import sys, json, re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init, sha, run, save_json

init()
root=Path('work/small')
root.mkdir(exist_ok=True)
spec=json.loads(Path('specs/tiny.json').read_text())
assert spec['bits']==3 and len(spec['rows'])==4 and all(len(r)==6 for r in spec['rows'])
sources=['rtl/tiny_fixed.v','rtl/tiny_fold.v']
s=''
for prefix,path in zip(('a','b'),sources):
    s+=re.sub(r'\b(core|df_\w+)\b',lambda m:prefix+'_'+m.group(),Path(path).read_text())
s+="""
module miter(input clk, output ok);
  (* anyconst *) reg [17:0] x;
  reg [2:0] t = 0;
  reg seen = 0;
  reg [1:0] saved;
  wire a_done, b_done, a_ready, b_ready;
  wire [1:0] a_addr,b_addr,a_w,b_w;
  wire rst = t==0;
  wire valid = t>=1 && t<=3;
  wire [5:0] word = t==1 ? x[17:12] : t==2 ? x[11:6] : x[5:0];
  a_core refbank(clk,rst,valid,word,a_ready,a_addr,a_done,a_w);
  b_core candidate(clk,rst,valid && !seen && !b_done,word,b_ready,b_addr,b_done,b_w);
  reg error = 0, owed = 0;
  always @(posedge clk) begin
    t <= t+1;
    if (!rst) begin
      owed <= !b_ready;
      if (b_done) begin seen<=1; saved<=b_w; end
      if ((valid && (!a_ready || (a_addr!=t-1))) ||
          (valid && !seen && !b_done && b_ready && b_addr!=t-1) ||
          (owed!=b_done) ||
          (b_done && (seen || t<3)) || a_done) error<=1;
    end
  end
"""
for j in range(6):
    s+=f"  wire signed [6:0] x{j} = $signed({{x[{j+12}],x[{j+6}],x[{j}]}});\n"
for i,r in enumerate(spec['rows']):
    s+=f"  wire signed [6:0] s{i} = 7'sd0 "+''.join((' + ' if c=='1' else ' - ')+f'x{j}' for j,c in enumerate(r))+';\n'
s+="""
  wire [1:0] truth = (s0>=s1 && s0>=s2 && s0>=s3) ? 0 :
                    (s1>=s2 && s1>=s3) ? 1 : (s2>=s3) ? 2 : 3;
  assign ok = (t==5) && (owed==b_done) && !error && a_done && (a_w==truth) &&
              (seen ^ b_done) && ((seen ? saved : b_w)==truth);
endmodule
"""
path=Path('proof/tiny_miter.sv')
# Recreate the self-contained miter, keeping the source byte-comparable.
if not path.exists() or path.read_text()!=s:
    path.write_text(s)
cmd=f'read_verilog -formal -sv {path}; prep -top miter -flatten; memory_map; opt; check -assert; sat -seq 6 -prove-skip 5 -prove ok 1 -verify -show x,t,truth,a_done,b_done,a_w,b_w'
log=root/'sat.log'
sec=run(['yosys','-Q','-p',cmd],log,timeout=2400)
lines=log.read_text().splitlines()
assert any('SAT proof finished - no model found: SUCCESS!' in l for l in lines)
save_json('results/proof/tiny_miter.json',dict(status='UNSAT',seconds=sec,inputs=2**18,
          sources={p:sha(p) for p in sources},miter_sha256=sha(path),command=cmd,
          proof_lines=[l for l in lines if 'Solving problem with' in l or 'SAT proof finished' in l]))
print('PASS all 262144 tiny transactions, both RTL cores vs direct bipolar sums',sec)
