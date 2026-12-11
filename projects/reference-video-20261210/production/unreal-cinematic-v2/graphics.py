"""Cinematic frame + measured mesh data, with captions kept below y=920."""
from pathlib import Path
import json, math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from prepare import WORK,save
G=WORK/'graphics';G.mkdir(exist_ok=True)
BG='#080e0d';Y='#e8cf83';W='#f0f3ec';T='#73c7c2';M='#aab6b0'
def font(n=38,bold=False):return ImageFont.truetype('C:/Windows/Fonts/malgun'+('bd' if bold else '')+'.ttf',n)
def canvas(title,chip='같은 캐릭터 · 실제 데이터'):
    im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im);d.text((64,44),title,font=font(48,True),fill=Y);d.text((66,116),chip,font=font(28),fill=M);d.line((64,165,1856,165),fill='#34423c',width=2);return im,d
def screenshot(mode,frame=240):return Image.open(WORK/'captures'/mode/f'{frame:06}.png').convert('RGB')
def paste(im,source,box):
    x,y,w,h=box;out=source.copy();out.thumbnail((w,h),Image.Resampling.LANCZOS);pos=(x+(w-out.width)//2,y+(h-out.height)//2);im.paste(out,pos);return (*pos,out.width,out.height)
def text(d,xy,s,size=36,fill=W):d.text(xy,s,font=font(size),fill=fill)
def arrow(d,a,b,color=T):
    d.line((a,b),fill=color,width=6);angle=math.atan2(b[1]-a[1],b[0]-a[0]);p=[b,(b[0]-20*math.cos(angle-.45),b[1]-20*math.sin(angle-.45)),(b[0]-20*math.cos(angle+.45),b[1]-20*math.sin(angle+.45))];d.polygon(p,fill=color)
def project(p,mode='weights',frame=240):
    meta=json.loads((WORK/(mode+'-build.json')).read_text());c=meta['camera'];t=frame/(meta['frames']-1);t=t*t*(3-2*t)
    eye=np.array(c['start'])*(1-t)+np.array(c['end'])*t;f=np.array(c['target'])-eye;f=f/np.linalg.norm(f);right=np.cross([0,0,1],f);right/=np.linalg.norm(right);up=np.cross(f,right)
    angle=math.radians(200);x,y,z=p;p=np.array([x*math.cos(angle)-y*math.sin(angle),x*math.sin(angle)+y*math.cos(angle),z]);delta=p-eye;scale=1920*c['focalLength']/36
    return (960+np.dot(delta,right)/np.dot(delta,f)*scale,540-np.dot(delta,up)/np.dot(delta,f)*scale)
def marked(im,p,r=11):
    d=ImageDraw.Draw(im);x,y=p;d.ellipse((x-r,y-r,x+r,y+r),outline='#ff8274',width=5);return im
def main():
    data=json.loads((WORK/'character-data.json').read_text());weight=json.loads((WORK/'selected-weight.json').read_text())
    im,d=canvas('뼈의 영향이 가중치를 거쳐 표면으로 전달됩니다')
    source=marked(screenshot('weights'),project(weight['position']));paste(im,source,(30,190,980,660))
    text(d,(1010,235),'선택한 정점의 실제 가중치',40,Y)
    names={'lowerarm_twist_01_r':'아래팔 회전 뼈','wrist_outer_r':'손목 바깥쪽 뼈','wrist_inner_r':'손목 안쪽 뼈'}
    for i,row in enumerate(weight['influences']):
        y=335+i*135;text(d,(1010,y),names.get(row['name'],row['name']),34);text(d,(1680,y),f"{row['weight']*100:.1f}%",34,T)
        d.rectangle((1010,y+55,1800,y+78),fill='#1c2a29');d.rectangle((1010,y+55,1010+790*row['weight'],y+78),fill=T)
    text(d,(1010,790),'뼈의 움직임 × 가중치 → 표면의 이동',32,Y);im.save(G/'weight-data.png')
    candidates=[i for i,p in enumerate(data['positions']) if p and abs(p[0])<10 and 118<p[2]<140]
    vid=max(candidates,key=lambda i:data['positions'][i][1]);tri=next(i for i,v in enumerate(data['triangles']) if vid in v and data['triangleUV0'][i]);uv=data['triangleUV0'][tri][data['triangles'][tri].index(vid)]
    im,d=canvas('UV Coordinates (UV 좌표) · 같은 정점과 텍스처의 위치')
    paste(im,marked(screenshot('uv'),project(data['positions'][vid],'uv')),(40,200,940,650))
    size=510;yy,xx=np.mgrid[0:size,0:size];u=xx/(size-1);v=yy/(size-1);colors=np.stack([u,v,np.full_like(u,.18)],axis=-1);mask=((u*12)%1<.04)|((v*12)%1<.04);colors[mask]=.04
    atlas=Image.fromarray((np.clip(colors,0,1)*255).astype(np.uint8));atlas=marked(atlas,(uv[0]*(size-1),uv[1]*(size-1)),12);im.paste(atlas,(1130,240))
    arrow(d,(1130,212),(1640,212));text(d,(1660,190),'U',35,T);arrow(d,(1685,240),(1685,750));text(d,(1710,720),'V',35,T)
    text(d,(1060,792),f"U = {uv[0]:.3f}    V = {uv[1]:.3f}",38,Y);text(d,(66,842),'왼쪽 정점과 오른쪽 표식은 같은 UV 데이터를 가리킵니다.',32)
    im.save(G/'uv-data.png');save(WORK/'uv-selection.json',{'vertex':vid,'position':data['positions'][vid],'triangle':tri,'uv':uv,'checker':'Same UV gradient/checker implemented in UE material'})
    base=screenshot('postprocess')
    im,d=canvas('완성된 화면도 다음 프로그램의 입력이 됩니다','언리얼 렌더 → 이미지 데이터 → 후처리')
    paste(im,base,(60,230,1160,652));arrow(d,(1250,520),(1410,520));text(d,(1450,410),'색상 버퍼',44,Y);text(d,(1430,495),'화면 전체를 읽기',32);text(d,(1430,555),'새 색을 계산하기',32);text(d,(1430,645),'다음 화면에 쓰기',32,T);im.save(G/'post-handoff.png')
    arr=np.asarray(base).astype(np.float32)/255;bright=np.maximum(arr-.68,0)/.32;bright_im=Image.fromarray(np.uint8(np.clip(bright,0,1)*255));blur=bright_im.filter(ImageFilter.GaussianBlur(15));out=Image.fromarray(np.uint8(np.clip(arr+np.asarray(blur)/255*.35,0,1)*255))
    im,d=canvas('Bloom (블룸) · 밝은 부분을 넓게 퍼뜨리기','같은 언리얼 프레임으로 후처리 원리를 재구성했습니다')
    titles=['원래 화면','밝은 부분 선택','선택 영역 흐리기','원래 화면과 합성'];descs=[['화면을 이미지로','다시 읽습니다.'],['밝기 기준을 넘는','부분을 남깁니다.'],['주변 픽셀로','빛을 퍼뜨립니다.'],['밝은 영역 주변에','부드러운 빛이 보입니다.']]
    for i,pic in enumerate([base,bright_im,blur,out]):
        x=35+i*472;text(d,(x,252),titles[i],32,Y);paste(im,pic,(x,325,435,245))
        for j,line in enumerate(descs[i]):text(d,(x,625+j*53),line,30)
        if i<3:arrow(d,(x+440,450),(x+467,450))
    text(d,(64,815),'메시를 더 만들지 않고, 이미 그린 픽셀을 가공합니다.',37,T);im.save(G/'bloom-stages.png')
    rgb=screenshot('order_near');depth=screenshot('depth');dep=np.asarray(depth).astype(float).mean(axis=-1)/255;sharp=np.asarray(rgb).astype(float);soft=np.asarray(rgb.filter(ImageFilter.GaussianBlur(12))).astype(float)
    camera=json.loads((WORK/'depth-build.json').read_text())['camera'];eye=np.asarray(camera['start'],float);forward=np.asarray(camera['target'],float)-eye;forward/=np.linalg.norm(forward)
    right=np.cross([0,0,1],forward);right/=np.linalg.norm(right);up=np.cross(forward,right);delta=np.array([0,240,150])-eye;scale=1920*camera['focalLength']/36
    px=round(960+np.dot(delta,right)/np.dot(delta,forward)*scale);py=round(540-np.dot(delta,up)/np.dot(delta,forward)*scale)
    focus=float(np.median(dep[py-3:py+4,px-3:px+4]));assert .1<focus<.9
    factor=np.clip((np.abs(dep-focus)-.035)*5,0,1)[...,None];dof=Image.fromarray(np.uint8(np.clip(sharp*(1-factor)+soft*factor,0,255)))
    im,d=canvas('Depth Buffer (깊이 버퍼) · 가림에 쓴 정보를 다시 활용','같은 카메라의 실제 깊이 · 마지막 흐림은 원리를 보여 주는 합성')
    for i,(title,pic) in enumerate(zip(['원래 장면','가까움 ↔ 멂','깊이에 따라 흐림'],[rgb,depth,dof])):
        x=50+i*630;text(d,(x,237),title,36,Y);paste(im,pic,(x,315,560,315))
        if i<2:arrow(d,(x+568,470),(x+615,470))
    text(d,(90,725),'캐릭터 거리에 초점을 두고, 더 가깝거나 먼 부분을 흐립니다.',38,T);im.save(G/'depth-reuse.png')
    save(WORK/'graphics-receipt.json',{'selectedWeight':weight,'uvSelection':json.loads((WORK/'uv-selection.json').read_text()),'bloom':'Illustrative image processing of an actual UE frame, not a UE internal-pass dump','depth':'Actual same-camera UE scene-depth material; DOF illustrative composite','captionProtectedBelowY':920})
    print('GRAPHICS_READY',flush=True)
if __name__=='__main__':main()
