from osgeo import ogr
import numpy as np,re,json,collections
ogr.UseExceptions()
d=ogr.Open('data/processed/study.gpkg');l=d.GetLayerByName('roads')
nodes={};edges=[];seen=collections.Counter()
exclude={'construction','proposed','motorway','motorway_link','raceway','abandoned','services','rest_area','disused','bus_guideway','busway'}
for f in l:
 tags=dict(re.findall(r'"([^"]+)"=>"([^"]*)"',f['other_tags'] or ''))
 h=f['highway'];foot=tags.get('foot','');access=tags.get('access','')
 if h in exclude or foot in ('private','no','use_sidepath') or (access in ('private','no','customers','permit') and foot not in ('yes','designated','permissive')) or (h in ('trunk','trunk_link','cycleway') and foot not in ('yes','designated','permissive')):
  seen['excluded']+=1;continue
 seen['candidate_ways']+=1
 coords=f.GetGeometryRef().GetPoints()
 prev=None
 for x,y in coords:
  i=nodes.setdefault((x,y),len(nodes))
  if prev is not None and i!=prev:edges.append((prev,i,f.GetFID()))
  prev=i
xy=np.asarray(list(nodes));del nodes
e=np.asarray(edges,dtype='int32');del edges
length=np.linalg.norm(xy[e[:,0]]-xy[e[:,1]],axis=1);assert length.min()>0
np.savez_compressed('data/processed/walk_candidates.npz',xy=xy,edges=e,length_m=length)
seen.update(nodes=len(xy),segments=len(e),junctions=int((np.bincount(e[:,:2].ravel())>=3).sum()))
print(seen);json.dump(seen,open('results/validation/topology.json','w'),indent=2)
