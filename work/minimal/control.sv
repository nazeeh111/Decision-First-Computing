module df_rom(input [11:0] address, output [5:0] value);
  assign value=$anyseq;
endmodule
module check(input clk, input rst, input valid, input [5:0] word,
    output ready, output [1:0] addr, output reg done, output reg [1:0] winner);
  reg fresh;
  reg [5:0] token;
  wire [5:0] state=fresh ? 0 : token;
  wire terminal=(&state[5:2]);
  wire [5:0] successor;
  wire [11:0] request={state,word};
  df_rom lookup(request,successor);
  assign ready=!rst && !terminal;
  assign addr=(state==0 || terminal) ? 0 : (state<=33 ? 1 : 2);
  always @(posedge clk) begin
    done<=!rst && terminal;
    if(terminal) winner<=state[1:0];
    if(rst || terminal) fresh<=1;
    else if(valid) fresh<=0;
    if(ready && valid) token<=successor;
  end

  reg old_done;
  reg [1:0] old_idx;
  reg [5:0] expected;
  always @(posedge clk) begin
    old_done<=!rst && state>=60;
    old_idx<=state[1:0];
    expected<=(rst || state>=60) ? 0 : valid ? successor : state;
  end
  always @* begin
    assert(request=={state,word});
    assert(ready==(!rst && state<60));
    if(state<58) assert(addr==(state==0 ? 0 : state<34 ? 1 : 2));
    assert(done==old_done);
    if(done) assert(winner==old_idx);
    assert(state==expected);
  end
endmodule
