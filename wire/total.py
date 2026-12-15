# FULL STACK, end to end, on a real drawing:
#   1) compress  (drop the repeated parts)           -> fewer bits to send
#   2) send each remaining bit-group in a 3-bit pulse (strength+timing) -> 3x per pulse
# Measure honestly against plain on/off with no compression.
import random, math
random.seed(4)

W=H=200
# make a line drawing (same style as the compression test): mostly blank, some strokes
img=[[0]*W for _ in range(H)]
for _ in range(14):                       # a few straight strokes
    x0,y0=random.randint(0,W-1),random.randint(0,H-1)
    dx,dy=random.choice([(1,0),(0,1),(1,1),(1,-1)])
    x,y=x0,y0
    for _ in range(random.randint(40,160)):
        if 0<=x<W and 0<=y<H: img[y][x]=1
        x+=dx; y+=dy
flat=[img[y][x] for y in range(H) for x in range(W)]
raw_bits=len(flat)                        # 40000 plain on/off bits

# 1) run-length compress: store (value, run-length) pairs
runs=[]; cur=flat[0]; ln=1
for b in flat[1:]:
    if b==cur: ln+=1
    else: runs.append((cur,ln)); cur=b; ln=1
runs.append((cur,ln))
# each pair = 1 value bit + a length. lengths up to 40000 need ~16 bits.
compressed_bits=sum(1+16 for _ in runs)

# 2) now SEND those compressed bits using 3-bit pulses (safe sweet spot)
BITS_PER_PULSE=3
pulses_plain      = math.ceil(raw_bits        / 1)              # plain: 1 bit per pulse, no compression
pulses_full       = math.ceil(compressed_bits / BITS_PER_PULSE) # compress + 3-bit pulses

print(f"drawing: {W}x{H} = {raw_bits} dots")
print(f"ink (black dots): {sum(flat)}  ({100*sum(flat)/raw_bits:.1f}% of the page)")
print()
print(f"1) plain on/off, no compression : {pulses_plain:>8} pulses to send")
print(f"2) after compression            : {compressed_bits:>8} bits "
      f"({raw_bits/compressed_bits:.1f}x smaller)")
print(f"3) + 3-bit pulses (strength+time): {pulses_full:>8} pulses to send")
print()
print(f"TOTAL SPEEDUP on this drawing: {pulses_plain/pulses_full:.1f}x fewer pulses")
print(f"   = compression ({raw_bits/compressed_bits:.1f}x) x pulse packing ({BITS_PER_PULSE}x)")

# sanity: verify compression is lossless (unpack and compare)
rebuilt=[]
for v,l in runs: rebuilt+=[v]*l
print(f"\ncompression lossless? {rebuilt==flat}")
