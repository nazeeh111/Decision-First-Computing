"""Independently validate an actual table and its sequential controller.

Read the Yosys memory image. Direct signed scores give the ordered vector of
all future answers at each prefix. Check each nonterminal and each transition.
"""
from pathlib import Path
from collections import Counter
import json,sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from common import init,run,save_json,sha,ivl
if not __debug__: raise RuntimeError('assertions required')
init()
out=Path('work/minimal')
out.mkdir(exist_ok=True)
spec=Path('specs/tiny.json')
s=json.loads(spec.read_text())
assert s['objective']=='argmax_bipolar' and s['tie']=='lowest_index' and s['bits']==3
assert len(s['rows'])==4 and all(len(r)==6 and set(r)<=set('01') for r in s['rows'])
mask=[[2*int(v)-1 for v in r] for r in s['rows']]
rtl=Path('rtl/tiny_minimum.v')
net=out/'inspect.json'
read=f'read_verilog {rtl}; hierarchy -check -top core; proc; memory_collect; check -assert; write_json {net}'
run(['yosys','-Q','-p',read],out/'inspect.log')
m=json.loads(net.read_text())['modules']
assert set(m)=={'core','df_rom'}
memory=m['df_rom']
c,=memory['cells'].values()
assert c['type']=='$mem_v2'
for key,val in dict(ABITS=12,WIDTH=6,SIZE=4096,OFFSET=0,RD_PORTS=1,WR_PORTS=0,RD_CLK_ENABLE=0).items():
    assert int(c['parameters'][key],2)==val
pins=c['connections']
assert pins['RD_ADDR']==memory['ports']['address']['bits']
assert pins['RD_DATA']==memory['ports']['value']['bits']
assert pins['RD_EN']==['1'] and pins['RD_ARST']==pins['RD_SRST']==['0']
lookup=m['core']['cells']['lookup']
assert lookup['type']=='df_rom'
assert lookup['connections']=={k:m['core']['netnames'][v]['bits']
    for k,v in [('address','request'),('value','successor')]}
init_bits=c['parameters']['INIT']
assert len(init_bits)==4096*6 and set(init_bits)==set('01')
rom=[int(init_bits[k-6:k],2) for k in range(len(init_bits),0,-6)]
rom_file=Path('rtl/tiny_minimum.hex')
assert rom==[int(v,16) for v in rom_file.read_text().split()]

# All 2^18 signed input vectors in raw bus order. No transformation to cost planes.
partial=[[sum(sgn*((x>>j)&1) for j,sgn in enumerate(r)) for r in mask] for x in range(64)]
truth=bytearray()
for w in range(1<<18):
    scores=[-4*x+2*y+z for x,y,z in zip(partial[w>>12],partial[(w>>6)&63],partial[w&63])]
    truth.append(scores.index(max(scores)))
expected=bytes(truth)
tokens={0:expected}
visits=0
depth=Counter()
open_counts=[]
checked=0
for t in range(3):
    unique={}
    later={}
    width=64**(2-t)
    open_counts.append(len(tokens))
    for state,f in tokens.items():
        assert 0<=state<58 and len(f)==64*width
        assert (0 if state==0 else 1 if state<=33 else 2)==t
        for word in range(64):
            ref=f[word*width:(word+1)*width]
            val=rom[(state<<6)+word]
            if min(ref)==max(ref):
                assert val==60+ref[0],(state,word)
            else:
                assert val<58 and t<2
                assert later.setdefault(val,ref)==ref
                assert unique.setdefault(ref,val)==val
            checked+=1
    tokens=later
assert not tokens and open_counts==[1,33,24]
assert 2**5<max(open_counts)<=2**6
assert checked==58*64
# Compute an independent gate-by-gate expected response for the Icarus test.
stim=out/'answers.hex'
with stim.open('w') as fd:
    for x,answer in enumerate(truth):
        state=0
        for length in range(1,4):
            state=rom[state*64+((x>>(18-6*length))&63)]
            if state>=60: break
        assert state==60+answer
        depth[length]+=1
        fd.write(f'{length*4+answer:x}\n')

# Prove the actual controller for all previous token and handshake values.
# The freely chosen ROM output will be bound by the checked table above.
code=rtl.read_text().split('module core(',1)[1].split('endmodule',1)[0]
harness=out/'control.sv'
harness.write_text("""module df_rom(input [11:0] address, output [5:0] value);
  assign value=$anyseq;
endmodule
module check("""+code+"""
  reg old_done;
  reg [1:0] old_idx;
  reg [5:0] expected;
  always @(posedge clk) begin
    old_done<=!rst && state>=60;
    old_idx<=state[1:0];
    expected<=(rst || state>=60) ? 0 : valid ? successor : state;
  end
  always @* begin
    assert(request=={state,word});
    assert(ready==(!rst && state<60));
    if(state<58) assert(addr==(state==0 ? 0 : state<34 ? 1 : 2));
    assert(done==old_done);
    if(done) assert(winner==old_idx);
    assert(state==expected);
  end
endmodule
""")
cmd=(f'read_verilog -formal -sv {harness}; prep -top check -flatten; chformal -lower; '
     'opt; check -assert; sat -verify -seq 2 -prove-skip 1 -prove-asserts')
sec=run(['yosys','-Q','-p',cmd],out/'controller.log')
log=(out/'controller.log').read_text()
assert 'SAT proof finished - no model found: SUCCESS!' in log
assert 'Import proof for assert' in log
print('Validated 3712 reachable entries and all controls',depth,flush=True)

tb=out/'all.sv'
tb.write_text("""module tb;
  reg clk=0,rst=1,valid=0; reg [5:0] word;
  wire ready,done; wire [1:0] addr,winner;
  core dut(clk,rst,valid,word,ready,addr,done,winner);
  reg [3:0] ref_word[0:262143];
  integer i,n,t;
  initial begin
    $readmemh("work/minimal/answers.hex",ref_word);
    #1; clk=1; #1; clk=0; rst=0; valid=1;
    for(i=0;i<262144;i=i+1) begin
      n=ref_word[i][3:2];
      for(t=0;t<n;t=t+1) begin
        word=i>>(12-6*t); #1;
        if(ready!==1 || addr!==t) $fatal(1,"bad address %d",i);
        clk=1; #1; clk=0;
        if(done!==0) $fatal(1,"unexpected response %d",i);
      end
      #1;
      if(ready!==0) $fatal(1,"extra read %d",i);
      clk=1; #1; clk=0;
      if(done!==1 || winner!==ref_word[i][1:0]) $fatal(1,"bad answer %d",i);
    end
    $display("VERIFIED %d",i); $finish;
  end
endmodule
""")
run(ivl()+['-s','tb','-o',out/'program',tb,rtl],out/'compile.log')
seconds=run(['vvp',out/'program'],out/'test.log',timeout=3600)
assert (out/'test.log').read_text().split()[:2]==['VERIFIED','262144']
save_json('results/minimal/proof.json',dict(status='PASS',spec=sha(spec),source=sha(rtl),table=sha(rom_file),
        checker=sha(__file__),inputs=len(expected),depths=depth,classes=open_counts,checked=checked,
        mean=sum(k*v for k,v in depth.items())/len(expected),winner_counts=[expected.count(i) for i in range(4)],
        harness=sha(harness),memory_command=read,control_command=cmd,sat='UNSAT',
        sat_seconds=sec,testbench=sha(tb),simulation_seconds=seconds,stimulus=sha(stim)))
print('Verified 262144 complete RTL transactions at their earliest possible depths',flush=True)
