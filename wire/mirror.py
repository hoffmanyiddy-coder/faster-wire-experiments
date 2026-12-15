import random, math, zlib
random.seed(12)
def read(level, L, noise):            # receiver rounds a noisy level to the nearest step
    sp=1/(L-1); return max(0,min(L-1,round((level*sp+random.gauss(0,noise))/sp)))

print("=== 1. LIGHT BOUNCING INSIDE THE FIBER (reflection carries it) ===")
# Thick fiber: light takes many bounce paths of different lengths, so each pulse arrives smeared.
def bounce(paths, spread, pulse_gap, n=4000):
    bits=[random.randint(0,1) for _ in range(n)]
    delays=[random.uniform(0,spread) for _ in range(paths)]
    first=min(delays); delays=[d-first for d in delays]       # receiver syncs to the first arrival
    rx=[0.0]*(n+50)
    for i,b in enumerate(bits):
        for d in delays: rx[i+int(d/pulse_gap)]+=b/paths
    return sum((rx[i]+random.gauss(0,0.05)>0.5)!=b for i,b in enumerate(bits))/n
for paths,name in [(1,"thin fiber, 1 path "),(20,"thick fiber, 20 paths")]:
    row=", ".join(f"gap {g}: {bounce(paths,1.0,g)*100:4.1f}% wrong" for g in [2,1,0.5,0.25])
    print(f"  {name}: {row}")

# shared setup for 2 & 3: whole words as colors (from word_colors.py), noisy line 0.005
msg=("Hello partner! Each color in this message stands for a whole word. "
     "The receiver looks up every color in the shared dictionary and rebuilds the message word by word. ")*3
words=msg.split(" "); vocab=sorted(set(words)); num={w:i for i,w in enumerate(vocab)}
L=32
def color(n): return (n//(L*L),(n//L)%L,n%L)
def back(c): return c[0]*L*L+c[1]*L+c[2]
def send_word(n, noise, copies=1):
    c=color(n); sp=1/(L-1); got=[]
    for x in c:
        v=sum(x*sp+random.gauss(0,noise) for _ in range(copies))/copies   # average the copies
        got.append(max(0,min(L-1,round(v/sp))))
    k=back(tuple(got)); return k
NOISE=0.006
nums=[num[w] for w in words]
def wrong(rx): return sum(a!=b for a,b in zip(rx,nums))

print(f"\n=== 2. RECEIVER MIRRORS A CHECK BACK, sender resends bad parts (noise {NOISE}) ===")
def with_check(copies=1, block=8):
    pulses=0; final=[]
    for s in range(0,len(nums),block):
        blk=nums[s:s+block]
        while True:
            rx=[send_word(n,NOISE,copies) for n in blk]; pulses+=len(blk)*copies
            pulses+=2                                          # short checksum mirrored back (2 colors)
            if zlib.crc32(bytes(str(rx),'ascii'))==zlib.crc32(bytes(str(blk),'ascii')): break
        final+=rx
    return pulses, wrong(final)
plain=[send_word(n,NOISE) for n in nums]
print(f"  no check:             {len(nums)} pulses, {wrong(plain)} words wrong")
p,w=with_check(); print(f"  with mirrored check:  {p} pulses, {w} words wrong")

print(f"\n=== 3. SEND A MIRRORED COPY of every color, receiver averages ===")
mc=[send_word(n,NOISE,2) for n in nums]
print(f"  mirrored copy only:   {2*len(nums)} pulses, {wrong(mc)} words wrong")
print("\n=== 1+2+3 COMBINED: thin fiber + mirrored copy + mirrored check ===")
p,w=with_check(copies=2); print(f"  combined:             {p} pulses, {w} words wrong")

print("\n=== NEW 4. ECHO CANCELLING: both ends talk at once on ONE wire ===")
# Each end hears the far signal PLUS a reflection (echo) of its own signal.
def duplex(cancel, n=20000, echo=0.6):
    e=0
    for _ in range(n):
        mine=random.randint(0,3); far=random.randint(0,3)
        v=far/3 + echo*mine/3 + random.gauss(0,0.04)
        if cancel: v-= echo*mine/3 * random.gauss(1,0.02)   # subtract own known echo (slightly imperfect)
        e+= max(0,min(3,round(v*3)))!=far
    return e/n
print(f"  without cancelling: {duplex(False)*100:5.1f}% wrong   with cancelling: {duplex(True)*100:4.1f}% wrong  -> both directions at once = 2x")

print("\n=== NEW 5+6. POLARIZATION + PHASE: mirrors/optics give more independent dials ===")
def dials(d, levels, noise, n=20000):
    ok=0
    for _ in range(n):
        c=[random.randint(0,levels-1) for _ in range(d)]
        ok+= all(read(x,levels,noise)==x for x in c)
    return d*math.log2(levels)*ok/n
for d,name in [(1,"brightness only        "),(2,"+ phase                "),(4,"+ 2 polarizations x2   ")]:
    print(f"  {name}: {dials(d,4,0.04):4.1f} correct bits per pulse")
