# Robot rule chip

A warehouse robot whose every move comes from a tiny lookup table: sensors turn
the situation into a 9-bit number (512 possible scenarios) and the table says
what to do. The table is then compiled into a chip and checked.

```
python3 hybrid.py        # simulation: rule chip alone vs rule chip + route planner
python3 make_chip.py     # writes rule_chip.v and expected.mem from the table
iverilog -g2012 -o sim rule_chip.v tb.v && vvp sim   # checks all 512 scenarios
```

## Results (50 random warehouses per row, 8 boxes each)

| obstacles | rule chip only | rule chip + planner |
|---|---|---|
| 18 | 98% delivered | **100%**, 0 out of battery |
| 40 | 79%, 5 out of battery | **100%**, 0 out of battery |
| 70 | 49%, 20 out of battery | **100%**, 0 out of battery |

The planner (shortest-route search plus a "can I still make it home?" battery
check) runs only when a new target is needed: about 1 in 5 decisions. The rule
chip makes every move.

**Chip:** 40 gates after Yosys synthesis (`synth -flatten; abc -g AND,NAND,OR,NOR,XOR,XNOR,MUX`),
8 gates deep, no memory, no clock. The full rule set is 192 bytes. Verified
against the table on all 512 scenarios: 0 wrong.

## Honest notes

- This is the standard reflex-layer + planner split used in real robots
  (behavior-based / subsumption-style control), not a new architecture.
- The planner is a classic route search, not a learned AI model.
- Grid world, perfect sensors, no wheel slip. Unreachable boxes are excluded
  from the totals.
- A bug in an earlier version of the rules ("goal behind → drive forward") made
  the planner look worse than no planner; the rule is now "goal behind → turn".
