// Retimed full prefixes, pair
module df_digit(input [31:0] word, input first,
    output [79:0] costs, output [15:0] perfect);
  wire [31:0] bits = first ? word : ~word;
  assign costs[0 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[1]}) + ({{4{1'b0}}, bits[3]} + {{4{1'b0}}, bits[4]})) + (({{4{1'b0}}, bits[7]} + {{4{1'b0}}, bits[8]}) + ({{4{1'b0}}, bits[9]} + {{4{1'b0}}, bits[14]}))) + ((({{4{1'b0}}, bits[15]} + {{4{1'b0}}, bits[17]}) + ({{4{1'b0}}, bits[19]} + {{4{1'b0}}, bits[22]})) + (({{4{1'b0}}, bits[26]} + {{4{1'b0}}, bits[28]}) + ({{4{1'b0}}, bits[29]} + {{4{1'b0}}, bits[30]}))));
  assign perfect[0] = ((word & 32'd4294967295) == 32'd2343910500);
  assign costs[5 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[1]}) + ({{4{1'b0}}, bits[2]} + {{4{1'b0}}, bits[4]})) + (({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[7]}) + ({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[11]}))) + ((({{4{1'b0}}, bits[12]} + {{4{1'b0}}, bits[13]}) + ({{4{1'b0}}, bits[18]} + {{4{1'b0}}, bits[19]})) + (({{4{1'b0}}, bits[21]} + {{4{1'b0}}, bits[23]}) + ({{4{1'b0}}, bits[26]} + {{4{1'b0}}, bits[30]}))));
  assign perfect[1] = ((word & 32'd4294967295) == 32'd3142829640);
  assign costs[10 +: 5] = (((({{4{1'b0}}, bits[2]} + {{4{1'b0}}, bits[4]}) + ({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[6]})) + (({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[9]}) + ({{4{1'b0}}, bits[11]} + {{4{1'b0}}, bits[12]}))) + ((({{4{1'b0}}, bits[15]} + {{4{1'b0}}, bits[16]}) + ({{4{1'b0}}, bits[17]} + {{4{1'b0}}, bits[22]})) + (({{4{1'b0}}, bits[23]} + {{4{1'b0}}, bits[25]}) + ({{4{1'b0}}, bits[27]} + {{4{1'b0}}, bits[30]}))));
  assign perfect[2] = ((word & 32'd4294967295) == 32'd3040633995);
  assign costs[15 +: 5] = (((({{4{1'b0}}, bits[2]} + {{4{1'b0}}, bits[6]}) + ({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[9]})) + (({{4{1'b0}}, bits[10]} + {{4{1'b0}}, bits[12]}) + ({{4{1'b0}}, bits[13]} + {{4{1'b0}}, bits[15]}))) + ((({{4{1'b0}}, bits[16]} + {{4{1'b0}}, bits[19]}) + ({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[21]})) + (({{4{1'b0}}, bits[26]} + {{4{1'b0}}, bits[27]}) + ({{4{1'b0}}, bits[29]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[3] = ((word & 32'd4294967295) == 32'd1405503675);
  assign costs[20 +: 5] = (((({{4{1'b0}}, bits[1]} + {{4{1'b0}}, bits[3]}) + ({{4{1'b0}}, bits[6]} + {{4{1'b0}}, bits[10]})) + (({{4{1'b0}}, bits[12]} + {{4{1'b0}}, bits[13]}) + ({{4{1'b0}}, bits[14]} + {{4{1'b0}}, bits[16]}))) + ((({{4{1'b0}}, bits[17]} + {{4{1'b0}}, bits[19]}) + ({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[23]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[25]}) + ({{4{1'b0}}, bits[30]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[4] = ((word & 32'd4294967295) == 32'd1013222325);
  assign costs[25 +: 5] = (((({{4{1'b0}}, bits[2]} + {{4{1'b0}}, bits[3]}) + ({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[7]})) + (({{4{1'b0}}, bits[10]} + {{4{1'b0}}, bits[14]}) + ({{4{1'b0}}, bits[16]} + {{4{1'b0}}, bits[17]}))) + ((({{4{1'b0}}, bits[18]} + {{4{1'b0}}, bits[20]}) + ({{4{1'b0}}, bits[21]} + {{4{1'b0}}, bits[23]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[27]}) + ({{4{1'b0}}, bits[28]} + {{4{1'b0}}, bits[29]}))));
  assign perfect[5] = ((word & 32'd4294967295) == 32'd3326655315);
  assign costs[30 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[1]}) + ({{4{1'b0}}, bits[6]} + {{4{1'b0}}, bits[7]})) + (({{4{1'b0}}, bits[9]} + {{4{1'b0}}, bits[11]}) + ({{4{1'b0}}, bits[14]} + {{4{1'b0}}, bits[18]}))) + ((({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[21]}) + ({{4{1'b0}}, bits[22]} + {{4{1'b0}}, bits[24]})) + (({{4{1'b0}}, bits[25]} + {{4{1'b0}}, bits[27]}) + ({{4{1'b0}}, bits[28]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[6] = ((word & 32'd4294967295) == 32'd1686877500);
  assign costs[35 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[3]}) + ({{4{1'b0}}, bits[4]} + {{4{1'b0}}, bits[5]})) + (({{4{1'b0}}, bits[10]} + {{4{1'b0}}, bits[11]}) + ({{4{1'b0}}, bits[13]} + {{4{1'b0}}, bits[15]}))) + ((({{4{1'b0}}, bits[18]} + {{4{1'b0}}, bits[22]}) + ({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[25]})) + (({{4{1'b0}}, bits[26]} + {{4{1'b0}}, bits[28]}) + ({{4{1'b0}}, bits[29]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[7] = ((word & 32'd4294967295) == 32'd1220236230);
  assign costs[40 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[4]}) + ({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[8]})) + (({{4{1'b0}}, bits[11]} + {{4{1'b0}}, bits[13]}) + ({{4{1'b0}}, bits[14]} + {{4{1'b0}}, bits[21]}))) + ((({{4{1'b0}}, bits[22]} + {{4{1'b0}}, bits[23]}) + ({{4{1'b0}}, bits[25]} + {{4{1'b0}}, bits[26]})) + (({{4{1'b0}}, bits[27]} + {{4{1'b0}}, bits[28]}) + ({{4{1'b0}}, bits[30]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[8] = ((word & 32'd4294967295) == 32'd555718350);
  assign costs[45 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[2]}) + ({{4{1'b0}}, bits[3]} + {{4{1'b0}}, bits[4]})) + (({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[9]}) + ({{4{1'b0}}, bits[12]} + {{4{1'b0}}, bits[15]}))) + ((({{4{1'b0}}, bits[17]} + {{4{1'b0}}, bits[18]}) + ({{4{1'b0}}, bits[25]} + {{4{1'b0}}, bits[26]})) + (({{4{1'b0}}, bits[27]} + {{4{1'b0}}, bits[29]}) + ({{4{1'b0}}, bits[30]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[9] = ((word & 32'd4294967295) == 32'd301559010);
  assign costs[50 +: 5] = (((({{4{1'b0}}, bits[1]} + {{4{1'b0}}, bits[2]}) + ({{4{1'b0}}, bits[3]} + {{4{1'b0}}, bits[4]})) + (({{4{1'b0}}, bits[6]} + {{4{1'b0}}, bits[7]}) + ({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[12]}))) + ((({{4{1'b0}}, bits[13]} + {{4{1'b0}}, bits[16]}) + ({{4{1'b0}}, bits[19]} + {{4{1'b0}}, bits[21]})) + (({{4{1'b0}}, bits[22]} + {{4{1'b0}}, bits[29]}) + ({{4{1'b0}}, bits[30]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[10] = ((word & 32'd4294967295) == 32'd529976865);
  assign costs[55 +: 5] = (((({{4{1'b0}}, bits[1]} + {{4{1'b0}}, bits[2]}) + ({{4{1'b0}}, bits[3]} + {{4{1'b0}}, bits[5]})) + (({{4{1'b0}}, bits[6]} + {{4{1'b0}}, bits[7]}) + ({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[10]}))) + ((({{4{1'b0}}, bits[11]} + {{4{1'b0}}, bits[12]}) + ({{4{1'b0}}, bits[16]} + {{4{1'b0}}, bits[17]})) + (({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[23]}) + ({{4{1'b0}}, bits[25]} + {{4{1'b0}}, bits[26]}))));
  assign perfect[11] = ((word & 32'd4294967295) == 32'd4184662545);
  assign costs[60 +: 5] = (((({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[6]}) + ({{4{1'b0}}, bits[7]} + {{4{1'b0}}, bits[9]})) + (({{4{1'b0}}, bits[10]} + {{4{1'b0}}, bits[11]}) + ({{4{1'b0}}, bits[12]} + {{4{1'b0}}, bits[14]}))) + ((({{4{1'b0}}, bits[15]} + {{4{1'b0}}, bits[16]}) + ({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[21]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[27]}) + ({{4{1'b0}}, bits[29]} + {{4{1'b0}}, bits[30]}))));
  assign perfect[12] = ((word & 32'd4294967295) == 32'd2530091295);
  assign costs[65 +: 5] = (((({{4{1'b0}}, bits[1]} + {{4{1'b0}}, bits[2]}) + ({{4{1'b0}}, bits[9]} + {{4{1'b0}}, bits[10]})) + (({{4{1'b0}}, bits[11]} + {{4{1'b0}}, bits[13]}) + ({{4{1'b0}}, bits[14]} + {{4{1'b0}}, bits[15]}))) + ((({{4{1'b0}}, bits[16]} + {{4{1'b0}}, bits[18]}) + ({{4{1'b0}}, bits[19]} + {{4{1'b0}}, bits[20]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[25]}) + ({{4{1'b0}}, bits[28]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[13] = ((word & 32'd4294967295) == 32'd1826755065);
  assign costs[70 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[3]}) + ({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[6]})) + (({{4{1'b0}}, bits[13]} + {{4{1'b0}}, bits[14]}) + ({{4{1'b0}}, bits[15]} + {{4{1'b0}}, bits[17]}))) + ((({{4{1'b0}}, bits[18]} + {{4{1'b0}}, bits[19]}) + ({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[22]})) + (({{4{1'b0}}, bits[23]} + {{4{1'b0}}, bits[24]}) + ({{4{1'b0}}, bits[28]} + {{4{1'b0}}, bits[29]}))));
  assign perfect[14] = ((word & 32'd4294967295) == 32'd3458277270);
  assign costs[75 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[1]}) + ({{4{1'b0}}, bits[4]} + {{4{1'b0}}, bits[7]})) + (({{4{1'b0}}, bits[9]} + {{4{1'b0}}, bits[10]}) + ({{4{1'b0}}, bits[17]} + {{4{1'b0}}, bits[18]}))) + ((({{4{1'b0}}, bits[19]} + {{4{1'b0}}, bits[21]}) + ({{4{1'b0}}, bits[22]} + {{4{1'b0}}, bits[23]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[26]}) + ({{4{1'b0}}, bits[27]} + {{4{1'b0}}, bits[28]}))));
  assign perfect[15] = ((word & 32'd4294967295) == 32'd3792828780);
endmodule


module df_full(input [255:0] prior, input [79:0] costs,
    input [3:0] pos, output [255:0] updated,
    output settled, output [3:0] winner);
  assign updated[0 +: 16] = prior[0 +: 16];
  assign updated[16 +: 16] = prior[16 +: 16];
  assign updated[32 +: 16] = prior[32 +: 16];
  assign updated[48 +: 16] = prior[48 +: 16];
  assign updated[64 +: 16] = prior[64 +: 16];
  assign updated[80 +: 16] = prior[80 +: 16];
  assign updated[96 +: 16] = prior[96 +: 16];
  assign updated[112 +: 16] = prior[112 +: 16];
  assign updated[128 +: 16] = prior[128 +: 16];
  assign updated[144 +: 16] = prior[144 +: 16];
  assign updated[160 +: 16] = prior[160 +: 16];
  assign updated[176 +: 16] = prior[176 +: 16];
  assign updated[192 +: 16] = prior[192 +: 16];
  assign updated[208 +: 16] = prior[208 +: 16];
  assign updated[224 +: 16] = prior[224 +: 16];
  assign updated[240 +: 16] = prior[240 +: 16];
  wire t1_0 = updated[0 +: 16] <= updated[16 +: 16];
  wire [15:0] t1_0v = t1_0 ? updated[0 +: 16] : updated[16 +: 16];
  wire [3:0] t1_0i = t1_0 ? 4'd0 : 4'd1;
  wire t1_1 = updated[32 +: 16] <= updated[48 +: 16];
  wire [15:0] t1_1v = t1_1 ? updated[32 +: 16] : updated[48 +: 16];
  wire [3:0] t1_1i = t1_1 ? 4'd2 : 4'd3;
  wire t1_2 = updated[64 +: 16] <= updated[80 +: 16];
  wire [15:0] t1_2v = t1_2 ? updated[64 +: 16] : updated[80 +: 16];
  wire [3:0] t1_2i = t1_2 ? 4'd4 : 4'd5;
  wire t1_3 = updated[96 +: 16] <= updated[112 +: 16];
  wire [15:0] t1_3v = t1_3 ? updated[96 +: 16] : updated[112 +: 16];
  wire [3:0] t1_3i = t1_3 ? 4'd6 : 4'd7;
  wire t1_4 = updated[128 +: 16] <= updated[144 +: 16];
  wire [15:0] t1_4v = t1_4 ? updated[128 +: 16] : updated[144 +: 16];
  wire [3:0] t1_4i = t1_4 ? 4'd8 : 4'd9;
  wire t1_5 = updated[160 +: 16] <= updated[176 +: 16];
  wire [15:0] t1_5v = t1_5 ? updated[160 +: 16] : updated[176 +: 16];
  wire [3:0] t1_5i = t1_5 ? 4'd10 : 4'd11;
  wire t1_6 = updated[192 +: 16] <= updated[208 +: 16];
  wire [15:0] t1_6v = t1_6 ? updated[192 +: 16] : updated[208 +: 16];
  wire [3:0] t1_6i = t1_6 ? 4'd12 : 4'd13;
  wire t1_7 = updated[224 +: 16] <= updated[240 +: 16];
  wire [15:0] t1_7v = t1_7 ? updated[224 +: 16] : updated[240 +: 16];
  wire [3:0] t1_7i = t1_7 ? 4'd14 : 4'd15;
  wire t2_0 = t1_0v <= t1_1v;
  wire [15:0] t2_0v = t2_0 ? t1_0v : t1_1v;
  wire [3:0] t2_0i = t2_0 ? t1_0i : t1_1i;
  wire t2_1 = t1_2v <= t1_3v;
  wire [15:0] t2_1v = t2_1 ? t1_2v : t1_3v;
  wire [3:0] t2_1i = t2_1 ? t1_2i : t1_3i;
  wire t2_2 = t1_4v <= t1_5v;
  wire [15:0] t2_2v = t2_2 ? t1_4v : t1_5v;
  wire [3:0] t2_2i = t2_2 ? t1_4i : t1_5i;
  wire t2_3 = t1_6v <= t1_7v;
  wire [15:0] t2_3v = t2_3 ? t1_6v : t1_7v;
  wire [3:0] t2_3i = t2_3 ? t1_6i : t1_7i;
  wire t3_0 = t2_0v <= t2_1v;
  wire [15:0] t3_0v = t3_0 ? t2_0v : t2_1v;
  wire [3:0] t3_0i = t3_0 ? t2_0i : t2_1i;
  wire t3_1 = t2_2v <= t2_3v;
  wire [15:0] t3_1v = t3_1 ? t2_2v : t2_3v;
  wire [3:0] t3_1i = t3_1 ? t2_2i : t2_3i;
  wire t4_0 = t3_0v <= t3_1v;
  wire [15:0] t4_0v = t4_0 ? t3_0v : t3_1v;
  wire [3:0] t4_0i = t4_0 ? t3_0i : t3_1i;
  assign winner = t4_0i;
  wire [15:0] ok;
  wire [3:0] rem = 4'd11 - pos;
  reg [4:0] h0; always @* begin case (winner) 4'd0: h0 = 5'd0; 4'd1: h0 = 5'd8; 4'd2: h0 = 5'd9; 4'd3: h0 = 5'd10; 4'd4: h0 = 5'd10; 4'd5: h0 = 5'd10; 4'd6: h0 = 5'd9; 4'd7: h0 = 5'd8; 4'd8: h0 = 5'd8; 4'd9: h0 = 5'd6; 4'd10: h0 = 5'd7; 4'd11: h0 = 5'd10; 4'd12: h0 = 5'd10; 4'd13: h0 = 5'd10; 4'd14: h0 = 5'd7; 4'd15: h0 = 5'd6; default: h0 = 0; endcase end
  wire [4:0] bias0 = h0 - (winner > 4'd0);
  wire [4:0] need0 = h0 - (bias0 >> rem);
  assign ok[0] = (updated[0 +: 16] - t4_0v) >= need0;
  reg [4:0] h1; always @* begin case (winner) 4'd0: h1 = 5'd8; 4'd1: h1 = 5'd0; 4'd2: h1 = 5'd8; 4'd3: h1 = 5'd9; 4'd4: h1 = 5'd10; 4'd5: h1 = 5'd10; 4'd6: h1 = 5'd10; 4'd7: h1 = 5'd9; 4'd8: h1 = 5'd6; 4'd9: h1 = 5'd8; 4'd10: h1 = 5'd6; 4'd11: h1 = 5'd7; 4'd12: h1 = 5'd10; 4'd13: h1 = 5'd10; 4'd14: h1 = 5'd10; 4'd15: h1 = 5'd7; default: h1 = 0; endcase end
  wire [4:0] bias1 = h1 - (winner > 4'd1);
  wire [4:0] need1 = h1 - (bias1 >> rem);
  assign ok[1] = (updated[16 +: 16] - t4_0v) >= need1;
  reg [4:0] h2; always @* begin case (winner) 4'd0: h2 = 5'd9; 4'd1: h2 = 5'd8; 4'd2: h2 = 5'd0; 4'd3: h2 = 5'd8; 4'd4: h2 = 5'd9; 4'd5: h2 = 5'd10; 4'd6: h2 = 5'd10; 4'd7: h2 = 5'd10; 4'd8: h2 = 5'd7; 4'd9: h2 = 5'd6; 4'd10: h2 = 5'd8; 4'd11: h2 = 5'd6; 4'd12: h2 = 5'd7; 4'd13: h2 = 5'd10; 4'd14: h2 = 5'd10; 4'd15: h2 = 5'd10; default: h2 = 0; endcase end
  wire [4:0] bias2 = h2 - (winner > 4'd2);
  wire [4:0] need2 = h2 - (bias2 >> rem);
  assign ok[2] = (updated[32 +: 16] - t4_0v) >= need2;
  reg [4:0] h3; always @* begin case (winner) 4'd0: h3 = 5'd10; 4'd1: h3 = 5'd9; 4'd2: h3 = 5'd8; 4'd3: h3 = 5'd0; 4'd4: h3 = 5'd8; 4'd5: h3 = 5'd9; 4'd6: h3 = 5'd10; 4'd7: h3 = 5'd10; 4'd8: h3 = 5'd10; 4'd9: h3 = 5'd7; 4'd10: h3 = 5'd6; 4'd11: h3 = 5'd8; 4'd12: h3 = 5'd6; 4'd13: h3 = 5'd7; 4'd14: h3 = 5'd10; 4'd15: h3 = 5'd10; default: h3 = 0; endcase end
  wire [4:0] bias3 = h3 - (winner > 4'd3);
  wire [4:0] need3 = h3 - (bias3 >> rem);
  assign ok[3] = (updated[48 +: 16] - t4_0v) >= need3;
  reg [4:0] h4; always @* begin case (winner) 4'd0: h4 = 5'd10; 4'd1: h4 = 5'd10; 4'd2: h4 = 5'd9; 4'd3: h4 = 5'd8; 4'd4: h4 = 5'd0; 4'd5: h4 = 5'd8; 4'd6: h4 = 5'd9; 4'd7: h4 = 5'd10; 4'd8: h4 = 5'd10; 4'd9: h4 = 5'd10; 4'd10: h4 = 5'd7; 4'd11: h4 = 5'd6; 4'd12: h4 = 5'd8; 4'd13: h4 = 5'd6; 4'd14: h4 = 5'd7; 4'd15: h4 = 5'd10; default: h4 = 0; endcase end
  wire [4:0] bias4 = h4 - (winner > 4'd4);
  wire [4:0] need4 = h4 - (bias4 >> rem);
  assign ok[4] = (updated[64 +: 16] - t4_0v) >= need4;
  reg [4:0] h5; always @* begin case (winner) 4'd0: h5 = 5'd10; 4'd1: h5 = 5'd10; 4'd2: h5 = 5'd10; 4'd3: h5 = 5'd9; 4'd4: h5 = 5'd8; 4'd5: h5 = 5'd0; 4'd6: h5 = 5'd8; 4'd7: h5 = 5'd9; 4'd8: h5 = 5'd10; 4'd9: h5 = 5'd10; 4'd10: h5 = 5'd10; 4'd11: h5 = 5'd7; 4'd12: h5 = 5'd6; 4'd13: h5 = 5'd8; 4'd14: h5 = 5'd6; 4'd15: h5 = 5'd7; default: h5 = 0; endcase end
  wire [4:0] bias5 = h5 - (winner > 4'd5);
  wire [4:0] need5 = h5 - (bias5 >> rem);
  assign ok[5] = (updated[80 +: 16] - t4_0v) >= need5;
  reg [4:0] h6; always @* begin case (winner) 4'd0: h6 = 5'd9; 4'd1: h6 = 5'd10; 4'd2: h6 = 5'd10; 4'd3: h6 = 5'd10; 4'd4: h6 = 5'd9; 4'd5: h6 = 5'd8; 4'd6: h6 = 5'd0; 4'd7: h6 = 5'd8; 4'd8: h6 = 5'd7; 4'd9: h6 = 5'd10; 4'd10: h6 = 5'd10; 4'd11: h6 = 5'd10; 4'd12: h6 = 5'd7; 4'd13: h6 = 5'd6; 4'd14: h6 = 5'd8; 4'd15: h6 = 5'd6; default: h6 = 0; endcase end
  wire [4:0] bias6 = h6 - (winner > 4'd6);
  wire [4:0] need6 = h6 - (bias6 >> rem);
  assign ok[6] = (updated[96 +: 16] - t4_0v) >= need6;
  reg [4:0] h7; always @* begin case (winner) 4'd0: h7 = 5'd8; 4'd1: h7 = 5'd9; 4'd2: h7 = 5'd10; 4'd3: h7 = 5'd10; 4'd4: h7 = 5'd10; 4'd5: h7 = 5'd9; 4'd6: h7 = 5'd8; 4'd7: h7 = 5'd0; 4'd8: h7 = 5'd6; 4'd9: h7 = 5'd7; 4'd10: h7 = 5'd10; 4'd11: h7 = 5'd10; 4'd12: h7 = 5'd10; 4'd13: h7 = 5'd7; 4'd14: h7 = 5'd6; 4'd15: h7 = 5'd8; default: h7 = 0; endcase end
  wire [4:0] bias7 = h7 - (winner > 4'd7);
  wire [4:0] need7 = h7 - (bias7 >> rem);
  assign ok[7] = (updated[112 +: 16] - t4_0v) >= need7;
  reg [4:0] h8; always @* begin case (winner) 4'd0: h8 = 5'd8; 4'd1: h8 = 5'd6; 4'd2: h8 = 5'd7; 4'd3: h8 = 5'd10; 4'd4: h8 = 5'd10; 4'd5: h8 = 5'd10; 4'd6: h8 = 5'd7; 4'd7: h8 = 5'd6; 4'd8: h8 = 5'd0; 4'd9: h8 = 5'd8; 4'd10: h8 = 5'd9; 4'd11: h8 = 5'd10; 4'd12: h8 = 5'd10; 4'd13: h8 = 5'd10; 4'd14: h8 = 5'd9; 4'd15: h8 = 5'd8; default: h8 = 0; endcase end
  wire [4:0] bias8 = h8 - (winner > 4'd8);
  wire [4:0] need8 = h8 - (bias8 >> rem);
  assign ok[8] = (updated[128 +: 16] - t4_0v) >= need8;
  reg [4:0] h9; always @* begin case (winner) 4'd0: h9 = 5'd6; 4'd1: h9 = 5'd8; 4'd2: h9 = 5'd6; 4'd3: h9 = 5'd7; 4'd4: h9 = 5'd10; 4'd5: h9 = 5'd10; 4'd6: h9 = 5'd10; 4'd7: h9 = 5'd7; 4'd8: h9 = 5'd8; 4'd9: h9 = 5'd0; 4'd10: h9 = 5'd8; 4'd11: h9 = 5'd9; 4'd12: h9 = 5'd10; 4'd13: h9 = 5'd10; 4'd14: h9 = 5'd10; 4'd15: h9 = 5'd9; default: h9 = 0; endcase end
  wire [4:0] bias9 = h9 - (winner > 4'd9);
  wire [4:0] need9 = h9 - (bias9 >> rem);
  assign ok[9] = (updated[144 +: 16] - t4_0v) >= need9;
  reg [4:0] h10; always @* begin case (winner) 4'd0: h10 = 5'd7; 4'd1: h10 = 5'd6; 4'd2: h10 = 5'd8; 4'd3: h10 = 5'd6; 4'd4: h10 = 5'd7; 4'd5: h10 = 5'd10; 4'd6: h10 = 5'd10; 4'd7: h10 = 5'd10; 4'd8: h10 = 5'd9; 4'd9: h10 = 5'd8; 4'd10: h10 = 5'd0; 4'd11: h10 = 5'd8; 4'd12: h10 = 5'd9; 4'd13: h10 = 5'd10; 4'd14: h10 = 5'd10; 4'd15: h10 = 5'd10; default: h10 = 0; endcase end
  wire [4:0] bias10 = h10 - (winner > 4'd10);
  wire [4:0] need10 = h10 - (bias10 >> rem);
  assign ok[10] = (updated[160 +: 16] - t4_0v) >= need10;
  reg [4:0] h11; always @* begin case (winner) 4'd0: h11 = 5'd10; 4'd1: h11 = 5'd7; 4'd2: h11 = 5'd6; 4'd3: h11 = 5'd8; 4'd4: h11 = 5'd6; 4'd5: h11 = 5'd7; 4'd6: h11 = 5'd10; 4'd7: h11 = 5'd10; 4'd8: h11 = 5'd10; 4'd9: h11 = 5'd9; 4'd10: h11 = 5'd8; 4'd11: h11 = 5'd0; 4'd12: h11 = 5'd8; 4'd13: h11 = 5'd9; 4'd14: h11 = 5'd10; 4'd15: h11 = 5'd10; default: h11 = 0; endcase end
  wire [4:0] bias11 = h11 - (winner > 4'd11);
  wire [4:0] need11 = h11 - (bias11 >> rem);
  assign ok[11] = (updated[176 +: 16] - t4_0v) >= need11;
  reg [4:0] h12; always @* begin case (winner) 4'd0: h12 = 5'd10; 4'd1: h12 = 5'd10; 4'd2: h12 = 5'd7; 4'd3: h12 = 5'd6; 4'd4: h12 = 5'd8; 4'd5: h12 = 5'd6; 4'd6: h12 = 5'd7; 4'd7: h12 = 5'd10; 4'd8: h12 = 5'd10; 4'd9: h12 = 5'd10; 4'd10: h12 = 5'd9; 4'd11: h12 = 5'd8; 4'd12: h12 = 5'd0; 4'd13: h12 = 5'd8; 4'd14: h12 = 5'd9; 4'd15: h12 = 5'd10; default: h12 = 0; endcase end
  wire [4:0] bias12 = h12 - (winner > 4'd12);
  wire [4:0] need12 = h12 - (bias12 >> rem);
  assign ok[12] = (updated[192 +: 16] - t4_0v) >= need12;
  reg [4:0] h13; always @* begin case (winner) 4'd0: h13 = 5'd10; 4'd1: h13 = 5'd10; 4'd2: h13 = 5'd10; 4'd3: h13 = 5'd7; 4'd4: h13 = 5'd6; 4'd5: h13 = 5'd8; 4'd6: h13 = 5'd6; 4'd7: h13 = 5'd7; 4'd8: h13 = 5'd10; 4'd9: h13 = 5'd10; 4'd10: h13 = 5'd10; 4'd11: h13 = 5'd9; 4'd12: h13 = 5'd8; 4'd13: h13 = 5'd0; 4'd14: h13 = 5'd8; 4'd15: h13 = 5'd9; default: h13 = 0; endcase end
  wire [4:0] bias13 = h13 - (winner > 4'd13);
  wire [4:0] need13 = h13 - (bias13 >> rem);
  assign ok[13] = (updated[208 +: 16] - t4_0v) >= need13;
  reg [4:0] h14; always @* begin case (winner) 4'd0: h14 = 5'd7; 4'd1: h14 = 5'd10; 4'd2: h14 = 5'd10; 4'd3: h14 = 5'd10; 4'd4: h14 = 5'd7; 4'd5: h14 = 5'd6; 4'd6: h14 = 5'd8; 4'd7: h14 = 5'd6; 4'd8: h14 = 5'd9; 4'd9: h14 = 5'd10; 4'd10: h14 = 5'd10; 4'd11: h14 = 5'd10; 4'd12: h14 = 5'd9; 4'd13: h14 = 5'd8; 4'd14: h14 = 5'd0; 4'd15: h14 = 5'd8; default: h14 = 0; endcase end
  wire [4:0] bias14 = h14 - (winner > 4'd14);
  wire [4:0] need14 = h14 - (bias14 >> rem);
  assign ok[14] = (updated[224 +: 16] - t4_0v) >= need14;
  reg [4:0] h15; always @* begin case (winner) 4'd0: h15 = 5'd6; 4'd1: h15 = 5'd7; 4'd2: h15 = 5'd10; 4'd3: h15 = 5'd10; 4'd4: h15 = 5'd10; 4'd5: h15 = 5'd7; 4'd6: h15 = 5'd6; 4'd7: h15 = 5'd8; 4'd8: h15 = 5'd8; 4'd9: h15 = 5'd9; 4'd10: h15 = 5'd10; 4'd11: h15 = 5'd10; 4'd12: h15 = 5'd10; 4'd13: h15 = 5'd9; 4'd14: h15 = 5'd8; 4'd15: h15 = 5'd0; default: h15 = 0; endcase end
  wire [4:0] bias15 = h15 - (winner > 4'd15);
  wire [4:0] need15 = h15 - (bias15 >> rem);
  assign ok[15] = (updated[240 +: 16] - t4_0v) >= need15;
  assign settled = &ok;
endmodule


module core(input clk, input rst, input valid, input [31:0] word,
    output ready, output [3:0] addr, output reg done, output reg [3:0] winner);
  reg [3:0] count;
  reg [255:0] sums;
  reg [15:0] match;
  wire [255:0] unused, next_sums;
  wire [79:0] costs;
  wire [15:0] perfect;
  wire [3:0] best;
  wire settled;
  wire first = count == 0;
  wire [3:0] pos = count - 1'b1;
  df_digit counts(word,first,costs,perfect);
  df_full compare(sums,costs,pos,unused,settled,best);
  assign next_sums[0 +: 16] = (sums[0 +: 16] << 1) + costs[0 +: 5];
  assign next_sums[16 +: 16] = (sums[16 +: 16] << 1) + costs[5 +: 5];
  assign next_sums[32 +: 16] = (sums[32 +: 16] << 1) + costs[10 +: 5];
  assign next_sums[48 +: 16] = (sums[48 +: 16] << 1) + costs[15 +: 5];
  assign next_sums[64 +: 16] = (sums[64 +: 16] << 1) + costs[20 +: 5];
  assign next_sums[80 +: 16] = (sums[80 +: 16] << 1) + costs[25 +: 5];
  assign next_sums[96 +: 16] = (sums[96 +: 16] << 1) + costs[30 +: 5];
  assign next_sums[112 +: 16] = (sums[112 +: 16] << 1) + costs[35 +: 5];
  assign next_sums[128 +: 16] = (sums[128 +: 16] << 1) + costs[40 +: 5];
  assign next_sums[144 +: 16] = (sums[144 +: 16] << 1) + costs[45 +: 5];
  assign next_sums[160 +: 16] = (sums[160 +: 16] << 1) + costs[50 +: 5];
  assign next_sums[176 +: 16] = (sums[176 +: 16] << 1) + costs[55 +: 5];
  assign next_sums[192 +: 16] = (sums[192 +: 16] << 1) + costs[60 +: 5];
  assign next_sums[208 +: 16] = (sums[208 +: 16] << 1) + costs[65 +: 5];
  assign next_sums[224 +: 16] = (sums[224 +: 16] << 1) + costs[70 +: 5];
  assign next_sums[240 +: 16] = (sums[240 +: 16] << 1) + costs[75 +: 5];
  wire retire = !first && (settled || (|match) || count == 12);
  assign addr = (count == 12) ? 0 : count[3:0];
  assign ready = !rst && !retire;
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= (|match) ? (match[0] ? 4'd0 : match[1] ? 4'd1 : match[2] ? 4'd2 : match[3] ? 4'd3 : match[4] ? 4'd4 : match[5] ? 4'd5 : match[6] ? 4'd6 : match[7] ? 4'd7 : match[8] ? 4'd8 : match[9] ? 4'd9 : match[10] ? 4'd10 : match[11] ? 4'd11 : match[12] ? 4'd12 : match[13] ? 4'd13 : match[14] ? 4'd14 : 4'd15) : best;
    if (rst || retire) begin
      count <= 0;
      sums <= 0;
      match <= 0;
    end else if (valid) begin
      count <= count + 1'b1;
      sums <= next_sums;
      match <= first ? perfect : 0;
    end
  end
endmodule
