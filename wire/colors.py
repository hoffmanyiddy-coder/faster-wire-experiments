# Each pulse is a COLOR. Color = mix of red, green, blue light (3 dials).
# 27 x 27 x 27 = 19,683 colors (~20,000) -> log2 = 14.3 bits per pulse.
# Receiver measures R,G,B with noise and picks the nearest color.
import random, math
random.seed(6)
def test(steps, noise, n=20000):
    sp=1/(steps-1); e=0
    for _ in range(n):
        c=[random.randint(0,steps-1) for _ in range(3)]
        r=[max(0,min(steps-1,round((k*sp+random.gauss(0,noise))/sp))) for k in c]
        e+= r!=c
    return e/n
print(f"{'colors':>8} {'bits/pulse':>10} | misread at noise 0.08   0.04   0.02   0.01  0.005")
for steps in [2,4,8,16,27]:
    cols=steps**3
    row=" ".join(f"{test(steps,nz)*100:6.1f}%" for nz in [0.08,0.04,0.02,0.01,0.005])
    print(f"{cols:>8} {math.log2(cols):>10.1f} |                 {row}")
