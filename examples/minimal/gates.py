"""Visit all reachable transition entries through the actual mapped FPGA models."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from common import init,sha,run,ivl,ice_model,save_json
if not __debug__: raise RuntimeError('assertions required')
init()
root=Path('work/minimal')
net=root/'minimum/net.json'
record=json.loads(Path('results/minimal/mapping.json').read_text())['measurements']['minimum']
assert sha(net)==record['net'] and record['ram']==6
assert sha('rtl/tiny_minimum.v')==record['source'] and sha('rtl/tiny_minimum.hex')==record['table']
rom=[int(x,16) for x in Path('rtl/tiny_minimum.hex').read_text().split()]
# Pick one representative prefix per state, and then all 64 inputs to it.
states={0:0}; patterns=[]
for state in range(58):
    t=0 if state==0 else 1 if state<34 else 2
    for x in range(64):
        item=states[state]|x<<(12-6*t)
        code=rom[state*64+x]
        if code<60:
            assert state<code<58 and t<2
            states.setdefault(code,item)
        patterns.append(item)
answers=(root/'answers.hex').read_text().splitlines()
assert len(answers)==262144 and len(patterns)==3712
stim=root/'vectors.hex'
stim.write_text(''.join(f'{(int(answers[v],16)<<18)|v:06x}\n' for v in patterns))
post=root/'post.v'
run(['yosys','-Q','-p',f'read_json {net}; write_verilog -noattr -noexpr {post}'],root/'post.log')
tb=root/'gates.sv'
tb.write_text("""module tb;
  reg clk=0,rst=1,valid=0; reg [5:0] word;
  wire [1:0] addr,winner;
  wire ready,done;
  core dut(.clk(clk),.rst(rst),.valid(valid),.word(word),.ready(ready),
           .addr(addr),.done(done),.winner(winner));
  reg [21:0] vec[0:3711];
  reg [17:0] x;
  reg [1:0] ref_answer,length;
  integer i,t;
  initial begin
    $readmemh("work/minimal/vectors.hex",vec);
    #5; clk=1; #5; clk=0; rst=0; valid=1;
    for(i=0;i<3712;i=i+1) begin
      {length,ref_answer,x}=vec[i];
      for(t=0;t<length;t=t+1) begin
        word=x>>(12-6*t); #5;
        if(ready!==1 || addr!==t) $fatal(1,"address %d",i);
        clk=1; #5; clk=0;
        if(done!==0) $fatal(1,"unexpected output %d",i);
      end
      #5;
      if(ready!==0) $fatal(1,"read beyond decision %d",i);
      clk=1; #5; clk=0;
      if(done!==1 || winner!==ref_answer) $fatal(1,"bad winner %d",i);
    end
    $display("VERIFIED %d",i); $finish;
  end
endmodule
""")
cmd=ivl()+['-s','tb','-o',root/'gate',tb,ice_model(),post]
cmd.insert(1,'-DNO_ICE40_DEFAULT_ASSIGNMENTS')
run(cmd,root/'gate_compile.log')
sec=run(['vvp',root/'gate'],root/'gate_sim.log',timeout=3600)
assert (root/'gate_sim.log').read_text().split()[:2]==['VERIFIED','3712']
save_json('results/minimal/gates.json',dict(net=sha(net),model=sha(ice_model()),stim=sha(stim),
    answers=sha(root/'answers.hex'),tb=sha(tb),transitions=len(patterns),test=sha(__file__),
    seconds=sec,status='PASS'))
print('All 3712 reachable transitions covered through the mapped memory and logic.')
