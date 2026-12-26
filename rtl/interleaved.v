// interleaved, 4 interleaved contexts, synchronous input, 6-bit completion IDs.
module df_counts(input [31:0] word, input first,
    output [79:0] costs, output [15:0] perfect);
  wire [31:0] digits = first ? word : ~word;
  wire [2:0] q0 = (({2'b0,digits[0]} + {2'b0,digits[4]}) + ({2'b0,digits[8]} + {2'b0,digits[26]}));
  wire [2:0] q1 = (({2'b0,digits[0]} + {2'b0,digits[18]}) + ({2'b0,digits[22]} + {2'b0,digits[24]}));
  wire [2:0] q2 = (({2'b0,digits[1]} + {2'b0,digits[3]}) + ({2'b0,digits[17]} + {2'b0,digits[19]}));
  wire [2:0] q3 = (({2'b0,digits[1]} + {2'b0,digits[7]}) + ({2'b0,digits[17]} + {2'b0,digits[23]}));
  wire [2:0] q4 = (({2'b0,digits[1]} + {2'b0,digits[7]}) + ({2'b0,digits[21]} + {2'b0,digits[31]}));
  wire [2:0] q5 = (({2'b0,digits[1]} + {2'b0,digits[11]}) + ({2'b0,digits[13]} + {2'b0,digits[19]}));
  wire [2:0] q6 = (({2'b0,digits[2]} + {2'b0,digits[6]}) + ({2'b0,digits[8]} + {2'b0,digits[12]}));
  wire [2:0] q7 = (({2'b0,digits[2]} + {2'b0,digits[12]}) + ({2'b0,digits[18]} + {2'b0,digits[30]}));
  wire [2:0] q8 = (({2'b0,digits[2]} + {2'b0,digits[18]}) + ({2'b0,digits[24]} + {2'b0,digits[28]}));
  wire [2:0] q9 = (({2'b0,digits[3]} + {2'b0,digits[5]}) + ({2'b0,digits[11]} + {2'b0,digits[25]}));
  wire [2:0] q10 = (({2'b0,digits[3]} + {2'b0,digits[13]}) + ({2'b0,digits[19]} + {2'b0,digits[29]}));
  wire [2:0] q11 = (({2'b0,digits[3]} + {2'b0,digits[17]}) + ({2'b0,digits[27]} + {2'b0,digits[29]}));
  wire [2:0] q12 = (({2'b0,digits[4]} + {2'b0,digits[10]}) + ({2'b0,digits[26]} + {2'b0,digits[28]}));
  wire [2:0] q13 = (({2'b0,digits[4]} + {2'b0,digits[16]}) + ({2'b0,digits[22]} + {2'b0,digits[30]}));
  wire [2:0] q14 = (({2'b0,digits[5]} + {2'b0,digits[7]}) + ({2'b0,digits[21]} + {2'b0,digits[23]}));
  wire [2:0] q15 = (({2'b0,digits[5]} + {2'b0,digits[11]}) + ({2'b0,digits[21]} + {2'b0,digits[27]}));
  wire [2:0] q16 = (({2'b0,digits[5]} + {2'b0,digits[15]}) + ({2'b0,digits[17]} + {2'b0,digits[23]}));
  wire [2:0] q17 = (({2'b0,digits[6]} + {2'b0,digits[12]}) + ({2'b0,digits[24]} + {2'b0,digits[30]}));
  wire [2:0] q18 = (({2'b0,digits[6]} + {2'b0,digits[14]}) + ({2'b0,digits[20]} + {2'b0,digits[28]}));
  wire [2:0] q19 = (({2'b0,digits[7]} + {2'b0,digits[9]}) + ({2'b0,digits[15]} + {2'b0,digits[29]}));
  wire [2:0] q20 = (({2'b0,digits[9]} + {2'b0,digits[11]}) + ({2'b0,digits[25]} + {2'b0,digits[27]}));
  wire [2:0] q21 = (({2'b0,digits[9]} + {2'b0,digits[15]}) + ({2'b0,digits[25]} + {2'b0,digits[31]}));
  wire [2:0] q22 = (({2'b0,digits[9]} + {2'b0,digits[19]}) + ({2'b0,digits[21]} + {2'b0,digits[27]}));
  wire [2:0] q23 = (({2'b0,digits[10]} + {2'b0,digits[14]}) + ({2'b0,digits[16]} + {2'b0,digits[20]}));
  wire [2:0] q24 = (({2'b0,digits[10]} + {2'b0,digits[16]}) + ({2'b0,digits[20]} + {2'b0,digits[26]}));
  wire [2:0] q25 = (({2'b0,digits[13]} + {2'b0,digits[15]}) + ({2'b0,digits[29]} + {2'b0,digits[31]}));
  wire [2:0] q26 = (({2'b0,digits[13]} + {2'b0,digits[23]}) + ({2'b0,digits[25]} + {2'b0,digits[31]}));
  wire [2:0] q27 = (({2'b0,digits[14]} + {2'b0,digits[22]}) + ({2'b0,digits[28]} + {2'b0,digits[30]}));
  wire [3:0] h0 = {1'b0,q0} + {1'b0,q7};
  wire [3:0] h1 = {1'b0,q0} + {1'b0,q27};
  wire [3:0] h2 = {1'b0,q1} + {1'b0,q12};
  wire [3:0] h3 = {1'b0,q1} + {1'b0,q18};
  wire [3:0] h4 = {1'b0,q2} + {1'b0,q19};
  wire [3:0] h5 = {1'b0,q2} + {1'b0,q26};
  wire [3:0] h6 = {1'b0,q3} + {1'b0,q9};
  wire [3:0] h7 = {1'b0,q3} + {1'b0,q22};
  wire [3:0] h8 = {1'b0,q4} + {1'b0,q10};
  wire [3:0] h9 = {1'b0,q4} + {1'b0,q20};
  wire [3:0] h10 = {1'b0,q5} + {1'b0,q14};
  wire [3:0] h11 = {1'b0,q5} + {1'b0,q21};
  wire [3:0] h12 = {1'b0,q6} + {1'b0,q13};
  wire [3:0] h13 = {1'b0,q6} + {1'b0,q24};
  wire [3:0] h14 = {1'b0,q8} + {1'b0,q23};
  wire [3:0] h15 = {1'b0,q9} + {1'b0,q25};
  wire [3:0] h16 = {1'b0,q10} + {1'b0,q16};
  wire [3:0] h17 = {1'b0,q11} + {1'b0,q14};
  wire [3:0] h18 = {1'b0,q11} + {1'b0,q21};
  wire [3:0] h19 = {1'b0,q15} + {1'b0,q19};
  wire [3:0] h20 = {1'b0,q15} + {1'b0,q26};
  wire [3:0] h21 = {1'b0,q16} + {1'b0,q20};
  wire [3:0] h22 = {1'b0,q17} + {1'b0,q23};
  wire [3:0] h23 = {1'b0,q22} + {1'b0,q25};
  assign costs[0 +: 5] = {1'b0,h1} + {1'b0,h4};
  assign perfect[0] = word == 32'h8bb53c64;
  assign costs[5 +: 5] = {1'b0,h0} + {1'b0,h10};
  assign perfect[1] = word == 32'hbb53c648;
  assign costs[10 +: 5] = {1'b0,h12} + {1'b0,h21};
  assign perfect[2] = word == 32'hb53c648b;
  assign costs[15 +: 5] = {1'b0,h13} + {1'b0,h23};
  assign perfect[3] = word == 32'h53c648bb;
  assign costs[20 +: 5] = {1'b0,h22} + {1'b0,h5};
  assign perfect[4] = word == 32'h3c648bb5;
  assign costs[25 +: 5] = {1'b0,h14} + {1'b0,h17};
  assign perfect[5] = word == 32'hc648bb53;
  assign costs[30 +: 5] = {1'b0,h3} + {1'b0,h9};
  assign perfect[6] = word == 32'h648bb53c;
  assign costs[35 +: 5] = {1'b0,h2} + {1'b0,h15};
  assign perfect[7] = word == 32'h48bb53c6;
  assign costs[40 +: 5] = {1'b0,h1} + {1'b0,h20};
  assign perfect[8] = word == 32'h211f96ce;
  assign costs[45 +: 5] = {1'b0,h0} + {1'b0,h18};
  assign perfect[9] = word == 32'h11f96ce2;
  assign costs[50 +: 5] = {1'b0,h12} + {1'b0,h8};
  assign perfect[10] = word == 32'h1f96ce21;
  assign costs[55 +: 5] = {1'b0,h13} + {1'b0,h6};
  assign perfect[11] = word == 32'hf96ce211;
  assign costs[60 +: 5] = {1'b0,h22} + {1'b0,h19};
  assign perfect[12] = word == 32'h96ce211f;
  assign costs[65 +: 5] = {1'b0,h14} + {1'b0,h11};
  assign perfect[13] = word == 32'h6ce211f9;
  assign costs[70 +: 5] = {1'b0,h3} + {1'b0,h16};
  assign perfect[14] = word == 32'hce211f96;
  assign costs[75 +: 5] = {1'b0,h2} + {1'b0,h7};
  assign perfect[15] = word == 32'he211f96c;
