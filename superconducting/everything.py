# ALL TOOLS COMBINED: deliver a new robot rule table through every piece built so far.
# Needs: pip install -r ../requirements.txt, plus Icarus Verilog (iverilog, vvp) for step 7.
# Run from anywhere:  python3 everything.py
import sys, math, random, zlib, subprocess, os, importlib.util, tempfile
import numpy as np, brotli
from commpy.modulation import QAMModem
HERE=os.path.dirname(os.path.abspath(__file__))
ROBOT=os.path.join(HERE,"..","robot")
spec=importlib.util.spec_from_file_location("hyb",f"{ROBOT}/hybrid.py"); hyb=importlib.util.module_from_spec(spec); spec.loader.exec_module(hyb)

table=hyb.TABLE                                            # 1. planner's rule table (512 rules x 3 bits)
raw=bytes(table)                                           #    one byte per rule for the compressor
packed=sum(a<<(3*i) for i,a in enumerate(table)).to_bytes(192,"little")   # plain 3-bit packing = 192 bytes
comp=brotli.compress(raw,quality=11)                       # 2. Brotli (Google, open source)
print(f"1+2. rule table: 192 bytes packed plainly; Brotli: {len(comp)} bytes ({192/len(comp):.1f}x smaller)")
bits=np.unpackbits(np.frombuffer(comp,dtype=np.uint8))

# 3. store in superconducting loops at 4.2 K for 1 hour (same flip model as superloop.py)
PHI0=2.067833848e-15; KB=1.380649e-23
def p_wrong(ic,T,t=3600):
    r=1e11*math.exp(-(ic*PHI0/(2*math.pi))/(KB*T)); return (1-math.exp(-2*r*t))/2
rng=np.random.default_rng(15)
stored=bits ^ (rng.random(len(bits))<p_wrong(100e-6,4.2)).astype(np.uint8)
print(f"3.   stored in {len(bits)} superconducting loops at 4.2 K for 1 hour: {int((stored!=bits).sum())} bits flipped")

# 4+5. send: CommPy 16-QAM (4 bits per pulse) on 44 colors at once, noise 0.04 (+3.2% bleed folded in), CRC check + resend
m=QAMModem(16); CH=44; sigma=0.04*2/(1/3)
tx_bits=np.concatenate([stored,np.zeros((-len(stored))%(4*CH),dtype=np.uint8)])
blocks=tx_bits.reshape(-1,4*CH); out=[]; pulse_times=0; resends=0
for blk in blocks:
    while True:
        sym=m.modulate(blk); bleed=0.032*(np.roll(sym,1)+np.roll(sym,-1))
        rx=sym+bleed+sigma*(rng.standard_normal(len(sym))+1j*rng.standard_normal(len(sym)))
        got=m.demodulate(rx,'hard').astype(np.uint8); pulse_times+=1
        if zlib.crc32(got.tobytes())==zlib.crc32(blk.tobytes()): break   # checksum mirrored back via echo cancelling
        resends+=1
    out.append(got)
recv=np.concatenate(out)[:len(stored)]
plain_pulses=192*8
print(f"4+5. sent as 16-QAM on {CH} colors with checksum: {pulse_times} pulse-times ({resends} resends) "
      f"vs {plain_pulses} for plain on/off -> {plain_pulses/pulse_times:.0f}x fewer")

# 6. robot decompresses and loads the table
new_table=list(brotli.decompress(np.packbits(recv).tobytes()))
print(f"6.   robot unpacked {len(new_table)} rules, identical to the planner's: {new_table==table}")

# 7. check on the real chip design (Icarus Verilog) with the received table
work=tempfile.mkdtemp(prefix="chipcheck_")
cases="\n".join(f"      9'd{i}: action = 3'd{a};" for i,a in enumerate(new_table))
open(f"{work}/rule_chip.v","w").write("module rule_chip(input [8:0] scenario, output reg [2:0] action);\n always @* case (scenario)\n"+cases+"\n default: action=3'd0;\n endcase\nendmodule\n")
open(f"{work}/expected.mem","w").write("\n".join(f"{a:x}" for a in table)+"\n")
subprocess.run(["iverilog","-g2012","-o",f"{work}/sim",f"{work}/rule_chip.v",f"{ROBOT}/tb.v"],check=True)
r=subprocess.run(["vvp","-n",f"{work}/sim"],cwd=work,capture_output=True,text=True).stdout.splitlines()[0]
print(f"7.   chip built from the RECEIVED table, {r}")

# 8. run the warehouse robots on the received table, with planner, most cluttered setting
hyb.TABLE[:]=new_table
D=R=dead=0
for seed in range(50):
    d,rr,x,_,_=hyb.run(seed,70,True); D+=d; R+=rr; dead+=x
print(f"8.   50 cluttered warehouses using the received table: {D} of {R} boxes delivered, {dead} out of battery")
