module df_advance(input [63:0] prior,input [79:0] costs,output [95:0] raw);
assign raw=$anyseq;
endmodule
module df_cert(input [63:0] vals,input [3:0] count,output [15:0] certified);
assign certified=$anyseq;
endmodule
module df_digit(input [31:0] word,input [0:0] first,output [79:0] costs,output [15:0] perfect);
assign costs=$anyseq;
assign perfect=$anyseq;
endmodule
module df_resolve(input [63:0] vals,output [0:0] alone,output [3:0] winner);
assign alone=$anyseq;
assign winner=$anyseq;
endmodule
module df_trim(input [95:0] raw,output [63:0] updated,output [5:0] base);
assign updated=$anyseq;
assign base=$anyseq;
endmodule
module check(input clk, input rst, input valid, input [31:0] word,
    output ready, output [3:0] addr, output reg done, output reg [3:0] winner);
  reg [3:0] count;
  reg [95:0] raw;
  wire [63:0] state;
  wire [95:0] next_raw;
  wire [79:0] costs;
  wire [15:0] perfect, certified;
  wire [5:0] unused;
  wire [3:0] best;
  wire alone;
  wire first = count == 0;
  df_digit counts(word, first, costs, perfect);
  df_trim trim(raw, state, unused);
  df_advance advance(state, costs, next_raw);
  df_resolve resolve(state, alone, best);
  df_cert test(state, count, certified);
  wire retire = !first && ((|certified) || count == 12);
  assign addr = (count == 12) ? 0 : count[3:0];
  assign ready = !rst && !retire;
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= best;
    if (rst || retire) begin
      count <= 0;
      raw <= 0;
    end else if (valid) begin
      count <= count + 1'b1;
      raw <= next_raw;
    end
  end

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
