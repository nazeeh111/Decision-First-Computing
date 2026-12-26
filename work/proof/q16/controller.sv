module df_digit(input [31:0] word,input [0:0] first,output [79:0] costs,output [15:0] perfect);
  assign costs = $anyseq;
  assign perfect = $anyseq;
endmodule
module df_resolve(input [79:0] vals,output [0:0] alone,output [3:0] winner);
  assign alone = $anyseq;
  assign winner = $anyseq;
endmodule
module df_update(input [79:0] prior,input [79:0] costs,output [79:0] updated,output [6:0] base);
  assign updated = $anyseq;
  assign base = $anyseq;
endmodule
module check(input clk, input rst, input valid, input [31:0] word,
    output ready, output [3:0] addr, output reg done, output reg [3:0] winner);
  reg [31:0] data;
  reg pending;
  reg [3:0] pos;
  reg [79:0] prior;
  wire [79:0] costs;
  wire [15:0] perfect;
  wire [79:0] updated;
  wire settled;
  wire [3:0] best;
  wire first = pos == 0;
  wire last = pos == 4'd11;
  df_digit counts(data,first,costs,perfect);
  wire [6:0] unused;
  df_update step(prior,costs,updated,unused);
  df_resolve resolve(updated,settled,best);
  wire bypass = first && |perfect;
  wire retire = pending && (last || settled || bypass);
  wire [3:0] decision = bypass ? (perfect[0] ? 4'd0 : perfect[1] ? 4'd1 : perfect[2] ? 4'd2 : perfect[3] ? 4'd3 : perfect[4] ? 4'd4 : perfect[5] ? 4'd5 : perfect[6] ? 4'd6 : perfect[7] ? 4'd7 : perfect[8] ? 4'd8 : perfect[9] ? 4'd9 : perfect[10] ? 4'd10 : perfect[11] ? 4'd11 : perfect[12] ? 4'd12 : perfect[13] ? 4'd13 : perfect[14] ? 4'd14 : 4'd15) : best;
  assign ready = !rst && !retire;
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
        prior <= retire ? 80'd0 : updated;
      end
    end
  end
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= decision;
  end

  wire sign_ok = (pos == 0) && (|perfect);
  wire expected_stop = pending && (sign_ok || settled || (pos == 11));
  wire [3:0] picked = sign_ok ? (perfect[0] ? 4'd0 : perfect[1] ? 4'd1 : perfect[2] ? 4'd2 : perfect[3] ? 4'd3 : perfect[4] ? 4'd4 : perfect[5] ? 4'd5 : perfect[6] ? 4'd6 : perfect[7] ? 4'd7 : perfect[8] ? 4'd8 : perfect[9] ? 4'd9 : perfect[10] ? 4'd10 : perfect[11] ? 4'd11 : perfect[12] ? 4'd12 : perfect[13] ? 4'd13 : perfect[14] ? 4'd14 : perfect[15] ? 4'd15 : 4'd0) : best;
  wire [3:0] request = (pending && pos == 11) ? 0 : (pos + pending);
  reg was_rst, was_fire, was_stop, was_pending;
  reg [31:0] saved_word;
  reg [3:0] saved_pick;
  reg [3:0] saved_pos;
  reg [79:0] saved_prior, saved_next;
  always @(posedge clk) begin
    was_rst <= rst;
    was_fire <= valid && ready;
    was_stop <= expected_stop;
    was_pending <= pending;
    saved_word <= word;
    saved_pick <= picked;
    saved_pos <= pos;
    saved_prior <= prior;
    saved_next <= updated;
  end
  always @* begin
    assert(first == (pos == 0));
    assert(ready == (!rst && !expected_stop));
    assert(addr == request);
    if (was_rst) begin
      assert(!pending && !done && prior==0 && pos==0);
    end else begin
      assert(pending == was_fire);
      if (pending) assert(data == saved_word);
      assert(done == was_stop);
      if (done) begin
        assert(winner == saved_pick);
        assert(prior==0 && pos==0);
      end else if (was_pending) begin
        assert(prior == saved_next);
        if (saved_pos < 11) assert(pos == saved_pos + 1);
      end else begin
        assert(prior == saved_prior && pos == saved_pos);
      end
    end
  end
endmodule
