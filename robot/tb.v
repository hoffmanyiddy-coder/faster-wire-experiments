module tb; reg [8:0] s; wire [2:0] a; reg [2:0] exp [0:511]; integer i, bad;
rule_chip dut(.scenario(s),.action(a));
initial begin $readmemh("expected.mem",exp); bad=0;
 for(i=0;i<512;i=i+1) begin s=i; #1; if(a!==exp[i]) bad=bad+1; end
 $display("chip checked on all 512 scenarios: %0d wrong", bad); $finish; end endmodule
