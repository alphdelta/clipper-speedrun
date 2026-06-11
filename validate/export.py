import sys,pickle,json; sys.path.insert(0,'.')
from common import hav
DB=pickle.load(open('legs2.pkl','rb'))
SPEED=30.0;BUF=8
NAME={ag:DB[ag]['name'] for ag in DB}
LASTBOARD={ag:DB[ag]['deps'][-1][0] for ag in DB}
FIRSTBOARD={ag:DB[ag]['deps'][0][0] for ag in DB}
def hhmm(m):
    m=int(round(m)); h=(m//60); mm=m%60; return f"{h:02d}:{mm:02d}"
def transfer(p,q):
    if p is None:return 0.0
    return max(BUF,hav(p,q)/SPEED*60+BUF)
def next_dep(ag,t):
    for x in DB[ag]['deps']:
        if x[0]>=t:return x
    return None
def plan(order,start):
    pos=None;t=start;legs=[]
    for k,ag in enumerate(order):
        bc=DB[ag]['board_coords'];tb=t+transfer(pos,bc)
        nd=next_dep(ag,tb); dep,route,hs,down=nd
        if k+1<len(order):
            nb=DB[order[k+1]]['board_coords'];best=None
            for (arr,la,lo,sid,nm) in down:
                ready=arr+transfer((la,lo),nb)
                if best is None or ready<best[0]:best=(ready,arr,la,lo,sid,nm)
            _,arr,la,lo,sid,nm=best
        else:
            arr,la,lo,sid,nm=down[min(3,len(down)-1)]
        legs.append({'ag':ag,'name':NAME[ag],'route':route,'headsign':hs,
            'board_stop':DB[ag]['board_name'],'board_time':dep,'arrive_board':tb,
            'alight_stop':nm,'alight_time':arr,'last_board':LASTBOARD[ag]})
        t=arr;pos=(la,lo)
    return legs
B=['santarosa','smart','petaluma','sonomacounty','vine','vacaville','fast','soltrans','westcat','ggtransit','marin','ggferry','muni','sfbayferry','bart','actransit','unioncity','dumbarton','countyconnection','tridelta','wheels','samtrans','caltrain','vta']
legs=plan(B,5*60+30)
# attach wait-to-next
for i,l in enumerate(legs):
    if i+1<len(legs):
        l['wait_next']=legs[i+1]['arrive_board']-l['alight_time']
    else: l['wait_next']=None
out={'date':'2026-06-10','dow':'Wednesday','start':'05:30','end':hhmm(legs[-1]['alight_time']),
     'makespan_h':round((legs[-1]['alight_time']-330)/60,2),'legs':[]}
for i,l in enumerate(legs,1):
    out['legs'].append({'n':i,'id':l['ag'],'agency':l['name'],'route':str(l['route']),'headsign':l['headsign'],
       'board':l['board_stop'],'depart':hhmm(l['board_time']),'alight':l['alight_stop'],
       'arrive':hhmm(l['alight_time']),'last_trip':hhmm(l['last_board']),
       'wait_to_next_min':None if l['wait_next'] is None else int(round(l['wait_next']))})
json.dump(out,open('../itinerary.json','w'),indent=2)
# per-agency service spans (boarding-hub-specific) for the PDF
spans={ag:{'first':hhmm(FIRSTBOARD[ag]),'last':hhmm(LASTBOARD[ag]),
           'board':DB[ag]['board_name']} for ag in DB}
json.dump(spans,open('../spans.json','w'),indent=1)
print("wrote ../itinerary.json and ../spans.json")
