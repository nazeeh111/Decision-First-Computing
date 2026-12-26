module tb;
  reg clk=0,rst=1,valid=0; reg [5:0] word;
  wire ready,done; wire [1:0] addr,winner;
  core dut(clk,rst,valid,word,ready,addr,done,winner);
  reg [3:0] ref_word[0:262143];
  integer i,n,t;
  initial begin
    $readmemh("work/minimal/answers.hex",ref_word);
    #1; clk=1; #1; clk=0; rst=0; valid=1;
    for(i=0;i<262144;i=i+1) begin
      n=ref_word[i][3:2];
      for(t=0;t<n;t=t+1) begin
        word=i>>(12-6*t); #1;
        if(ready!==1 || addr!==t) $fatal(1,"bad address %d",i);
        clk=1; #1; clk=0;
        if(done!==0) $fatal(1,"unexpected response %d",i);
      end
      #1;
      if(ready!==0) $fatal(1,"extra read %d",i);
      clk=1; #1; clk=0;
      if(done!==1 || winner!==ref_word[i][1:0]) $fatal(1,"bad answer %d",i);
    end
    $display("VERIFIED %d",i); $finish;
  end
endmodule
