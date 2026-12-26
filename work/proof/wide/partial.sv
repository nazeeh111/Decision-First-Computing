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

module check(input [255:0] x,input [79:0] digit);
  wire [255:0] y;
  wire [63:0] mins;
  wire [15:0] seen;
  df_acc a(x,digit,y);
  df_local l(x,mins);
  genvar i,j;
  generate for (i=0;i<16;i=i+1) begin
    wire [15:0] v=x[16*i+:16];
    wire [4:0] d=digit[5*i+:5];
    wire [15:0] current=mins[16*(i/4)+:16];
    assign seen[i]=(v==current);
    always @* begin
      if (v<=32752 && d<=16) assert(y[16*i+:16]==v*2+d);
      assert(current<=v);
    end
  end
  for (j=0;j<4;j=j+1) begin
    always @* assert(|seen[j*4+:4]);
  end endgenerate
endmodule