endmodule

module df_advance(input [63:0] prior, input [79:0] costs,
    output [95:0] raw);
  assign raw[0 +: 6] = prior[0 +: 4] == 4'd15 ? 6'd63 : { prior[0 +: 4], 1'b0 } + costs[0 +: 5];
  assign raw[6 +: 6] = prior[4 +: 4] == 4'd15 ? 6'd63 : { prior[4 +: 4], 1'b0 } + costs[5 +: 5];
  assign raw[12 +: 6] = prior[8 +: 4] == 4'd15 ? 6'd63 : { prior[8 +: 4], 1'b0 } + costs[10 +: 5];
  assign raw[18 +: 6] = prior[12 +: 4] == 4'd15 ? 6'd63 : { prior[12 +: 4], 1'b0 } + costs[15 +: 5];
  assign raw[24 +: 6] = prior[16 +: 4] == 4'd15 ? 6'd63 : { prior[16 +: 4], 1'b0 } + costs[20 +: 5];
  assign raw[30 +: 6] = prior[20 +: 4] == 4'd15 ? 6'd63 : { prior[20 +: 4], 1'b0 } + costs[25 +: 5];
  assign raw[36 +: 6] = prior[24 +: 4] == 4'd15 ? 6'd63 : { prior[24 +: 4], 1'b0 } + costs[30 +: 5];
  assign raw[42 +: 6] = prior[28 +: 4] == 4'd15 ? 6'd63 : { prior[28 +: 4], 1'b0 } + costs[35 +: 5];
  assign raw[48 +: 6] = prior[32 +: 4] == 4'd15 ? 6'd63 : { prior[32 +: 4], 1'b0 } + costs[40 +: 5];
  assign raw[54 +: 6] = prior[36 +: 4] == 4'd15 ? 6'd63 : { prior[36 +: 4], 1'b0 } + costs[45 +: 5];
  assign raw[60 +: 6] = prior[40 +: 4] == 4'd15 ? 6'd63 : { prior[40 +: 4], 1'b0 } + costs[50 +: 5];
  assign raw[66 +: 6] = prior[44 +: 4] == 4'd15 ? 6'd63 : { prior[44 +: 4], 1'b0 } + costs[55 +: 5];
  assign raw[72 +: 6] = prior[48 +: 4] == 4'd15 ? 6'd63 : { prior[48 +: 4], 1'b0 } + costs[60 +: 5];
  assign raw[78 +: 6] = prior[52 +: 4] == 4'd15 ? 6'd63 : { prior[52 +: 4], 1'b0 } + costs[65 +: 5];
  assign raw[84 +: 6] = prior[56 +: 4] == 4'd15 ? 6'd63 : { prior[56 +: 4], 1'b0 } + costs[70 +: 5];
  assign raw[90 +: 6] = prior[60 +: 4] == 4'd15 ? 6'd63 : { prior[60 +: 4], 1'b0 } + costs[75 +: 5];
endmodule

module df_trim(input [95:0] raw,
    output [63:0] updated, output [5:0] base);
  wire occ0 = (((((raw[5:2] == 4'd0) | (raw[11:8] == 4'd0)) | ((raw[17:14] == 4'd0) | (raw[23:20] == 4'd0))) | (((raw[29:26] == 4'd0) | (raw[35:32] == 4'd0)) | ((raw[41:38] == 4'd0) | (raw[47:44] == 4'd0)))) | ((((raw[53:50] == 4'd0) | (raw[59:56] == 4'd0)) | ((raw[65:62] == 4'd0) | (raw[71:68] == 4'd0))) | (((raw[77:74] == 4'd0) | (raw[83:80] == 4'd0)) | ((raw[89:86] == 4'd0) | (raw[95:92] == 4'd0)))));
  wire occ1 = (((((raw[5:2] == 4'd1) | (raw[11:8] == 4'd1)) | ((raw[17:14] == 4'd1) | (raw[23:20] == 4'd1))) | (((raw[29:26] == 4'd1) | (raw[35:32] == 4'd1)) | ((raw[41:38] == 4'd1) | (raw[47:44] == 4'd1)))) | ((((raw[53:50] == 4'd1) | (raw[59:56] == 4'd1)) | ((raw[65:62] == 4'd1) | (raw[71:68] == 4'd1))) | (((raw[77:74] == 4'd1) | (raw[83:80] == 4'd1)) | ((raw[89:86] == 4'd1) | (raw[95:92] == 4'd1)))));
  wire occ2 = (((((raw[5:2] == 4'd2) | (raw[11:8] == 4'd2)) | ((raw[17:14] == 4'd2) | (raw[23:20] == 4'd2))) | (((raw[29:26] == 4'd2) | (raw[35:32] == 4'd2)) | ((raw[41:38] == 4'd2) | (raw[47:44] == 4'd2)))) | ((((raw[53:50] == 4'd2) | (raw[59:56] == 4'd2)) | ((raw[65:62] == 4'd2) | (raw[71:68] == 4'd2))) | (((raw[77:74] == 4'd2) | (raw[83:80] == 4'd2)) | ((raw[89:86] == 4'd2) | (raw[95:92] == 4'd2)))));
  wire occ3 = (((((raw[5:2] == 4'd3) | (raw[11:8] == 4'd3)) | ((raw[17:14] == 4'd3) | (raw[23:20] == 4'd3))) | (((raw[29:26] == 4'd3) | (raw[35:32] == 4'd3)) | ((raw[41:38] == 4'd3) | (raw[47:44] == 4'd3)))) | ((((raw[53:50] == 4'd3) | (raw[59:56] == 4'd3)) | ((raw[65:62] == 4'd3) | (raw[71:68] == 4'd3))) | (((raw[77:74] == 4'd3) | (raw[83:80] == 4'd3)) | ((raw[89:86] == 4'd3) | (raw[95:92] == 4'd3)))));
  wire occ4 = (((((raw[5:2] == 4'd4) | (raw[11:8] == 4'd4)) | ((raw[17:14] == 4'd4) | (raw[23:20] == 4'd4))) | (((raw[29:26] == 4'd4) | (raw[35:32] == 4'd4)) | ((raw[41:38] == 4'd4) | (raw[47:44] == 4'd4)))) | ((((raw[53:50] == 4'd4) | (raw[59:56] == 4'd4)) | ((raw[65:62] == 4'd4) | (raw[71:68] == 4'd4))) | (((raw[77:74] == 4'd4) | (raw[83:80] == 4'd4)) | ((raw[89:86] == 4'd4) | (raw[95:92] == 4'd4)))));
  assign base = occ0 ? 6'd0 : occ1 ? 6'd4 : occ2 ? 6'd8 : occ3 ? 6'd12 : occ4 ? 6'd16 : 6'd20;
  wire [5:0] diff0 = raw[0 +: 6] - base;
  assign updated[0 +: 4] = (diff0 < 6'd13) ? diff0[3:0] : 4'd15;
  wire [5:0] diff1 = raw[6 +: 6] - base;
  assign updated[4 +: 4] = (diff1 < 6'd13) ? diff1[3:0] : 4'd15;
  wire [5:0] diff2 = raw[12 +: 6] - base;
  assign updated[8 +: 4] = (diff2 < 6'd13) ? diff2[3:0] : 4'd15;
  wire [5:0] diff3 = raw[18 +: 6] - base;
  assign updated[12 +: 4] = (diff3 < 6'd13) ? diff3[3:0] : 4'd15;
  wire [5:0] diff4 = raw[24 +: 6] - base;
  assign updated[16 +: 4] = (diff4 < 6'd13) ? diff4[3:0] : 4'd15;
  wire [5:0] diff5 = raw[30 +: 6] - base;
  assign updated[20 +: 4] = (diff5 < 6'd13) ? diff5[3:0] : 4'd15;
  wire [5:0] diff6 = raw[36 +: 6] - base;
  assign updated[24 +: 4] = (diff6 < 6'd13) ? diff6[3:0] : 4'd15;
  wire [5:0] diff7 = raw[42 +: 6] - base;
  assign updated[28 +: 4] = (diff7 < 6'd13) ? diff7[3:0] : 4'd15;
  wire [5:0] diff8 = raw[48 +: 6] - base;
  assign updated[32 +: 4] = (diff8 < 6'd13) ? diff8[3:0] : 4'd15;
  wire [5:0] diff9 = raw[54 +: 6] - base;
  assign updated[36 +: 4] = (diff9 < 6'd13) ? diff9[3:0] : 4'd15;
  wire [5:0] diff10 = raw[60 +: 6] - base;
  assign updated[40 +: 4] = (diff10 < 6'd13) ? diff10[3:0] : 4'd15;
  wire [5:0] diff11 = raw[66 +: 6] - base;
  assign updated[44 +: 4] = (diff11 < 6'd13) ? diff11[3:0] : 4'd15;
  wire [5:0] diff12 = raw[72 +: 6] - base;
  assign updated[48 +: 4] = (diff12 < 6'd13) ? diff12[3:0] : 4'd15;
  wire [5:0] diff13 = raw[78 +: 6] - base;
  assign updated[52 +: 4] = (diff13 < 6'd13) ? diff13[3:0] : 4'd15;
  wire [5:0] diff14 = raw[84 +: 6] - base;
  assign updated[56 +: 4] = (diff14 < 6'd13) ? diff14[3:0] : 4'd15;
  wire [5:0] diff15 = raw[90 +: 6] - base;
  assign updated[60 +: 4] = (diff15 < 6'd13) ? diff15[3:0] : 4'd15;
endmodule

module df_resolve(input [63:0] vals,
    output alone, output [3:0] winner);
  wire [15:0] live, m2;
  assign live[0] = (vals[0 +: 4] != 4'd15);
  assign m2[0] = (vals[0 +: 4] < 4'd4);
  assign live[1] = (vals[4 +: 4] != 4'd15);
  assign m2[1] = (vals[4 +: 4] < 4'd4);
  assign live[2] = (vals[8 +: 4] != 4'd15);
  assign m2[2] = (vals[8 +: 4] < 4'd4);
  assign live[3] = (vals[12 +: 4] != 4'd15);
  assign m2[3] = (vals[12 +: 4] < 4'd4);
  assign live[4] = (vals[16 +: 4] != 4'd15);
  assign m2[4] = (vals[16 +: 4] < 4'd4);
  assign live[5] = (vals[20 +: 4] != 4'd15);
  assign m2[5] = (vals[20 +: 4] < 4'd4);
  assign live[6] = (vals[24 +: 4] != 4'd15);
  assign m2[6] = (vals[24 +: 4] < 4'd4);
  assign live[7] = (vals[28 +: 4] != 4'd15);
  assign m2[7] = (vals[28 +: 4] < 4'd4);
  assign live[8] = (vals[32 +: 4] != 4'd15);
  assign m2[8] = (vals[32 +: 4] < 4'd4);
  assign live[9] = (vals[36 +: 4] != 4'd15);
  assign m2[9] = (vals[36 +: 4] < 4'd4);
  assign live[10] = (vals[40 +: 4] != 4'd15);
  assign m2[10] = (vals[40 +: 4] < 4'd4);
  assign live[11] = (vals[44 +: 4] != 4'd15);
  assign m2[11] = (vals[44 +: 4] < 4'd4);
  assign live[12] = (vals[48 +: 4] != 4'd15);
  assign m2[12] = (vals[48 +: 4] < 4'd4);
  assign live[13] = (vals[52 +: 4] != 4'd15);
  assign m2[13] = (vals[52 +: 4] < 4'd4);
  assign live[14] = (vals[56 +: 4] != 4'd15);
  assign m2[14] = (vals[56 +: 4] < 4'd4);
  assign live[15] = (vals[60 +: 4] != 4'd15);
  assign m2[15] = (vals[60 +: 4] < 4'd4);
  assign alone = (live & (live - 16'd1)) == 0;
  wire [15:0] p1 = m2 & {~vals[61],~vals[57],~vals[53],~vals[49],~vals[45],~vals[41],~vals[37],~vals[33],~vals[29],~vals[25],~vals[21],~vals[17],~vals[13],~vals[9],~vals[5],~vals[1]};
  wire [15:0] m1 = |p1 ? p1 : m2;
  wire [15:0] p0 = m1 & {~vals[60],~vals[56],~vals[52],~vals[48],~vals[44],~vals[40],~vals[36],~vals[32],~vals[28],~vals[24],~vals[20],~vals[16],~vals[12],~vals[8],~vals[4],~vals[0]};
  wire [15:0] m0 = |p0 ? p0 : m1;
  assign winner = m0[0] ? 4'd0 : m0[1] ? 4'd1 : m0[2] ? 4'd2 : m0[3] ? 4'd3 : m0[4] ? 4'd4 : m0[5] ? 4'd5 : m0[6] ? 4'd6 : m0[7] ? 4'd7 : m0[8] ? 4'd8 : m0[9] ? 4'd9 : m0[10] ? 4'd10 : m0[11] ? 4'd11 : m0[12] ? 4'd12 : m0[13] ? 4'd13 : m0[14] ? 4'd14 : 4'd15;
endmodule


module core(input clk, input rst, input step, input looping, input [31:0] word,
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
endmodule

module resident(input clk, input rst, input wr, input [7:0] waddr, input [31:0] wdata,
    input step, input looping, output done, output [3:0] winner, output [5:0] tag);
  reg [31:0] ram [0:255];
  reg [31:0] word;
  wire read;
  wire [7:0] request;
  always @(posedge clk) begin
    if (rst && wr) ram[waddr] <= wdata;
    if (read) word <= ram[request];
  end
  core engine(clk,rst,step,looping,word,read,request,done,winner,tag);
endmodule
