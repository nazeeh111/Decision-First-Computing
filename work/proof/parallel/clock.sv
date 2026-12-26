module df_counts(input [31:0] word,input [0:0] first,output [79:0] costs,output [15:0] perfect);
assign costs=$anyseq;
assign perfect=$anyseq;
endmodule
module df_offset(input [95:0] raw,input [15:0] live,input [2:0] bucket,input [79:0] costs,output [95:0] result);
assign result=$anyseq;
endmodule
module df_parallel(input [95:0] raw,output [15:0] live,output [2:0] bucket,output [0:0] alone);
assign live=$anyseq;
assign bucket=$anyseq;
assign alone=$anyseq;
endmodule
module df_winner(input [95:0] raw,input [2:0] bucket,output [3:0] best);
assign best=$anyseq;
endmodule
module check(input clk, input rst, input valid, input [31:0] word,
    output ready, output [3:0] addr, output reg done, output reg [3:0] winner);
  reg [3:0] count;
  reg [95:0] raw;
  reg matched;
  wire [79:0] costs;
  wire [15:0] perfect, live;
  wire [2:0] bucket;
  wire alone;
  wire [95:0] result;
  wire [3:0] best;
  wire first = count == 0;
  df_counts counts(word,first,costs,perfect);
  df_parallel witnesses(raw,live,bucket,alone);
  df_offset advance(raw,live,bucket,costs,result);
  df_winner resolve(raw,bucket,best);
  wire retire = !first && (alone || matched || count == 12);
  assign addr = (count == 12) ? 0 : count;
  assign ready = !rst && !retire;
  always @(posedge clk) begin
    done <= !rst && retire;
    if (retire) winner <= best;
    if (rst || retire) begin
      count <= 0;
      raw <= 0;
      matched <= 0;
    end else if (valid) begin
      count <= count + 1'b1;
      raw <= result;
      matched <= first && |perfect;
    end
  end

  wire finish = (count!=0) && (count==12 || matched || alone);
  reg r,old_finish,good;
  reg [3:0] cnt,index;
  reg [95:0] z;
  always @(posedge clk) begin
    r<=rst;
    old_finish<=finish;
    index<=best;
    z<=valid ? result : raw;
    good<=valid ? (count==0 && perfect!=0) : matched;
    cnt<=count+valid;
  end
  always @* begin
    assert(first==(count==0));
    assert(ready==(!finish && !rst));
    if(count<=12) assert(addr==(count==12 ? 0 : count));
    assert(done==(!r && old_finish));
    if(done) assert(winner==index);
    if(r || old_finish) assert(count==0 && !matched && raw==0);
    else assert(count==cnt && matched==good && raw==z);
  end
endmodule
