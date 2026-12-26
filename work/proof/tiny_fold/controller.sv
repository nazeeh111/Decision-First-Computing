module df_digit(input [5:0] word,input [0:0] first,output [7:0] costs,output [3:0] perfect);
  assign costs = $anyseq;
  assign perfect = $anyseq;
endmodule
module df_resolve(input [11:0] vals,output [0:0] alone,output [1:0] winner);
  assign alone = $anyseq;
  assign winner = $anyseq;
endmodule
module df_update(input [11:0] prior,input [7:0] costs,output [11:0] updated,output [4:0] base);
  assign updated = $anyseq;
  assign base = $anyseq;
endmodule
module check(input clk, input rst, input valid, input [5:0] word,
    output ready, output [1:0] addr, output reg done, output reg [1:0] winner);
  reg [5:0] data;
  reg pending;
  reg [1:0] pos;
  reg [11:0] prior;
  wire [7:0] costs;
  wire [3:0] perfect;
  wire [11:0] updated;
  wire settled;
  wire [1:0] best;
  wire first = pos == 0;
  wire last = pos == 2'd2;
  df_digit counts(data,first,costs,perfect);
  wire [4:0] unused;
  df_update step(prior,costs,updated,unused);
  df_resolve resolve(updated,settled,best);
  wire bypass = first && |perfect;
  wire retire = pending && (last || settled || bypass);
  wire [1:0] decision = bypass ? (perfect[0] ? 2'd0 : perfect[1] ? 2'd1 : perfect[2] ? 2'd2 : 2'd3) : best;
  assign ready = !rst && !retire;
  assign addr = pending ? (last ? 2'd0 : pos + 2'd1) : pos;
  always @(posedge clk) begin
    if (rst) begin
      pending <= 0;
      pos <= 0;
      prior <= 0;
    end else begin
      pending <= valid && ready;
      if (valid && ready) data <= word;
      if (pending) begin
        pos <= retire ? 2'd0 : pos + 2'd1;
        prior <= retire ? 12'd0 : updated;
      end
    end
  end
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= decision;
  end

  wire sign_ok = (pos == 0) && (|perfect);
  wire expected_stop = pending && (sign_ok || settled || (pos == 2));
  wire [1:0] picked = sign_ok ? (perfect[0] ? 2'd0 : perfect[1] ? 2'd1 : perfect[2] ? 2'd2 : perfect[3] ? 2'd3 : 2'd0) : best;
  wire [1:0] request = (pending && pos == 2) ? 0 : (pos + pending);
  reg was_rst, was_fire, was_stop, was_pending;
  reg [5:0] saved_word;
  reg [1:0] saved_pick;
  reg [1:0] saved_pos;
  reg [11:0] saved_prior, saved_next;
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
        if (saved_pos < 2) assert(pos == saved_pos + 1);
      end else begin
        assert(prior == saved_prior && pos == saved_pos);
      end
    end
  end
endmodule
