# Combines this project with real open-source tools:
#   compression: zlib, lzma (Python built-ins), Brotli (Google, MIT), Zstandard (Meta, BSD)
#   signaling check: CommPy (BSD-3) 16-QAM modem vs this project's 4x4 pulse simulation
# Needs:  pip install -r ../requirements.txt     Run:  python3 combine.py
import os, random, math, zlib, lzma
import numpy as np, brotli, zstandard
from commpy.modulation import QAMModem

print("=== A. COMPRESSION: your lazy run-length vs real open-source compressors ===")
# the same drawing as total.py
random.seed(4); W=H=200; img=[[0]*W for _ in range(H)]
for _ in range(14):
    x0,y0=random.randint(0,W-1),random.randint(0,H-1); dx,dy=random.choice([(1,0),(0,1),(1,1),(1,-1)]); x,y=x0,y0
    for _ in range(random.randint(40,160)):
        if 0<=x<W and 0<=y<H: img[y][x]=1
        x+=dx; y+=dy
flat=[img[y][x] for y in range(H) for x in range(W)]
raw=bytes(int("".join(map(str,flat[i:i+8])),2) for i in range(0,len(flat),8))
runs=1+sum(1 for a,b in zip(flat,flat[1:]) if a!=b)
text=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"sample_text.txt")).read().encode()
def sizes(data):
    return {"zlib (in every phone)":len(zlib.compress(data,9))*8,
            "lzma / xz":len(lzma.compress(data,preset=9))*8,
            "brotli (Google, MIT)":len(brotli.compress(data,quality=11))*8,
            "zstandard (Meta, BSD)":len(zstandard.ZstdCompressor(level=19).compress(data))*8}
d=sizes(raw); d={"your run-length (lazy, 17 bits/run)":runs*17, **d}
print(f" drawing: {len(raw)*8} bits raw")
for k,v in d.items(): print(f"   {k:<38} {v:>6} bits  {len(raw)*8/v:4.1f}x smaller")
best_draw=min(d.values())
t=sizes(text); words=len(text.split())
t={"your word dictionary (best case*)":words*15, **t}
print(f" real English text (sample_text.txt, {len(text)} letters, {words} words): {len(text)*8} bits raw")
for k,v in t.items(): print(f"   {k:<38} {v:>6} bits  {len(text)*8/v:4.1f}x smaller")
print("   *assumes every word is in a shared 32,768-word dictionary; real text has names, numbers, symbols")

print("\n=== B. NEW TOTAL for the drawing: best real compressor + your 3-bit pulses ===")
print(f"   before (lazy run-length): {math.ceil(runs*17/3)} pulses -> {40000/math.ceil(runs*17/3):.1f}x fewer than plain on/off")
print(f"   now  (best compressor) : {math.ceil(best_draw/3)} pulses -> {40000/math.ceil(best_draw/3):.1f}x fewer than plain on/off")

print("\n=== C. INDEPENDENT CHECK of your pulse numbers with CommPy (BSD, 660+ stars) ===")
# your 4 strengths x 4 lengths at noise 0.08 == standard 16-QAM. CommPy grid spacing is 2, yours is 1/3.
m=QAMModem(16); rng=np.random.default_rng(1); n=200000
bits=rng.integers(0,2,n*4); tx=m.modulate(bits)
sigma=0.08*2/(1/3)
rx=tx+sigma*(rng.standard_normal(len(tx))+1j*rng.standard_normal(len(tx)))
out=m.demodulate(rx,'hard')
sym_err=np.mean(np.any((out!=bits).reshape(-1,4),axis=1))
q=lambda x:0.5*math.erfc(x/math.sqrt(2)); p=1.5*q(1/sigma); theory=1-(1-p)**2
print(f"   your simulation (timing.py / push.py): 5.6% misread")
print(f"   CommPy 16-QAM, same noise           : {sym_err*100:.1f}% misread")
print(f"   textbook formula                    : {theory*100:.1f}% misread")
