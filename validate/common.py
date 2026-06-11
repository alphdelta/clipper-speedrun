import zipfile,csv,io,math,datetime
ID2FILE={'actransit':'actransit','bart':'bart','caltrain':'caltrain','countyconnection':'county_conn','dumbarton':'dumbarton','fast':'fast','ggferry':'gg_ferry','ggtransit':'ggt','marin':'marin','muni':'muni','petaluma':'petaluma','samtrans':'samtrans','santarosa':'santa_rosa','sfbayferry':'sf_ferry','smart':'smart','soltrans':'soltrans','sonomacounty':'sonoma_ct','tridelta':'tridelta','unioncity':'unioncity','vacaville':'vacaville','vine':'vine','vta':'vta','westcat':'westcat','wheels':'wheels'}
import os
GTFS_DIR=os.environ.get('GTFS_DIR','gtfs511')
DATE='20260610'; DOW='wednesday'
def reader(zf,n): return csv.DictReader(io.TextIOWrapper(zf.open(n),'utf-8-sig'))
def hav(a,b):
    R=3958.8;la1,lo1,la2,lo2=map(math.radians,[a[0],a[1],b[0],b[1]])
    d=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(d))
def t2m(t):
    h,m,s=t.split(':');return int(h)*60+int(m)+int(s)/60
def hhmm(m):
    if m is None:return'--'
    h=int(m//60)%48;mm=int(round(m%60));return f"{h:02d}:{mm:02d}"
def dt(m):
    if m is None:return'--'
    day=int(m//1440)+1;tod=m%1440;h=int(tod//60);mm=int(round(tod%60))
    if mm==60:h+=1;mm=0
    return f"D{day} {h:02d}:{mm:02d}"
def active(zf):
    a=set();nm=zf.namelist()
    if 'calendar.txt' in nm:
        for r in reader(zf,'calendar.txt'):
            if r['start_date']<=DATE<=r['end_date'] and r.get(DOW)=='1':a.add(r['service_id'])
    if 'calendar_dates.txt' in nm:
        for r in reader(zf,'calendar_dates.txt'):
            if r['date']==DATE:
                if r['exception_type']=='1':a.add(r['service_id'])
                else:a.discard(r['service_id'])
    return a
def load(ag):
    f=ID2FILE.get(ag,ag);zf=zipfile.ZipFile(f'{GTFS_DIR}/{f}.zip');return zf
