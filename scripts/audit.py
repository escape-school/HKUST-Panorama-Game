from pathlib import Path
import json,csv,collections,hashlib,os,sys
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];base=root/'审查'
os.chdir(base)
order=['室外','岸线复核','北岸','沙滩','室内4','室内5','室内反向','室内门厅','室内灰模','BIM','分离核对','首版','室内首测','室内']
inventory={};all_rows=[];catalog=[];objects={};stats=[];counts=collections.Counter();seen=0;paths=set()
def report(file,rows,header):
 with open(file,'w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
def track(k,ob):
 return (k,ob['name'])
for folder in ['室内5','岸线复核','BIM']:
 d=Path(folder)
 if (d/'objects.json').is_file():
  m=json.loads((d/'objects.json').read_bytes());sector='室内' if folder=='室内5' else '室外' if folder=='岸线复核' else 'BIM'
  for i,x in m.items():inventory[track(sector,x)]=x
for label in order:
 d=Path(label);by=collections.defaultdict(list)
 if not (d/'objects.json').is_file():continue
 m=json.loads((d/'objects.json').read_bytes())
 for f in sorted(d.glob('*_*.json')):
  r=json.loads(f.read_bytes());p=d/r['jpg']
  assert p.exists()
  if '--full' in sys.argv:assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
  with Image.open(p) as im:assert im.size==tuple(r['size'])
  sector='BIM' if label=='BIM' else ('室内' if label.startswith('室内') else '室外')
  # Forensic dump uses only the final version of each zone, plus targeted extra cameras.
  code=p.stem.split('_')[0]
  accepted=label not in ('室内首测','首版','室内') and not (label=='室内4' and code in ['H','K','L6'])
  valid=0;chips=[]
  for i,n in r['pixels'].items():
   ob=m[i];key=track(sector,ob);chips.append(i+'='+str(n))
   if not accepted or key not in inventory:continue
   if label=='岸线复核' and '北侧沙滩' in ob['name']:continue
   if label=='室内4' and (ob['name'].startswith(('LG5','一舍','双人房','茶水间'))):continue
   obj=objects.setdefault(key,[0,0,0,0,0,0,''])
   isolated=label=='分离核对'
   if isolated:obj[2]+=1;obj[3]+=int(n>=16)
   else:obj[0]+=1;obj[1]+=int(n>=16)
   if n>obj[4] and not isolated:obj[4]=n;obj[6]=p.as_posix()
   obj[5]=max(obj[5],n)
   valid+=int(n>=16)
  kind='材质'
  if label=='BIM':kind='BIM 分色'
  if r['clay'] and (sector=='室外' or label=='室内灰模'):kind='灰模'
  if label=='分离核对':kind='分离灰模'
  if label=='室内4' and code in ['H','K','L6']:kind+=' · 改前'
  assert p not in paths;paths.add(p)
  name=r['zone']
  if code=='X' and label=='室内反向':name='图书馆 LG4 西侧圆桌'
  if code=='L6' and label.startswith('室内'):name='图书馆 LG5'
  if p.stem.startswith('13_') and label=='沙滩':name='北滩补口'
  counts[label]+=1
  all_rows.append([label,code,r['round'],name,p.as_posix(),*r['size'],kind,round(r['lens'],4),*[round(x,4) for x in r['eye']+r['target']],len(chips),valid,' '.join(chips),r['sha256'],'是' if accepted else '对照'])
  by[code].append([p.as_posix(),r['round'],kind,round(r['lens'],1),len(chips),name])
 for k,arr in by.items():
  catalog.append([label,k,arr[0][-1],arr])
  if len(arr)>=30 and '--sheets' in sys.argv:
   w=336;h=189
   out=Image.new('RGB',(5*w,6*(h+24)+72),(12,29,42));draw=ImageDraw.Draw(out)
   draw.text((15,13),label+'     /     '+k+'     '+arr[0][-1],fill='#eaf3f8',font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',26))
   for n,q in enumerate(arr[:30]):
    x=n%5*w;y=n//5*(h+24)+65
    with Image.open(q[0]) as im:out.paste(im.resize((w-3,h-2)),(x,y))
    draw.text((x+5,y+h),str(n+1).zfill(2)+'    '+q[2]+'    '+str(q[3])+' mm',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14),fill='#89d5cc')
   Path('联系表').mkdir(exist_ok=True);out.save('联系表/'+label+'_'+k+'.jpg',quality=88)
report('逐帧记录.csv',all_rows,['批次','机位','轮','区域','图像','宽','高','显示','焦距mm','眼E','眼N','眼Z','目标E','目标N','目标Z','命中数','有效对象数','本目录objects.json编号=像素','SHA256','纳入统计'])
by_type=collections.defaultdict(list)
for (k,name),x in inventory.items():
 a,b,c,d,peak,maximum,example=objects.get((k,name),[0,0,0,0,0,0,''])
 status='常规入镜≥30' if b>=30 else ('含分离检查≥30' if b+d>=30 else '可见不足30')
 stats.append([k,name,x['group'],a,b,c,d,peak,maximum,status,example,x['data'],x['lo'],x['hi']])
 by_type[k].append((a,b,c,d))
report('物体可见性.csv',stats,['类别','对象','集合','常规≥1像素','常规≥16像素','分离≥1像素','分离≥16像素','常规最大像素数','综合最大像素数','结论','示例','源图块','最小边界','最大边界'])
total={}
for k,v in by_type.items():
 total[k]=dict(objects=len(v),natural1=sum(a>=30 for a,b,c,d in v),natural16=sum(b>=30 for a,b,c,d in v),including_isolated16=sum(b+d>=30 for a,b,c,d in v),including_isolated1=sum(a+c>=30 for a,b,c,d in v))
summary={'counts':dict(counts),'images':len(all_rows),'unique_hashes':len(set(r[-2] for r in all_rows)),'objects':total,'short':[r[:2] for r in stats if r[9]=='可见不足30']}
Path('统计.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(summary,ensure_ascii=False)[:1330])
text=(root/'scripts/index.html').read_text(encoding='utf8')
Path('打开检查图.html').write_text(text.replace('/*TABLE*/[]',json.dumps(catalog,ensure_ascii=False)).replace('/*STATS*/{}',json.dumps(summary,ensure_ascii=False)),encoding='utf8')
