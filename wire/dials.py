# Mix 3 vs 5 base colors ("dials"). Each dial has some brightness levels.
import random, math
random.seed(9)
def test(dials, levels, noise, n=20000):
    sp=1/(levels-1); ok=0
    for _ in range(n):
        c=[random.randint(0,levels-1) for _ in range(dials)]
        r=[max(0,min(levels-1,round((k*sp+random.gauss(0,noise))/sp))) for k in c]
        ok+= r==c
    bits=dials*math.log2(levels)
    return levels**dials, bits, 1-ok/n, bits*ok/n
for noise in [0.08,0.04]:
    print(f"noise {noise}:")
    for d in [3,5]:
        for L in [2,4,8]:
            cols,bits,err,good=test(d,L,noise)
            print(f"  {d} base colors x {L} levels = {cols:>6} colors, {bits:>4.0f} bits, misread {err*100:5.1f}%, correct bits/pulse {good:5.1f}")
