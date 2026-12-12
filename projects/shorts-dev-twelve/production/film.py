from take import *
from PIL import ImageDraw,ImageFont
from functools import lru_cache
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
gold='#edce83';mint='#79e3ce';white='#f5f5f5';red='#ff858a';navy='#101d32';ink='#061024'
@lru_cache(None)
def font(z,b=True):
 f=ImageFont.truetype('C:/Windows/Fonts/'+('malgunbd.ttf' if b else 'NotoSansKR-VF.ttf'),z)
 if not b:f.set_variation_by_name('Medium')
 return f
def txt(d,x,y,s,z,col=white,b=True,maxw=930):
 while font(z,b).getlength(s)>maxw:z-=1
 f=font(z,b);l,t,r,h=d.textbbox((0,0),s,font=f)
 d.text((round(x-(r+l)/2),round(y-(t+h)/2)),s,col,font=f)
 return z
def ease(u):
 u=min(1,max(0,u));return u*u*(3-2*u)
@lru_cache(2)
def label(k,i):
 ep=read(H/f'timeline-{k}.json');c=ep['cues'][i]
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 txt(d,540,137,ep['top'],78,maxw=896);txt(d,540,238,ep['bot'],80,gold,maxw=896)
 txt(d,540,345,c['tag'],41,mint,maxw=890)
 s=c['ko'];z=49
 if font(z,False).getlength(s)>794:
  splits=[s.split()[:j] for j in range(1,len(s.split()))]
  lines=min([[' '.join(x),' '.join(s.split()[len(x):])] for x in splits],key=lambda l:max(font(z,False).getlength(x) for x in l)+ (120 if l[1].split()[0] in ['수','게','때','건','더','비트죠.','칸이에요.'] else 0))
 else:lines=[s]
 while max(font(z,False).getlength(a) for a in lines)>808:z-=1
 assert z>=42 and ' '.join(lines)==s,(s,z)
 w=math.ceil(max(font(z,False).getlength(a) for a in lines)/2)+24;h=32*len(lines)+14
 d.rectangle((554-w,2054-h,554+w,2054+h),'#073c32')
 d.rectangle((540-w,2040-h,540+w,2040+h),'white','#161b18',3)
 for j,s in enumerate(lines):txt(d,540,2040+(2*j-len(lines)+1)*32,s,z,'#080b09',False)
 return np.asarray(im)
def chip(d,x,y,s,c=mint,z=34):
 w=int(font(z).getlength(s)/2)+21
 d.rounded_rectangle((x-w,y-32,x+w,y+32),14,fill=ink,outline=c,width=2)
 txt(d,x,y,s,z,c)
@lru_cache(None)
def cat(p):
 row=next(q for q in read(R/'shared/assets/branding/cat-reactions-v1/provenance.json')['assets'] if q['pose']==p)
 assert sha(R/row['path'])==row['sha256']
 return Image.open(R/row['path']).convert('RGBA').resize((159,159),Image.Resampling.LANCZOS)
def panel(k,i,c,f,pilot):
 u=f/c['count'];n=c['start']+f

 # Preserve slot 00 while introducing it. The following cue performs the scroll.
 if k=='12' and i==5 and not pilot:n=c['start']
 pic=W/(('pilot3' if int(k) in (1,2,3,4,6,8,12) else 'pilot2') if pilot else 'capture')/f"{int(k)}-{n:05d}.jpg"
 with Image.open(pic) as src:
  assert src.size==(1080,1080),pic
  b=np.array(src.resize((984,984),Image.Resampling.BILINEAR))
 if k=='12' and i==5 and not pilot:
  a=Image.fromarray(b);d=ImageDraw.Draw(a)
  pad=round(4+5*math.sin(u*math.pi)**2)
  d.rounded_rectangle((90-pad,128-pad,242+pad,288+pad),6,outline=gold,width=6)
  b=np.array(a)
 if k=='10' and (3<=i<=6 or i in [8,9]):
  a=Image.fromarray(b);d=ImageDraw.Draw(a)
  for j,tag in enumerate(['가까이','중간','멀리']):chip(d,141,191+209*j,tag,white,31)
  chip(d,492,851,'노랑 · 바닥     흰색 · 선',gold,35)
  b=np.array(a)
 if k=='07' and 6<=i<=8:
  a=Image.fromarray(b);d=ImageDraw.Draw(a);chip(d,492,206,'민트색 점 · 발이 놓일 자리',mint,35);b=np.array(a)
 if k=='02':
  a=Image.fromarray(b);d=ImageDraw.Draw(a)
  chip(d,785,87,'기본 판정',gold,29);chip(d,785,572,'시간 보정',mint,29)
  b=np.array(a)
 return b
def compose(k,i,c,f,pilot=False):
 im=label(k,i).copy();b=panel(k,i,c,f,pilot)
 if i in [0,len(episodes[k]['cues'])-1] and f<130:
  e=min(ease(f/12),ease((min(130,c['count'])-f)/12))
  x=788;y=799+round((1-e)*20);p=np.asarray(cat('puzzled' if i==0 else 'relief'))
  a=p[:,:,3:]*e/255
  b[y:y+159,x:x+159]=(1-a)*b[y:y+159,x:x+159]+a*p[:,:,:3]
 im[396:1380,48:1032]=b
 return im
def preview(k,pilot=True):
 ep=read(H/f'timeline-{k}.json');sheet=Image.new('RGB',(5*228,math.ceil(len(ep['cues'])/5)*404),'#202434')
 for i,c in enumerate(ep['cues']):
  a=compose(k,i,c,c['count']//2,pilot);a[1480:1720]=a[1920:];pic=Image.fromarray(a[:1920])
  sheet.paste(pic.resize((225,400)),(i%5*228,i//5*404))
 sheet.save(Q/f'layout-{k}.jpg',quality=93)
if __name__=='__main__':
 for k in sys.argv[1:] or episodes:preview(k)
