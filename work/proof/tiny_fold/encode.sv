module df_digit(input [5:0] word, input first,
    output [7:0] costs, output [3:0] perfect, output [5:0] observed);
  wire [5:0] bits = first ? word : ~word;
  assign costs[0 +: 2] = (({{1{1'b0}}, bits[0]} + {{1{1'b0}}, bits[1]}) + {{1{1'b0}}, bits[4]});
  assign perfect[0] = ((word & 6'd63) == 6'd44);
  assign costs[2 +: 2] = (({{1{1'b0}}, bits[0]} + {{1{1'b0}}, bits[2]}) + {{1{1'b0}}, bits[4]});
  assign perfect[1] = ((word & 6'd63) == 6'd42);
  assign costs[4 +: 2] = (({{1{1'b0}}, bits[3]} + {{1{1'b0}}, bits[4]}) + {{1{1'b0}}, bits[5]});
  assign perfect[2] = ((word & 6'd63) == 6'd7);
  assign costs[6 +: 2] = (({{1{1'b0}}, bits[1]} + {{1{1'b0}}, bits[2]}) + {{1{1'b0}}, bits[3]});
  assign perfect[3] = ((word & 6'd63) == 6'd49);
assign observed = bits;
endmodule

module check(input [5:0] word,input first);
  wire [5:0] observed;
  wire [3:0] perfect;
  df_digit dut(.word(word),.first(first),.observed(observed),.perfect(perfect));
  always @* begin
    assert(observed == (word ^ {6{!first}}));
    assert(perfect[0] == ((!word[0]) && (!word[1]) && (word[2]) && (word[3]) && (!word[4]) && (word[5])));
    assert(perfect[1] == ((!word[0]) && (word[1]) && (!word[2]) && (word[3]) && (!word[4]) && (word[5])));
    assert(perfect[2] == ((word[0]) && (word[1]) && (word[2]) && (!word[3]) && (!word[4]) && (!word[5])));
    assert(perfect[3] == ((word[0]) && (!word[1]) && (!word[2]) && (!word[3]) && (word[4]) && (word[5])));
  end
endmodule
