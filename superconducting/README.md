# Superconducting loop memory

A current circling a superconducting ring never dies down, so the ring can hold
a bit. These scripts model that with real physical constants and textbook
formulas, then use it in one chain together with everything else in this repo.

```
python3 superloop.py      # plain Python 3, no packages
python3 everything.py     # needs: pip install -r ../requirements.txt, and Icarus Verilog
```

## `superloop.py`

| question | result |
|---|---|
| does the current keep going? | copper ring (1 nH, 1 mΩ): time constant 1 µs, gone within a millisecond. Superconducting ring: no measurable decay; experimental lower bound on the lifetime is over 100,000 years (File & Mills, 1963) |
| what is a bit? | one magnetic flux quantum (Φ₀ = h/2e). In a 10 pH loop, '1' = 207 µA circling, '0' = none. Flux comes only in whole steps, so states are very clean |
| more levels per loop? | with a 1 mA maximum current: 8 µm loop = 5 levels, 800 µm loop = 487 levels, but data per area falls from ~36,000 to ~14 bits/mm². Smallest loops pack the most, the same lesson as the multi-level wire tests |
| how cold? (time until heat flips a bit, Josephson barrier, 10¹¹/s attempt rate) | 4.2 K: longer than the universe. 77 K: weak 0.1 mA loops ~5 minutes, strong 1 mA loops longer than the universe. No known superconductor works at room temperature |
| store a 448-bit message for an hour | 4.2 K: 0 wrong. 77 K, weak loops: 239 wrong (bits flip back and forth, so about half end up wrong). 77 K, strong loops: 0 wrong |
| infinite storage? | no. A 1 cm² chip at one loop per micrometre holds ~12.5 MB, against ~1 TB on a microSD card. Energy per flip is tiny (~2×10⁻¹⁸ J), but cooling to 4 K costs hundreds of watts per watt removed |

## `everything.py`: all tools combined

A new robot rule table (512 rules) delivered through every piece in this repo:

1. **Brotli** (Google, open source): 192 bytes → 70 bytes (2.7×)
2. **Superconducting loops** at 4.2 K for one hour: 560 bits stored, 0 flipped
3. **16-QAM** pulses via **CommPy** on **44 colors** at once (3.2% neighbour bleed, noise 0.04), with a CRC checksum mirrored back: 4 pulse-times instead of 1,536 plain on/off (~384×), 0 resends
4. Robot unpacks the table: all 512 rules identical
5. A **Verilog chip** generated from the *received* table, run in **Icarus Verilog**: 0 wrong on all 512 scenarios
6. **Warehouse robots** (with planner) using the received table, 70 obstacles, 50 warehouses: 378 of 378 boxes delivered

## Honest notes

- Simulations with textbook physics, not a real cryogenic chip. The flip model
  (single barrier, fixed attempt rate) is a simplification.
- The checksum never had to resend at this noise level, so the resend path was
  not exercised in this run.
- Most of the ~384× is what modern fiber already does (multi-level symbols on
  many wavelengths); compression adds ~2.7×.
- An earlier draft wrongly showed *every* bit flipping at 77 K. Corrected:
  repeated flips leave about half the bits wrong.
