"""Public HKUST references for visual analysis. Do not pack photos in the .blend."""
from pathlib import Path
import sys,re,json,urllib.request as u,urllib.parse as url
from concurrent.futures import ThreadPoolExecutor
out=Path(__file__).resolve().parents[1]/'check/research'
out.mkdir(exist_ok=True)
pages={'F%d'%i:'https://lbcone.hkust.edu.hk/floorplans/floor/'+str(i) for i in range(1,7)}
pages.update(dict(indoors='https://portal.csdi.gov.hk/csdi-webpage/apidoc/3d-indoor-map-api',outdoors='https://portal.csdi.gov.hk/csdi-webpage/apidoc/3d-visualisation-map-api',list3d='https://data.gov.hk/en-data/api/3/action/package_show?id=hk-landsd-openmap-3d-indoor-map',rooms='https://shrl.hkust.edu.hk/residential-halls/ug/ughall1',beds='https://shrl.hkust.edu.hk/apply-for-housing/ug/number-of-hall-places-and-room-types',shaw='https://shaw-auditorium.hkust.edu.hk/floor-plans',sha='https://cdo.hkust.edu.hk/projects/shaw-auditorium',ias='https://ias.hkust.edu.hk/about-us/our-facilities',lib='https://library.hkust.edu.hk/facilities-space/space',lib360='https://libguides.hkust.edu.hk/getstarted/360tour',libnews='https://library.hkust.edu.hk/news-events/news/notes-library-issue-no-137-september-2025',atrium='https://shss.hkust.edu.hk/',cmo='https://cmo.hkust.edu.hk/venue-photos',plan='https://sen.hkust.edu.hk/page.php?sid=6',cdo='https://cdo.hkust.edu.hk/downloads',atrium2='https://commons.wikimedia.org/wiki/File:HKUST_Jockey_Club_Atrium_2017.jpg',lib2='https://learningspacedesignanddevelopment.blogspot.com/2012/05/hong-kong-university-of-science-and.html'))
def fetch(item):
 k,v=item;p=out/k
 if p.exists():return
 try:
  with u.urlopen(v,timeout=19) as r:d=r.read()
  if len(d)>500:p.write_bytes(d)
  print(k,len(d),flush=True)
 except Exception as ex:print(k,type(ex).__name__,getattr(ex,'code',''),flush=True)
if __name__=='__main__':
 (out/'pages.json').write_text(json.dumps(pages,indent=1))
 urls=pages if len(sys.argv)<2 else json.loads((out/sys.argv[1]).read_bytes())
 with ThreadPoolExecutor(7) as pool:list(pool.map(fetch,urls.items()))
