"""Render rolling pairs of one-scene segments. Approved intro & outro keep their own pictures."""
from design import *
from sound import timing
import av,time,sys,re
from fractions import Fraction
from av.video.reformatter import VideoReformatter
from contextlib import ExitStack
clock=time.monotonic
BUMP=R/'shared/output/motion-canvas'
BUMPERS={'intro':(BUMP/'yamyam-intro-sample-v2-visual.mp4',120),'outro':(BUMP/'ai-craft-membership-v1.mp4',600)}
@lru_cache(200)
def caption(s):
    key=next((x for x in ('픽셀코어','반사광','레이어','사인 곡선','카메라에 더 가깝다','깊이 화면','바탕색','충돌 판정','같은 위치','움직일지','일렁이는','시간에 따라','등불의 위치') if x in s),'')
    n=48
    assert font(n,'Medium').getlength(s)<1560,(s,font(n,'Medium').getlength(s))
    parts=[s] if not key else [s.split(key,1)[0],key,s.split(key,1)[1]]
    spans=[(str(f),font(n,('Bold' if f==key else 'Medium')),'#0b6b66' if f==key else '#080b09') for f in parts]
    width=round(sum(fontObj.getlength(z) for z,fontObj,_ in spans))
    w=((width+51)//2)*2
    banner=Image.new('RGB',(w+14,88),'#fffefb')
    d=ImageDraw.Draw(banner)
    d.rectangle((14,14,w+13,87),'#073c32')
    d.rectangle((0,0,w-1,73),'#fffefb',outline='#161b18',width=3)
    x=(w-width)/2
    for z,face,c in spans:
        d.text((x,54),z,font=face,anchor='ls',fill=c)
        x+=face.getlength(z)
    return banner,960-w//2
def applycaption(im,s):
    banner,x=caption(s)
    im.paste(banner.crop((0,0,banner.width-14,74)),(x,933))
    im.paste('#073c32',(x+14,1007,x+banner.width,1021))
    im.paste('#073c32',(x+banner.width-14,947,x+banner.width,1007))
def segment(k,variant):
    return W/(k+'-'+variant+'.mp4')
def stream(file,stack):
    oc=stack.enter_context(av.open(str(file),'w',options={'video_track_timescale':'60000'}))
    vs=oc.add_stream('libx264',rate=60)
    vs.width=1920;vs.height=1080;vs.pix_fmt='yuv420p'
    vs.options={'preset':'ultrafast','crf':'14','g':'120','bf':'0','threads':'2','tune':'zerolatency','x264-params':'colorprim=bt709:transfer=bt709:colormatrix=bt709:scenecut=0'}
    vs.time_base=Fraction(1,60)
    def add(frame,i=0):
        if frame is not None:frame.pts=i;frame.time_base=Fraction(1,60)
        for p in vs.encode(frame):oc.mux(p)
    return add
def encode(k,start,n,subs):
    starttime=clock()
    paths=[segment(k,var) for var in ['clean','cc']]
    signature=dict(frames=n,start=start,captions=subs)
    if k=='a07':signature['edit']='ship-1.40'
    if '--refresh' in sys.argv and k in sys.argv:signature['revision']=2
    check=W/(k+'-ok.json')
    if check.exists() and load(check)==signature and all(p.exists() for p in paths):return
    with ExitStack() as stack:
        clean,cc=[stream(f.with_suffix('.part.mp4'),stack) for f in paths]
        convert=VideoReformatter()
        if k in BUMPERS:
            ic=stack.enter_context(av.open(str(BUMPERS[k][0])))
            for i,f in enumerate(ic.decode(video=0)):
                assert f.width==1920 and f.height==1080
                clean(f,i);cc(f,i)
            assert i+1==n
        else:
            assert subs[0]['first']==start and subs[-1]['stop']==start+n
            # Use the RGB frame once for both editions. Repeated source frames keep the 60 Hz time base.
            fixed={'b05','b10','b11','d03','e04','e05','e06','g02'}
            for i in range(n):
                s=next(r['ko'] for r in subs if r['first']<=start+i<r['stop'])
                stride=1 if k in ('a02','a03','a05','a09','b04','b09','b13','c09','c10','c11','d01','d04','d05','d06','d07','d08','e03','e07','f04','f05','f09','g04','g05','g06','g07','g08','g09') else 2
                j=i-i%stride
                if k in fixed:j=(i//6)*6
                if k in ('e04','g02'):j=0
                if k in ('e05','e06'):j=0 if i/n<(.25 if k=='e05' else .48) else n-1
                if k=='e08':j=int(i*3/n)*n//3+1
                if i==0 or j!=oldJ or s!=oldS:
                    u=j/n
                    im=pane(k,u,(start+j)/60,j/60)
                    a=convert.reformat(av.VideoFrame.from_image(im),format='yuv420p',dst_colorspace='ITU709')
                    applycaption(im,s)
                    b=convert.reformat(av.VideoFrame.from_image(im),format='yuv420p',dst_colorspace='ITU709')
                    oldJ,oldS=j,s
                clean(a,i);cc(b,i)
        clean(None);cc(None)
    for f in paths:
        tmp=f.with_suffix('.part.mp4')
        with av.open(str(tmp)) as ic:assert ic.streams.video[0].frames==n
        tmp.replace(f)
    save(check,signature)
    print(k,n,round(clock()-starttime,1),'s',flush=True)
def assemble():
    data=load(H/'timeline.json')
    keys=['intro']+[r['key'] for r in data['cues']]+['outro']
    assert data['frames']>300*60
    for tag,out in [('cc','captioned'),('clean','clean')]:
        listing=W/(tag+'.txt')
        listing.write_text(''.join("file '"+segment(k,tag).as_posix()+"'\n" for k in keys),'utf-8')
        # Decode timestamps of independently encoded fragments must join exactly on a 60 Hz grid.
        dst=O/(P.name+'.'+out+'.mp4')
        ff('-f','concat','-safe','0','-i',listing,'-i',A/'sound.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-bsf:v','setts=pts=N*1000:dts=N*1000:duration=1000','-video_track_timescale','60000','-movflags','+faststart',dst)
        print(out,dst.stat().st_size)
if __name__=='__main__':
    if 'join' in sys.argv:assemble()
    else:
        rows,caps=timing(True)
        for s in caps:caption(s['ko'])
        selected=set(sys.argv[1:])
        print('ready',len(rows),len(caps),flush=True)
        for key in ['intro','outro']:
            if not selected or key in selected:encode(key,0,BUMPERS[key][1],[])
        for row in rows:
            k=row['key']
            if not selected or k in selected:
                encode(k,row['first'],row['stop']-row['first'],[s for s in caps if s['key']==k])
