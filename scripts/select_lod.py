"""Choose exactly one complete LOD per 150 m cell. Never layer a parent with its children."""
from mesh_data import *
def buckets(tiles):
 by={}
 for q in tiles:
  parent=Path(q['uri']).parent.name
  if parent=='temp0':parent=q['uri']
  by.setdefault(parent,[]).append(q)
 return by
coarse=buckets(dataset('detail'));fine=buckets(dataset('plus'))
tiles=dataset('west');more=[]
for k,group in coarse.items():
 if k in fine and all(pathof(r).exists() for r in fine[k]):
  group=fine[k]
  if len(group)>len(coarse[k]):more.append(k)
 assert all(pathof(r).exists() for r in group)
 tiles.extend(group)
assert len(set(x['uri'] for x in tiles))==len(tiles)
print('selected',len(tiles),'refined',more,flush=True)
(source/'chosen.json').write_text(json.dumps(tiles,indent=1))
