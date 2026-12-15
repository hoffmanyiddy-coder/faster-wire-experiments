# EVERYTHING TOGETHER, end to end, on the same 88-word message.
#  1 whole words -> dictionary numbers (15 bits each)           [word_colors.py]
#  2 each pulse = 4 dials x 4 levels = 8 bits                    [mirror.py: brightness, phase, 2 polarizations]
#  3 44 colors at once, real neighbour bleed 3.2% (100 GHz)      [real_colors.py]
#  4 receiver mirrors a checksum back; bad blocks are resent     [mirror.py]
#  5 echo cancelling: the checksum travels back AT THE SAME TIME [mirror.py]
import random, zlib
random.seed(13)
msg=("Hello partner! Each color in this message stands for a whole word. "
     "The receiver looks up every color in the shared dictionary and rebuilds the message word by word. ")*3
words=msg.split(" "); vocab=sorted(set(words)); num={w:i for i,w in enumerate(vocab)}

# 1: words -> 15-bit numbers -> one bit string
bits="".join(f"{num[w]:015b}" for w in words)
# 2: bits -> 8-bit symbols, each = 4 dials with 4 levels
bits+= "0"*(-len(bits)%8)
symbols=[[int(bits[i+2*d:i+2*d+2],2) for d in range(4)] for i in range(0,len(bits),8)]
CH=44; BLEED=0.032; NOISE=0.04

def send_block(block):
    # 3: one pulse-time carries one symbol on each of the 44 colors at once
    rx=[]
    for i,sym in enumerate(block):
        nb=[block[j] for j in (i-1,i+1) if 0<=j<len(block)]
        got=[]
        for d in range(4):
            v=sym[d]/3 + random.gauss(0,NOISE) + sum(BLEED*n[d]/3 for n in nb)
            got.append(max(0,min(3,round(v*3))))
        rx.append(got)
    return rx

pulse_times=0; received=[]; resends=0
for s in range(0,len(symbols),CH):
    block=symbols[s:s+CH]
    while True:
        rx=send_block(block); pulse_times+=1
        # 4+5: checksum mirrored back on the same wire at the same time (echo cancelled): no extra time
        if zlib.crc32(str(rx).encode())==zlib.crc32(str(block).encode()): break
        resends+=1
    received+=rx

rbits="".join(f"{v:02b}" for sym in received for v in sym)[:len(words)*15]
out=" ".join(vocab[int(rbits[i:i+15],2)] if int(rbits[i:i+15],2)<len(vocab) else "?" for i in range(0,len(rbits),15))
plain=len(msg.encode())*8
print(f"message: {len(msg)} letters, {len(words)} words")
print(f"plain on/off, one wire, one color : {plain} pulse-times")
print(f"after whole-word dictionary       : {len(words)*15} bits ({plain/(len(words)*15):.1f}x less)")
print(f"8 bits per pulse                  : {len(symbols)} pulses")
print(f"44 colors at once                 : {pulse_times-resends} pulse-times, +{resends} resent block(s)")
print(f"TOTAL                             : {pulse_times} pulse-times -> {plain/pulse_times:.0f}x faster")
print(f"message arrived perfectly         : {out==msg}")
