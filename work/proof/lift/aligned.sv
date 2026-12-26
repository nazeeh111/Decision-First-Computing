// Retimed 16 x 32 x 12. Registered raw costs, Q=4.
module df_digit(input [31:0] word, input first,
    output [79:0] costs, output [15:0] perfect);
  wire [31:0] bits = first ? word : ~word;
  assign costs[0 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[1]}) + ({{4{1'b0}}, bits[3]} + {{4{1'b0}}, bits[4]})) + (({{4{1'b0}}, bits[7]} + {{4{1'b0}}, bits[8]}) + ({{4{1'b0}}, bits[9]} + {{4{1'b0}}, bits[14]}))) + ((({{4{1'b0}}, bits[15]} + {{4{1'b0}}, bits[17]}) + ({{4{1'b0}}, bits[19]} + {{4{1'b0}}, bits[22]})) + (({{4{1'b0}}, bits[26]} + {{4{1'b0}}, bits[28]}) + ({{4{1'b0}}, bits[29]} + {{4{1'b0}}, bits[30]}))));
  assign perfect[0] = ((bits & 32'd4294967295) == 32'd2343910500);
  assign costs[5 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[1]}) + ({{4{1'b0}}, bits[2]} + {{4{1'b0}}, bits[4]})) + (({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[7]}) + ({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[11]}))) + ((({{4{1'b0}}, bits[12]} + {{4{1'b0}}, bits[13]}) + ({{4{1'b0}}, bits[18]} + {{4{1'b0}}, bits[19]})) + (({{4{1'b0}}, bits[21]} + {{4{1'b0}}, bits[23]}) + ({{4{1'b0}}, bits[26]} + {{4{1'b0}}, bits[30]}))));
  assign perfect[1] = ((bits & 32'd4294967295) == 32'd3142829640);
  assign costs[10 +: 5] = (((({{4{1'b0}}, bits[2]} + {{4{1'b0}}, bits[4]}) + ({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[6]})) + (({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[9]}) + ({{4{1'b0}}, bits[11]} + {{4{1'b0}}, bits[12]}))) + ((({{4{1'b0}}, bits[15]} + {{4{1'b0}}, bits[16]}) + ({{4{1'b0}}, bits[17]} + {{4{1'b0}}, bits[22]})) + (({{4{1'b0}}, bits[23]} + {{4{1'b0}}, bits[25]}) + ({{4{1'b0}}, bits[27]} + {{4{1'b0}}, bits[30]}))));
  assign perfect[2] = ((bits & 32'd4294967295) == 32'd3040633995);
  assign costs[15 +: 5] = (((({{4{1'b0}}, bits[2]} + {{4{1'b0}}, bits[6]}) + ({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[9]})) + (({{4{1'b0}}, bits[10]} + {{4{1'b0}}, bits[12]}) + ({{4{1'b0}}, bits[13]} + {{4{1'b0}}, bits[15]}))) + ((({{4{1'b0}}, bits[16]} + {{4{1'b0}}, bits[19]}) + ({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[21]})) + (({{4{1'b0}}, bits[26]} + {{4{1'b0}}, bits[27]}) + ({{4{1'b0}}, bits[29]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[3] = ((bits & 32'd4294967295) == 32'd1405503675);
  assign costs[20 +: 5] = (((({{4{1'b0}}, bits[1]} + {{4{1'b0}}, bits[3]}) + ({{4{1'b0}}, bits[6]} + {{4{1'b0}}, bits[10]})) + (({{4{1'b0}}, bits[12]} + {{4{1'b0}}, bits[13]}) + ({{4{1'b0}}, bits[14]} + {{4{1'b0}}, bits[16]}))) + ((({{4{1'b0}}, bits[17]} + {{4{1'b0}}, bits[19]}) + ({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[23]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[25]}) + ({{4{1'b0}}, bits[30]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[4] = ((bits & 32'd4294967295) == 32'd1013222325);
  assign costs[25 +: 5] = (((({{4{1'b0}}, bits[2]} + {{4{1'b0}}, bits[3]}) + ({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[7]})) + (({{4{1'b0}}, bits[10]} + {{4{1'b0}}, bits[14]}) + ({{4{1'b0}}, bits[16]} + {{4{1'b0}}, bits[17]}))) + ((({{4{1'b0}}, bits[18]} + {{4{1'b0}}, bits[20]}) + ({{4{1'b0}}, bits[21]} + {{4{1'b0}}, bits[23]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[27]}) + ({{4{1'b0}}, bits[28]} + {{4{1'b0}}, bits[29]}))));
  assign perfect[5] = ((bits & 32'd4294967295) == 32'd3326655315);
  assign costs[30 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[1]}) + ({{4{1'b0}}, bits[6]} + {{4{1'b0}}, bits[7]})) + (({{4{1'b0}}, bits[9]} + {{4{1'b0}}, bits[11]}) + ({{4{1'b0}}, bits[14]} + {{4{1'b0}}, bits[18]}))) + ((({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[21]}) + ({{4{1'b0}}, bits[22]} + {{4{1'b0}}, bits[24]})) + (({{4{1'b0}}, bits[25]} + {{4{1'b0}}, bits[27]}) + ({{4{1'b0}}, bits[28]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[6] = ((bits & 32'd4294967295) == 32'd1686877500);
  assign costs[35 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[3]}) + ({{4{1'b0}}, bits[4]} + {{4{1'b0}}, bits[5]})) + (({{4{1'b0}}, bits[10]} + {{4{1'b0}}, bits[11]}) + ({{4{1'b0}}, bits[13]} + {{4{1'b0}}, bits[15]}))) + ((({{4{1'b0}}, bits[18]} + {{4{1'b0}}, bits[22]}) + ({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[25]})) + (({{4{1'b0}}, bits[26]} + {{4{1'b0}}, bits[28]}) + ({{4{1'b0}}, bits[29]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[7] = ((bits & 32'd4294967295) == 32'd1220236230);
  assign costs[40 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[4]}) + ({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[8]})) + (({{4{1'b0}}, bits[11]} + {{4{1'b0}}, bits[13]}) + ({{4{1'b0}}, bits[14]} + {{4{1'b0}}, bits[21]}))) + ((({{4{1'b0}}, bits[22]} + {{4{1'b0}}, bits[23]}) + ({{4{1'b0}}, bits[25]} + {{4{1'b0}}, bits[26]})) + (({{4{1'b0}}, bits[27]} + {{4{1'b0}}, bits[28]}) + ({{4{1'b0}}, bits[30]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[8] = ((bits & 32'd4294967295) == 32'd555718350);
  assign costs[45 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[2]}) + ({{4{1'b0}}, bits[3]} + {{4{1'b0}}, bits[4]})) + (({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[9]}) + ({{4{1'b0}}, bits[12]} + {{4{1'b0}}, bits[15]}))) + ((({{4{1'b0}}, bits[17]} + {{4{1'b0}}, bits[18]}) + ({{4{1'b0}}, bits[25]} + {{4{1'b0}}, bits[26]})) + (({{4{1'b0}}, bits[27]} + {{4{1'b0}}, bits[29]}) + ({{4{1'b0}}, bits[30]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[9] = ((bits & 32'd4294967295) == 32'd301559010);
  assign costs[50 +: 5] = (((({{4{1'b0}}, bits[1]} + {{4{1'b0}}, bits[2]}) + ({{4{1'b0}}, bits[3]} + {{4{1'b0}}, bits[4]})) + (({{4{1'b0}}, bits[6]} + {{4{1'b0}}, bits[7]}) + ({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[12]}))) + ((({{4{1'b0}}, bits[13]} + {{4{1'b0}}, bits[16]}) + ({{4{1'b0}}, bits[19]} + {{4{1'b0}}, bits[21]})) + (({{4{1'b0}}, bits[22]} + {{4{1'b0}}, bits[29]}) + ({{4{1'b0}}, bits[30]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[10] = ((bits & 32'd4294967295) == 32'd529976865);
  assign costs[55 +: 5] = (((({{4{1'b0}}, bits[1]} + {{4{1'b0}}, bits[2]}) + ({{4{1'b0}}, bits[3]} + {{4{1'b0}}, bits[5]})) + (({{4{1'b0}}, bits[6]} + {{4{1'b0}}, bits[7]}) + ({{4{1'b0}}, bits[8]} + {{4{1'b0}}, bits[10]}))) + ((({{4{1'b0}}, bits[11]} + {{4{1'b0}}, bits[12]}) + ({{4{1'b0}}, bits[16]} + {{4{1'b0}}, bits[17]})) + (({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[23]}) + ({{4{1'b0}}, bits[25]} + {{4{1'b0}}, bits[26]}))));
  assign perfect[11] = ((bits & 32'd4294967295) == 32'd4184662545);
  assign costs[60 +: 5] = (((({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[6]}) + ({{4{1'b0}}, bits[7]} + {{4{1'b0}}, bits[9]})) + (({{4{1'b0}}, bits[10]} + {{4{1'b0}}, bits[11]}) + ({{4{1'b0}}, bits[12]} + {{4{1'b0}}, bits[14]}))) + ((({{4{1'b0}}, bits[15]} + {{4{1'b0}}, bits[16]}) + ({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[21]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[27]}) + ({{4{1'b0}}, bits[29]} + {{4{1'b0}}, bits[30]}))));
  assign perfect[12] = ((bits & 32'd4294967295) == 32'd2530091295);
  assign costs[65 +: 5] = (((({{4{1'b0}}, bits[1]} + {{4{1'b0}}, bits[2]}) + ({{4{1'b0}}, bits[9]} + {{4{1'b0}}, bits[10]})) + (({{4{1'b0}}, bits[11]} + {{4{1'b0}}, bits[13]}) + ({{4{1'b0}}, bits[14]} + {{4{1'b0}}, bits[15]}))) + ((({{4{1'b0}}, bits[16]} + {{4{1'b0}}, bits[18]}) + ({{4{1'b0}}, bits[19]} + {{4{1'b0}}, bits[20]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[25]}) + ({{4{1'b0}}, bits[28]} + {{4{1'b0}}, bits[31]}))));
  assign perfect[13] = ((bits & 32'd4294967295) == 32'd1826755065);
  assign costs[70 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[3]}) + ({{4{1'b0}}, bits[5]} + {{4{1'b0}}, bits[6]})) + (({{4{1'b0}}, bits[13]} + {{4{1'b0}}, bits[14]}) + ({{4{1'b0}}, bits[15]} + {{4{1'b0}}, bits[17]}))) + ((({{4{1'b0}}, bits[18]} + {{4{1'b0}}, bits[19]}) + ({{4{1'b0}}, bits[20]} + {{4{1'b0}}, bits[22]})) + (({{4{1'b0}}, bits[23]} + {{4{1'b0}}, bits[24]}) + ({{4{1'b0}}, bits[28]} + {{4{1'b0}}, bits[29]}))));
  assign perfect[14] = ((bits & 32'd4294967295) == 32'd3458277270);
  assign costs[75 +: 5] = (((({{4{1'b0}}, bits[0]} + {{4{1'b0}}, bits[1]}) + ({{4{1'b0}}, bits[4]} + {{4{1'b0}}, bits[7]})) + (({{4{1'b0}}, bits[9]} + {{4{1'b0}}, bits[10]}) + ({{4{1'b0}}, bits[17]} + {{4{1'b0}}, bits[18]}))) + ((({{4{1'b0}}, bits[19]} + {{4{1'b0}}, bits[21]}) + ({{4{1'b0}}, bits[22]} + {{4{1'b0}}, bits[23]})) + (({{4{1'b0}}, bits[24]} + {{4{1'b0}}, bits[26]}) + ({{4{1'b0}}, bits[27]} + {{4{1'b0}}, bits[28]}))));
  assign perfect[15] = ((bits & 32'd4294967295) == 32'd3792828780);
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

module core(input clk, input rst, input valid, input [31:0] word,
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
endmodule
module original_digit(input [31:0] word, input first,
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

module check(input [31:0] word,input first);
  wire [79:0] costs,a,unused;
  wire [15:0] match,b,other;
  df_digit implementation(word,first,costs,match);
  original_digit reference(word,first,a,other);
  original_digit normalized(first ? word : ~word,1'b1,unused,b);
  always @* assert(costs==a && match==b);
endmodule
