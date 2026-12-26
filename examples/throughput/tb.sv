module tb;
  parameter N=1;
  reg clk=0,rst,valid;
  reg [31:0] word;
  wire ready,done;
  wire [3:0] addr,winner;
  core uut(.clk(clk),.rst(rst),.valid(valid),.word(word),
    .ready(ready),.done(done),.addr(addr),.winner(winner));
  reg [43:0] words[0:N-1];
  reg er,ed;
  reg [3:0] ea,ew;
  integer i,answers;
  initial begin
    $readmemh("work/deep/rtl.mem",words);
    answers=0;
    for (i=0;i<N;i=i+1) begin
      {rst,valid,word,er,ea,ed,ew}=words[i];
      #5;
      if (ready !== er || (ready && addr !== ea)) $fatal(1,"request at cycle %d",i);
      clk=1; #5;
      if (done !== ed || (done && winner !== ew)) $fatal(1,"response at cycle %d",i);
      answers=answers+done;
      clk=0; #5;
    end
    $display("VERIFIED %0d %0d",answers,N);
    $finish;
  end
endmodule
