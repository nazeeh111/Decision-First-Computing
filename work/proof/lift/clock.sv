module df_advance(input [63:0] prior,input [79:0] costs,output [95:0] raw);
assign raw=$anyseq;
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
  reg flat;
  reg [95:0] raw;
  reg [15:0] match;
  wire [63:0] state;
  wire [95:0] next_raw;
  wire [79:0] costs;
  wire [15:0] perfect;
  wire [5:0] unused;
  wire [3:0] best;
  wire alone;
  wire first = count == 0;
  df_digit counts(word, first, costs, perfect);
  df_trim trim(raw, state, unused);
  df_advance advance(state, costs, next_raw);
  df_resolve resolve(state, alone, best);
  wire retire = !first && (alone || (|match) || count == 12);
  assign addr = (count == 12) ? 0 : count[3:0];
  assign ready = !rst && !retire;
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= (|match) ? (match[0] ? 4'd0 : match[1] ? 4'd1 : match[2] ? 4'd2 : match[3] ? 4'd3 : match[4] ? 4'd4 : match[5] ? 4'd5 : match[6] ? 4'd6 : match[7] ? 4'd7 : match[8] ? 4'd8 : match[9] ? 4'd9 : match[10] ? 4'd10 : match[11] ? 4'd11 : match[12] ? 4'd12 : match[13] ? 4'd13 : match[14] ? 4'd14 : 4'd15) : best;
    if (rst || retire) begin
      count <= 0;
      flat <= 1;
      raw <= 0;
      match <= 0;
    end else if (valid) begin
      count <= count + 1'b1;
      raw <= next_raw;
      flat <= flat && ((&word) || !(|word));
      match <= flat ? perfect : 0;
    end
  end

  reg was_reset, finish, old_valid;
  reg [95:0] stored_z;
  reg [3:0] stored_count;
  reg [15:0] stored_match;
  reg [3:0] stored_index;
  integer j;
  reg [3:0] expected;
  wire terminal = count!=0 && (count==12 || match!=0 || alone);
  reg was_flat; always @(posedge clk) was_flat <= rst || terminal || (flat && (!valid || word == 0 || word == 32'hffffffff)); always @* assert(flat==was_flat);
  always @* begin
    expected=best;
    for(j=15;j>=0;j=j-1) if(match[j]) expected=j;
  end
  always @(posedge clk) begin
    was_reset<=rst; finish<=terminal; old_valid<=valid;
    stored_z<=valid ? next_raw : raw;
    stored_count<=count + valid;
    stored_match<=valid ? (flat ? perfect : 16'd0) : match;
    stored_index<=expected;
  end
  always @* begin
    assert(first==(count==0));
    assert(ready==(!terminal && !rst));
    if (count<=12) assert(addr==(count==12 ? 0 : count));
    assert(done==(finish && !was_reset));
    if (done) assert(winner==stored_index);
    if (was_reset || finish) assert(count==0 && raw==0 && match==0);
    else assert(raw==stored_z && count==stored_count && match==stored_match);
  end
endmodule
