# Each color stands for a binary code (a codebook). How long can each code be?
import itertools
colors = ["red","green","blue","yellow","cyan","purple","white","black"]  # 8 colors
for code_len in [3, 4, 5]:
    codes = ["".join(p) for p in itertools.product("01", repeat=code_len)]
    book = {code: colors[i % len(colors)] for i, code in enumerate(codes)}   # give every code a color
    # receiver: sees a color, must recover the ONE code it stands for
    back = {}
    for code, col in book.items(): back.setdefault(col, []).append(code)
    clashes = sum(1 for v in back.values() if len(v) > 1)
    print(f"{code_len}-bit codes: {len(codes)} possible codes for {len(colors)} colors -> ", end="")
    if clashes == 0: print("works, every color = exactly one code")
    else:
        ex = next(v for v in back.values() if len(v) > 1)
        print(f"FAILS: {clashes} colors stand for 2+ codes, e.g. one color = {ex}")
