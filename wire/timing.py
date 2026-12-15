# "Every amount of time determines a definition" = TIMING-BASED SIGNALING.
# Instead of 0/1, the LENGTH of a current pulse (how long it lasts) is the data.
# N possible lengths -> log2(N) bits per pulse. Real: PWM / pulse-position.
# Honest catch: clocks wobble ("jitter"); the more lengths you split time into,
# the easier two lengths get confused.
import random, math
random.seed(2)

def simulate(slots, jitter, n=20000):
    step = 1.0/(slots-1) if slots>1 else 1.0   # spacing between time-lengths (0..1)
    errors=0
    for _ in range(n):
        s=random.randint(0,slots-1)
        t=s*step + random.gauss(0,jitter)       # measured length, with clock wobble
        r=max(0,min(slots-1,round(t/step)))
        if r!=s: errors+=1
    return errors/n

jitter=0.08
print(f"clock wobble (jitter): {jitter}")
print(f"{'time-slots':>10} {'bits/pulse':>11} {'vs on/off':>10} {'misread %':>10}")
for S in [2,4,8,16]:
    e=simulate(S,jitter)
    print(f"{S:>10} {math.log2(S):>11.0f} {math.log2(S):>9.0f}x {e*100:>9.2f}%")

# NOW COMBINE: current-level (amplitude) AND timing in one pulse.
# 4 current levels x 4 time-slots = 16 combos = 4 bits in a single pulse.
print()
def combo(levels, slots, noise, n=20000):
    ls=1.0/(levels-1); ts=1.0/(slots-1); errors=0
    for _ in range(n):
        a=random.randint(0,levels-1); b=random.randint(0,slots-1)
        va=a*ls+random.gauss(0,noise); vb=b*ts+random.gauss(0,noise)
        ra=max(0,min(levels-1,round(va/ls))); rb=max(0,min(slots-1,round(vb/ts)))
        if ra!=a or rb!=b: errors+=1
    return errors/n
e=combo(4,4,0.08)
print(f"COMBINED 4 current-levels x 4 time-slots = {math.log2(16):.0f} bits/pulse "
      f"({math.log2(16):.0f}x on/off), misread {e*100:.2f}%")
