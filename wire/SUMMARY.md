# Sending data faster on the same wire — idea + tested results

*A short technical brief. Everything below was simulated and measured, not guessed. Honest numbers and honest limits.*

## Full system, end to end (`orchestra.py`)

All the winning pieces chained together and run on a real 88-word, 495-letter message:

| step | effect | gain |
|---|---|---|
| whole-word dictionary (15-bit word numbers) | 3,960 bits → 1,320 | 3× |
| 4 dials per pulse: brightness, phase, 2 polarizations, 4 levels each | 8 bits per pulse | 8× |
| 44 colors at once, 100 GHz grid, 3.2% neighbour bleed (published figures) | 44 pulses in parallel | 44× |
| receiver mirrors a checksum back, bad blocks resent; echo cancelling lets it travel back simultaneously | error safety net at no extra time | 0 resends needed @ noise 0.04 |
| **total** | **3,960 → 4 pulse-times, message perfect** | **~990× vs plain on/off, one color** |

**Read this before quoting 990×:**
1. The 8× (multi-dial pulses) and 44× (WDM) are what deployed fiber already does (coherent dual-polarization QAM over DWDM, ~32–64 Tb/s per fiber). Against a modern fiber link, the only extra is the ~3× from the dictionary, and much real traffic is already compressed.
2. The test message repeats two sentences three times, so its vocabulary is tiny and favors the dictionary. Ordinary text compresses less.
3. Simplified channel: Gaussian noise plus neighbour bleed only (no amplifier noise, dispersion, nonlinearity). The checksum path never had to resend at this noise, so it was not really exercised here.

## The idea in one line

Send a picture (or any data) using **far fewer, richer pulses** instead of a long stream of plain on/off bits — by combining two old-but-real techniques that stack cleanly.

## Two parts

**1. Compression — don't send the boring repeats.**
A line drawing is mostly blank. Instead of sending 40,000 separate on/off dots, send "blank ×900, ink ×3, blank ×1200…" (run-length encoding). Fewer things to transmit.

**2. Richer pulses — strength + timing.**
Instead of each pulse meaning just 0 or 1, let a pulse carry more by varying **how strong the current is** (amplitude / multi-level signaling, à la PAM-4, MLC NAND) **and how long it lasts** (pulse timing / PWM). One pulse can then encode several bits.

These are independent, so they multiply.

## Tested results

Test input: a 200×200 line drawing = 40,000 dots, ~2.2% ink (sparse, like real drawings).

| Stage | Result |
|---|---|
| Plain on/off, no tricks | 40,000 pulses |
| + run-length compression | 1.8× smaller |
| + 3-bit pulses (strength × timing) | **7,282 pulses** |
| **Total** | **5.5× fewer pulses, lossless (exact round-trip verified)** |
| **With a real compressor instead** (Brotli, `combine.py`) | **1,187 pulses: 33.7× fewer, lossless** |

### How far one pulse can safely go (at a fixed noise level of 0.08)

| current-levels × time-slots | bits/pulse | misread rate | verdict |
|---|---|---|---|
| 2 × 4 | 3 | 2.8% | ✅ safe |
| 4 × 2 | 3 | 2.8% | ✅ safe |
| 4 × 4 | 4 | 5.6% | ⚠️ borderline |
| 4 × 8 | 5 | 35% | ❌ breaks |
| 8 × 8 | 6 | 55% | ❌ garbage |

**Sweet spot: ~3 bits/pulse (3×) safely; 4 bits if the channel is clean.**

### The sweet spot moves with noise (`noise_sweep.py`)

| noise | best safe pulse | bits/pulse |
|---|---|---|
| 0.16 | 2 × 2 | 2 |
| 0.08 (used above) | 2 × 4 | 3 |
| 0.04 | 4 × 4 | 4 |
| 0.02 | 8 × 8 | 6 |
| 0.01 | 16 × 16 (largest tested) | 8 |

So the scheme should adapt to the measured channel, like real links do.

## Follow-up: colors (light) instead of current

**One color per pulse** (`colors.py`, `transfer.py`): an RGB color is three dials instead of two. ~20,000 colors = 14.3 bits/pulse in theory, but counting only *correct* bits delivered: at noise 0.08 the best is 64 colors (~5.5 bits); 20,000 colors delivers ~0.1 bits (nearly all misread). Only on a very clean channel (0.01) does it reach ~12 bits.

**Many colors at once** (`real_colors.py`, = WDM, how fiber-optic cables work), using published figures (C-band ≈ 4.4 THz, ITU 100/50 GHz grid, vendor filter isolation 30 dB / 25 dB adjacent):

| spacing | colors | read right | correct bits per pulse-time |
|---|---|---|---|
| 100 GHz | 44 | 99.9% | 88 |
| 50 GHz | 88 | 97.6% | 172 |

Real deployed fiber reaches ~32 Tb/s (C-band) and ~64 Tb/s (C+L) per fiber, ~120 Tb/s real-time S+C+L, ~430–450 Tb/s in labs. Those systems already combine many colors *and* multi-level signals per color, so this part is a re-derivation of known practice, not a new idea.

