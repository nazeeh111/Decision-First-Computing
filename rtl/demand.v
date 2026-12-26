// Synchronous plane store. Load while reset, then loop through 16 pages.
// 12 valid words per page. Demand version for adaptive cores. Issue only if the result is still open.
module resident #(parameter FIXED=0)(
    input clk, input rst, input wr, input [7:0] waddr, input [31:0] wdata,
    output done, output [3:0] winner);
  reg [31:0] ram [0:255];
  reg [31:0] word;
  reg [3:0] page, cursor;
  reg valid;
  wire ready;
  wire [3:0] addr;
  wire cancel = !FIXED && !ready;
  wire [3:0] nextpage = page + 1'b1;
  wire [7:0] request = cancel ? {nextpage, 4'b0} : {page,cursor};
  wire read = !rst && (cancel || (cursor<12 && !valid));
  always @(posedge clk) begin
    if (rst && wr) ram[waddr] <= wdata;
    if (read) word <= ram[request];
    valid <= read;
    if (rst) begin
      page <= 0;
      cursor <= 0;
    end else if (cancel) begin
      page <= nextpage;
      cursor <= 1;
    end else if (FIXED && cursor==11) begin
      page <= nextpage;
      cursor <= 0;
    end else if (read) begin
      cursor <= cursor+1'b1;
    end
  end
  core engine(clk,rst,valid,word,ready,addr,done,winner);
endmodule
