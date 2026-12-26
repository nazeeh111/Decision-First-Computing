module core(input [0:0] clk,input [0:0] rst,input [0:0] step,input [0:0] looping,input [31:0] word,output [0:0] read,output [7:0] request,output [0:0] done,output [3:0] winner,output [5:0] tag);
assign read=$anyseq;
assign request=$anyseq;
assign done=$anyseq;
assign winner=$anyseq;
assign tag=$anyseq;
endmodule
module check(input clk, input rst, input wr, input [7:0] waddr, input [31:0] wdata,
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

  wire [7:0] watch=$anyseq;
  reg [7:0] prev;
  reg [31:0] expected_data, expected_word;
  always @(posedge clk) begin
    prev<=watch;
    expected_data<=(rst && wr && watch==waddr) ? wdata : ram[watch];
    expected_word<=read ? ram[request] : word;
  end
  always @* begin
    assert(ram[prev]==expected_data);
    assert(word==expected_word);
  end
endmodule
