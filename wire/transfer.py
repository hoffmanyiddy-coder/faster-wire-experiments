import random, math
random.seed(7)
NOISE=[0.08,0.04,0.02,0.01]

# PART 1: one color per pulse. Real data delivered = bits that arrive CORRECT.
def one_color(steps, noise, n=20000):
    sp=1/(steps-1); ok=0
    for _ in range(n):
        c=[random.randint(0,steps-1) for _ in range(3)]
        r=[max(0,min(steps-1,round((k*sp+random.gauss(0,noise))/sp))) for k in c]
        ok+= r==c
    return ok/n
print("PART 1 — one color per pulse: CORRECT bits delivered per pulse")
print(f"{'colors':>7} | " + "  ".join(f"noise {z:<5}" for z in NOISE))
for steps in [2,4,8,16,27]:
    b=math.log2(steps**3)
    print(f"{steps**3:>7} | " + "  ".join(f"{b*one_color(steps,z):>11.1f}" for z in NOISE))
# (A rough many-colors-at-once model was removed: its made-up bleed number was
#  not trustworthy. real_colors.py does that test with published figures.)
