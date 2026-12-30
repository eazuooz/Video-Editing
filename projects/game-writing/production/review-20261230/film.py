"""Assemble the new C13 review cut from measured game takes and line clocks."""
from contextlib import ExitStack
from functools import lru_cache
from fractions import Fraction
import math
import shutil
import subprocess as sp
import sys
import time

import av
from PIL import Image, ImageDraw
import edit as E
import graphics as G

OUT = E.OUT
# Revisit the real controls in the longer diagrams.
LIVE = {**E.CLIPS, 15:(E.REPEAT,9.25,15.7,'speech'), 18:(E.REPEAT,12.9,17.1,'1'),
        48:(E.SEAL,11.3,15.9,'owner'), 51:(E.SEAL,37.6,44,'owner'),
        64:(E.DRIVE,12.24,17.53,'speech')}
markers = {1:'동료에게 맡긴 순간',8:'첫 방문',10:'두 번째 방문',13:'질문을 마친 뒤',
           22:'게시판을 읽음',25:'읽었다고 말하기 전',27:'문지기에게 알린 뒤',
           36:'내가 갖고 있을 때',38:'동료가 갖고 있을 때',40:'동료가 없을 때',42:'다시 돌려받은 뒤',
           57:'먹이 주기',59:'우회하기',62:'물러나게 하기',75:'설명을 건너뜀',77:'설명을 읽음',
           81:'증표를 건넨 뒤',91:'첫째   ·   기본 순서',92:'둘째   ·   설명 생략',93:'셋째   ·   동료 부재',94:'넷째   ·   식량 변화'}
# Centers and endpoints of visual emphasis in a diagram.
tracks={
    2:(484,475,710,475), 3:(986,647,1210,647),14:(510,503,510,594),16:(510,503,510,594),
    17:(1410,503,1410,594),19:(1410,503,1410,594),20:(1080,723,1740,723),
    29:(232,706,536,706),30:(576,457,748,457),31:(1151,457,1323,457),
    32:(1102,527,1382,527),33:(1302,734,1762,734),45:(1092,619,1723,619),
    46:(1225,348,1580,348),47:(576,457,748,457),49:(228,703,542,703),50:(1151,457,1323,457),
    52:(1200,736,1820,736),53:(423,372,533,372),60:(423,608,533,608),65:(423,686,533,686),
    66:(1300,732,1759,732),67:(223,610,766,610),68:(1135,610,1695,610),
    69:(1115,722,1715,722),70:(1170,722,1665,722),71:(654,737,1266,737),
    78:(1093,514,1720,514),82:(185,514,830,514),83:(1093,514,1720,514),
    87:(1145,756,1675,756),95:(576,457,748,457),96:(1151,457,1323,457),
    98:(588,728,1372,728),99:(588,728,1372,728),100:(457,858,1463,858),
}

class Sources:
    def __init__(self):
        self.stack=ExitStack()
        self.data={}

    def get(self,key,index):
        if key not in self.data:
            if key!='brand' and not (E.GAME/(key+'.json')).is_file():
                raise FileNotFoundError('Missing game capture verification '+key)
            path=E.CARD if key=='brand' else E.GAME/(key+'.mp4')
            f=self.stack.enter_context(av.open(str(path)))
            v=f.streams.video[0]
            assert (v.width,v.height,v.average_rate)==(1920,1080,60),path
            v.thread_count=2
            self.data[key]=[f,v,iter(()),-1,None]
        f,v,it,old,img=self.data[key]
        if old==index:return img
        if old>index or old<0 or index-old>75:
            f.seek(int(index/60/float(v.time_base)),stream=v,backward=True)
            it=f.decode(v)
        for frame in it:
            number=round(frame.time*60)
            if number<index:continue
            assert number==index,(key,number,index)
            # Preserve the 709 colour matrix of the recorded game on the RGB graphics pass.
            img=frame.reformat(format='rgb24',src_colorspace='ITU709').to_image()
            self.data[key]=[f,v,it,index,img]
            return img
        raise ValueError((key,index))

    @lru_cache(maxsize=8)
    def snap(self,key,sec):
        return self.get(key,round(sec*60))

