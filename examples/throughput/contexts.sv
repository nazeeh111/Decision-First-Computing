module tb;
  parameter N=1;
  reg clk=0,rst,wr,step,looping;
  reg [7:0] waddr;
  reg [31:0] wdata;
  wire done;
  wire [3:0] winner;
  wire [5:0] tag;
  resident dut(clk,rst,wr,waddr,wdata,step,looping,done,winner,tag);
  reg [63:0] stimulus [0:N-1];
  reg [31:0] shadow [0:255];
  reg [31:0] held;
  reg read,due;
  reg [7:0] addr;
  reg [9:0] expected;
  integer i,n,s;
  string file;
  initial begin
    if (!$value$plusargs("INPUT=%s",file)) $fatal(1,"missing pattern");
    $readmemh(file,stimulus);
    n=0; s=0;
    for (i=0;i<N;i=i+1) begin
      {rst,wr,step,looping,waddr,wdata,read,addr,due,expected}=stimulus[i];
      #5;
      if (rst && wr) shadow[waddr]=wdata;
      held=dut.word;
      if (dut.read!==read || (read && dut.request!==addr))
        $fatal(1,"request at %0d expected %b %h got %b %h",i,read,addr,dut.read,dut.request);
      clk=1; #5;
      if (dut.word!==(read ? shadow[addr] : held)) $fatal(1,"read data at %d",i);
      if (done!==due || (done && {tag,winner}!==expected))
        $fatal(1,"response at %0d expected %b %h got %b %h",i,due,expected,done,{tag,winner});
      n=n+done; s=s+read;
      clk=0; #5;
    end
    $display("VERIFIED %0d %0d %0d",n,s,N);
    $finish;
  end
endmodule
