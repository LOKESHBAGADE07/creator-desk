from pathlib import Path
import requests,hashlib,json
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
clips=[
('darkroom',10273775,'10273775-uhd_4096_2160_25fps.mp4','Ron Lach','https://www.pexels.com/video/a-person-developing-film-in-a-darkroom-10273775/'),
('lens',1787376,'1787376-hd_1920_1080_30fps.mp4','Miguel A. Padrinan','https://www.pexels.com/video/close-view-of-a-lens-of-a-camera-1787376/'),
('focus',10253357,'10253357-uhd_4096_2160_25fps.mp4','Ron Lach','https://www.pexels.com/video/extreme-close-up-of-a-person-adjusting-the-lens-on-a-film-camera-10253357/'),
('film',1908637,'1908637-hd_1920_1080_24fps.mp4','Athena Sandrini','https://www.pexels.com/video/person-holding-a-film-of-camera-1908637/'),
('phone',3569286,'3569286-uhd_3840_2160_24fps.mp4','RawFilm Stock Footage','https://www.pexels.com/video/woman-taking-video-with-her-phone-3569286/'),
('loading',10276467,'10276467-uhd_2160_4096_25fps.mp4','Ron Lach','https://www.pexels.com/video/a-person-loading-a-film-roll-on-a-camera-10276467/'),
('camera',18673491,'18673491-uhd_3840_2160_30fps.mp4','utopia 36','https://www.pexels.com/video/a-person-holding-a-camera-in-their-hands-18673491/'),
]
def get(row):
 name,id,file,credit,page=row
 p=ROOT/'assets'/f'{name}.mp4'
 if not p.exists():
  r=requests.get(f'https://videos.pexels.com/video-files/{id}/{file}',timeout=120);r.raise_for_status();p.write_bytes(r.content)
 print(name,p.stat().st_size,flush=True)
 return dict(file=p.name,source=page,credit=credit,license='Pexels License',license_url='https://www.pexels.com/license/',download_date='2026-11-04',purpose='Illustrative stock; not archival Kodak footage',sha256=hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(get,clips))
 (ROOT/'assets/rights.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