def trace(d,coords,elapsed,duration,color):
    a,b,x,y=coords
    p=min(1,elapsed/max(1,duration))
    p=p*p*(3-2*p)
    X,Y=a+round(p*(x-a)),b+round(p*(y-b))
    d.line((a,b,X,Y),color,7)
    d.ellipse((X-9,Y-9,X+9,Y+9),color)

@lru_cache(maxsize=32)
def badge(value):
    w=round(G.font(32,True).getlength(value))+77
    im=Image.new('RGBA',(w,67))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,66),14,G.INK)
    d.ellipse((18,26,32,40),G.GOLD)
    G.text(d,48,31,value,32,G.PAPER,'lm')
    return im

def live_frame(n,i,length,sources):
    segments=E.SPLIT[n] if n in E.SPLIT else [LIVE[n]]
    k=i*len(segments)//length
    lo=math.ceil(length*k/len(segments))
    hi=math.ceil(length*(k+1)/len(segments))
    key,start,end,target=segments[k]
    # Include the button response, even when the narration is shorter than the take.
    a,b=round(start*60),round(end*60)
    assert 0<=a<b<=E.TAKES[key]['frames'], (key,a,b)
    if b-a>hi-lo:
        a+=round((b-a-hi+lo)*.59)
    f=min(a+i-lo,b-1)
    frame=sources.get(key,f).copy()
    d=ImageDraw.Draw(frame)
    t=i-lo
    if target:
        box=E.BOXES[target]
        l,top,r,bot=box
        # Only point at the selected response once that entry really exists.
        choice=target.isdigit() or target in ('speech','answers')
        active=next((v for v in reversed(E.TAKES[key]['actions']) if v['resultFrame']<=f),None)
        safe=active and (not choice or active['line'] and
             (not target.isdigit() or int(target)<=len(active['choices'])))
        if safe and t>9 and (not choice or f>=active['resultFrame']+5):
            pad=round(8*(1-min(1,(t-9)/17))**2)
            col=G.GOLD if n not in (13,27,38,42,81,89) else G.MINT
            d.rounded_rectangle((l-pad,top-pad,r+pad,bot+pad),15,outline=G.INK,width=10)
            d.rounded_rectangle((l+2-pad,top+2-pad,r-2+pad,bot-2+pad),13,outline=col,width=6)
            if l>1300 and t>20:
                move=round(6*math.cos(t/11))
                G.arrow(d,l-92+move,(top+bot)//2,l-14+move,(top+bot)//2,col)
    if n in markers and (not n==42 or k==1):
        tag=badge(markers[n])
        frame.paste(tag,(61,789),tag)
    return frame

def frame_for(n,i,length,sources,plate):
    if not plate:return live_frame(n,i,length,sources)
    im=plate.copy()
    d=ImageDraw.Draw(im)
    # Lead the eye from condition to response. The cue underline follows each spoken change.
    if n==90:
        line=min(3,4*i//length)
        trace(d,(919,350+line*137,1023,350+line*137),i%(max(1,length//4)),max(1,length//6),G.GOLD)
    elif n in tracks:
        trace(d,tracks[n],max(0,i-5),min(88,round(length*.68)),G.RED if n in (2,14,16,32,69) else G.GOLD)
    return im

def produce(part, target):
    start=time.monotonic()
    source=Sources()
    try:
        with av.open(str(target),mode='w',options={'movflags':'+faststart'}) as f:
            enc=f.add_stream('h264_nvenc',rate=60)
            enc.width,enc.height,enc.pix_fmt=1920,1080,'yuv420p'
            enc.options={'preset':'p5','cq':'15','rc':'vbr','b':'0','g':'120','bf':'2'}
            enc.codec_context.colorspace=1
            enc.codec_context.color_trc=1
            enc.codec_context.color_primaries=1
            last=None
            count=0
            def send(image):
                nonlocal count
                rgb=av.VideoFrame(1920,1080,'rgb24')
                rgb.planes[0].update(image.tobytes())
                yuv=rgb.reformat(format='yuv420p',dst_colorspace='ITU709')
                yuv.pts=count
                yuv.time_base=Fraction(1,60)
                for packet in enc.encode(yuv):f.mux(packet)
                count+=1
            if part[0]['id']==1:
                for i in range(120):send(source.get('brand',i))
            for item in part:
                n,L=item['id'],item['end']-item['start']
                plate=None if n in LIVE or n in E.SPLIT else G.diagram(n,source.snap)
                for i in range(L):
                    image=frame_for(n,i,L,source,plate)
                    if last and i<11 and item['scene']!=prev:
                        image=Image.blend(last,image,(i+1)/12)
                    send(image)
                last,prev=image,item['scene']
                if n%5==0:print(n,count,round(time.monotonic()-start,1),'s',flush=True)
            if part[-1]['id']==100:
                for i in range(120,720):send(source.get('brand',i))
            for pkt in enc.encode():f.mux(pkt)
        with av.open(str(target)) as f:assert f.streams.video[0].frames==count
    finally:
        source.stack.close()

def examples():
    source=Sources()
    path=OUT/'proof'
    path.mkdir(exist_ok=True)
    try:
        for n in range(1,101):
            try:
                plate=None if n in LIVE or n in E.SPLIT else G.diagram(n,source.snap)
                image=frame_for(n,130,230,source,plate)
                image.resize((576,324),Image.Resampling.LANCZOS).save(path/f'{n:03}.jpg',quality=92)
            except FileNotFoundError as e:
                print('Not ready',n,e)
    finally:
        source.stack.close()

def finish():
    # Mux the clean master without another video encode. Burn Korean, keep both SRTs.
    common=['ffmpeg','-hide_banner','-nostdin','-y','-loglevel','error','-xerror','-i','picture.mp4',
            '-i','audio/mix.m4a','-map','0:v','-map','1:a','-c:a','copy','-movflags','+faststart']
    sp.run(common+['-c:v','copy','C13.clean.mp4'],cwd=OUT,check=True)
    sp.run(common+['-vf','ass=C13.ko.ass','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','15',
                   '-b:v','0','-g','120','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                   'C13.captioned.mp4'],cwd=OUT,check=True)
    shutil.copyfile(OUT/'audio/music-and-effects.flac',OUT/'C13.music-and-effects.flac')

if __name__=='__main__':
    if 'examples' in sys.argv:examples()
    elif 'finish' in sys.argv:finish()
    elif 'test' in sys.argv:
        produce([dict(id=i,scene=E.SCRIPT[i-1][0],start=0,end=150) for i in (1,2,3,8,11,13,14,17,29,45,70,100)],OUT/'test.mp4')
    elif 'parts' in sys.argv:
        import concurrent.futures
        lines=E.load(OUT/'clock.json')['lines']
        ranges=[(1,14),(14,28),(28,43),(43,54),(54,67),(67,79),(79,91),(91,101)]
        cuts=[OUT/f'part-{x:03d}.mp4' for x,_ in ranges]
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            jobs=[]
            for (a,b),path in zip(ranges,cuts):
                if len(sys.argv)==2 or str(a) in sys.argv[2:]:
                    jobs.append(pool.submit(produce,lines[a-1:b-1],path))
            for job in jobs:job.result()
        if 'stage' in sys.argv:sys.exit(0)
        joins=[]
        actual=0
        for (a,b),path in zip(ranges,cuts):
            start=lines[a-1]['start'] if a>1 else 0
            end=lines[b-2]['end']+(600 if b==101 else 0)
            with av.open(str(path)) as part:
                count=part.streams.video[0].frames
                # Rounding cue times after the pickups can shift an interior join one frame.
                actual+=count
                assert abs(actual-end)<=1, (path,actual,end)
            joins.append(f"file '{path.name}'\nduration {count/60:.6f}\n")
        assert actual==lines[-1]['end']+600
        (OUT/'concat.txt').write_text(''.join(joins),encoding='utf8')
        sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','1','-i','concat.txt','-c:v','copy','picture.mp4'],cwd=OUT,check=True)
    else:produce(E.clock()['lines'],OUT/'picture.mp4')
