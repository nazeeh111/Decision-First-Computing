"""Validate the cut through the conventional pipelined winner tree."""
from pathlib import Path
import json
from verify import Proof,init,sha,save_json
init()
p=Proof('pipe','specs/radio.json','fixed',1)
spec=json.loads(Path('results/proof/fixed.json').read_text())
assert spec['rtl_sha256']==sha('rtl/fixed.v') and spec['status']=='PASS'
assert spec['spec_sha256']==sha(p.spec) and spec['checker_sha256']==sha('proof/verify.py')
def read_module(name,file):
    src=Path(file).read_text()
    assert src.count('module '+name+'(')==1
    return src.split('module '+name+'(',1)[1].split('endmodule',1)[0]
for name in ['df_digit','df_full']:
    assert read_module(name,p.rtl)==read_module(name,'rtl/fixed.v')
p.structure()
m=p.mods['core']
byout=lambda kind,pin:{tuple(c['connections'][pin]):c for c in m['cells'].values() if c['type']==kind}
mux=byout('$mux','Y')
le=byout('$le','Y')
dffs=byout('$dff','Q')
wires={k:v['bits'] for k,v in m['netnames'].items()}
cuts=set()


def cross(bits):
    cell=dffs[tuple(bits)]
    assert cell['connections']['CLK']==wires['clk']
    assert int(cell['parameters']['CLK_POLARITY'],2)==1
    assert len(cell['connections']['D'])==len(bits)
    cuts.add(tuple(bits))
    return cell['connections']['D']


def visit(idx,value=None,depth=0):
    assert len(idx)==4
    if tuple(idx) in dffs:
        assert value is not None and depth==0
        idx,value=cross(idx),cross(value)
        depth+=1
    if all(q in ('0','1') for q in idx):
        i=int(''.join(reversed(idx)),2)
        assert value==wires['totals'][16*i:16*i+16] and depth==1
        return [i]
    choice=mux[tuple(idx)]['connections']
    cmp=le[tuple(choice['S'])]
    assert int(cmp['parameters']['A_SIGNED'],2)==int(cmp['parameters']['B_SIGNED'],2)==0
    left,right=cmp['connections']['A'],cmp['connections']['B']
    assert len(left)==len(right)==16
    if value is not None:
        assert mux[tuple(value)]['connections']==dict(A=right,B=left,S=choice['S'],Y=value)
    return visit(choice['B'],left,depth)+visit(choice['A'],right,depth)


assert visit(wires['p4_0i'])==list(range(16))
assert len(cuts)==8
p.results['checks']['pipeline_tree']=dict(status='checked',leaves=16,
    internal_register_bits=sum(map(len,cuts)),cut_count_per_leaf=1)
stubs=[]
for name,child in p.mods.items():
    if name=='core': continue
    ports=[]; free=[]
    for pin,desc in child['ports'].items():
        ports.append(f"{desc['direction']} [{len(desc['bits'])-1}:0] {pin}")
        if desc['direction']=='output':
            free.append(f'assign {pin}=$anyseq;')
    stubs+=['module '+name+'('+','.join(ports)+');',*free,'endmodule']
p.check('response','\n'.join(stubs)+'\nmodule check('+read_module('core',p.rtl)+"""
  wire terminal = pending && (pos==11 || settled);
  reg r, take, finishing, old_pending;
  reg [31:0] old_input;
  reg [3:0] old_index, old_pos;
  reg [1:0] old_delay;
  reg [255:0] old_partial,completed;
  always @(posedge clk) begin
    r<=rst; take<=valid && !rst; finishing<=terminal; old_input<=word;
    old_pending<=pending; old_index<=p4_0i; old_pos<=pos;
    old_delay<=delay; old_partial<=pending ? updated : prior;
    completed<=updated;
  end
  always @* begin
    assert(first==(pos==0));
    assert(ready==!rst);
    if (pos<=11) assert(addr==((pos==11 && pending) ? 0 : pos+pending));
    assert(done==(!r && old_delay[1]));
    if(done) assert(winner==old_index);
    assert(delay==(r ? 2'b00 : {old_delay[0],finishing}));
    if (r) assert(!pending && !done && prior==0 && pos==0);
    else begin
      assert(pending==take);
      if (pending) assert(data==old_input);
      if (finishing) assert(prior==0 && pos==0 && totals==completed);
      else begin
        assert(prior==old_partial);
        if(old_pos<=11) assert(pos==old_pos+old_pending);
      end
    end
  end
endmodule
""",True)
p.results.update(checker_sha256=sha('proof/pipeline.py'),mode='pipe',
                 prerequisite_checker=sha('proof/verify.py'),prerequisite_rtl=sha('rtl/fixed.v'),status='PASS')
save_json('results/proof/pipe.json',p.results)
print('PASS all 16 leaves crossed exactly one positive-edge data and index cut')
