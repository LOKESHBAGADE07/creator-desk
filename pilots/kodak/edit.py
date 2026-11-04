"""Footage-led documentary pilot, original data cards and Hindi timed narration."""
import hashlib,json,math,re,shutil,subprocess,sys,wave
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent.parent
sys.path.insert(0,str(ROOT.parent/'orbit-cloud'))
from film_voice import soundtrack,FPS
from longfilm import verify_cut
OUT=BASE/'outputs/Brand-Ki-File/Kodak';OUT.mkdir(parents=True,exist_ok=True)
ART=ROOT/'edit-v3';ART.mkdir(exist_ok=True)
FF=imageio_ffmpeg.get_ffmpeg_exe()
FONT=ROOT.parent/'orbit-cloud/longform/fonts/Devanagari.ttf'
shutil.copyfile(FONT,ART/'Devanagari.ttf')
DATA=json.loads((ROOT/'episode.json').read_text(encoding='utf-8'))
YELLOW='#ffe14c';WHITE='#f4f0e7';GRAY='#a7adb7';BG='#10151c'
def font(n):return ImageFont.truetype(str(FONT),n)
def run(args):
 r=subprocess.run([FF,'-hide_banner','-v','error','-nostdin','-y',*args],capture_output=True)
 if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace')[-2200:])
def wrap(text,width,size):
 text=text.replace('→',' / ').replace('≠','vs')
 f=font(size);d=ImageDraw.Draw(Image.new('RGB',(1,1)));lines=['']
 for word in text.split():
  trial=(lines[-1]+' '+word).strip()
  if d.textlength(trial,font=f)>width and lines[-1]:lines.append(word)
  else:lines[-1]=trial
 return lines
def block(d,text,xy,width,size,fill=WHITE,gap=1.22):
 x,y=xy
 for line in wrap(text,width,size):d.text((x,y),line,font=font(size),fill=fill);y+=size*gap
 return y
