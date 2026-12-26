module df_digit(input [5:0] word, input first,
    output [5:0] costs, output [2:0] perfect, output [5:0] observed);
  wire [5:0] bits = first ? word : ~word;
  assign costs[0 +: 2] = ({{1{1'b0}}, bits[2]} + {{1{1'b0}}, bits[3]});
  assign perfect[0] = ((word & 6'd30) == 6'd18);
  assign costs[2 +: 2] = ({{1{1'b0}}, bits[1]} + {{1{1'b0}}, bits[4]});
  assign perfect[1] = ((word & 6'd30) == 6'd12);
  assign costs[4 +: 2] = ({{1{1'b0}}, bits[1]} + {{1{1'b0}}, bits[3]});
  assign perfect[2] = ((word & 6'd30) == 6'd20);
assign observed = bits;
endmodule

module check(input [5:0] word,input first);
  wire [5:0] observed;
  wire [2:0] perfect;
  df_digit dut(.word(word),.first(first),.observed(observed),.perfect(perfect));
  always @* begin
    assert(observed == (word ^ {6{!first}}));
    assert(perfect[0] == ((word[1]) && (!word[2]) && (!word[3]) && (word[4])));
    assert(perfect[1] == ((!word[1]) && (word[2]) && (word[3]) && (!word[4])));
    assert(perfect[2] == ((!word[1]) && (word[2]) && (!word[3]) && (word[4])));
  end
endmodule
