"""D11. Follow the same shot through the shot's normal and slow replay."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import av
from inspect_design import sha
SOURCE=Path('D:/YamyamProduction/design-specifics-18-teaching-v2/recovered-footage/DS07/DS07-kid-icarus-land.mp4')
HASH='f1b1add3cf88a19993c3e592fb35f4b94fd68cf3893fb28ea2ecc5778b10d512'
START,END=9567,10546
GREEN='#7ee6c7'
YELLOW='#ffdc89'
@lru_cache
def font(px):
    f=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',px)
    f.set_variation_by_axes([680])
    return f
def write(d,pos,s,px,c):
    d.text(pos,s,font=font(px),fill=c,anchor='lm')
class Dodge:
    def __init__(self):
        self.stream=None
        self.index=-1
    def read(self,i):
        if self.stream is None or i<self.index:
            if self.stream:self.stream.close()
            else:assert sha(SOURCE)==HASH
            self.stream=av.open(str(SOURCE))
            v=self.stream.streams.video[0]
            self.stream.seek(int(7/v.time_base),stream=v)
            self.frames=self.stream.decode(v)
            self.index=-1
        while self.index<i:
            fr=next(self.frames)
            self.index=round(fr.time*60)
            if self.index>=i:
                self.image=fr.to_image().crop((0,0,1080,648)).resize((1250,750),Image.Resampling.LANCZOS)
        return self.image
    def __call__(self,f,grab):
        # First locate the approaching orb, then replay exactly the same motion.
        if f<9710:
            source_frame=518; speed='정지'; step=0
        elif f<10018:
            source_frame=min(690,452+f-9710)
            speed='1.0×' if f<9949 else '정지'
            step=0 if source_frame<604 else 1 if source_frame<633 else 2
        else:
            source_frame=min(689,452+(f-10018)//2)
            speed='0.5×' if f<10494 else '정지'
            step=0 if source_frame<604 else 1 if source_frame<633 else 2
        im=Image.new('RGB',(1920,1080),'#0a130f')
        im.paste(self.read(source_frame),(56,116))
        d=ImageDraw.Draw(im)
        write(d,(56,60),'피트의 회피',48,YELLOW)
        write(d,(405,60),'다가오는 탄을 보고 옆으로 빠지는 순간',36,'#dae5df')
        write(d,(1600,60),speed,44,GREEN)
        # Mark only a held frame. During the dash the camera rotates with Pit.
        if f<9710:
            d.ellipse((732,362,916,546),outline='#371632',width=13)
            d.ellipse((732,362,916,546),outline='#ffdb71',width=7)
        for j,(label,hint) in enumerate([('접근','보라색 탄이 가까워져요'),('회피','피트가 옆으로 빠져요'),('통과','탄이 뒤로 지나가요')]):
            y=221+232*j; col=GREEN if j==step else '#96aaa0'
            d.line((1368,y-64,1846,y-64),fill=col,width=7 if j==step else 2)
            write(d,(1368,y),f'0{j+1}    '+label,49,col)
            write(d,(1368,y+80),hint,35,'#f4f6ed' if j==step else '#a4b6b0')
        return im
def cuts():
    return {11:[(START,END,Dodge())]}
