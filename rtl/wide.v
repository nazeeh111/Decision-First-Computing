// wide, 5 interleaved contexts, synchronous input, 6-bit completion IDs.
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

module df_acc(input [255:0] prior, input [79:0] costs, output [255:0] updated);
  assign updated[0 +: 16] = (prior[0 +: 16] << 1) + costs[0 +: 5];
  assign updated[16 +: 16] = (prior[16 +: 16] << 1) + costs[5 +: 5];
  assign updated[32 +: 16] = (prior[32 +: 16] << 1) + costs[10 +: 5];
  assign updated[48 +: 16] = (prior[48 +: 16] << 1) + costs[15 +: 5];
  assign updated[64 +: 16] = (prior[64 +: 16] << 1) + costs[20 +: 5];
  assign updated[80 +: 16] = (prior[80 +: 16] << 1) + costs[25 +: 5];
  assign updated[96 +: 16] = (prior[96 +: 16] << 1) + costs[30 +: 5];
  assign updated[112 +: 16] = (prior[112 +: 16] << 1) + costs[35 +: 5];
  assign updated[128 +: 16] = (prior[128 +: 16] << 1) + costs[40 +: 5];
  assign updated[144 +: 16] = (prior[144 +: 16] << 1) + costs[45 +: 5];
  assign updated[160 +: 16] = (prior[160 +: 16] << 1) + costs[50 +: 5];
  assign updated[176 +: 16] = (prior[176 +: 16] << 1) + costs[55 +: 5];
  assign updated[192 +: 16] = (prior[192 +: 16] << 1) + costs[60 +: 5];
  assign updated[208 +: 16] = (prior[208 +: 16] << 1) + costs[65 +: 5];
  assign updated[224 +: 16] = (prior[224 +: 16] << 1) + costs[70 +: 5];
  assign updated[240 +: 16] = (prior[240 +: 16] << 1) + costs[75 +: 5];
endmodule

module df_local(input [255:0] totals, output [63:0] minima);
  wire [15:0] m0_0 = totals[0 +: 16] <= totals[16 +: 16] ? totals[0 +: 16] : totals[16 +: 16];
  wire [15:0] m0_1 = totals[32 +: 16] <= totals[48 +: 16] ? totals[32 +: 16] : totals[48 +: 16];
  wire [15:0] m0 = m0_0 <= m0_1 ? m0_0 : m0_1;
  assign minima[0 +: 16] = m0;
  wire [15:0] m1_0 = totals[64 +: 16] <= totals[80 +: 16] ? totals[64 +: 16] : totals[80 +: 16];
  wire [15:0] m1_1 = totals[96 +: 16] <= totals[112 +: 16] ? totals[96 +: 16] : totals[112 +: 16];
  wire [15:0] m1 = m1_0 <= m1_1 ? m1_0 : m1_1;
  assign minima[16 +: 16] = m1;
  wire [15:0] m2_0 = totals[128 +: 16] <= totals[144 +: 16] ? totals[128 +: 16] : totals[144 +: 16];
  wire [15:0] m2_1 = totals[160 +: 16] <= totals[176 +: 16] ? totals[160 +: 16] : totals[176 +: 16];
  wire [15:0] m2 = m2_0 <= m2_1 ? m2_0 : m2_1;
  assign minima[32 +: 16] = m2;
  wire [15:0] m3_0 = totals[192 +: 16] <= totals[208 +: 16] ? totals[192 +: 16] : totals[208 +: 16];
  wire [15:0] m3_1 = totals[224 +: 16] <= totals[240 +: 16] ? totals[224 +: 16] : totals[240 +: 16];
  wire [15:0] m3 = m3_0 <= m3_1 ? m3_0 : m3_1;
  assign minima[48 +: 16] = m3;
endmodule

