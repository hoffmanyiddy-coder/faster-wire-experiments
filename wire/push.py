import random, math
random.seed(3)

def combo(levels, slots, noise, n=40000):
    ls=1.0/(levels-1) if levels>1 else 1.0
    ts=1.0/(slots-1)  if slots>1  else 1.0
    errors=0
    for _ in range(n):
        a=random.randint(0,levels-1); b=random.randint(0,slots-1)
        va=a*ls+random.gauss(0,noise); vb=b*ts+random.gauss(0,noise)
        ra=max(0,min(levels-1,round(va/ls))); rb=max(0,min(slots-1,round(vb/ts)))
        if ra!=a or rb!=b: errors+=1
    return errors/n

noise=0.08
print(f"noise = {noise}   (how far we can push one pulse)")
print(f"{'current x time':>16} {'combos':>7} {'bits/pulse':>11} {'vs on/off':>10} {'misread %':>10}")
best=None
for lv in [2,4,8]:
    for sl in [2,4,8]:
        combos=lv*sl; bits=math.log2(combos)
        e=combo(lv,sl,noise)
        tag=""
        # "safe" = under 5% misread; track the most bits that stays safe
        if e<0.05 and (best is None or bits>best[0]):
            best=(bits,lv,sl,e); tag="  <- safe sweet spot"
        print(f"{lv:>5} x {sl:<8} {combos:>7} {bits:>11.0f} {bits:>9.0f}x {e*100:>9.2f}%{tag}")
print(f"\nbest safe pulse: {best[1]} current-levels x {best[2]} time-slots "
      f"= {best[0]:.0f} bits/pulse at {best[3]*100:.1f}% misread")

# Can error-correction rescue a GREEDY pulse (8x8 = 6 bits but ~noisy)?
# Simple repeat-3 vote: send each pulse 3 times, take the majority.
def combo_repeat3(levels, slots, noise, n=40000):
    ls=1.0/(levels-1); ts=1.0/(slots-1); errors=0
    for _ in range(n):
        a=random.randint(0,levels-1); b=random.randint(0,slots-1)
        ras=[];rbs=[]
        for _ in range(3):
            va=a*ls+random.gauss(0,noise); vb=b*ts+random.gauss(0,noise)
            ras.append(max(0,min(levels-1,round(va/ls))))
            rbs.append(max(0,min(slots-1,round(vb/ts))))
        ra=max(set(ras),key=ras.count); rb=max(set(rbs),key=rbs.count)
        if ra!=a or rb!=b: errors+=1
    return errors/n

print("\n--- rescuing a GREEDY pulse with error-correction (send 3x, majority vote) ---")
for lv,sl in [(8,8),(8,4)]:
    raw=combo(lv,sl,noise); fixed=combo_repeat3(lv,sl,noise)
    bits=math.log2(lv*sl)
    eff=bits/3  # cost of sending 3 copies
    print(f"{lv}x{sl} = {bits:.0f} raw bits/pulse: misread {raw*100:5.1f}% -> with 3x vote {fixed*100:5.1f}%, "
          f"effective {eff:.1f} bits/pulse")
