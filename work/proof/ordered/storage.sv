module check(input clk, input rst, input step, input complete, input [3:0] value,
    input [5:0] index, output reg done, output reg [3:0] winner, output reg [5:0] tag);
  reg [63:0] present;
  reg [255:0] answers;
  reg [5:0] head;
  reg parked;
  wire available = present[head];
  wire commit = parked || complete;
  wire [63:0] insert = commit ? (64'd1 << index) : 0;
  wire [63:0] remove = 64'd1 << head;
  // A disabled cycle holds the engine's tag and answer. Save its valid pulse.
  always @(posedge clk) begin
    done <= !rst && step && available;
    if (rst) begin
      head <= 0;
      present <= 0;
      parked <= 0;
    end else begin
      parked <= !step && commit;
      if (step) begin
        present <= (present & ~remove) | insert;
        if (available) begin
          winner <= answers[head*4+:4];
          tag <= head;
          head <= head+1'b1;
        end
      end
    end
  end
  genvar i;
  generate for (i=0;i<64;i=i+1) begin : store
    always @(posedge clk)
      if (!rst && step && commit && index==i) answers[i*4+:4] <= value;
  end endgenerate

  wire [5:0] which=$anyseq;
  reg [5:0] old_slot,expected_head,return_id;
  reg have,pulse,keep;
  reg [3:0] data,expected;
  wire write_now = !rst && step && (complete || parked);
  wire emit_now = !rst && step && present[head];
  always @(posedge clk) begin
    old_slot<=which;
    have<=!rst && ((write_now && index==which) ||
           (present[which] && !(emit_now && head==which)));
    data<=(write_now && index==which) ? value : answers[4*which+:4];
    expected_head<=rst ? 0 : head+emit_now;
    return_id<=head;
    expected<=answers[4*head+:4];
    pulse<=emit_now;
    keep<=!rst && !step && (complete || parked);
  end
  always @* begin
    assert(present[old_slot]==have);
    assert(answers[4*old_slot+:4]==data);
    assert(head==expected_head);
    assert(parked==keep);
    assert(done==pulse);
    if(done) assert(tag==return_id && winner==expected);
  end
endmodule
