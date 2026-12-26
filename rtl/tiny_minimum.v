// Exact decision states for the 4 x 6 x 3 bank. Run from the project root.
module df_rom(input [11:0] address, output [5:0] value);
  (* rom_style = "block" *) reg [5:0] table_data [0:4095];
  initial $readmemh("rtl/tiny_minimum.hex",table_data);
  assign value=table_data[address];
endmodule

module core(input clk, input rst, input valid, input [5:0] word,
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
endmodule
