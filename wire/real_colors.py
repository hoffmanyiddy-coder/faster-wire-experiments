# Many colors at once, using REAL published figures instead of my made-up leak:
#  - C-band of fiber is ~4.4 THz wide (about 1530-1565 nm)
#  - vendor filter isolation (AFL datasheet): 100 GHz spacing -> 30 dB adjacent, 45 dB next-over
#                                              50 GHz spacing -> 25 dB adjacent, 35 dB next-over
# Each color carries 4 brightness levels (2 bits). Noise 0.04 as before.
import random, math
random.seed(8)
def amp(db): return math.sqrt(10**(-db/10))   # dB of isolation -> fraction that bleeds through
def run(spacing_ghz, adj_db, far_db, noise=0.04, pulses=3000):
    ch=int(4400//spacing_ghz); a1=amp(adj_db); a2=amp(far_db); ok=tot=0
    for _ in range(pulses):
        s=[random.randint(0,3) for _ in range(ch)]
        for i,x in enumerate(s):
            v=x/3+random.gauss(0,noise)
            for d,a in ((1,a1),(2,a2)):
                for j in (i-d,i+d):
                    if 0<=j<ch: v+=a*s[j]/3
            ok+= max(0,min(3,round(v*3)))==x; tot+=1
    return ch, ok/tot
for sp,ad,fd in [(100,30,45),(50,25,35)]:
    ch,f=run(sp,ad,fd)
    print(f"{sp} GHz spacing: {ch} colors at once, bleed {100*amp(ad):.1f}% from each neighbour -> "
          f"{f*100:.1f}% read right, {ch*2*f:.0f} correct bits per pulse-time")
