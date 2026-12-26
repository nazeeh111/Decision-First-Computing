// refined, 5 interleaved contexts, synchronous input, 6-bit completion IDs.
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
  wire [15:0] live, m0;
  assign live[0] = (vals[0 +: 4] != 4'd15);
  assign m0[0] = (vals[0 +: 4] < 4'd1);
  assign live[1] = (vals[4 +: 4] != 4'd15);
  assign m0[1] = (vals[4 +: 4] < 4'd1);
  assign live[2] = (vals[8 +: 4] != 4'd15);
  assign m0[2] = (vals[8 +: 4] < 4'd1);
  assign live[3] = (vals[12 +: 4] != 4'd15);
  assign m0[3] = (vals[12 +: 4] < 4'd1);
  assign live[4] = (vals[16 +: 4] != 4'd15);
  assign m0[4] = (vals[16 +: 4] < 4'd1);
  assign live[5] = (vals[20 +: 4] != 4'd15);
  assign m0[5] = (vals[20 +: 4] < 4'd1);
  assign live[6] = (vals[24 +: 4] != 4'd15);
  assign m0[6] = (vals[24 +: 4] < 4'd1);
  assign live[7] = (vals[28 +: 4] != 4'd15);
  assign m0[7] = (vals[28 +: 4] < 4'd1);
  assign live[8] = (vals[32 +: 4] != 4'd15);
  assign m0[8] = (vals[32 +: 4] < 4'd1);
  assign live[9] = (vals[36 +: 4] != 4'd15);
  assign m0[9] = (vals[36 +: 4] < 4'd1);
  assign live[10] = (vals[40 +: 4] != 4'd15);
  assign m0[10] = (vals[40 +: 4] < 4'd1);
  assign live[11] = (vals[44 +: 4] != 4'd15);
  assign m0[11] = (vals[44 +: 4] < 4'd1);
  assign live[12] = (vals[48 +: 4] != 4'd15);
  assign m0[12] = (vals[48 +: 4] < 4'd1);
  assign live[13] = (vals[52 +: 4] != 4'd15);
  assign m0[13] = (vals[52 +: 4] < 4'd1);
  assign live[14] = (vals[56 +: 4] != 4'd15);
  assign m0[14] = (vals[56 +: 4] < 4'd1);
  assign live[15] = (vals[60 +: 4] != 4'd15);
  assign m0[15] = (vals[60 +: 4] < 4'd1);
  assign alone = (live & (live - 16'd1)) == 0;
  assign winner = m0[0] ? 4'd0 : m0[1] ? 4'd1 : m0[2] ? 4'd2 : m0[3] ? 4'd3 : m0[4] ? 4'd4 : m0[5] ? 4'd5 : m0[6] ? 4'd6 : m0[7] ? 4'd7 : m0[8] ? 4'd8 : m0[9] ? 4'd9 : m0[10] ? 4'd10 : m0[11] ? 4'd11 : m0[12] ? 4'd12 : m0[13] ? 4'd13 : m0[14] ? 4'd14 : 4'd15;
endmodule


module df_refine(input [63:0] coarse, output [63:0] exact);
  wire occ0 = (((((coarse[0 +: 4] == 4'd0) | (coarse[4 +: 4] == 4'd0)) | ((coarse[8 +: 4] == 4'd0) | (coarse[12 +: 4] == 4'd0))) | (((coarse[16 +: 4] == 4'd0) | (coarse[20 +: 4] == 4'd0)) | ((coarse[24 +: 4] == 4'd0) | (coarse[28 +: 4] == 4'd0)))) | ((((coarse[32 +: 4] == 4'd0) | (coarse[36 +: 4] == 4'd0)) | ((coarse[40 +: 4] == 4'd0) | (coarse[44 +: 4] == 4'd0))) | (((coarse[48 +: 4] == 4'd0) | (coarse[52 +: 4] == 4'd0)) | ((coarse[56 +: 4] == 4'd0) | (coarse[60 +: 4] == 4'd0)))));
  wire occ1 = (((((coarse[0 +: 4] == 4'd1) | (coarse[4 +: 4] == 4'd1)) | ((coarse[8 +: 4] == 4'd1) | (coarse[12 +: 4] == 4'd1))) | (((coarse[16 +: 4] == 4'd1) | (coarse[20 +: 4] == 4'd1)) | ((coarse[24 +: 4] == 4'd1) | (coarse[28 +: 4] == 4'd1)))) | ((((coarse[32 +: 4] == 4'd1) | (coarse[36 +: 4] == 4'd1)) | ((coarse[40 +: 4] == 4'd1) | (coarse[44 +: 4] == 4'd1))) | (((coarse[48 +: 4] == 4'd1) | (coarse[52 +: 4] == 4'd1)) | ((coarse[56 +: 4] == 4'd1) | (coarse[60 +: 4] == 4'd1)))));
  wire occ2 = (((((coarse[0 +: 4] == 4'd2) | (coarse[4 +: 4] == 4'd2)) | ((coarse[8 +: 4] == 4'd2) | (coarse[12 +: 4] == 4'd2))) | (((coarse[16 +: 4] == 4'd2) | (coarse[20 +: 4] == 4'd2)) | ((coarse[24 +: 4] == 4'd2) | (coarse[28 +: 4] == 4'd2)))) | ((((coarse[32 +: 4] == 4'd2) | (coarse[36 +: 4] == 4'd2)) | ((coarse[40 +: 4] == 4'd2) | (coarse[44 +: 4] == 4'd2))) | (((coarse[48 +: 4] == 4'd2) | (coarse[52 +: 4] == 4'd2)) | ((coarse[56 +: 4] == 4'd2) | (coarse[60 +: 4] == 4'd2)))));
  wire [1:0] low = occ0 ? 2'd0 : occ1 ? 2'd1 : occ2 ? 2'd2 : 2'd3;
  wire [3:0] gap0 = coarse[0 +: 4] - low;
  assign exact[0 +: 4] = gap0 < 4'd10 ? gap0 : 4'd15;
  wire [3:0] gap1 = coarse[4 +: 4] - low;
  assign exact[4 +: 4] = gap1 < 4'd10 ? gap1 : 4'd15;
  wire [3:0] gap2 = coarse[8 +: 4] - low;
  assign exact[8 +: 4] = gap2 < 4'd10 ? gap2 : 4'd15;
  wire [3:0] gap3 = coarse[12 +: 4] - low;
  assign exact[12 +: 4] = gap3 < 4'd10 ? gap3 : 4'd15;
  wire [3:0] gap4 = coarse[16 +: 4] - low;
  assign exact[16 +: 4] = gap4 < 4'd10 ? gap4 : 4'd15;
  wire [3:0] gap5 = coarse[20 +: 4] - low;
  assign exact[20 +: 4] = gap5 < 4'd10 ? gap5 : 4'd15;
  wire [3:0] gap6 = coarse[24 +: 4] - low;
  assign exact[24 +: 4] = gap6 < 4'd10 ? gap6 : 4'd15;
  wire [3:0] gap7 = coarse[28 +: 4] - low;
  assign exact[28 +: 4] = gap7 < 4'd10 ? gap7 : 4'd15;
  wire [3:0] gap8 = coarse[32 +: 4] - low;
  assign exact[32 +: 4] = gap8 < 4'd10 ? gap8 : 4'd15;
  wire [3:0] gap9 = coarse[36 +: 4] - low;
  assign exact[36 +: 4] = gap9 < 4'd10 ? gap9 : 4'd15;
  wire [3:0] gap10 = coarse[40 +: 4] - low;
  assign exact[40 +: 4] = gap10 < 4'd10 ? gap10 : 4'd15;
  wire [3:0] gap11 = coarse[44 +: 4] - low;
  assign exact[44 +: 4] = gap11 < 4'd10 ? gap11 : 4'd15;
  wire [3:0] gap12 = coarse[48 +: 4] - low;
  assign exact[48 +: 4] = gap12 < 4'd10 ? gap12 : 4'd15;
  wire [3:0] gap13 = coarse[52 +: 4] - low;
  assign exact[52 +: 4] = gap13 < 4'd10 ? gap13 : 4'd15;
  wire [3:0] gap14 = coarse[56 +: 4] - low;
  assign exact[56 +: 4] = gap14 < 4'd10 ? gap14 : 4'd15;
  wire [3:0] gap15 = coarse[60 +: 4] - low;
  assign exact[60 +: 4] = gap15 < 4'd10 ? gap15 : 4'd15;
endmodule

module df_cert(input [63:0] vals, input [3:0] count,
    output [15:0] certified);
  wire pass0 = (((vals[4 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[4 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[4 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[4 +: 4] >= 4'd4))));
  wire pass1 = (((vals[8 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[8 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[8 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[8 +: 4] >= 4'd5))));
  wire pass2 = (((vals[12 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[12 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[12 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[12 +: 4] >= 4'd5))));
  wire pass3 = (((vals[16 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[16 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[16 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[16 +: 4] >= 4'd5))));
  wire pass4 = (((vals[20 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[20 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[20 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[20 +: 4] >= 4'd5))));
  wire pass5 = (((vals[24 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[24 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[24 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[24 +: 4] >= 4'd5))));
  wire pass6 = (((vals[28 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[28 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[28 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[28 +: 4] >= 4'd4))));
  wire pass7 = (((vals[32 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[32 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[32 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[32 +: 4] >= 4'd4))));
  wire pass8 = (((vals[36 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[36 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[36 +: 4] >= 4'd3)));
  wire pass9 = (((vals[40 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[40 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[40 +: 4] >= 4'd4)));
  wire pass10 = (((vals[44 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[44 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[44 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[44 +: 4] >= 4'd5))));
  wire pass11 = (((vals[48 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[48 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[48 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[48 +: 4] >= 4'd5))));
  wire pass12 = (((vals[52 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[52 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[52 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[52 +: 4] >= 4'd5))));
  wire pass13 = (((vals[56 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[56 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[56 +: 4] >= 4'd4)));
  wire pass14 = (((vals[60 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[60 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[60 +: 4] >= 4'd3)));
  assign certified[0] = ((((pass0 & pass1) & (pass2 & pass3)) & ((pass4 & pass5) & (pass6 & pass7))) & (((pass8 & pass9) & (pass10 & pass11)) & ((pass12 & pass13) & pass14)));
  wire pass15 = (((vals[0 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[0 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[0 +: 4] >= 4'd5)));
  wire pass16 = (((vals[8 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[8 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[8 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[8 +: 4] >= 4'd4))));
  wire pass17 = (((vals[12 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[12 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[12 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[12 +: 4] >= 4'd5))));
  wire pass18 = (((vals[24 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[24 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[24 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[24 +: 4] >= 4'd5))));
  wire pass19 = (((vals[28 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[28 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[28 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[28 +: 4] >= 4'd5))));
  wire pass20 = (((vals[32 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[32 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[32 +: 4] >= 4'd3)));
  wire pass21 = (((vals[36 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[36 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[36 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[36 +: 4] >= 4'd4))));
  wire pass22 = (((vals[40 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[40 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[40 +: 4] >= 4'd3)));
  wire pass23 = (((vals[44 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[44 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[44 +: 4] >= 4'd4)));
  wire pass24 = (((vals[56 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[56 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[56 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[56 +: 4] >= 4'd5))));
  wire pass25 = (((vals[60 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[60 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[60 +: 4] >= 4'd4)));
  assign certified[1] = ((((pass15 & pass16) & (pass17 & pass3)) & ((pass4 & pass18) & (pass19 & pass20))) & (((pass21 & pass22) & (pass23 & pass11)) & ((pass12 & pass24) & pass25)));
  wire pass26 = (((vals[0 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[0 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[0 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[0 +: 4] >= 4'd5))));
  wire pass27 = (((vals[4 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[4 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[4 +: 4] >= 4'd5)));
  wire pass28 = (((vals[12 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[12 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[12 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[12 +: 4] >= 4'd4))));
  wire pass29 = (((vals[16 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[16 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[16 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[16 +: 4] >= 4'd5))));
  wire pass30 = (((vals[28 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[28 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[28 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[28 +: 4] >= 4'd5))));
  wire pass31 = (((vals[32 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[32 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[32 +: 4] >= 4'd4)));
  wire pass32 = (((vals[40 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[40 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[40 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[40 +: 4] >= 4'd4))));
  wire pass33 = (((vals[44 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[44 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[44 +: 4] >= 4'd3)));
  wire pass34 = (((vals[48 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[48 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[48 +: 4] >= 4'd4)));
  wire pass35 = (((vals[60 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[60 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[60 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[60 +: 4] >= 4'd5))));
  assign certified[2] = ((((pass26 & pass27) & (pass28 & pass29)) & ((pass4 & pass18) & (pass30 & pass31))) & (((pass8 & pass32) & (pass33 & pass34)) & ((pass12 & pass24) & pass35)));
  wire pass36 = (((vals[0 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[0 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[0 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[0 +: 4] >= 4'd6))));
  wire pass37 = (((vals[4 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[4 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[4 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[4 +: 4] >= 4'd5))));
  wire pass38 = (((vals[8 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[8 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[8 +: 4] >= 4'd5)));
  wire pass39 = (((vals[16 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[16 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[16 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[16 +: 4] >= 4'd4))));
  wire pass40 = (((vals[20 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[20 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[20 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[20 +: 4] >= 4'd5))));
  wire pass41 = (((vals[32 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[32 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[32 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[32 +: 4] >= 4'd5))));
  wire pass42 = (((vals[36 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[36 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[36 +: 4] >= 4'd4)));
  wire pass43 = (((vals[44 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[44 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[44 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[44 +: 4] >= 4'd4))));
  wire pass44 = (((vals[48 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[48 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[48 +: 4] >= 4'd3)));
  wire pass45 = (((vals[52 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[52 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[52 +: 4] >= 4'd4)));
  assign certified[3] = ((((pass36 & pass37) & (pass38 & pass39)) & ((pass40 & pass18) & (pass30 & pass41))) & (((pass42 & pass22) & (pass43 & pass44)) & ((pass45 & pass24) & pass35)));
  wire pass46 = (((vals[4 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[4 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[4 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[4 +: 4] >= 4'd6))));
  wire pass47 = (((vals[12 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[12 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[12 +: 4] >= 4'd5)));
  wire pass48 = (((vals[20 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[20 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[20 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[20 +: 4] >= 4'd4))));
  wire pass49 = (((vals[36 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[36 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[36 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[36 +: 4] >= 4'd5))));
  wire pass50 = (((vals[48 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[48 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[48 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[48 +: 4] >= 4'd4))));
  wire pass51 = (((vals[52 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[52 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[52 +: 4] >= 4'd3)));
  assign certified[4] = ((((pass36 & pass46) & (pass1 & pass47)) & ((pass48 & pass5) & (pass30 & pass41))) & (((pass49 & pass9) & (pass33 & pass50)) & ((pass51 & pass13) & pass35)));
  wire pass52 = (((vals[8 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[8 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[8 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[8 +: 4] >= 4'd6))));
  wire pass53 = (((vals[16 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[16 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[16 +: 4] >= 4'd5)));
  wire pass54 = (((vals[24 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[24 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[24 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[24 +: 4] >= 4'd4))));
  wire pass55 = (((vals[40 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[40 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[40 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[40 +: 4] >= 4'd5))));
  wire pass56 = (((vals[52 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[52 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[52 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[52 +: 4] >= 4'd4))));
  wire pass57 = (((vals[56 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[56 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[56 +: 4] >= 4'd3)));
  assign certified[5] = ((((pass36 & pass46) & (pass52 & pass17)) & ((pass53 & pass54) & (pass19 & pass41))) & (((pass49 & pass55) & (pass23 & pass44)) & ((pass56 & pass57) & pass25)));
  wire pass58 = (((vals[12 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[12 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[12 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[12 +: 4] >= 4'd6))));
  wire pass59 = (((vals[20 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[20 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[20 +: 4] >= 4'd5)));
  wire pass60 = (((vals[56 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[56 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[56 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[56 +: 4] >= 4'd4))));
  assign certified[6] = ((((pass26 & pass46) & (pass52 & pass58)) & ((pass29 & pass59) & (pass6 & pass31))) & (((pass49 & pass55) & (pass10 & pass34)) & ((pass51 & pass60) & pass14)));
  wire pass61 = (((vals[16 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[16 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[16 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[16 +: 4] >= 4'd6))));
  wire pass62 = (((vals[24 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[24 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[24 +: 4] >= 4'd5)));
  wire pass63 = (((vals[60 +: 4] >= 4'd8) | ((count >= 4'd9) && (vals[60 +: 4] >= 4'd7))) | (((count >= 4'd10) && (vals[60 +: 4] >= 4'd6)) | ((count >= 4'd11) && (vals[60 +: 4] >= 4'd4))));
  assign certified[7] = ((((pass15 & pass37) & (pass52 & pass58)) & ((pass61 & pass40) & (pass62 & pass20))) & (((pass42 & pass55) & (pass10 & pass11)) & ((pass45 & pass57) & pass63)));
  wire pass64 = (((vals[4 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[4 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[4 +: 4] >= 4'd4)));
  wire pass65 = (((vals[8 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[8 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[8 +: 4] >= 4'd4)));
  wire pass66 = (((vals[20 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[20 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[20 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[20 +: 4] >= 4'd6))));
  wire pass67 = (((vals[24 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[24 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[24 +: 4] >= 4'd4)));
  wire pass68 = (((vals[28 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[28 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[28 +: 4] >= 4'd4)));
  wire pass69 = (((vals[40 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[40 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[40 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[40 +: 4] >= 4'd5))));
  wire pass70 = (((vals[56 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[56 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[56 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[56 +: 4] >= 4'd5))));
  assign certified[8] = ((((pass15 & pass64) & (pass65 & pass58)) & ((pass61 & pass66) & (pass67 & pass68))) & (((pass21 & pass69) & (pass10 & pass11)) & ((pass12 & pass70) & pass63)));
  wire pass71 = (((vals[0 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[0 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[0 +: 4] >= 4'd4)));
  wire pass72 = (((vals[8 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[8 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[8 +: 4] >= 4'd4)));
  wire pass73 = (((vals[12 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[12 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[12 +: 4] >= 4'd4)));
  wire pass74 = (((vals[24 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[24 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[24 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[24 +: 4] >= 4'd6))));
  wire pass75 = (((vals[28 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[28 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[28 +: 4] >= 4'd4)));
  wire pass76 = (((vals[32 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[32 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[32 +: 4] >= 4'd5)));
  wire pass77 = (((vals[44 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[44 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[44 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[44 +: 4] >= 4'd5))));
  wire pass78 = (((vals[60 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[60 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[60 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[60 +: 4] >= 4'd5))));
  assign certified[9] = ((((pass71 & pass27) & (pass72 & pass73)) & ((pass61 & pass66) & (pass74 & pass75))) & (((pass76 & pass32) & (pass77 & pass11)) & ((pass12 & pass24) & pass78)));
  wire pass79 = (((vals[0 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[0 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[0 +: 4] >= 4'd4)));
  wire pass80 = (((vals[12 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[12 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[12 +: 4] >= 4'd4)));
  wire pass81 = (((vals[16 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[16 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[16 +: 4] >= 4'd4)));
  wire pass82 = (((vals[28 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[28 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[28 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[28 +: 4] >= 4'd6))));
  wire pass83 = (((vals[32 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[32 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[32 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[32 +: 4] >= 4'd5))));
  wire pass84 = (((vals[36 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[36 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[36 +: 4] >= 4'd5)));
  wire pass85 = (((vals[48 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[48 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[48 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[48 +: 4] >= 4'd5))));
  assign certified[10] = ((((pass79 & pass64) & (pass38 & pass80)) & ((pass81 & pass66) & (pass74 & pass82))) & (((pass83 & pass84) & (pass43 & pass85)) & ((pass12 & pass24) & pass35)));
  wire pass86 = (((vals[4 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[4 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[4 +: 4] >= 4'd4)));
  wire pass87 = (((vals[16 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[16 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[16 +: 4] >= 4'd4)));
  wire pass88 = (((vals[20 +: 4] >= 4'd7) | ((count >= 4'd10) && (vals[20 +: 4] >= 4'd6))) | ((count >= 4'd11) && (vals[20 +: 4] >= 4'd4)));
  wire pass89 = (((vals[32 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[32 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[32 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[32 +: 4] >= 4'd6))));
  wire pass90 = (((vals[36 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[36 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[36 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[36 +: 4] >= 4'd5))));
  wire pass91 = (((vals[40 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[40 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[40 +: 4] >= 4'd5)));
  wire pass92 = (((vals[52 +: 4] >= 4'd9) | ((count >= 4'd9) && (vals[52 +: 4] >= 4'd8))) | (((count >= 4'd10) && (vals[52 +: 4] >= 4'd7)) | ((count >= 4'd11) && (vals[52 +: 4] >= 4'd5))));
  assign certified[11] = ((((pass36 & pass86) & (pass72 & pass47)) & ((pass87 & pass88) & (pass74 & pass82))) & (((pass89 & pass90) & (pass91 & pass50)) & ((pass92 & pass24) & pass35)));
  wire pass93 = (((vals[20 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[20 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[20 +: 4] >= 4'd4)));
  wire pass94 = (((vals[36 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[36 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[36 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[36 +: 4] >= 4'd6))));
  wire pass95 = (((vals[44 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[44 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[44 +: 4] >= 4'd5)));
  assign certified[12] = ((((pass36 & pass46) & (pass65 & pass80)) & ((pass53 & pass93) & (pass67 & pass82))) & (((pass89 & pass94) & (pass69 & pass95)) & ((pass56 & pass70) & pass35)));
  wire pass96 = (((vals[24 +: 4] >= 4'd6) | ((count >= 4'd10) && (vals[24 +: 4] >= 4'd5))) | ((count >= 4'd11) && (vals[24 +: 4] >= 4'd4)));
  wire pass97 = (((vals[40 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[40 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[40 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[40 +: 4] >= 4'd6))));
  wire pass98 = (((vals[48 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[48 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[48 +: 4] >= 4'd5)));
  assign certified[13] = ((((pass36 & pass46) & (pass52 & pass73)) & ((pass87 & pass59) & (pass96 & pass75))) & (((pass89 & pass94) & (pass97 & pass77)) & ((pass98 & pass60) & pass78)));
  wire pass99 = (((vals[44 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[44 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[44 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[44 +: 4] >= 4'd6))));
  wire pass100 = (((vals[52 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[52 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[52 +: 4] >= 4'd5)));
  assign certified[14] = ((((pass79 & pass46) & (pass52 & pass58)) & ((pass81 & pass93) & (pass62 & pass68))) & (((pass83 & pass94) & (pass97 & pass99)) & ((pass85 & pass100) & pass63)));
  wire pass101 = (((vals[28 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[28 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[28 +: 4] >= 4'd5)));
  wire pass102 = (((vals[48 +: 4] >= 4'd10) | ((count >= 4'd9) && (vals[48 +: 4] >= 4'd9))) | (((count >= 4'd10) && (vals[48 +: 4] >= 4'd8)) | ((count >= 4'd11) && (vals[48 +: 4] >= 4'd6))));
  wire pass103 = (((vals[56 +: 4] >= 4'd8) | ((count >= 4'd10) && (vals[56 +: 4] >= 4'd7))) | ((count >= 4'd11) && (vals[56 +: 4] >= 4'd5)));
  assign certified[15] = ((((pass71 & pass86) & (pass52 & pass58)) & ((pass61 & pass88) & (pass96 & pass101))) & (((pass76 & pass90) & (pass97 & pass99)) & ((pass102 & pass92) & pass103)));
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

  reg v4;
  reg [63:0] g4;
  reg [3:0] p4;
  reg [5:0] t4;
  wire [63:0] corrected;
  wire [15:0] certified;
  df_refine fine(g3,corrected);
  df_cert test(g4,p4,certified);
  df_resolve choose(g4,alone,best);
  wire terminal = (p4 == 12) || (|certified);

  always @(posedge clk) begin
    done <= !rst && step && v4 && terminal;
    if (rst) begin
      cursor <= 0;
      active <= 0;
      v1 <= 0;
      v2 <= 0;
      v3 <= 0;
      v4 <= 0;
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
      v4 <= v3;
      if (v3) begin
        t4 <= t3;
        p4 <= p3;
        g4 <= corrected;
      end
      active <= v4 && !terminal;
      if (v4) begin
        saved_tag <= t4;
        saved_pos <= p4;
        saved <= g4;
        tag <= t4;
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
  wire complete;
  wire [3:0] value;
  wire [5:0] index;
  core engine(clk,rst,step,looping,word,read,request,complete,value,index);
  df_order responses(clk,rst,step,complete,value,index,done,winner,tag);
endmodule

// Return in request order. The delay bound of 62 enabled edges fits 64 IDs.
module df_order(input clk, input rst, input step, input complete, input [3:0] value,
    input [5:0] index, output reg done, output reg [3:0] winner, output reg [5:0] tag);
  reg [63:0] present;
  reg [255:0] answers;
  reg [5:0] head;
  reg parked;
  wire available = present[head];
  wire commit = parked || complete;
  wire [63:0] insert = commit ? (64'd1 << index) : 0;
  wire [63:0] remove = 64'd1 << head;
  // A disabled cycle holds the engine's tag and answer. Save its valid pulse.
  always @(posedge clk) begin
    done <= !rst && step && available;
    if (rst) begin
      head <= 0;
      present <= 0;
      parked <= 0;
    end else begin
      parked <= !step && commit;
      if (step) begin
        present <= (present & ~remove) | insert;
        if (available) begin
          winner <= answers[head*4+:4];
          tag <= head;
          head <= head+1'b1;
        end
      end
    end
  end
  genvar i;
  generate for (i=0;i<64;i=i+1) begin : store
    always @(posedge clk)
      if (!rst && step && commit && index==i) answers[i*4+:4] <= value;
  end endgenerate
endmodule
