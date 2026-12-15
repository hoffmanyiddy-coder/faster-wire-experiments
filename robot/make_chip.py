# Turns the robot's rule table into a Verilog chip (rule_chip.v) and a test answer key (expected.mem).
import subprocess, sys
t=subprocess.run([sys.executable,"hybrid.py","--table"],capture_output=True,text=True,check=True).stdout.split()
assert len(t)==512
cases="\n".join(f"      9'd{i}: action = 3'd{a};" for i,a in enumerate(t))
open("rule_chip.v","w").write(f"""// Rule chip: 9-bit scenario in, 3-bit action out. Pure logic, no memory, no clock.
// Actions: 0 forward, 1 turn left, 2 turn right, 3 pick up, 4 drop off, 5 charge.
module rule_chip(input [8:0] scenario, output reg [2:0] action);
  always @* begin
    case (scenario)
{cases}
      default: action = 3'd0;
    endcase
  end
endmodule
""")
open("expected.mem","w").write("\n".join(f"{int(a):x}" for a in t)+"\n")
print("wrote rule_chip.v and expected.mem")
