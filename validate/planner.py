import sys,pickle,random,math,time; sys.path.insert(0,'.')
from common import hav,hhmm
DB=pickle.load(open('legs2.pkl','rb'))
AGS=list(DB.keys())
SPEED=30.0; BUF=8
def transfer(p,q):
    if p is None: return 0.0
    return max(BUF, hav(p,q)/SPEED*60+BUF)
def next_dep(ag,t):
    d=DB[ag]['deps']
    for x in d:
        if x[0]>=t: return x
    return None
def evaluate(order,start):
    pos=None;t=start;infeas=0;legs=[]
    for k,ag in enumerate(order):
        bc=DB[ag]['board_coords']; tb=t+transfer(pos,bc)
        nd=next_dep(ag,tb)
        if nd is None:
            # No trip available after arrival at the boarding stop: infeasible.
            # Can't ride, so don't advance the clock or move position.
            infeas+=1
            legs.append((ag,DB[ag]['deps'][-1][0],DB[ag]['deps'][-1][1],
                         DB[ag]['deps'][-1][2],tb,'NO TRIP',False))
            continue
        dep,route,hs,down=nd
        if k+1<len(order):
            nb=DB[order[k+1]]['board_coords']; best=None
            for (arr,la,lo,sid,nm) in down:
                ready=arr+transfer((la,lo),nb)
                if best is None or ready<best[0]: best=(ready,arr,la,lo,sid,nm)
            _,arr,la,lo,sid,nm=best
        else: arr,la,lo,sid,nm=down[min(3,len(down)-1)]
        legs.append((ag,dep,route,hs,arr,nm,True)); t=arr;pos=(la,lo)
    return infeas,t-start,legs
def cost(order,start):
    inf,ms,_=evaluate(order,start); return inf*1000000+ms
seed=['santarosa','smart','petaluma','sonomacounty','vine','vacaville','fast','soltrans','westcat','ggtransit','marin','ggferry','muni','sfbayferry','bart','actransit','countyconnection','tridelta','wheels','unioncity','dumbarton','samtrans','caltrain','vta']
random.seed(12); best=None; t0=time.time()
for start in [5*60,5*60+30,6*60,6*60+30,7*60]:
    for restart in range(4):
        cur=seed[:] if restart==0 else random.sample(AGS,len(AGS))
        cc=cost(cur,start);bcur=cur[:];bc=cc;T=300.0
        for it in range(12000):
            i,j=random.sample(range(24),2);no=cur[:]
            if random.random()<0.5: no[i],no[j]=no[j],no[i]
            else: x=no.pop(i);no.insert(j,x)
            nc=cost(no,start)
            if nc<cc or random.random()<math.exp(-(nc-cc)/max(T,1e-3)): cur=no;cc=nc
            if cc<bc:bc=cc;bcur=cur[:]
            T*=0.9990
        inf,ms,_=evaluate(bcur,start)
        if best is None or (inf,ms)<(best[0],best[1]): best=(inf,ms,start,bcur)
    print(f"start {hhmm(start)} done, best so far inf={best[0]} ms={best[1]/60:.2f}h  ({time.time()-t0:.0f}s)",flush=True)
inf,ms,start,order=best
print(f"\nBEST: infeasible={inf} makespan={ms/60:.2f}h start {hhmm(start)} end {hhmm(start+ms)}\n")
_,_,legs=evaluate(order,start)
for i,(ag,dep,route,hs,arr,nm,feas) in enumerate(legs,1):
    print(f"{i:2} {ag:16} brd {hhmm(dep)} [{str(route)[:12]:12}] -> {hhmm(arr)} @ {str(nm)[:24]:24}{'' if feas else '  <-- INFEASIBLE'}")
pickle.dump((order,start),open('best_order.pkl','wb'))
