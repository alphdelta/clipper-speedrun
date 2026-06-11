import sys; sys.path.insert(0,'.'); sys.path.insert(0,'..')
from common import *
from agencies import AGENCIES
import pickle
HUB={a['id']:(a['hub'],a['hub_name'],a['name']) for a in AGENCIES}
def build(ag):
    zf=load(ag); svc=active(zf)
    routes={r['route_id']:((r.get('route_short_name','') or r.get('route_long_name','')).strip()) for r in reader(zf,'routes.txt')}
    trips={}
    for r in reader(zf,'trips.txt'):
        if r['service_id'] in svc: trips[r['trip_id']]=(r['route_id'],r.get('trip_headsign','').strip())
    stops={}
    for r in reader(zf,'stops.txt'):
        try: stops[r['stop_id']]=(r.get('stop_name','').strip(),float(r['stop_lat']),float(r['stop_lon']))
        except: pass
    seq={}
    for r in reader(zf,'stop_times.txt'):
        t=r['trip_id']
        if t not in trips: continue
        dep=r.get('departure_time') or r.get('arrival_time'); arr=r.get('arrival_time') or r.get('departure_time')
        if not dep: continue
        seq.setdefault(t,[]).append((int(r['stop_sequence']),r['stop_id'],t2m(dep),t2m(arr)))
    from collections import Counter
    cnt=Counter()
    for t,lst in seq.items():
        lst.sort()
        for sq,sid,dep,arr in lst[:-1]: cnt[sid]+=1
    h,hn,name=HUB[ag]
    cand=[(sid,c) for sid,c in cnt.items() if sid in stops and hav(h,(stops[sid][1],stops[sid][2]))<=2.0] or [(sid,c) for sid,c in cnt.items() if sid in stops]
    cand.sort(key=lambda x:-x[1]); board=cand[0][0]
    # For each trip passing board: record dep time and downstream stops (after board) as list of (arr_time,lat,lon,stop_id,name)
    deps=[]
    for t,lst in seq.items():
        lst.sort()
        idx=[i for i,(sq,sid,dp,ar) in enumerate(lst) if sid==board]
        if not idx: continue
        i=idx[0]
        if i>=len(lst)-1: continue
        dep=lst[i][2]; rid,hs=trips[t]
        down=[]
        for (sq,sid,dp,ar) in lst[i+1:]:
            if sid in stops:
                nm,la,lo=stops[sid]; down.append((ar,la,lo,sid,nm))
        if down:
            deps.append((dep,routes.get(rid,rid),hs,tuple(down)))
    deps.sort(key=lambda x:x[0])
    bn,bla,blo=stops[board]
    return {'name':name,'board_stop':board,'board_name':bn,'board_coords':(bla,blo),'deps':deps}
DB={}
order=['santarosa','smart','petaluma','sonomacounty','vine','vacaville','fast','soltrans','westcat','ggtransit','marin','ggferry','muni','sfbayferry','bart','actransit','countyconnection','tridelta','wheels','unioncity','dumbarton','samtrans','caltrain','vta']
for ag in order:
    DB[ag]=build(ag); print(f"{ag:16} board={DB[ag]['board_name'][:30]:30} deps={len(DB[ag]['deps'])}")
pickle.dump(DB,open('legs2.pkl','wb'))
