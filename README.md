# Faster-wire experiments

Small, reproducible simulations exploring how to move data faster, plus a tiny
rule-table "chip" for robots. Every number in this repo comes from running the
code here, and each folder spells out its limits.

## Install and run

```
pip install faster-wire-experiments
faster-wire list            # see all experiments
faster-wire run total       # run one
faster-wire run all         # run every experiment that needs nothing extra
```

Two experiments compare against open-source tools (Brotli, Zstandard, CommPy):
`pip install "faster-wire-experiments[tools]"`. The `everything` experiment
also needs Icarus Verilog. Or clone this repo and run any script directly with
`python3`.

| Folder | What's in it |
|---|---|
| [`wire/`](wire/) | 16 Python scripts: compression, multi-level pulses (strength and timing), colors, whole-word dictionaries, reflection tricks (checksums, echo cancelling, phase, polarization), a full end-to-end chain, and a comparison against open-source compressors (Brotli, Zstandard) and the CommPy signal toolkit. Start with [`wire/SUMMARY.md`](wire/SUMMARY.md). |
| [`robot/`](robot/) | A warehouse robot driven by a 512-entry rule table, the same table compiled to a 40-gate Verilog chip, and a comparison with a route planner on top. |
| [`superconducting/`](superconducting/) | A superconducting loop memory model with real constants (does the current last, how cold, how much it holds), and `everything.py`: one rule-table delivery through Brotli, the loop memory, CommPy 16-QAM on 44 colors with a checksum, the Verilog chip and the robot simulation. |

**Requirements:** Python 3, no packages, except `wire/combine.py` and `superconducting/everything.py`, which use open-source tools (`pip install -r requirements.txt`). The chip test uses Icarus Verilog; gate counts use Yosys.

## The honest headline

The techniques here (multi-level signaling, wavelength multiplexing,
dictionary compression, echo cancellation, reflex-plus-planner robot control)
are all established. This repo re-derives them step by step from first
principles and measures them in simple models. It is a learning project, not a
claim of new technology. The end-to-end chain in `wire/orchestra.py` sends a
test message ~990× faster than plain on/off with one color, but most of that
gain is what modern fiber already does. See the caveats in `wire/SUMMARY.md`.

## License

MIT, see [LICENSE](LICENSE).
