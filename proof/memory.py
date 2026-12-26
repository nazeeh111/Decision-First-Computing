"""Universal step checks on the actual synchronous source RTL, including RAM.

The proof replaces just the core by an engine that may stop at any legal depth.
Use the engine's own proof for its particular depth and winner. See EXTENSIONS.md.
"""
from pathlib import Path
import json,sys
from verify import init,run,save_json,sha
init()
root=Path('work/proof/memory')
root.mkdir(exist_ok=True,parents=True)
stub="""
module core(input clk, rst, valid, input [31:0] word, output ready,
            output [3:0] addr, output done, output [3:0] winner);
  assign ready=$anyseq;
  assign addr=$anyseq;
  assign done=$anyseq;
  assign winner=$anyseq;
endmodule
"""
# Step induction. p and a are the intended page and number of words consumed.
# tag records the address corresponding to data on the registered read port.
# The page and cursor in fixed mode point forward even if word 11 is pending.
ghost="""
  reg [3:0] p, a;
  reg [7:0] tag;
  wire fire=!rst && ready && valid;
  wire [3:0] following=p+4'd1;
  wire [3:0] successor=a+4'd1;
  wire allowed=FIXED ? ready : ((a!=0 || ready) && (a!=12 || !ready));
  wire correct_tag=!valid || (tag=={p,a} && a<12);
  wire continuous=(a<12) && (valid ?
    (cursor==(a==11 ? 0 : successor) && page==(a==11 ? following : p)) :
    (a==0 && cursor==0 && page==p));
  wire variable=(a<=12 && page==p &&
    (valid ? cursor==successor : (cursor==a && (DEMAND || a==0 || a==12))));
  wire invariant=correct_tag && (FIXED ? continuous : variable);
  reg obligated;
  always @(posedge clk) begin
    obligated<=rst || (allowed && invariant);
    if(read) tag<=request;
    if (rst) begin p<=0; a<=0; end
    else if ((!FIXED && !ready) || (FIXED && fire && a==11)) begin
      p<=following; a<=0;
    end else if(fire) a<=successor;
  end
  always @* begin
    if(obligated) assert(invariant);
    if(rst) assert(!read);
    if(!rst && allowed && invariant) begin
      if(fire) assert(tag=={p,a} && a<12);
      if(!ready) assert(read && request=={following,4'b0});
      else if(!valid) assert(read && request=={p,a});
      else if(DEMAND) assert(!read);
      else if(a<11) assert(read && request=={p,successor});
      else if(FIXED) assert(read && request=={following,4'b0});
      else assert(!read);
    end
  end
  // An arbitrary watched location must have exactly the specified state.
  // With a simultaneous read impossible on write, the bus must present
  // the word at the preceding edge's address, or retain its old value.
  wire [7:0] watch=$anyseq;
  reg [7:0] prev_watch;
  reg [31:0] expected, expected_bus;
  reg prior_read;
  always @(posedge clk) begin
    prev_watch<=watch;
    expected<=(rst && wr && waddr==watch) ? wdata : ram[watch];
    expected_bus<=read ? ram[request] : word;
    prior_read<=read;
  end
  always @* begin
    assert(ram[prev_watch]==expected);
    assert(word==expected_bus);
    assert(valid==prior_read);
  end
endmodule
"""
def prove(name):
    path=Path('rtl/demand.v' if name=='demand' else 'rtl/resident.v')
    actual=path.read_text()
    assert actual.count('endmodule')==1
    assert actual.count('core engine(clk,rst,valid,word,ready,addr,done,winner);')==1
    src=root/(name+'.sv')
    log=root/(name+'.log')
    src.write_text(stub+actual.split('endmodule')[0]+
                   f"  localparam DEMAND={int(name=='demand')};\n"+ghost)
    y=(f'read_verilog -formal -sv {src}; chparam -set FIXED {int(name=="pipeline")} resident; '
       'prep -top resident -flatten; chformal -lower; memory_map; opt; check -assert; '
       'sat -seq 2 -prove-skip 1 -prove-asserts -verify -show-inputs -show-outputs')
    sec=run(['yosys','-Q','-p',y],log,timeout=3000)
    out=log.read_text()
    assert 'SAT proof finished - no model found: SUCCESS!' in out
    assert out.count('Import proof for assert')>=5
    assert 'Warning: Resizing cell port' not in out
    rec=dict(status='UNSAT',source=str(path),source_sha256=sha(path),
             checker_sha256=sha('proof/memory.py'),seconds=sec,harness_sha256=sha(src),
             command=y,proof_lines=[x.strip() for x in out.splitlines()
                 if 'Solving problem with' in x or 'SAT proof finished' in x])
    save_json('results/memory_proof/'+name+'.json',rec)
    print(name,'PASS',sec,flush=True)

for key in sys.argv[1:] or ['adaptive','pipeline','demand']:
    assert key in ('adaptive','pipeline','demand')
    prove(key)
