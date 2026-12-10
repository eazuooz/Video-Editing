"""Explanatory cards from the exact Unity image/data, with a fixed caption-safe area."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');U=W/'unity-review-v2';E=W/'edit';G=E/'graphics';G.mkdir(parents=True,exist_ok=True)
C={'bg':'#000000','body':'#f5f5f5','muted':'#b8b8b8','title':'#e8cf83','a':'#73c7c2','b':'#f39a4b','line':'#6b7280'}
def font(size,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('malgunbd.ttf'if bold else'malgun.ttf'),size)
def text(d,p,s,size=36,color='body',bold=False):d.text(p,s,font=font(size,bold),fill=C.get(color,color))
def base(title,source=None):
 im=Image.open(U/source).convert('RGB')if source else Image.new('RGB',(1920,1080),C['bg']);d=ImageDraw.Draw(im)
 d.rectangle((0,0,1920,175),fill=C['bg']);text(d,(96,48),title,52,'title',True);d.line((96,150,1824,150),fill=C['line'],width=2)
 # All supporting content ends at 880. Caption box has fixed y=970, top>=894.
 return im,d
def panel(im,path,xy,wh,crop=None):
 shot=Image.open(U/path).convert('RGB');shot=shot.crop(crop)if crop else shot
 assert abs(shot.width/shot.height-wh[0]/wh[1])<.01,'Preserve the source aspect ratio'
 shot=shot.resize(wh,Image.Resampling.LANCZOS);im.paste(shot,xy)
def arrow(d,a,b,color='a',width=6):
 d.line((*a,*b),fill=C[color],width=width);ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-18*math.cos(ang-.5),b[1]-18*math.sin(ang-.5)),(b[0]-18*math.cos(ang+.5),b[1]-18*math.sin(ang+.5))],fill=C[color])
def world_screen(data):
 eye=np.array([3.1,1.7,1.1]);target=np.array([0,1.02,5]);f=(target-eye);f/=np.linalg.norm(f);right=np.cross([0,1,0],f);right/=np.linalg.norm(right);up=np.cross(f,right);p=np.array(list(data['position'].values()))-eye;z=np.dot(p,f);t=math.tan(math.radians(42/2));return (960+np.dot(p,right)/z/t*540,540-np.dot(p,up)/z/t*540)
def main():
 ledger=[]
 def save(im,name,meaning,inputs):im.save(G/(name+'.png'));ledger.append({'file':name+'.png','meaning':meaning,'inputs':inputs,'maxSupportingContentY':880})
 im,d=base('UV 좌표 · 이 정점이 읽는 실제 텍스처 위치','surface.png');sel=json.loads((U/'uv-selection.json').read_text('utf8'));point=world_screen(sel)
 atlas=Image.open(U/'actual-character-atlas.png').resize((448,448),Image.Resampling.NEAREST);im.paste(atlas,(1290,245));d=ImageDraw.Draw(im);uv=(1290+448*sel['uv']['x'],245+448*(1-sel['uv']['y']));arrow(d,point,uv,'b');d.ellipse((point[0]-12,point[1]-12,point[0]+12,point[1]+12),outline=C['b'],width=4);d.ellipse((uv[0]-11,uv[1]-11,uv[0]+11,uv[1]+11),outline=C['b'],width=4)
 text(d,(1260,190),'이 캐릭터의 색상 텍스처',32,'a');text(d,(1250,725),'U 0.044  /  V 0.964',36,'title');text(d,(1250,784),'같은 메시의 정점 30번',30,'muted');save(im,'uv-data','Actual selected mesh UV and its matching texture texel. Atlas enlarged with nearest-neighbor; scene itself stays native.', ['surface.png','uv-selection.json','actual-character-atlas.png'])
 im,d=base('Skinning (스키닝) · 뼈의 영향이 표면으로','weights.png');point=world_screen(sel);arrow(d,point,(1230,395),'b');text(d,(1250,260),'선택한 정점의 실제 가중치',32,'a');text(d,(1250,350),'아래팔 80%',46,'title',True);text(d,(1250,425),'위팔 20%',46,'body',True);text(d,(1250,535),'뼈의 움직임을 이 비율로 혼합',31);text(d,(1250,600),'다른 정점은 다른 비율을 가집니다.',28,'muted');save(im,'weight-data','Actual forearm80 / upper-arm20 read from imported mesh, not assumed uniform weights.',['weights.png','weights-selection.json'])
 im,d=base('Bloom (블룸) · 같은 프레임을 단계별로')
 for i,(name,label)in enumerate([('postprocess.png','1  처음 화면'),('bloom-bright-pass.png','2  밝은 부분 선택'),('bloom-blur.png','3  주변으로 퍼뜨림'),('bloom-combined.png','4  원래 화면과 합성')]):
  x=160+(i%2)*830;y=220+(i//2)*345;text(d,(x,y-46),label,33,'a'if i<3 else'title',True);panel(im,name,(x,y),(640,300),(0,0,1920,900))
 save(im,'bloom-stages','Same camera image, extracted bright threshold, separable blur and combined shader outputs; identical top900px crop, no aspect distortion.',['postprocess.png','bloom-bright-pass.png','bloom-blur.png','bloom-combined.png'])
 im,d=base('Depth of Field (피사계 심도) · 깊이가 초점을 정할 때')
 for x,name,label in[(110,'postprocess-linear-depth.png','앞에서 저장한 실제 깊이'),(1020,'depth-of-field.png','캐릭터 거리 주변만 또렷하게')]:
  text(d,(x,215),label,34,'a');panel(im,name,(x,285),(790,444))
 arrow(d,(910,490),(1005,490));text(d,(110,800),'가림에 쓰던 깊이 → 초점 거리와 비교 → 멀어진 부분을 흐림',38,'title');save(im,'depth-reuse','The actual URP camera depth was read while alive and used for the depth-of-field pass.',['postprocess-linear-depth.png','depth-of-field.png','depth-readback.json'])
 im,d=base('Post-processing (후처리) · 완성 화면을 다시 입력으로')
 panel(im,'postprocess.png',(100,230),(800,450));panel(im,'bloom-combined.png',(1020,230),(800,450));arrow(d,(910,450),(1000,450));text(d,(100,710),'완성한 장면 이미지',36,'a');text(d,(1020,710),'주변 픽셀을 읽어 계산한 결과',36,'title');text(d,(100,810),'물체의 텍스처 대신, 이미 그린 화면을 읽습니다.',38);save(im,'post-handoff','The previous rendered image becomes the input for screen-space processing.',['postprocess.png','bloom-combined.png'])
 im,d=base('같은 실행 파일을 모든 GPU에 넣기 어려운 이유')
 for x,label,lines in[(100,'CPU',['같은 명령 체계','미리 만든 실행 파일']),(1060,'GPU',['제조사 · 세대별 구조','GPU 명령 · 드라이버 조합'])]:
  text(d,(x,230),label,60,'a',True)
  for i,line in enumerate(lines):text(d,(x,340+i*95),line,42)
 arrow(d,(100,610),(800,610));text(d,(100,660),'대상 명령 체계에 맞춰 배포',36,'muted');arrow(d,(1060,610),(1780,610),'b');text(d,(1060,660),'현재 GPU에 맞는 코드 준비',36,'title');text(d,(100,800),'컴파일: 프로그램을 실행 가능한 형태로 바꾸는 과정',38);save(im,'hardware','CPU executable compatibility and GPU architecture/driver targeting distinction.',['research/fact-checks.json'])
 im,d=base('Pipeline State Object (PSO) · 실행 상태를 함께 준비')
 for x,label in[(110,'셰이더 코드'),(730,'렌더 상태'),(1350,'파이프라인 상태 객체')]:
  d.rectangle((x,310,x+460,490),fill='#162026',outline=C['a'],width=3);text(d,(x+35,368),label,34)
 text(d,(610,364),'+',50,'title');arrow(d,(1200,400),(1325,400));text(d,(110,630),'깊이 검사 · 블렌딩 · 렌더 대상 형식 등',38,'muted');text(d,(110,785),'필요한 셰이더와 상태 조합을 사용할 순간 전에 준비합니다.',38,'title');save(im,'pso','PSO bundles shaders and rendering state. Examples are conceptual, not a game-specific captured state.',['research/fact-checks.json'])
 (G/'ledger.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print('Seven same-data cards ready')
if __name__=='__main__':main()
