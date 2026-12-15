# Faster-wire simulations

Reproducible scripts behind the one-pager (`SUMMARY.md`, in this folder).
Pure Python 3, no dependencies. Run each with:

```
python3 <file>.py
```

| Script | What it tests | Key result |
|---|---|---|
| `rle.py` | Compression (run-length) on a line drawing, exact round-trip | lossless, ~2× smaller (lazy encoder) |
| `levels.py` | Multi-level current (amplitude) — more levels = more bits, vs noise | 4 levels = 2×, safe (~3%); 8+ breaks |
| `timing.py` | Pulse timing (how long each pulse lasts), + amplitude×timing combined | 4 slots = 2×; 4×4 combined = 4 bits/pulse |
| `push.py` | Push the combined pulse to its limit; try error-correction rescue | sweet spot ~3 bits/pulse; greed backfires |
| `total.py` | Full stack: compress → 3-bit pulses, end to end on a drawing | 5.5× fewer pulses, lossless |
| `noise_sweep.py` | How the safe sweet spot moves as noise drops | 3 bits @0.08 → 4 @0.04 → 6 @0.02 → 8+ @0.01 |
| `colors.py` | One RGB color per pulse (up to 27³ ≈ 20,000 colors = 14.3 bits), misread rate vs noise | 20k colors only works on a very clean channel |
| `transfer.py` | Same, counting only *correct* bits delivered per pulse | best: 64 colors (~5.5 bits) @0.08; ~12 bits only @0.01 |
| `real_colors.py` | Many colors at once (WDM) using published grid + filter-isolation figures | 44 ch @100 GHz: 88 correct bits/pulse; 88 ch @50 GHz: 172 |
| `codebook.py` | Each color stands for a binary code: how long can the code be? | N colors → at most log2(N)-bit codes; 20M colors = 24 bits, not 20M× |
| `dials.py` | Mixing 5 base colors instead of 3 (more independent dials) | best @0.08: 8.7 vs 5.5 correct bits/pulse; 5 on/off dials = 5 bits, 0% error |
| `color_message.py` | Sends a real text message, one color = one bit combination, and decodes it | 64 colors: 6× fewer pulses, perfect @0.04; 4,096: 12×; 32,768: 15×, perfect @0.005 |
| `word_colors.py` | Whole words → dictionary numbers → one color per word (32,768-word shared dictionary) | 88 pulses vs 3,960 on/off = 45× fewer; perfect @0.0025, 2/88 words wrong @0.005 |
| `mirror.py` | Reflection ideas: bounce paths in thin vs thick fiber, mirrored check + resend, mirrored copy, combined, echo cancelling, phase, polarization | check+resend: 0 wrong for 130 vs 88 pulses (copy: 176; all combined: 198); echo cancelling: 52% → 0% wrong, 2× duplex; brightness+phase+2 polarizations: 8 correct bits/pulse @0.04 |
| `orchestra.py` | **Full system end to end:** word dictionary → 4 dials × 4 levels (8 bits/pulse) → 44 colors at once (3.2% bleed) → mirrored checksum + resend, echo-cancelled | 3,960 → 4 pulse-times (~990×), message perfect, 0 resends @0.04 |
| `combine.py` | **With open-source tools:** lazy run-length vs zlib, lzma, Brotli, Zstandard; best compressor + 3-bit pulses; CommPy 16-QAM check of the 4×4 pulse (needs `pip install -r ../requirements.txt`) | drawing: Brotli 11.2× vs lazy 1.8× → total **33.7× fewer pulses** (was 5.5×); text: word dictionary 3.1× (best case) vs Brotli 2.6×; misread 5.6% here vs 5.5% CommPy vs 5.5% textbook |

## Notes for reproduction

- All randomness is seeded, so numbers are stable run to run.
- Noise is modelled as Gaussian on the received level (amplitude) or pulse
  length (timing). The assumed level is `0.08`; change it near the top of each
  script to match a real channel.
- `rle.py` uses a deliberately lazy fixed-16-bit run length. `combine.py`
  measures real compressors on the same drawing: Brotli reaches 11.2×.

## The honest limits (read these first)

1. Noise sets the ceiling; the sweet spot moves with the real channel.
2. Greed backfires — naive repetition ECC netted *fewer* effective bits than a
   clean 3-bit pulse (measured in `push.py`). Proper FEC (Reed–Solomon) is the
   real comparison, but won't rescue a symbol wrong >50% of the time.
3. `real_colors.py` is still simplified: 4 brightness levels per channel,
   bleed added one-sided from the AFL DWDM datasheet isolation figures
   (30/45 dB @100 GHz, 25/35 dB @50 GHz), C-band taken as ~4.4 THz. No
   amplifier noise, dispersion or nonlinearity. Real systems put far more
   than 2 bits on each wavelength (coherent QAM), reaching ~32 Tb/s C-band
   and ~64 Tb/s C+L deployed per fiber.
4. None of the techniques are new (multi-level signaling, PWM, RLE all ship
   today). The only thing worth evaluating is the *stacking* for sparse
   line/drawing data, and whether it beats existing PAM-4 + FEC baselines.
