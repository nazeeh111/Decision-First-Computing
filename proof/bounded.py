"""Check the prefix-optimal circuit. No import from the compiler or workload oracle."""
import json,sys
from pathlib import Path
from verify import Proof,init,run,save_json,sha

init()
src=Path('rtl/boundpair.v')
ref=Path('rtl/rtmin.v')
p=Proof('boundpair','specs/radio.json','fold',1)
assert (p.k,p.n,p.b,p.h,p.dead,p.s)==(16,32,12,10,15,4)
record=json.loads(Path('results/proof/rtmin.json').read_text())
assert record['status']=='PASS' and record['rtl_sha256']==sha(ref)
assert record['checker_sha256']==sha('proof/retime.py')
assert record['prerequisite_checker']==sha('proof/verify.py')
assert record['prerequisite_rtl']==sha('rtl/q1.v')
assert record['spec_sha256']==sha(p.spec)
text=src.read_text()
shared=['df_digit','df_advance','df_trim','df_resolve']
def module(raw,name):
    assert raw.count('module '+name+'(')==1
    return raw.split('module '+name+'(',1)[1].split('endmodule',1)[0]
for m in shared:
    assert module(text,m)==module(ref.read_text(),m)
net=p.root/'net.json'
cmd=f'read_verilog {src}; hierarchy -check -top core; proc; check -assert; write_json {net}'
run(['yosys','-Q','-p',cmd],p.root/'net.log')
mods=json.loads(net.read_text())['modules']
assert set(mods)==set(shared+['df_cert','core'])
top=mods['core']
wires={name:item['bits'] for name,item in top['netnames'].items()}
def link(name,kind,pins):
    c=top['cells'][name]
    assert c['type']==kind
    assert c['connections']=={k:wires[v] for k,v in pins.items()}
    assert all(len(c['connections'][k])==len(v['bits']) for k,v in mods[kind]['ports'].items())
link('counts','df_digit',dict(word='word',first='first',costs='costs',perfect='perfect'))
link('trim','df_trim',dict(raw='raw',updated='state',base='unused'))
link('advance','df_advance',dict(prior='state',costs='costs',raw='next_raw'))
link('resolve','df_resolve',dict(vals='state',alone='alone',winner='best'))
link('test','df_cert',dict(vals='state',count='count',certified='certified'))
assert {n:(d['direction'],len(d['bits'])) for n,d in top['ports'].items()}==dict(
    clk=('input',1),rst=('input',1),valid=('input',1),word=('input',32),
    addr=('output',4),ready=('output',1),done=('output',1),winner=('output',4))
p.results['checks']['cut']=dict(status='checked',command=cmd,shared=shared,source=sha(ref))

# Independent inequality. Use the actual signed suffix lower bound in its
# rearranged nonnegative form. 16 bits suffice even for 15*2048.
lines=[text,"""
module check(input [63:0] g, input [3:0] t);
  wire [15:0] cert, valid, zero;
  df_cert dut(g,t,cert);
  wire [15:0] scale = 16'b1 << (12-t);
  genvar i;
  generate for(i=0;i<16;i=i+1) begin
    assign valid[i]=g[4*i+:4] < 10 || g[4*i+:4]==15;
    assign zero[i]=g[4*i+:4]==0;
  end endgenerate
  wire legal = (t>0 && t<12 && (&valid) && (|zero));
"""]
for j in range(16):
    cond=[f'zero[{j}]']
    for i in range(16):
        if i==j: continue
        h=len(p.rows[j]-p.rows[i])
        g=f'g[{4*i}+:4]'
        cond.append(f'({g}==15 || {g}*scale >= {h}*(scale-1) + {int(i<j)})')
    lines.append(f'  always @* if (legal) assert(cert[{j}]==('+' && '.join(cond)+'));')
lines.append('endmodule')
p.check('exact_stop','\n'.join(lines))

# Replace only the checked module outputs by arbitrary sequences for the
# universal, one-transition controller test.
stub=[]
for name,m in mods.items():
    if name=='core': continue
    ports=[]; free=[]
    for pin,desc in m['ports'].items():
        ports.append(f"{desc['direction']} [{len(desc['bits'])-1}:0] {pin}")
        if desc['direction']=='output':
            free.append(f'assign {pin}=$anyseq;')
    stub+=['module '+name+'('+','.join(ports)+');',*free,'endmodule']
p.check('control','\n'.join(stub)+'\nmodule check('+module(text,'core')+"""
  reg old_reset, old_retire;
  reg [95:0] old_result;
  reg [3:0] old_count, old_index;
  wire terminal=count!=0 && ((|certified) || count==12);
  always @(posedge clk) begin
    old_reset<=rst; old_retire<=terminal;
    old_count<=count+valid; old_result<=valid ? next_raw : raw;
    old_index<=best;
  end
  always @* begin
    assert(first==(count==0));
    assert(ready==(!terminal && !rst));
    if (count<=12) assert(addr==(count==12 ? 0 : count));
    assert(done==(old_retire && !old_reset));
    if (done) assert(winner==old_index);
    if (old_reset || old_retire) assert(count==0 && raw==0);
    else assert(raw==old_result && count==old_count);
  end
endmodule
""",True)
p.results.update(checker_sha256=sha('proof/bounded.py'),mode='boundpair',
                 prerequisite_checker=sha('proof/retime.py'),prerequisite_rtl=sha(ref),status='PASS')
save_json('results/proof/boundpair.json',p.results)
