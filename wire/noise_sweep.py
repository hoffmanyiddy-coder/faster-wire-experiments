# How the safe sweet spot (best pulse under 5% misread) moves as the noise drops.
import random, math
random.seed(5)
def combo(L,S,noise,n=40000):
    ls=1/(L-1); ts=1/(S-1); e=0
    for _ in range(n):
        a=random.randint(0,L-1); b=random.randint(0,S-1)
        ra=max(0,min(L-1,round((a*ls+random.gauss(0,noise))/ls)))
        rb=max(0,min(S-1,round((b*ts+random.gauss(0,noise))/ts)))
        e+= (ra!=a or rb!=b)
    return e/n
grid=[(L,S) for L in [2,4,8,16] for S in [2,4,8,16]]
print(f"{'noise':>6} {'best safe pulse (<5% misread)':>32} {'bits':>5} {'misread':>8}")
for noise in [0.16,0.08,0.04,0.02,0.01,0.005]:
    best=None
    for L,S in grid:
        bits=math.log2(L*S); e=combo(L,S,noise,20000)
        if e<0.05 and (best is None or bits>best[0] or (bits==best[0] and e<best[3])):
            best=(bits,L,S,e)
    if best: print(f"{noise:>6} {str(best[1])+' strengths x '+str(best[2])+' lengths':>32} {best[0]:>5.0f} {best[3]*100:>7.2f}%")
    else: print(f"{noise:>6} {'none safe — only plain on/off':>32}")
