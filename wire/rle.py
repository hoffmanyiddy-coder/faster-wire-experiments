# "Lines into a short code" = compression. Here: a black/white drawing, turned
# into a short code (run-length encoding) and turned back, exactly. We measure
# how much less data it is to send.

def make_drawing(w=200, h=200):
    # mostly white (0), with a few black (1) lines — like a sketch.
    img = [[0]*w for _ in range(h)]
    for x in range(w): img[h//2][x] = 1          # one horizontal line
    for y in range(h): img[y][w//3] = 1          # one vertical line
    for d in range(min(w,h)): img[d][d] = 1      # one diagonal line
    return img

def flatten(img): return [p for row in img for p in row]

def rle_encode(bits):
    # write as (value, run-length) pairs: the "short code"
    out = []
    if not bits: return out
    cur, n = bits[0], 1
    for b in bits[1:]:
        if b == cur and n < 65535: n += 1
        else: out.append((cur, n)); cur, n = b, 1
    out.append((cur, n))
    return out

def rle_decode(pairs):
    bits = []
    for val, n in pairs: bits.extend([val]*n)
    return bits

img = make_drawing()
bits = flatten(img)
code = rle_encode(bits)
back = rle_decode(code)

# sizes: raw = 1 bit per pixel; code = each pair is 1 bit value + 16 bits length = 17 bits
raw_bits  = len(bits)
code_bits = len(code) * 17

print(f"drawing: {len(img)}x{len(img[0])} = {raw_bits} pixels (bits)")
print(f"compressed to {len(code)} codes = {code_bits} bits")
print(f"round-trip exact: {back == bits}")
print(f"size now: {code_bits*100//raw_bits}% of the original  (about {raw_bits//code_bits}x smaller)")
