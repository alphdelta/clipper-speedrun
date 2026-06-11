import zipfile,csv,io,os,datetime

DATE='20260610'  # Wednesday
DOW=datetime.datetime.strptime(DATE,'%Y%m%d').strftime('%A').lower()

def reader(zf,name):
    return csv.DictReader(io.TextIOWrapper(zf.open(name),'utf-8-sig'))

def active_services(zf,date,dow):
    names=zf.namelist(); active=set()
    if 'calendar.txt' in names:
        for r in reader(zf,'calendar.txt'):
            if r['start_date']<=date<=r['end_date'] and r.get(dow)=='1':
                active.add(r['service_id'])
    if 'calendar_dates.txt' in names:
        for r in reader(zf,'calendar_dates.txt'):
            if r['date']==date:
                if r['exception_type']=='1': active.add(r['service_id'])
                elif r['exception_type']=='2': active.discard(r['service_id'])
    return active

def t2m(t):
    h,m,s=t.split(':'); return int(h)*60+int(m)+int(s)/60

def hhmm(m):
    if m is None: return '--'
    h=int(m//60); mm=int(m%60); return f"{h:02d}:{mm:02d}"

rows=[]
GTFS_DIR=os.environ.get('GTFS_DIR','gtfs511')
for z in sorted(os.listdir(GTFS_DIR)):
    ag=z[:-4]; zf=zipfile.ZipFile(f'{GTFS_DIR}/{z}'); names=zf.namelist()
    svc=active_services(zf,DATE,DOW)
    # route types
    rtypes={}
    if 'routes.txt' in names:
        for r in reader(zf,'routes.txt'): rtypes[r['route_id']]=r.get('route_type','')
    trip_route={}; trips=set()
    for r in reader(zf,'trips.txt'):
        if r['service_id'] in svc:
            trips.add(r['trip_id']); trip_route[r['trip_id']]=r.get('route_id','')
    mn=mx=None; ntrip_with_stops=set()
    # stream stop_times
    for r in reader(zf,'stop_times.txt'):
        if r['trip_id'] in trips:
            dep=r.get('departure_time') or r.get('arrival_time')
            if not dep: continue
            m=t2m(dep); ntrip_with_stops.add(r['trip_id'])
            if mn is None or m<mn: mn=m
            if mx is None or m>mx: mx=m
    used_types=sorted(set(rtypes.get(trip_route[t],'') for t in ntrip_with_stops))
    rows.append((ag,len(svc),len(trips),hhmm(mn),hhmm(mx),','.join(used_types)))
    print(f"{ag:12} svc={len(svc):>3} trips={len(trips):>5} span={hhmm(mn)}..{hhmm(mx)} rtypes={','.join(used_types)}")

print("\nDATE",DATE,DOW)
