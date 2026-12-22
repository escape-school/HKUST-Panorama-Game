from fetch import *
from concurrent.futures import ThreadPoolExecutor,as_completed
def choose(x,level):
 path=x.get('content',{}).get('uri',x.get('content',{}).get('url',''))
 if not x.get('children') or (level==0 and path) or ('_L'+str(level)+'_' in path):
  if path: yield path.lstrip('./')
 else:
  for c in x['children']:yield from choose(c,level)
def group(label,k,levels):
 q={i.filename:i for i in getindex(k)}
 jobs=[]
 for n,l in levels.items():
  tile=k+'-'+str(n)
  entry(q[tile+'/tileset.json'])
  model=json.loads((folder/tile/'tileset.json').read_bytes())
  jobs.extend([q[tile+'/'+name] for name in choose(model['root'],l)])
 out=folder/(label+'.json')
 out.write_text(json.dumps(dict(sheet=G[k],levels=levels,entries={i.filename:'%08x'%i.CRC for i in jobs}),indent=2),encoding='utf8')
 return jobs
groups={
'main':('12-NW-6C',{1:18,2:18,7:18,6:18,3:17,8:17,12:17,11:17,13:17,4:16,5:16,9:16,10:16,14:16,15:16,16:16,17:16,18:16,19:16,20:16}),
'north':('12-NW-6A',{16:17,17:17,18:16,19:16,20:16,11:16,12:16,13:16,14:16,15:16,6:0,7:0,8:0,9:0,10:0,1:0,2:0,3:0,4:0,5:0}),
'west':('11-NE-10D',{n:0 for n in [5,10,15,20,4,9,14,19]}),
'nw':('11-NE-10B',{n:0 for n in [20,15,10,5,19,14,9,4]}),
'south':('12-NW-11A',{n:0 for n in range(1,11)}),
'east':('12-NW-6D',{n:0 for n in [1,6,11,16,2,7,12,17]}),
'fine':('12-NW-6C',{1:19,2:19,7:19})
}
def batch(label,workers):
 k,levels=groups[label]
 q={i.filename:i for i in getindex(k)}
 with ThreadPoolExecutor(workers) as pool:
  list(pool.map(entry,[q[k+'-'+str(n)+'/tileset.json'] for n in levels]))
  jobs=group(label,k,levels)
  print(label,len(jobs),sum(i.file_size for i in jobs),flush=True)
  list(pool.map(entry,jobs))
 print('COMPLETE',label,flush=True)
if __name__=='__main__':
 for label in sys.argv[2:]:batch(label,int(sys.argv[1]))
