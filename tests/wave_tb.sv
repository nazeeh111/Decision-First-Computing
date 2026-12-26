// One specific equal-noise benchmark input, followed by the all-zero tie.
// No unread word is put on the bus for the first query.
`timescale 1ns/1ps
module wave_tb;
  reg clk=0, rst=1, valid=0;
  reg [31:0] word=0;
  wire ready,done;
  wire [3:0] addr,winner;
  core dut(clk,rst,valid,word,ready,addr,done,winner);
  // 31.25 ns per cycle. Functional simulation, no FPGA delays.
  always #15.625 clk = !clk;
  integer i,fd;
  task step;
    input [3:0] plane;
    input [31:0] data;
    input [5:0] base;
    begin
      valid=1; word=data;
      #1;
      if (!ready || addr!==plane-1) $fatal(1,"address");
      @(negedge clk);
      if(dut.unused!==base || done!==0) $fatal(1,"bad cut");
      $fwrite(fd,"%0d,%08x,%0d",plane,data,dut.unused);
      for(i=0;i<16;i=i+1) $fwrite(fd,",%0d",dut.state[i*4+:4]);
      $fdisplay(fd,"");
    end
  endtask
  initial begin
    $dumpfile("results/decision.vcd");
    $dumpvars(1,wave_tb);
    $dumpvars(1,dut);
    fd=$fopen("results/worked.csv","w");
    $fwrite(fd,"plane,word_hex,base");
    for(i=0;i<16;i=i+1) $fwrite(fd,",row_%0d",i);
    $fdisplay(fd,"");
    @(negedge clk); rst=0;
    step(1,32'h55c568bb,0);
    step(2,32'h7dd6e400,12);
    step(3,32'hf8ebb27d,8);
    $fclose(fd);
    valid=0;
    if (ready!==0) $fatal(1,"expected stop");
    @(negedge clk);
    if (done!==1 || winner!==3) $fatal(1,"noisy result");
    valid=1;word=0;
    for (i=0;i<12;i=i+1) begin
      if(ready!==1 || addr!==i) $fatal(1,"tie read");
      @(negedge clk);
      if(done!==0) $fatal(1,"premature");
    end
    if(ready!==0) $fatal(1,"expected last");
    valid=0;
    @(negedge clk);
    if(done!==1 || winner!==0) $fatal(1,"tie priority");
    $display("PASS 3 words => symbol 3, 12 words => tied symbol 0");
    $finish;
  end
endmodule
