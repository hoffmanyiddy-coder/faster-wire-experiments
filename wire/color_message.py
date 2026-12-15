# ONE COLOR = ONE BIT COMBINATION. Send a real message as colors, decode it back.
import random, math
random.seed(10)
msg = "Hello partner! Each color in this message stands for its own bit combination. " * 4
bits = "".join(f"{b:08b}" for b in msg.encode())

def send(msg_bits, levels_per_dial, noise):
    bits_per_color = 3 * int(math.log2(levels_per_dial))      # 3 dials: red, green, blue
    colors = levels_per_dial ** 3
    # codebook: every bit combination gets its own color (r,g,b)
    def to_color(chunk):
        k=int(chunk,2); L=levels_per_dial
        return (k//(L*L), (k//L)%L, k%L)
    def to_bits(c):
        L=levels_per_dial; return f"{c[0]*L*L+c[1]*L+c[2]:0{bits_per_color}b}"
    padded = msg_bits + "0"*(-len(msg_bits)%bits_per_color)
    chunks=[padded[i:i+bits_per_color] for i in range(0,len(padded),bits_per_color)]
    sp=1/(levels_per_dial-1); out=[]
    for ch in chunks:
        c=to_color(ch)                                       # sender picks the color
        seen=tuple(max(0,min(levels_per_dial-1,round((x*sp+random.gauss(0,noise))/sp))) for x in c)
        out.append(to_bits(seen))                            # receiver looks the color up
    got="".join(out)[:len(msg_bits)]
    text=bytes(int(got[i:i+8],2) for i in range(0,len(got),8)).decode("latin-1")
    return colors, bits_per_color, len(chunks), text
print(f"message: {len(msg)} letters = {len(bits)} bits (= {len(bits)} pulses with plain on/off)\n")
for L,noise in [(4,0.04),(16,0.01),(16,0.005),(32,0.005),(32,0.0025)]:
    L2 = 2**round(math.log2(L))
    colors,bpc,pulses,text=send(bits,L2,noise)
    print(f"{colors:>6} colors, each = a {bpc}-bit combination, noise {noise}:")
    print(f"   {pulses} color pulses instead of {len(bits)} -> {len(bits)/pulses:.0f}x fewer pulses")
    wrong=sum(a!=b for a,b in zip(text,msg)); print(f"   letters wrong: {wrong} of {len(msg)}   perfect: {text==msg}\n")