module df_compare(input [255:0] totals, input [63:0] minima, output [63:0] gaps);
  wire [15:0] lowest_0 = minima[0 +: 16] <= minima[16 +: 16] ? minima[0 +: 16] : minima[16 +: 16];
  wire [15:0] lowest_1 = minima[32 +: 16] <= minima[48 +: 16] ? minima[32 +: 16] : minima[48 +: 16];
  wire [15:0] lowest = lowest_0 <= lowest_1 ? lowest_0 : lowest_1;
  wire [15:0] d0 = totals[0 +: 16] - lowest;
  assign gaps[0 +: 4] = d0 < 16'd10 ? d0[3:0] : 4'd15;
  wire [15:0] d1 = totals[16 +: 16] - lowest;
  assign gaps[4 +: 4] = d1 < 16'd10 ? d1[3:0] : 4'd15;
  wire [15:0] d2 = totals[32 +: 16] - lowest;
  assign gaps[8 +: 4] = d2 < 16'd10 ? d2[3:0] : 4'd15;
  wire [15:0] d3 = totals[48 +: 16] - lowest;
  assign gaps[12 +: 4] = d3 < 16'd10 ? d3[3:0] : 4'd15;
  wire [15:0] d4 = totals[64 +: 16] - lowest;
  assign gaps[16 +: 4] = d4 < 16'd10 ? d4[3:0] : 4'd15;
  wire [15:0] d5 = totals[80 +: 16] - lowest;
  assign gaps[20 +: 4] = d5 < 16'd10 ? d5[3:0] : 4'd15;
  wire [15:0] d6 = totals[96 +: 16] - lowest;
  assign gaps[24 +: 4] = d6 < 16'd10 ? d6[3:0] : 4'd15;
  wire [15:0] d7 = totals[112 +: 16] - lowest;
  assign gaps[28 +: 4] = d7 < 16'd10 ? d7[3:0] : 4'd15;
  wire [15:0] d8 = totals[128 +: 16] - lowest;
  assign gaps[32 +: 4] = d8 < 16'd10 ? d8[3:0] : 4'd15;
  wire [15:0] d9 = totals[144 +: 16] - lowest;
  assign gaps[36 +: 4] = d9 < 16'd10 ? d9[3:0] : 4'd15;
  wire [15:0] d10 = totals[160 +: 16] - lowest;
  assign gaps[40 +: 4] = d10 < 16'd10 ? d10[3:0] : 4'd15;
  wire [15:0] d11 = totals[176 +: 16] - lowest;
  assign gaps[44 +: 4] = d11 < 16'd10 ? d11[3:0] : 4'd15;
  wire [15:0] d12 = totals[192 +: 16] - lowest;
  assign gaps[48 +: 4] = d12 < 16'd10 ? d12[3:0] : 4'd15;
  wire [15:0] d13 = totals[208 +: 16] - lowest;
  assign gaps[52 +: 4] = d13 < 16'd10 ? d13[3:0] : 4'd15;
  wire [15:0] d14 = totals[224 +: 16] - lowest;
  assign gaps[56 +: 4] = d14 < 16'd10 ? d14[3:0] : 4'd15;
  wire [15:0] d15 = totals[240 +: 16] - lowest;
  assign gaps[60 +: 4] = d15 < 16'd10 ? d15[3:0] : 4'd15;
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
  reg [255:0] saved, g1, g3;
  reg [255:0] raw2;
  reg active, v1, v2, v3;
  wire accepting = looping || cursor[5:4] == 0;
  wire [5:0] issuing = active ? saved_tag : cursor;
  wire [3:0] address = active ? saved_pos : 0;
  assign request = {issuing[3:0],address};
  assign read = step && !rst && (active || accepting);

  wire [79:0] costs;
  wire [15:0] perfect;
  wire first1 = p1 == 0;
  wire [255:0] next_raw;
  wire [63:0] trimmed;
  wire [5:0] unused;
  wire [3:0] best;
  wire alone;
  df_counts counts(word,first1,costs,perfect);
  df_acc add(g1,costs,next_raw);
  df_local trim(raw2,trimmed);

  reg v4;
  reg [63:0] g4;
  reg [3:0] p4;
  reg [5:0] t4;
  wire [63:0] corrected;
  wire [15:0] certified;
  reg [63:0] local3;
  reg [255:0] full4;
  df_compare fine(g3,local3,corrected);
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
        g3 <= raw2;
        local3 <= trimmed;
      end
      v4 <= v3;
      if (v3) begin
        t4 <= t3;
        p4 <= p3;
        g4 <= corrected;
        full4 <= g3;
      end
      active <= v4 && !terminal;
      if (v4) begin
        saved_tag <= t4;
        saved_pos <= p4;
        saved <= full4;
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
  core engine(clk,rst,step,looping,word,read,request,done,winner,tag);
endmodule
