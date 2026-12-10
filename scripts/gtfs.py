import csv,zipfile,io,json,datetime,collections
from pathlib import Path
cfg=json.load(open('config/project.json'))
date=datetime.date.fromisoformat(cfg['date'])
z=zipfile.ZipFile(cfg['raw']+'/bmtc.zip')
stats={};errors=collections.Counter()
def read(t):
 f=io.TextIOWrapper(z.open(t+'.txt'),encoding='utf-8-sig',newline='')
 r=csv.reader(f);h=next(r);stats[t]={'schema':h,'rows':0}
 for row in r:
  stats[t]['rows']+=1
  yield row
def keyed(t,i=0):
 d={r[i]:r for r in read(t)}
 errors[t+'_duplicate_ids']=stats[t]['rows']-len(d)
 return d
a=keyed('agency');s=keyed('stops');r=keyed('routes');c=keyed('calendar');tr=keyed('trips',2)
stats['publisher']=list(read('feed_info'));stats['agency_data']=list(a.values())
day=date.strftime('%Y%m%d')
active={i for i,v in c.items() if v[-2]<=day<=v[-1] and v[date.weekday()+1]=='1'}
if 'calendar_dates.txt' in z.namelist():
 for i,d,e in read('calendar_dates'):
  if d==day:(active.add if e=='1' else active.discard)(i)
else:stats['calendar_dates']='absent'
stats['calendar_ranges']=sorted(set((v[-2],v[-1]) for v in c.values()))
stats['active_trips']=sum(v[1] in active for v in tr.values())
stats['directions']=collections.Counter(v[5] for v in tr.values())
errors['route_agency']=sum(v[1] not in a for v in r.values())
errors['bad_coordinates']=sum(not(-90<=float(v[4])<=90 and -180<=float(v[5])<=180) for v in s.values())
stats['stop_bbox']=[fn(float(v[i]) for v in s.values()) for fn in (min,max) for i in (5,4)]
sh={};last={};counts=collections.Counter()
for i,y,x,n,*_ in read('shapes'):
 n=int(n)
 if n<=sh.get(i,-1):errors['shape_sequence']+=1
 sh[i]=n
for v in tr.values():
 for k,test in [('trip_route',v[0] in r),('trip_calendar',v[1] in c),('trip_shape',v[6] in sh)]:
  if not test:errors[k]+=1
for i,arr,dep,j,n,*_ in read('stop_times'):
 n=int(n)
 if i not in tr:errors['unknown_trip']+=1
 if j not in s:errors['unknown_stop']+=1
 if n<=last.get(i,-1):errors['stop_sequence']+=1
 last[i]=n;counts[i]+=1
errors['short_trips']=sum(counts[i]<2 for i in tr)
stats.update(errors=errors,unique_shapes=len(sh),within_feed=stats['publisher'][0][3]<=day<=stats['publisher'][0][4])
json.dump(stats,open('results/validation/gtfs.json','w'),indent=2)
print({k:v.get('rows') for k,v in stats.items() if isinstance(v,dict)},errors,stats['active_trips'])
