module tb;
  reg clk=0,rst=1,valid=0; reg [5:0] word;
  wire [1:0] addr,winner;
  wire ready,done;
  core dut(.clk(clk),.rst(rst),.valid(valid),.word(word),.ready(ready),
           .addr(addr),.done(done),.winner(winner));
  reg [21:0] vec[0:3711];
  reg [17:0] x;
  reg [1:0] ref_answer,length;
  integer i,t;
  initial begin
    $readmemh("work/minimal/vectors.hex",vec);
    #5; clk=1; #5; clk=0; rst=0; valid=1;
    for(i=0;i<3712;i=i+1) begin
      {length,ref_answer,x}=vec[i];
      for(t=0;t<length;t=t+1) begin
        word=x>>(12-6*t); #5;
        if(ready!==1 || addr!==t) $fatal(1,"address %d",i);
        clk=1; #5; clk=0;
        if(done!==0) $fatal(1,"unexpected output %d",i);
      end
      #5;
      if(ready!==0) $fatal(1,"read beyond decision %d",i);
      clk=1; #5; clk=0;
      if(done!==1 || winner!==ref_answer) $fatal(1,"bad winner %d",i);
    end
    $display("VERIFIED %d",i); $finish;
  end
endmodule
