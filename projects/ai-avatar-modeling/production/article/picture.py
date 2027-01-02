"""Simple cuts on the author's own plates. No new model, illustrative substitute or fabricated motion."""
from timeline import *
from PIL import Image,ImageDraw
from design import font
from functools import lru_cache
index={a['block']:a for a in read(w/'assets.json')}
specs={row[0]:row[1:]for row in [line.split('|')for line in (here/'frames.txt').read_text(encoding='utf8').splitlines() if line.strip()]}
stills=w/'stills'
stills.mkdir(exist_ok=True)
BG='#101822'
FG='#f8f7f2'
ICE='#abe4ea'
SUN='#ffda85'
GREY='#a8bccc'
@lru_cache(5)
def photo(id):
    return Image.open(gallery/index[id]['file']).convert('RGB')
def box(im,rect):
    a,b,c,d=map(float,rect.split())
    assert 0<=a<c<=1 and 0<=b<d<=1,rect
    return im.crop((round(a*im.width),round(b*im.height),round(c*im.width),round(d*im.height)))
def place(im,img,cx,cy,ww,hh):
    f=min(ww/img.width,hh/img.height)
    width,height=round(img.width*f),round(img.height*f)
    px,py=round(cx-width/2),round(cy-height/2)
    assert px>=0 and py>=75 and px+width<=1920 and py+height<=905,(px,py,width,height)
    im.paste(img.resize((width,height),Image.Resampling.LANCZOS),(px,py))
    return px,py,width,height
def label(im,x,y,text,pt,color=FG,bold=700,anchor='lm',width=1700):
    sz=pt
    while font(sz,bold).getlength(text)>width:sz-=1
    assert sz>=min(pt,30),(text,pt,width)
    dr=ImageDraw.Draw(im)
    rect=dr.textbbox((x,y),text,font=font(sz,bold),anchor=anchor)
    assert rect[0]>=0 and rect[1]>=0 and rect[2]<1920 and rect[3]<=900,(text,rect)
    dr.text((x,y),text,font=font(sz,bold),fill=color,anchor=anchor)
def base(key,scene):
    title=specs[key][0]
    im=Image.new('RGB',(1920,1080),BG)
    ch=scene['section']
    mark='RABI' if ch<2 or ch>10 else f'{ch-1:02d}'
    label(im,64,45,mark,41,SUN,800)
    x=203 if mark=='RABI' else 145
    label(im,x,43,title,43,FG,750,width=1470-x)
    label(im,1854,42,'X   /   @cla_kuro37459',30,GREY,500,'rm',355)
    dr=ImageDraw.Draw(im)
    dr.line((64,86,1856,86),fill='#364554',width=2)
    return im
def movie_back(key,scene):
    im=base(key,scene)
    if key in ('002','206e'):
        for text,x in zip(['네 가지 표현','애니메이션','시네마틱'],[343,942,1482]):
            label(im,x,127,text,36,ICE,700,'mm')
    if key=='062':
        label(im,1220,333,'Tripo × Charakuru',49,SUN,740,width=610)
        label(im,1220,452,'라비의 첫',68,FG,780)
        label(im,1220,541,'3D 모델',68,FG,780)
    if key.startswith('096'):
        label(im,483,310,'수정 전',53,SUN,760,'rm')
        label(im,483,695,'수정 후',53,ICE,760,'rm')
        a,b=('정면과 30도','실제 속도')if key=='096a' else ('정면' if key=='096b' else '30도','느리게 보기')
        label(im,1442,445,a,47,FG,710)
        label(im,1442,525,b,40,GREY,590)
    if key=='143':
        label(im,374,128,'크리스마스 영상',34,ICE,700,'mm')
        label(im,1250,128,'같은 장면 확대',34,ICE,700,'mm')
    if key=='110':
        prefix,topic,one,two={
         '068l':('윤곽 비교','눈을 얼마나 올릴까?','그림과 모델에서','같은 부위 찾기'),
         '110a':('처음 비교','정면에서 나란히 보기','왼쪽   기준 그림','오른쪽   3D 모델'),
         '110b':('반투명 비교','그림과 모델 포개기','눈의 크기','턱의 너비'),
         '110c':('윤곽선 추출','모든 선이 잡히는 문제','그림자와 반사광까지','함께 검출됩니다'),
         '110d':('부위 분리','같은 부위끼리 비교하기','눈썹과 속눈썹','흰자와 눈동자'),
         '110e':('두 윤곽선','같은 부위의 경계','하늘색   기준 그림','노란색   3D 모델'),
         '110f':('오차 측정','두 선 사이의 거리','부위마다 얼마나','어긋났는지 측정'),
         '110g':('다시 확인','남은 차이 표시하기','이미지를 포개 보고','빨간색으로 수정 요청')
        }[scene['key']]
        label(im,176,302,prefix,40,SUN,670)
        label(im,173,412,topic,64,FG,800,width=745)
        label(im,175,562,one,45,ICE,650,width=730)
        label(im,175,631,two,45,FG,620,width=730)
    return im
