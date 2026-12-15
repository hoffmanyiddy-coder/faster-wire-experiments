# WHOLE WORDS -> NUMBERS -> COLORS. Both sides share the same word dictionary.
# Receiver turns each color back into its number, then its word, and rebuilds the message.
import random
random.seed(11)
msg = ("Hello partner! Each color in this message stands for a whole word. "
       "The receiver looks up every color in the shared dictionary and rebuilds the message word by word. ") * 3
words = msg.split(" ")
# shared dictionary: pretend it holds 32,768 common words (15-bit numbers).
# words from the message get real slots; the rest are filler words.
vocab = sorted(set(words))
dictionary = vocab + [f"word{i}" for i in range(32768 - len(vocab))]
number_of = {w:i for i,w in enumerate(dictionary)}

L = 32                      # 32 shades x 3 base colors = 32,768 colors = one per dictionary word
def to_color(n): return (n//(L*L), (n//L)%L, n%L)
def to_number(c): return c[0]*L*L + c[1]*L + c[2]

def send(noise):
    sp=1/(L-1); out=[]
    for w in words:
        c=to_color(number_of[w])                                   # word -> number -> color
        seen=tuple(max(0,min(L-1,round((x*sp+random.gauss(0,noise))/sp))) for x in c)
        out.append(dictionary[to_number(seen)])                    # color -> number -> word
    return " ".join(out)

plain_bits = len(msg.encode())*8
print(f"message: {len(msg)} letters, {len(words)} words")
print(f"  plain on/off              : {plain_bits} pulses")
print(f"  one color per 15 bits     : {-(-plain_bits//15)} pulses  (the last test's method)")
print(f"  one color per WHOLE WORD  : {len(words)} pulses  -> {plain_bits/len(words):.0f}x fewer than on/off\n")
for noise in [0.005, 0.0025]:
    got=send(noise); wrong=sum(a!=b for a,b in zip(got.split(' '),words))
    print(f"noise {noise}: words wrong {wrong} of {len(words)}, perfect: {got==msg}")
print("\nfirst words received:", send(0.0025)[:70])
