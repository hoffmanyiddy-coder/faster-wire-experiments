# "More current = more data per signal" = MULTI-LEVEL SIGNALING (real: PAM-4,
# MLC flash). Instead of 2 levels (0/1 = 1 bit per signal), use N levels to
# carry log2(N) bits per signal. Test: how much more data, and the honest catch
# (with electrical noise, close-together levels get misread).
import random
random.seed(1)

def bits_per_symbol(levels): 
    import math; return math.log2(levels)

def simulate(levels, noise, n=20000):
    # send n random symbols at `levels` levels; add noise; see how many are misread.
    step = 1.0 / (levels - 1)            # spacing between current levels (0..1)
    errors = 0
    for _ in range(n):
        s = random.randint(0, levels-1)
        v = s*step + random.gauss(0, noise)        # the received current, with noise
        r = round(v/step)                           # nearest level
        r = max(0, min(levels-1, r))
        if r != s: errors += 1
    return errors/n

noise = 0.08  # fixed electrical noise
print(f"electrical noise level: {noise}")
print(f"{'levels':>6} {'bits/signal':>12} {'data vs on/off':>14} {'misread %':>10}")
for L in [2, 4, 8, 16]:
    err = simulate(L, noise)
    print(f"{L:>6} {bits_per_symbol(L):>12.0f} {bits_per_symbol(L):>13.0f}x {err*100:>9.2f}%")
