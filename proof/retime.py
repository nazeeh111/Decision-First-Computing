"""Translation validation of the moved register boundary, against the pinned proof."""
import sys,json
from pathlib import Path
from verify import Proof,init,run,save_json,sha
if not __debug__:
    raise RuntimeError("assertions are required")
init()
design=sys.argv[1] if len(sys.argv)>1 else 'fast'
assert design in ('fast','lift','rtmin','b8_fast','b16_fast')
bits=8 if design=='b8_fast' else 16 if design=='b16_fast' else 12
count_bits=bits.bit_length()
addr_bits=(bits-1).bit_length()
q,ref=(1,'q1') if design=='rtmin' else (4,'fold')
if bits!=12: ref=f'b{bits}_fold'
src=Path(f'rtl/{design}.v')
base=Path(f'rtl/{ref}.v')
record=json.loads(Path(f'results/proof/{ref}.json').read_text())
assert record['status']=='PASS' and record['rtl_sha256']==sha(base)
assert record['checker_sha256']==sha('proof/verify.py')
assert record['spec_sha256']==sha('specs/radio.json')
p=Proof(design,'specs/radio.json','fold',q,bits)
raw=src.read_text()
def module(s,k):
    return 'module '+k+'('+s.split('module '+k+'(',1)[1].split('endmodule',1)[0]+'endmodule\n'
lift=design=='lift'
assert module(raw,'df_resolve')==module(base.read_text(),'df_resolve')
if not lift:
    assert module(raw,'df_digit')==module(base.read_text(),'df_digit')
else:
    old=module(base.read_text(),'df_digit').replace('module df_digit(', 'module original_digit(')
    p.check('aligned',raw+old+'''
module check(input [31:0] word,input first);
  wire [79:0] costs,a,unused;
  wire [15:0] match,b,other;
  df_digit implementation(word,first,costs,match);
  original_digit reference(word,first,a,other);
  original_digit normalized(first ? word : ~word,1'b1,unused,b);
  always @* assert(costs==a && match==b);
endmodule
''')
net=p.root/'net.json'
run(['yosys','-Q','-p',f'read_verilog {src}; hierarchy -check -top core; proc; check -assert; write_json {net}'],p.root/'net.log')
mods=json.loads(net.read_text())['modules']
top=mods['core']
sig={k:v['bits'] for k,v in top['netnames'].items()}
def link(inst,kind,ports):
    cell=top['cells'][inst]
    assert cell['type']==kind
    assert cell['connections']=={k:sig[v] for k,v in ports.items()}
    assert all(len(cell['connections'][k])==len(v['bits']) for k,v in mods[kind]['ports'].items())
link('counts','df_digit',dict(word='word',first='first',costs='costs',perfect='perfect'))
link('advance','df_advance',dict(prior='state',costs='costs',raw='next_raw'))
link('trim','df_trim',dict(raw='raw',updated='state',base='unused'))
link('resolve','df_resolve',dict(vals='state',alone='alone',winner='best'))
assert {k:len(v['bits']) for k,v in top['ports'].items()}==dict(clk=1,rst=1,valid=1,word=32,ready=1,addr=addr_bits,done=1,winner=4)
p.results['checks']['cut']=dict(status='checked',source=sha(base),shared=['df_resolve'] if lift else ['df_digit','df_resolve'])
p.check('across_register',raw+module(base.read_text(),'df_update')+f"""
module check(input [63:0] g,input [79:0] c);
  wire [63:0] ref_y, mapped_y, empty;
  wire [95:0] z;
  wire [5:0] f0,f1,f2;
  wire [15:0] valid, low;
  df_update original(g,c,ref_y,f0);
  df_advance first(g,c,z);
  df_trim second(z,mapped_y,f1);
  df_trim reset_trim(96'b0,empty,f2);
  genvar i;
  generate for(i=0;i<16;i=i+1) begin
    assign valid[i]=(g[i*4+:4]<{p.lim} || g[i*4+:4]==15) && c[i*5+:5]<=16;
    assign low[i]=g[i*4+:4]<{q};
  end endgenerate
  always @* begin
    assert(empty==0);
    if ((&valid) && (|low)) assert(ref_y==mapped_y);
  end
endmodule
""")
# Free cut outputs prevent the clocked harness from assuming data constraints.
stub=[]
for name,m in mods.items():
    if name=='core':
        continue
    ports=[]; assignments=[]
    for pin,desc in m['ports'].items():
        ports.append(f"{desc['direction']} [{len(desc['bits'])-1}:0] {pin}")
        if desc['direction']=='output':
            assignments.append(f'assign {pin}=$anyseq;')
    stub+=['module '+name+'('+','.join(ports)+');',*assignments,'endmodule']
stripped='module check('+raw.split('module core(',1)[1].split('endmodule',1)[0]
guard='flat' if lift else '(count==0)'
shadow='reg was_flat; always @(posedge clk) was_flat <= rst || terminal || (flat && (!valid || word == 0 || word == 32\'hffffffff)); always @* assert(flat==was_flat);' if lift else ''
p.check('clock','\n'.join(stub+[''])+stripped+f"""
  reg was_reset, finish, old_valid;
  reg [95:0] stored_z;
  reg [{count_bits-1}:0] stored_count;
  reg [15:0] stored_match;
  reg [3:0] stored_index;
  integer j;
  reg [3:0] expected;
  wire terminal = count!=0 && (count=={bits} || match!=0 || alone);
  {shadow}
  always @* begin
    expected=best;
    for(j=15;j>=0;j=j-1) if(match[j]) expected=j;
  end
  always @(posedge clk) begin
    was_reset<=rst; finish<=terminal; old_valid<=valid;
    stored_z<=valid ? next_raw : raw;
    stored_count<=count + valid;
    stored_match<=valid ? ({guard} ? perfect : 16'd0) : match;
    stored_index<=expected;
  end
  always @* begin
    assert(first==(count==0));
    assert(ready==(!terminal && !rst));
    if (count<={bits}) assert(addr==(count=={bits} ? 0 : count));
    assert(done==(finish && !was_reset));
    if (done) assert(winner==stored_index);
    if (was_reset || finish) assert(count==0 && raw==0 && match==0);
    else assert(raw==stored_z && count==stored_count && match==stored_match);
  end
endmodule
""",True)
p.results['status']='PASS'
p.results['checker_sha256']=sha('proof/retime.py')
p.results['prerequisite_checker']=sha('proof/verify.py')
p.results['prerequisite_rtl']=sha(base)
save_json(f'results/proof/{design}.json',p.results)
