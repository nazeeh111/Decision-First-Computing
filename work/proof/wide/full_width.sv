module df_compare(input [255:0] totals, input [63:0] minima, output [63:0] gaps,output [15:0] observed);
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
assign observed=lowest;
endmodule

module check(input [255:0] x,input [63:0] mins);
  wire [63:0] gaps;
  wire [3:0] seen;
  wire [15:0] lowest;
  df_compare c(x,mins,gaps,lowest);
  genvar i,j;
  generate for (i=0;i<4;i=i+1) begin
    assign seen[i]=(lowest==mins[16*i+:16]);
    always @* assert(lowest<=mins[16*i+:16]);
  end
  for (j=0;j<16;j=j+1) begin
    wire [15:0] v=x[16*j+:16];
    always @* if (lowest<=v) begin
      if (v-lowest<10) assert(gaps[4*j+:4]==v-lowest);
      else assert(gaps[4*j+:4]==15);
    end
  end endgenerate
  always @* assert(|seen);
endmodule
