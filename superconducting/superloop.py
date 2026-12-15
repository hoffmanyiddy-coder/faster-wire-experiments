# Superconducting loop memory: a current circling a ring with no loss stores a bit.
# Uses real constants. Simple textbook models, no fitted numbers.
import math, random
PHI0 = 2.067833848e-15      # magnetic flux quantum h/2e (webers): flux in a loop comes in these steps only
KB   = 1.380649e-23         # Boltzmann constant
MU0  = 4e-7*math.pi
YEAR = 3.156e7

print("=== 1. DOES THE CURRENT KEEP GOING? ===")
L = 1e-9                                  # a 1 nanohenry ring
R_copper = 1e-3                           # ordinary copper ring, 1 milliohm
tau_cu = L/R_copper
print(f" copper ring: current dies down with time constant {tau_cu*1e6:.0f} microsecond")
for t,name in [(1e-6,"1 microsecond"),(1e-3,"1 millisecond"),(1,"1 second")]:
    print(f"   after {name:<13}: {100*math.exp(-t/tau_cu):.3g}% of the current left")
print(" superconducting ring: experiments saw NO measurable decay;")
print("   measured lower bound on its lifetime is over 100,000 years (File & Mills, 1963)")

print("\n=== 2. ONE BIT = ONE FLUX QUANTUM ===")
for L in [10e-12, 100e-12]:
    print(f" loop of {L*1e12:.0f} pH: bit '1' = current of {PHI0/L*1e6:.0f} microamps circling; bit '0' = no current")
print(" flux can only be 0, 1, 2, 3... quanta. Nothing in between. That makes bits very clean.")

print("\n=== 3. CAN ONE LOOP HOLD MORE LEVELS? (the 'more colors' question again) ===")
IC = 1e-3                                 # max current the loop's junction can carry: 1 mA
print(f" max current {IC*1e3:.0f} mA. Bigger loop = more levels, but takes more chip area:")
print(f" {'loop size':>10} {'levels':>7} {'bits/loop':>9} {'bits per mm^2':>14}")
for d_um in [8, 25, 80, 250, 800]:
    d=d_um*1e-6; L=MU0*d                  # rough: a ring's inductance ~ mu0 x its diameter
    levels=int(IC*L/PHI0)+1; bits=math.log2(levels) if levels>1 else 0
    per_mm2=bits/((d*1e3)**2)
    print(f" {d_um:>7} um {levels:>7} {bits:>9.1f} {per_mm2:>14.1f}")
print(" -> the smallest loops pack the most data per area. Same lesson as the wire tests: more levels per spot loses.")

print("\n=== 4. HOW COLD MUST IT BE? time until heat randomly flips a stored bit ===")
F0 = 1e11                                 # attempt rate, typical order for these junctions
def flip_time(ic, T):
    barrier = ic*PHI0/(2*math.pi)         # Josephson energy: the 'wall' holding the bit in place
    r = F0*math.exp(-barrier/(KB*T))
    return (1/r if r>0 else float('inf')), barrier/(KB*T)
def fmt(s):
    if s==float('inf') or s>1e30*YEAR: return "longer than the universe"
    if s>YEAR: return f"{s/YEAR:.2g} years"
    if s>1: return f"{s:.2g} seconds"
    return f"{s*1e9:.2g} nanoseconds"
for T,where in [(4.2,"liquid helium; niobium works (<9 K)"),(40,"needs high-temp superconductor"),
                (77,"liquid nitrogen; YBCO works (<92 K)"),(300,"room temp: no known superconductor, numbers are hypothetical")]:
    a,_=flip_time(100e-6,T); b,_=flip_time(1e-3,T)
    print(f" {T:>5} K ({where}):\n     weak loop 0.1 mA -> {fmt(a)};   strong loop 1 mA -> {fmt(b)}")

print("\n=== 5. STORE A MESSAGE, WAIT ONE HOUR, READ IT BACK ===")
random.seed(14)
msg="Superconducting loops keep current flowing with no loss."
bits=[int(b) for ch in msg.encode() for b in f"{ch:08b}"]
for T,ic in [(4.2,100e-6),(77,100e-6),(77,1e-3)]:
    tf,_=flip_time(ic,T)
    p=(1-math.exp(-2*3600/tf))/2 if tf!=float('inf') else 0.0   # chance of an ODD number of flips (a bit can flip back)
    got=[b^(random.random()<p) for b in bits]
    text=bytes(int("".join(map(str,got[i:i+8])),2) for i in range(0,len(got),8)).decode('latin-1')
    print(f" {T:>4} K, {ic*1e3:.1f} mA loops: {sum(g!=b for g,b in zip(got,bits))} of {len(bits)} bits flipped -> {text[:40]!r}")

print("\n=== 6. IS IT INFINITE STORAGE? ===")
pitch=1e-6                                 # very generous: one loop per micrometre
loops=(1e-2/pitch)**2                      # on a 1 cm x 1 cm chip
print(f" 1 cm^2 chip, one loop per micrometre: {loops:.0e} bits = {loops/8/1e6:.1f} megabytes")
print(f" a fingernail-size microSD card: about 1,000,000 megabytes (1 terabyte)")
e_bit=IC*PHI0
print(f"\n energy to flip one bit: about {e_bit:.1e} joules (ordinary chips: roughly 1e-15 to 1e-14)")
print(" but cooling to 4 K costs hundreds of watts of wall power per watt removed, which eats most of that saving")
