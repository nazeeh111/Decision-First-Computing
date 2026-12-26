module df_digit(input [31:0] word,input [0:0] first,output [79:0] costs,output [15:0] perfect);
assign costs=$anyseq;
assign perfect=$anyseq;
endmodule
module df_full(input [255:0] prior,input [79:0] costs,input [3:0] pos,output [255:0] updated,output [0:0] settled,output [3:0] winner);
assign updated=$anyseq;
assign settled=$anyseq;
assign winner=$anyseq;
endmodule
module check(input clk, input rst, input valid, input [31:0] word,
    output ready, output [3:0] addr, output reg done, output reg [3:0] winner);
  reg [31:0] data;
  reg pending;
  reg [3:0] pos;
  reg [255:0] prior;
  wire [79:0] costs;
  wire [15:0] perfect;
  wire [255:0] updated;
  wire settled;
  wire [3:0] best;
  wire first = pos == 0;
  wire last = pos == 4'd11;
  df_digit counts(data,first,costs,perfect);
  df_full step(prior,costs,pos,updated,settled,best);
  wire bypass = 1'b0;
  wire retire = pending && (last || settled || bypass);
  wire [3:0] decision = bypass ? (perfect[0] ? 4'd0 : perfect[1] ? 4'd1 : perfect[2] ? 4'd2 : perfect[3] ? 4'd3 : perfect[4] ? 4'd4 : perfect[5] ? 4'd5 : perfect[6] ? 4'd6 : perfect[7] ? 4'd7 : perfect[8] ? 4'd8 : perfect[9] ? 4'd9 : perfect[10] ? 4'd10 : perfect[11] ? 4'd11 : perfect[12] ? 4'd12 : perfect[13] ? 4'd13 : perfect[14] ? 4'd14 : 4'd15) : best;
  assign ready = !rst;
  assign addr = pending ? (last ? 4'd0 : pos + 4'd1) : pos;
  always @(posedge clk) begin
    if (rst) begin
      pending <= 0;
      pos <= 0;
      prior <= 0;
    end else begin
      pending <= valid && ready;
      if (valid && ready) data <= word;
      if (pending) begin
        pos <= retire ? 4'd0 : pos + 4'd1;
        prior <= retire ? 256'd0 : updated;
      end
    end
  end
  reg [255:0] totals;
  always @(posedge clk) if (retire) totals <= updated;
  wire p1_0 = totals[0 +: 16] <= totals[16 +: 16];
  wire [15:0] p1_0v = p1_0 ? totals[0 +: 16] : totals[16 +: 16];
  wire [3:0] p1_0i = p1_0 ? 4'd0 : 4'd1;
  wire p1_1 = totals[32 +: 16] <= totals[48 +: 16];
  wire [15:0] p1_1v = p1_1 ? totals[32 +: 16] : totals[48 +: 16];
  wire [3:0] p1_1i = p1_1 ? 4'd2 : 4'd3;
  wire p1_2 = totals[64 +: 16] <= totals[80 +: 16];
  wire [15:0] p1_2v = p1_2 ? totals[64 +: 16] : totals[80 +: 16];
  wire [3:0] p1_2i = p1_2 ? 4'd4 : 4'd5;
  wire p1_3 = totals[96 +: 16] <= totals[112 +: 16];
  wire [15:0] p1_3v = p1_3 ? totals[96 +: 16] : totals[112 +: 16];
  wire [3:0] p1_3i = p1_3 ? 4'd6 : 4'd7;
  wire p1_4 = totals[128 +: 16] <= totals[144 +: 16];
  wire [15:0] p1_4v = p1_4 ? totals[128 +: 16] : totals[144 +: 16];
  wire [3:0] p1_4i = p1_4 ? 4'd8 : 4'd9;
  wire p1_5 = totals[160 +: 16] <= totals[176 +: 16];
  wire [15:0] p1_5v = p1_5 ? totals[160 +: 16] : totals[176 +: 16];
  wire [3:0] p1_5i = p1_5 ? 4'd10 : 4'd11;
  wire p1_6 = totals[192 +: 16] <= totals[208 +: 16];
  wire [15:0] p1_6v = p1_6 ? totals[192 +: 16] : totals[208 +: 16];
  wire [3:0] p1_6i = p1_6 ? 4'd12 : 4'd13;
  wire p1_7 = totals[224 +: 16] <= totals[240 +: 16];
  wire [15:0] p1_7v = p1_7 ? totals[224 +: 16] : totals[240 +: 16];
  wire [3:0] p1_7i = p1_7 ? 4'd14 : 4'd15;
  wire p2_0 = p1_0v <= p1_1v;
  reg [15:0] p2_0v; always @(posedge clk) p2_0v <= p2_0 ? p1_0v : p1_1v;
  reg [3:0] p2_0i; always @(posedge clk) p2_0i <= p2_0 ? p1_0i : p1_1i;
  wire p2_1 = p1_2v <= p1_3v;
  reg [15:0] p2_1v; always @(posedge clk) p2_1v <= p2_1 ? p1_2v : p1_3v;
  reg [3:0] p2_1i; always @(posedge clk) p2_1i <= p2_1 ? p1_2i : p1_3i;
  wire p2_2 = p1_4v <= p1_5v;
  reg [15:0] p2_2v; always @(posedge clk) p2_2v <= p2_2 ? p1_4v : p1_5v;
  reg [3:0] p2_2i; always @(posedge clk) p2_2i <= p2_2 ? p1_4i : p1_5i;
  wire p2_3 = p1_6v <= p1_7v;
  reg [15:0] p2_3v; always @(posedge clk) p2_3v <= p2_3 ? p1_6v : p1_7v;
  reg [3:0] p2_3i; always @(posedge clk) p2_3i <= p2_3 ? p1_6i : p1_7i;
  wire p3_0 = p2_0v <= p2_1v;
  wire [15:0] p3_0v = p3_0 ? p2_0v : p2_1v;
  wire [3:0] p3_0i = p3_0 ? p2_0i : p2_1i;
  wire p3_1 = p2_2v <= p2_3v;
  wire [15:0] p3_1v = p3_1 ? p2_2v : p2_3v;
  wire [3:0] p3_1i = p3_1 ? p2_2i : p2_3i;
  wire p4_0 = p3_0v <= p3_1v;
  wire [15:0] p4_0v = p4_0 ? p3_0v : p3_1v;
  wire [3:0] p4_0i = p4_0 ? p3_0i : p3_1i;
  reg [1:0] delay;
  always @(posedge clk) begin
    delay <= rst ? 0 : ((delay << 1) | retire);
    done <= !rst && delay[1];
    if (delay[1]) winner <= p4_0i;
  end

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
