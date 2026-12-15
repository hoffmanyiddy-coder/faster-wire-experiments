# A warehouse robot whose every move comes from a 512-entry RULE TABLE (the "rule chip"):
# sensors -> 9-bit scenario number -> action. Compares the rule chip alone against the
# rule chip plus a route planner that runs only when a new target is needed.
# Scenario bits: front/left/right blocked, item here, carrying, at home, battery low,
#                goal direction (0 ahead, 1 left, 2 right, 3 behind).
# Run:  python3 hybrid.py          (simulation)
#       python3 hybrid.py --table  (print the table, used by make_chip.py)
import random
from collections import deque
FWD,LEFT,RIGHT,PICK,DROP,CHARGE = range(6)
def rule(s):
    fb,lb,rb = s>>8&1, s>>7&1, s>>6&1
    item,carry,home,low = s>>5&1, s>>4&1, s>>3&1, s>>2&1
    goal = s&3
    if home and low:            return CHARGE
    if home and carry:          return DROP
    if item and not carry and not low: return PICK
    if goal==0 and not fb:      return FWD
    if goal==1 and not lb:      return LEFT
    if goal==2 and not rb:      return RIGHT
    if goal==3:                 return RIGHT        # goal behind: turn around
    if not fb:                  return FWD
    if not rb:                  return RIGHT
    return LEFT
TABLE=[rule(s) for s in range(512)]
DIRS=[(0,-1),(1,0),(0,1),(-1,0)]
import sys
if __name__=="__main__" and "--table" in sys.argv:
    print(" ".join(str(a) for a in TABLE)); sys.exit()

def distances(goal, walls, N):            # the planner: shortest-route map to the goal
    d={goal:0}; q=deque([goal])
    while q:
        p=q.popleft()
        for a,b in DIRS:
            n=(p[0]+a,p[1]+b)
            if n not in walls and n not in d and 0<=n[0]<N and 0<=n[1]<N: d[n]=d[p]+1; q.append(n)
    return d

def run(seed, obstacles, planner, steps=3000, N=15):
    rnd=random.Random(seed)
    walls={(x,y) for x in range(N) for y in range(N) if x in(0,N-1) or y in(0,N-1)}
    walls|={(rnd.randint(2,N-3),rnd.randint(2,N-3)) for _ in range(obstacles)}
    home=(1,1); walls.discard(home); walls.discard((2,1)); walls.discard((1,2))
    free=[(x,y) for x in range(N) for y in range(N) if (x,y) not in walls and (x,y)!=home]
    items=set(rnd.sample(free,8))
    reach=distances(home,walls,N); reachable=len([i for i in items if i in reach])
    pos=home; h=1; carry=0; bat=100; delivered=0; dead=0; plans=0; moves=0
    goal_pos=None; field=None; home_field=reach
    for t in range(steps):
        if not [i for i in items if i in reach] and not carry: break
        if planner:
            low = bat < home_field.get(pos,99) + 6          # planner: "can I still make it home?"
        else:
            low = bat < 35
        if carry or low: new_goal=home
        else:
            cands=[i for i in items if i in reach]
            if planner:
                if goal_pos in cands: new_goal=goal_pos          # keep current target, no replanning
                else: new_goal=min(cands,key=lambda p:distances(p,walls,N).get(pos,999)); plans+=len(cands)
            else: new_goal=min(cands,key=lambda p:abs(p[0]-pos[0])+abs(p[1]-pos[1]))
        if planner and new_goal!=goal_pos:
            field=distances(new_goal,walls,N); plans+=1
        goal_pos=new_goal
        if planner:   # next step = neighbour that is closer on the route map
            want=[i for i,(a,b) in enumerate(DIRS) if field.get((pos[0]+a,pos[1]+b),999) < field.get(pos,999)]
        else:         # no planner: just head straight at the goal
            dx,dy=goal_pos[0]-pos[0],goal_pos[1]-pos[1]
            want=[i for i,(a,b) in enumerate(DIRS) if (a and a*dx>0) or (b and b*dy>0)]
        g=3
        if h in want: g=0
        elif (h-1)%4 in want: g=1
        elif (h+1)%4 in want: g=2
        blk=lambda d:(pos[0]+DIRS[d][0],pos[1]+DIRS[d][1]) in walls
        s=(blk(h)<<8)|(blk((h-1)%4)<<7)|(blk((h+1)%4)<<6)|((pos in items)<<5)|(carry<<4)|((pos==home)<<3)|(low<<2)|g
        a=TABLE[s]; moves+=1                                   # rule chip decides
        if a==FWD: pos=(pos[0]+DIRS[h][0],pos[1]+DIRS[h][1]); bat-=1
        elif a==LEFT: h=(h-1)%4
        elif a==RIGHT: h=(h+1)%4
        elif a==PICK: items.discard(pos); carry=1
        elif a==DROP: carry=0; delivered+=1
        elif a==CHARGE: bat=100
        if bat<=0: dead=1; break
    return delivered, reachable, dead, plans, moves

if __name__=="__main__":
  for obs in [18,40,70]:
      print(f"== {obs} obstacles, 50 warehouses ==")
      for planner in [False,True]:
          D=R=dead=P=M=0
          for seed in range(50):
              d,r,x,p,m=run(seed,obs,planner); D+=d; R+=r; dead+=x; P+=p; M+=m
          name="rule chip + planner" if planner else "rule chip only     "
          extra=f", planner ran {P} times vs {M} chip decisions ({100*P/M:.1f}%)" if planner else ""
          print(f"  {name}: {D} of {R} reachable boxes ({100*D/R:.0f}%), {dead} ran out of battery{extra}")