def still(key,scene):
    name,mode,*layout=specs[key]
    im=base(key,scene)
    fig=photo(scene['block'])
    if mode=='all':
        x,y,width,height=place(im,fig,960,504,1810,792)
        if key=='131b':
            ImageDraw.Draw(im).rectangle((x+.775*width,y+.35*height,x+width-2,y+.645*height),outline=SUN,width=5)
    else:
        fig=box(fig,layout[0])
        if mode=='view':
            place(im,fig,960,505,1810,786)
        elif mode=='strip':
            labels=layout[1].split('~')
            x,y,width,height=place(im,fig,960,535,1810,718)
            for j,text in enumerate(labels):
                label(im,round(x+(j+.5)*width/len(labels)),y-42,text,39,ICE,710,'mm',width/len(labels)-16)
        elif mode in ('side','chapter'):
            x,y,width,height=place(im,fig,620,505,1110,790)
            xx=1292 if width>950 else (1204 if width>680 else 1100)
            if width<780:
                im=base(key,scene)
                place(im,fig,686,505,790,790)
            width=1854-xx
            for t,q in enumerate(layout[1:]):
                label(im,xx,[340,460,543][t],q,53 if t else 46,SUN if not t else FG,760 if t else 680,width=width)
        else:raise ValueError(mode)
    return im
def arrange(key,scene):
    mode=specs[key][1]
    im=movie_back(key,scene) if mode=='clip' else still(key,scene)
    return im
# All source-in and source-out positions are visual times. Cut only public video streams.
def moveseq(key,scene,n):
    srcid=scene['block']
    d=float(index[srcid]['duration'])
    duration=n/60
    if key=='110':
        k=scene['key']
        a,b={'068l':(0,0.28),'110a':(.28,4.03),'110b':(4.03,11.45),'110c':(11.45,16.2),'110d':(16.2,21.35),'110e':(21.35,27.65),'110f':(27.65,33.6),'110g':(33.6,d)}[k]
        return (a,b,1 if k=='068l' else duration/(b-a),1)
    if key=='206e':return (1.2,min(1.2+duration,24),1,1)
    if key=='062':
        return (0,d,duration/(2*d),2)
    if key=='096b':return (0,d/2,duration/(d/2),1)
    if key=='096c':return (d/2,d,duration/(d/2),1)
    if key=='096a':return (0,d,1,1)
    return (0,d,duration/d,1)
def moviefilter(key,scene,n):
    a,b,stretch,loops=moveseq(key,scene,n)
    dur=float(index[scene['block']]['duration'])
    chain=f'[1:v]trim=start={a}:end={b if loops==1 else dur*2},settb=AVTB,setpts=(PTS-STARTPTS)*{stretch:.9f},fps=60,tpad=stop_mode=clone:stop_duration=15,trim=end_frame={n},setsar=1'
    if key in ('002','206e','143'):
        filt=chain+',split=2[small][big];'
        filt+='[small]scale=414:736:flags=lanczos[original];'
        if key=='143':
            filt+='[big]crop=1080:764:0:450,scale=1036:732:flags=lanczos[detail];'
            filt+='[bg][original]overlay=166:158:shortest=1[x];[x][detail]overlay=732:160:shortest=1'
        else:
            filt+='[big]crop=1080:736:0:960[detail];'
            filt+='[bg][original]overlay=136:158:shortest=1[x];[x][detail]overlay=672:158:shortest=1'
        return filt
    sx,sy,x,y={'062':(776,776,268,116),'110':(636,796,1076,104)}.get(key,(636,790,642,106))
    return chain+f',scale={sx}:{sy}:flags=lanczos[detail];[bg][detail]overlay={x}:{y}:shortest=1'
def encode(key,g,path):
    scene=g[0];n=sum(s['count'] for s in g)
    art=stills/f"{key}-{scene['key']}.png"
    arrange(key,scene).save(art,compress_level=2)
    srcid=scene['block']
    args=['-threads',1,'-framerate',60,'-i',art]
    flt='[0:v]format=yuv420p,loop=loop=-1:size=1:start=0,setpts=N/(60*TB)'
    if specs[key][1]=='clip':
        loops=moveseq(key,scene,n)[-1]
        args+=['-threads',2,'-stream_loop',loops-1,'-i',gallery/index[srcid]['file']]
        flt+='[bg];'+moviefilter(key,scene,n)
    enc=e.encoder();enc[enc.index('-threads')+1]='2'
    e.ff([*args,'-filter_complex',flt+',setsar=1,format=yuv420p[out]','-map','[out]','-frames:v',n,*enc,path])
    p=e.probe(path)
    assert len(p)==1 and int(p[0]['nb_frames'])==n and p[0]['r_frame_rate']=='60/1',(key,n,p[0]['nb_frames'])
def chapters(rows):
    return [dict(title=title,at=round(next(x['first'] for x in rows if x['key']==k)/60,4)) for k,title in sections]
def arrangement(rows):
    assert list(specs)==[k for k,g in grouped(rows)]
    for key,g in grouped(rows):
        if key=='110':
            for s in g:yield key,[s]
        else:yield key,g
def layoutcheck():
    allrows=list(arrangement(timing()))
    for start in range(0,len(allrows),24):
        sheet=Image.new('RGB',(4*368,6*225),'#25242a')
        for i,(key,g) in enumerate(allrows[start:start+24]):
            im=arrange(key,g[0])
            x,y=i%4*368,i//4*225
            sheet.paste(im.resize((364,205),Image.Resampling.LANCZOS),(x,y+17))
            ImageDraw.Draw(sheet).text((x+3,y+1),g[0]['key'],fill=SUN)
        sheet.save(w/('layout%d.jpg'%(start//24)),quality=92)
    print(len(allrows),'cuts',flush=True)
if __name__=='__main__':
    if 'layout' in sys.argv:layoutcheck()
    for k,g in arrangement(timing()):
        if g[0]['key'] in sys.argv[1:] or k in sys.argv[1:]:
            print(k,g[0]['key'],flush=True)
            encode(k,g,w/(g[0]['key']+'.mp4'))
