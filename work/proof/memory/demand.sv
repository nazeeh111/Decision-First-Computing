
module core(input clk, rst, valid, input [31:0] word, output ready,
            output [3:0] addr, output done, output [3:0] winner);
  assign ready=$anyseq;
  assign addr=$anyseq;
  assign done=$anyseq;
  assign winner=$anyseq;
endmodule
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
  localparam DEMAND=1;

  reg [3:0] p, a;
  reg [7:0] tag;
  wire fire=!rst && ready && valid;
  wire [3:0] following=p+4'd1;
  wire [3:0] successor=a+4'd1;
  wire allowed=FIXED ? ready : ((a!=0 || ready) && (a!=12 || !ready));
  wire correct_tag=!valid || (tag=={p,a} && a<12);
  wire continuous=(a<12) && (valid ?
    (cursor==(a==11 ? 0 : successor) && page==(a==11 ? following : p)) :
    (a==0 && cursor==0 && page==p));
  wire variable=(a<=12 && page==p &&
    (valid ? cursor==successor : (cursor==a && (DEMAND || a==0 || a==12))));
  wire invariant=correct_tag && (FIXED ? continuous : variable);
  reg obligated;
  always @(posedge clk) begin
    obligated<=rst || (allowed && invariant);
    if(read) tag<=request;
    if (rst) begin p<=0; a<=0; end
    else if ((!FIXED && !ready) || (FIXED && fire && a==11)) begin
      p<=following; a<=0;
    end else if(fire) a<=successor;
  end
  always @* begin
    if(obligated) assert(invariant);
    if(rst) assert(!read);
    if(!rst && allowed && invariant) begin
      if(fire) assert(tag=={p,a} && a<12);
      if(!ready) assert(read && request=={following,4'b0});
      else if(!valid) assert(read && request=={p,a});
      else if(DEMAND) assert(!read);
      else if(a<11) assert(read && request=={p,successor});
      else if(FIXED) assert(read && request=={following,4'b0});
      else assert(!read);
    end
  end
  // An arbitrary watched location must have exactly the specified state.
  // With a simultaneous read impossible on write, the bus must present
  // the word at the preceding edge's address, or retain its old value.
  wire [7:0] watch=$anyseq;
  reg [7:0] prev_watch;
  reg [31:0] expected, expected_bus;
  reg prior_read;
  always @(posedge clk) begin
    prev_watch<=watch;
    expected<=(rst && wr && waddr==watch) ? wdata : ram[watch];
    expected_bus<=read ? ram[request] : word;
    prior_read<=read;
  end
  always @* begin
    assert(ram[prev_watch]==expected);
    assert(word==expected_bus);
    assert(valid==prior_read);
  end
endmodule