def graphic(section,w,h,variant=0):
 im=Image.new('RGB',(w,h),BG);d=ImageDraw.Draw(im);sc=w/1920
 m=int(w*.065);top=int(h*.15)
 d.text((m,int(h*.06)),'BRAND KI FILE   /   KODAK',font=font(int(w*.019)),fill=YELLOW)
 d.line((m,top-12,w-m,top-12),fill='#36404b',width=2)
 v=section['visual'];title_size=int(w*.04 if w>h else w*.061)
 bottom=block(d,section['headline'],(m,top),w-2*m,title_size)
 y=max(bottom+35,int(h*.34))
 if v=='years':
  for i,(year,note) in enumerate([('1975','Digital camera invention'),('2012','Chapter 11 filing')]):
   x=m if w<h else m+i*(w//2)
   yy=y+i*int(h*.20) if w<h else y
   d.text((x,yy),year,font=font(int(w*.12 if w>h else w*.15)),fill=YELLOW if i==0 else WHITE)
   d.text((x,yy+int(w*.15 if w<h else w*.12)),note,font=font(int(w*.026 if w>h else w*.036)),fill=GRAY)
 elif v=='digital':
  d.text((m,y),'$3.215B',font=font(int(w*.12 if w>h else w*.15)),fill=YELLOW)
  yy=y+int(w*.16)
  yy=block(d,'Consumer Digital Imaging Group',(m,yy),w-2*m,int(w*.035),WHITE)
  yy=block(d,'2005 sales / NOT profit',(m,yy+20),w-2*m,int(w*.03),GRAY)
  block(d,'Source: Kodak 2006 Form 10-K',(m,yy+30),w-2*m,int(w*.022 if w>h else w*.033),GRAY)
 elif v=='chart':
  size=int(w*.024 if w>h else w*.037)
  rows=[('Film & photofinishing',7.051,4.156),('Consumer digital',2.366,2.920)]
  bw=w-2*m;maxval=7.5
  barh=int(h*.037);yy=y
  for name,a,b in rows:
   d.text((m,yy),name,font=font(size),fill=WHITE);yy+=size+20
   for year,val,color in [('2004',a,'#65758a'),('2006',b,YELLOW)]:
    d.rectangle((m,yy,m+bw*.72*val/maxval,yy+barh),fill=color)
    d.text((m+bw*.74,yy),f'{year}  {val:.3f}',font=font(size),fill=WHITE)
    yy+=barh+18
   yy+=35
  d.text((m,yy),'USD billion / sales, not profit',font=font(size),fill=GRAY)
 elif v=='model':
  for i,(a,b) in enumerate([('FILM','Buy → shoot → develop → repeat'),('DIGITAL','Shoot → view → delete → retry')]):
   yy=y+i*int(h*.19)
   d.text((m,yy),a,font=font(int(w*.045)),fill=YELLOW)
   block(d,b,(m,yy+int(w*.06)),w-2*m,int(w*.03 if w>h else w*.04))
 elif v=='research':
  yy=block(d,'Demand timing',(m,y),w-2*m,int(w*.065),YELLOW)
  yy=block(d,'Transition costs',(m,yy+20),w-2*m,int(w*.065))
  yy=block(d,'Signals from the old business',(m,yy+20),w-2*m,int(w*.045),GRAY)
 elif v=='end':
  yy=block(d,'01   Can we build it?',(m,y),w-2*m,int(w*.052),YELLOW)
  yy=block(d,'02   Will customers pay?',(m,yy+25),w-2*m,int(w*.052))
  block(d,'03   Can the business sustain it?',(m,yy+25),w-2*m,int(w*.052))
 d.text((m,int(h*(.82 if w>h else .70))),section['label'].replace('→','to'),font=font(int(w*.018 if w>h else w*.025)),fill=GRAY)
 return im
def overlay(section,w,h,kind):
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
 d.rectangle((0,0,w,110 if w>h else 155),fill=(6,10,16,175))
 m=int(w*.055)
 d.text((m,30 if w>h else 60),'BRAND KI FILE',font=font(31 if w>h else 34),fill=YELLOW)
 d.text((w-int(w*.35),35 if w>h else 67),section['chapter'],font=font(23 if w>h else 22),fill=WHITE)
 if kind=='footage':
  y=int(h*.64 if w>h else h*.59)
  d.rectangle((0,y-24,w,h),fill=(6,10,16,180))
  block(d,section['headline'],(m,y),w-2*m,58 if w>h else 62)
  d.text((m,int(h*(.83 if w>h else .74))), 'ILLUSTRATIVE FOOTAGE / PEXELS',font=font(22 if w>h else 27),fill=GRAY)
 return im
def ass_time(t):
 cs=round(t*100);return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'
def render(sections,vertical=False):
 name='vertical' if vertical else 'film';tmp=ART/name;tmp.mkdir(exist_ok=True)
 w,h=(1080,1920) if vertical else (1920,1080)
 chapters=[{'name':s['chapter'],'shots':[s]} for s in sections]
 timeline,times,subs,duration=soundtrack(chapters,ROOT.parent/'models',ROOT/'voice-cache',tmp)
 (OUT/('reel.hi.srt' if vertical else 'captions.hi.srt')).write_text(subs,encoding='utf-8')
 family=font(30).getname()[0]
 ass=f'''[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{family},{52 if vertical else 50},&H00FFFFFF,&H000000FF,&H0010141A,&H70000000,0,0,0,0,100,100,0,0,1,2,1,2,{85 if vertical else 140},{85 if vertical else 140},{220 if vertical else 52},1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 cursor=0;tasks=[];idx=0;edl=[]
 for si,(chapter,s,cues,length) in enumerate(timeline):
  dur=length/FPS
  for count,caption in cues:
   words=caption.split();line=caption
   if len(words)>(10 if vertical else 16):
    mid=len(words)//2;line=' '.join(words[:mid])+r'\N'+' '.join(words[mid:])
   ass+=f'Dialogue: 0,{ass_time(cursor)},{ass_time(cursor+count/FPS)},Default,,0,0,0,,{line}\n';cursor+=count/FPS
  chunks=max(1,math.ceil(dur/6));segdur=dur/chunks
  for n in range(chunks):
   target=tmp/f'{idx:03}.mp4';idx+=1
   kind=s['visual'];shot=dict(s)
   # Short cutaways keep analysis cards readable without leaving one still up for 30s.
   usefoot=kind=='footage' or (n%3==2 and kind not in ('chart','digital'))
   ov=tmp/f'{idx:03}-overlay.png'
   overlay(s,w,h,'footage' if usefoot else kind).save(ov)
   if usefoot:
    clip=s.get('clips',['lens','darkroom','phone'])[(n+si)%len(s.get('clips',['lens','darkroom','phone']))]
    path=ROOT/'assets'/f'{clip}.mp4'
    inputs=['-stream_loop','-1','-i',str(path),'-loop','1','-i',str(ov)]
    crop=f'crop={w}:{h}:(iw-ow)*0.12:(ih-oh)/2' if vertical and clip=='phone' else f'crop={w}:{h}'
    filt=f'[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,{crop},setsar=1,fps=24,eq=contrast=1.04:saturation=0.88[v];[v][1:v]overlay=0:0:shortest=1[out]'
    edl.append(dict(section=si,clip=clip,duration=segdur,purpose='Illustrative footage'))
   else:
    art=tmp/f'{idx:03}-card.png';graphic(s,w,h,n).save(art)
    inputs=['-loop','1','-i',str(art)]
    filt=f'[0:v]fps=24,setsar=1[out]'
    edl.append(dict(section=si,graphic=kind,duration=segdur,purpose='Original analysis / sourced facts'))
   args=[*inputs,'-filter_complex',filt,'-map','[out]','-an','-t',f'{segdur:.4f}','-r','24','-c:v','libx264','-crf','18','-preset','veryfast','-threads','2','-pix_fmt','yuv420p',str(target)]
   tasks.append((target,args))
 def job(pair):
  path,args=pair
  if not path.exists():run(args)
 with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(job,tasks))
 (tmp/'concat.txt').write_text(''.join("file '"+p.as_posix()+"'\n" for p,_ in tasks),encoding='utf-8')
 (tmp/'captions.ass').write_text(ass,encoding='utf-8')
 # Relative subtitle paths avoid Windows drive-colon ambiguity in FFmpeg filters.
 cwd=Path.cwd()
 import os
 os.chdir(tmp)
 try:
  target=OUT/('reel.mp4' if vertical else 'film.mp4')
  run(['-f','concat','-safe','0','-i','concat.txt','-i','voice.wav','-vf',"subtitles=captions.ass:fontsdir=..",'-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf','18','-preset','veryfast','-threads','3','-c:a','aac','-b:a','192k','-af','loudnorm=I=-16:TP=-3:LRA=9,aresample=48000,alimiter=limit=0.70:level=false:latency=true','-t',f'{duration:.4f}','-movflags','+faststart',str(target)])
  verify_cut(target,repair_peak=True)
 finally:os.chdir(cwd)
 (OUT/(name+'-edit.json')).write_text(json.dumps(edl,indent=2),encoding='utf-8')
 print(name,'ready',round(duration,2),'seconds',flush=True)
 return duration,times

if __name__=='__main__':
 sec,times=render(DATA['sections']);rsec,_=render(DATA['short'],True)
 shutil.copyfile(ROOT/'episode.json',OUT/'episode.json')
 shutil.copyfile(ROOT/'assets/rights.json',OUT/'footage-rights.json')
 note=DATA['title']+'\n\nOriginal Hindi business analysis. Illustrative licensed stock footage. Synthetic Hindi narration.\n\n'
 note+='\n'.join(f'{int(t)//60}:{int(t)%60:02} {c}' for t,c in times)
 note+='\n\nResearch\n'+'\n'.join(k+'\n'+v for k,v in DATA['sources'].items())
 note+='\n\nAll footage is illustrative, not footage of Kodak staff, facilities or the 1975 prototype. Pexels licence and each contributor are recorded in footage-rights.json.\nPilot awaiting editorial review. No channel connected or publication scheduled.\n'
 (OUT/'description.txt').write_text(note,encoding='utf-8')
 manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob('*') if p.is_file() and p.name!='manifest.json'}
 manifest['duration_seconds']={'film':sec,'reel':rsec};manifest['status']='review'
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