**Each color as a binary code** (`codebook.py`): a color can stand for a code, but every code needs its own color, so N colors carry at most log2(N) bits. 20 million colors = 24-bit codes = ~24× on/off, not 20 million×. Gains grow with the *logarithm* of the color count.

**5 base colors instead of 3** (`dials.py`): adding independent dials beats adding shades, because it adds bits without squeezing levels together. Best correct bits/pulse at noise 0.08: 8.7 (5 dials) vs 5.5 (3 dials); at 0.04: 10.7 vs 7.3. Five on/off dials give 5 bits with 0% error. Each extra base color is its own slice of spectrum, so this converges on many-colors-at-once (WDM) and is capped by usable spectrum width (Shannon limit).

**End-to-end message test** (`color_message.py`): a 312-letter text sent as colors, each color = one bit combination, then decoded. 64 colors (6 bits): 6× fewer pulses, perfect at noise 0.04. 4,096 colors (12 bits): 12× fewer, 1 wrong letter at 0.01, perfect at 0.005. 32,768 colors (15 bits): 15× fewer, perfect at 0.005.

**Whole words as colors** (`word_colors.py`): both sides share a 32,768-word dictionary; each word becomes one number, sent as one color. A 495-letter, 88-word message took 88 pulses instead of 3,960 (45× fewer), rebuilt perfectly at noise 0.0025 (2 of 88 words wrong at 0.005). Biggest gain of the study, but it is mostly *compression* (dictionary coding, as in LZW or AI tokenizers), not faster signaling. Needs an identical dictionary on both ends, a fallback for unknown words, and error-checking, since one misread color swaps a whole word.

**Reflection / mirroring** (`mirror.py`), on the 88-word message at noise 0.006:

| method | pulses | words wrong |
|---|---|---|
| no mirroring | 88 | 1 |
| receiver mirrors back a checksum, sender resends bad blocks | 130 | 0 |
| mirrored copy of every color, averaged | 176 | 0 |
| bounce + copy + checksum combined | 198 | 0 |

The checksum-and-resend wins; adding a full copy on top only wastes pulses. Thick (multipath) fiber smears pulses at the fastest rate tested (27% wrong) while thin single-path fiber stays clean, which is why long links use single-mode fiber. Further reflection-related tricks tested: echo cancelling lets both ends share one wire at once (52% → 0% wrong, 2× duplex); phase and two polarizations raise brightness-only 2 bits to 8 correct bits/pulse at noise 0.04. All are established practice (Ethernet echo cancellation, coherent dual-polarization QAM); mirror-based optical switches and modulating retroreflectors were described but not simulated.

## Combined with open-source tools (`combine.py`)

| test | result |
|---|---|
| drawing (40,000 bits): lazy run-length / zlib / lzma / Zstandard / **Brotli** | 1.8× / 7.4× / 10.2× / 10.8× / **11.2×** smaller |
| drawing, Brotli + 3-bit pulses | **1,187 pulses, 33.7× fewer than plain on/off** (was 5.5×) |
| real English text (`sample_text.txt`, an early snapshot of this summary, 1,542 words): word dictionary* / Brotli / zlib | **3.1×** / 2.6× / 2.1× smaller |
| 4 strengths × 4 lengths at noise 0.08 (= 16-QAM): this project / CommPy / textbook formula | 5.6% / 5.5% / 5.5% misread |

*Best case: assumes every word is already in a shared 32,768-word dictionary. Real text has names, numbers and typos that need a fallback, so the real figure is lower. The CommPy and textbook match is an independent check that the simple simulations in this folder are sound.

## The honest limits (please poke at these)

- **Noise is the enemy.** More levels/slots sit closer together, so noise and clock jitter confuse them. The numbers above are at one assumed noise level (0.08); the sweet spot moves with the real channel. Characterize the actual channel first.
- **Greed backfires — tested.** Grabbing 6 bits/pulse and fixing errors with a simple 3× repeat-vote netted only ~2 effective bits/pulse — *worse* than just sending a clean 3-bit pulse. A reliable modest pulse beats a crammed broken one. (A proper ECC like Reed–Solomon would do better than naive repetition — worth evaluating, but it won't rescue a symbol that's wrong >50% of the time.)
- **The 1.8× compression is deliberately lazy.** It stores every run-length in a fixed 16 bits. Now measured with real open-source compressors (`combine.py`): zlib 7.4×, lzma 10.2×, Zstandard 10.8×, Brotli 11.2× on the same drawing, which takes the total from 5.5× to **33.7× fewer pulses**.

## What's genuinely novel vs. known

Nothing here breaks new physics — multi-level signaling, pulse timing, and run-length compression are all real, deployed techniques. What's worth a look is the **specific stacking for sparse line/drawing data**: compression first, then richer pulses on what remains, choosing the pulse richness from the measured channel noise rather than a fixed scheme.

## Suggested next steps

1. ~~Replace the lazy run-length encoder with a real entropy coder; re-measure total gain.~~ Done in `combine.py`: 33.7× total.
2. Measure the actual channel (real noise + jitter), then pick levels/slots from a measured error target instead of the assumed 0.08.
3. Compare against existing PAM-4 + FEC baselines — is the sparse-data stacking actually a win over what's already shipping, and where?

---

*All results above are reproducible with the scripts in this folder.*
