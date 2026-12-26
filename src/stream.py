"""Chip-order system counterfactuals for the radio instance.

Either accumulate each incoming 12-bit chip immediately, or transpose one
frame into register storage and run a complete plane-order core on it.
"""
from generate import lit, tournament, generate
from retime import retimed


def streamed(a,mode):
    if (a.n,a.b,a.k)!=(32,12,16):
        raise ValueError("chip-order wrappers are for the 12-bit radio instance")
    if mode=='stream':
        return serial(a)
    if mode not in ('buffer','bufref'):
        raise ValueError(mode)
    core=retimed(a,4) if mode=='buffer' else generate(a,'pipe',4)
    out=[core.replace('module core(','module inner('),"""
module core(input clk, input rst, input valid, input [11:0] word,
    output ready, output [4:0] addr, output done, output [3:0] winner);
  reg [4:0] written;
  reg full;
  reg [11:0] store [0:31];
  wire take;
  wire [3:0] plane;
  wire [31:0] bus;
  wire feed;
  assign addr = written;
  assign ready = !rst && (!full || done);
  integer j;
  always @(posedge clk) begin
    if (rst) begin
      written <= 0;
      full <= 0;
    end else begin
      if (done) full <= 0;
      if (valid && ready) begin
        for (j=0; j<32; j=j+1)
          if (written == j) store[j] <= word;
        written <= written + 1'b1;
        if (written == 31) full <= 1;
      end
    end
  end
  genvar i;
  generate for(i=0; i<32; i=i+1) begin: column
    assign bus[i] = store[i][11-plane];
  end endgenerate
"""]
    if mode=='buffer':
        out.append('  assign feed = full && !done;')
    else:
        out.append("""  reg issued;
  always @(posedge clk) begin
    if (rst || done) issued <= 0;
    else if (take && feed && plane==11) issued <= 1;
  end
  assign feed = full && !done && !issued;""")
    out+=['  inner compute(clk,rst,feed,bus,take,plane,done,winner);','endmodule\n']
    return '\n'.join(out)


def serial(a):
    # Register the chip to include incoming data paths in internal timing.
    out=["""// Direct 12-bit chip stream. Fully overlapped, no bit-plane staging buffer.
module core(input clk, input rst, input valid, input [11:0] word,
    output ready, output [4:0] addr, output reg done, output reg [3:0] winner);
  reg [4:0] position;
  reg [11:0] data;
  reg pending, complete, stage;
  wire finish = pending && position == 31;
  assign addr = position + pending;
  assign ready = !rst;
  always @(posedge clk) begin
    if (rst) begin
      pending <= 0;
      position <= 0;
      complete <= 0;
      stage <= 0;
      done <= 0;
    end else begin
      pending <= valid;
      if(valid) data <= {word[11], ~word[10:0]};
      if(pending) position <= position+1'b1;
      complete <= finish;
      stage <= complete;
      done <= stage;
    end
  end"""]
    for i,m in enumerate(a.pos):
        out+= [f"  wire [31:0] m{i} = {lit(32,m)};",
               f"  reg [15:0] v{i};",
               f"  always @(posedge clk) if(pending) v{i} <= (position==0 ? 16'd0 : v{i}) + (m{i}[position] ? data : 12'd0);"]
    levels=[]
    _,idx=tournament(a,'p',[f'v{i}' for i in range(16)],16,levels,(2,))
    # Enable the middle reduction registers only for finished scores.
    out += [line.replace('always @(posedge clk) ','always @(posedge clk) if (complete) ') for line in levels]
    out+=[f'  always @(posedge clk) if (stage) winner <= {idx};','endmodule\n']
    return '\n'.join(out)
