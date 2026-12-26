module df_advance(input [63:0] prior,input [79:0] costs,output [95:0] raw);
assign raw=$anyseq;
endmodule
module df_counts(input [31:0] word,input [0:0] first,output [79:0] costs,output [15:0] perfect);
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
module check(input clk, input rst, input step, input looping, input [31:0] word,
    output read, output [7:0] request, output reg done, output reg [3:0] winner,
    output reg [5:0] tag);
  reg [5:0] cursor, saved_tag, t1, t2, t3;
  reg [3:0] saved_pos, p1, p2, p3;
  reg [63:0] saved, g1, g3;
  reg [95:0] raw2;
  reg active, v1, v2, v3;
  wire accepting = looping || cursor[5:4] == 0;
  wire [5:0] issuing = active ? saved_tag : cursor;
  wire [3:0] address = active ? saved_pos : 0;
  assign request = {issuing[3:0],address};
  assign read = step && !rst && (active || accepting);

  wire [79:0] costs;
  wire [15:0] perfect;
  wire first1 = p1 == 0;
  wire [95:0] next_raw;
  wire [63:0] trimmed;
  wire [5:0] unused;
  wire [3:0] best;
  wire alone;
  df_counts counts(word,first1,costs,perfect);
  df_advance add(g1,costs,next_raw);
  df_trim trim(raw2,trimmed,unused);

  reg match2,match3;
  df_resolve choose(g3,alone,best);
  wire terminal = (p3 == 12) || match3 || alone;

  always @(posedge clk) begin
    done <= !rst && step && v3 && terminal;
    if (rst) begin
      cursor <= 0;
      active <= 0;
      v1 <= 0;
      v2 <= 0;
      v3 <= 0;
    end else if (step) begin
      // A read and the metadata for its answer cross the same edge.
      if (read && !active) cursor <= cursor + 1'b1;
      v1 <= read;
      if (read) begin
        t1 <= issuing;
        p1 <= address;
        g1 <= active ? saved : 0;
      end
      v2 <= v1;
      if (v1) begin
        t2 <= t1;
        p2 <= p1 + 1'b1;
        raw2 <= next_raw;
      end
      v3 <= v2;
      if (v2) begin
        t3 <= t2;
        p3 <= p2;
        g3 <= trimmed;
      end
      match2 <= first1 && (|perfect);
      match3 <= match2;
      active <= v3 && !terminal;
      if (v3) begin
        saved_tag <= t3;
        saved_pos <= p3;
        saved <= g3;
        tag <= t3;
        winner <= best;
      end
    end
  end

  wire reference_read = !rst && step && (active || looping || cursor < 16);
  wire [5:0] reference_id = active ? saved_tag : cursor;
  wire [3:0] reference_pos = active ? saved_pos : 0;
  wire reference_done = v3 && (p3==12 || match3 || alone);
  always @* begin
    assert(read == reference_read);
    assert(request == {reference_id[3:0],reference_pos});
    assert(first1 == (p1==0));
    assert(terminal == (p3==12 || match3 || alone));
  end

  reg [0:0] expected_done;
  always @(posedge clk) expected_done <= !rst && step && reference_done;
  always @* assert(done==expected_done);

  reg [5:0] expected_cursor;
  always @(posedge clk) expected_cursor <= rst ? 0 : (step ? (cursor + (reference_read && !active)) : cursor);
  always @* assert(cursor==expected_cursor);

  reg [0:0] expected_active;
  always @(posedge clk) expected_active <= rst ? 0 : (step ? (v3 && !reference_done) : active);
  always @* assert(active==expected_active);

  reg [0:0] expected_v1;
  always @(posedge clk) expected_v1 <= rst ? 0 : (step ? (reference_read) : v1);
  always @* assert(v1==expected_v1);

  reg [0:0] expected_v2;
  always @(posedge clk) expected_v2 <= rst ? 0 : (step ? (v1) : v2);
  always @* assert(v2==expected_v2);

  reg [0:0] expected_v3;
  always @(posedge clk) expected_v3 <= rst ? 0 : (step ? (v2) : v3);
  always @* assert(v3==expected_v3);

  reg [5:0] expected_t1;
  always @(posedge clk) expected_t1 <= (!rst && step && (reference_read)) ? (reference_id) : t1;
  always @* assert(t1==expected_t1);

  reg [3:0] expected_p1;
  always @(posedge clk) expected_p1 <= (!rst && step && (reference_read)) ? (reference_pos) : p1;
  always @* assert(p1==expected_p1);

  reg [63:0] expected_g1;
  always @(posedge clk) expected_g1 <= (!rst && step && (reference_read)) ? (active ? saved : 0) : g1;
  always @* assert(g1==expected_g1);

  reg [5:0] expected_t2;
  always @(posedge clk) expected_t2 <= (!rst && step && (v1)) ? (t1) : t2;
  always @* assert(t2==expected_t2);

  reg [3:0] expected_p2;
  always @(posedge clk) expected_p2 <= (!rst && step && (v1)) ? (p1 + 1) : p2;
  always @* assert(p2==expected_p2);

  reg [5:0] expected_t3;
  always @(posedge clk) expected_t3 <= (!rst && step && (v2)) ? (t2) : t3;
  always @* assert(t3==expected_t3);

  reg [3:0] expected_p3;
  always @(posedge clk) expected_p3 <= (!rst && step && (v2)) ? (p2) : p3;
  always @* assert(p3==expected_p3);

  reg [95:0] expected_raw2;
  always @(posedge clk) expected_raw2 <= (!rst && step && (v1)) ? (next_raw) : raw2;
  always @* assert(raw2==expected_raw2);

  reg [63:0] expected_g3;
  always @(posedge clk) expected_g3 <= (!rst && step && (v2)) ? (trimmed) : g3;
  always @* assert(g3==expected_g3);

  reg [0:0] expected_match2;
  always @(posedge clk) expected_match2 <= (!rst && step && (1)) ? ((p1==0) && (perfect!=0)) : match2;
  always @* assert(match2==expected_match2);

  reg [0:0] expected_match3;
  always @(posedge clk) expected_match3 <= (!rst && step && (1)) ? (match2) : match3;
  always @* assert(match3==expected_match3);

  reg [5:0] expected_saved_tag;
  always @(posedge clk) expected_saved_tag <= (!rst && step && (v3)) ? (t3) : saved_tag;
  always @* assert(saved_tag==expected_saved_tag);

  reg [3:0] expected_saved_pos;
  always @(posedge clk) expected_saved_pos <= (!rst && step && (v3)) ? (p3) : saved_pos;
  always @* assert(saved_pos==expected_saved_pos);

  reg [63:0] expected_saved;
  always @(posedge clk) expected_saved <= (!rst && step && (v3)) ? (g3) : saved;
  always @* assert(saved==expected_saved);

  reg [5:0] expected_tag;
  always @(posedge clk) expected_tag <= (!rst && step && (v3)) ? (t3) : tag;
  always @* assert(tag==expected_tag);

  reg [3:0] expected_winner;
  always @(posedge clk) expected_winner <= (!rst && step && (v3)) ? (best) : winner;
  always @* assert(winner==expected_winner);
endmodule
