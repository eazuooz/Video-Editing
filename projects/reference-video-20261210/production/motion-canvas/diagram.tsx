import {Circle,Img,Line,Node,Rect,Txt,makeScene2D} from '@motion-canvas/2d';
import {createSignal,tween,useScene} from '@motion-canvas/core';

const C={bg:'#000000',text:'#f5f5f5',muted:'#b8b8b8',title:'#e8cf83',a:'#73c7c2',b:'#f39a4b',line:'#6b7280',surface:'#162026'};
type P=[number,number];
const titles:Record<string,string>={pipeline:'Shader (셰이더) · 데이터가 화면이 되는 순서',projection:'Vertex Shader (정점 셰이더) · 공간에서 화면으로',coverage:'Rasterization (래스터화) · 삼각형이 덮는 샘플',interpolation:'UV Interpolation (UV 보간) · 꼭짓점 사이의 값',painter:'Overdraw (오버드로) · 마지막 색 아래의 계산',depth_cell:'Depth Buffer (깊이 버퍼) · 같은 한 칸의 앞뒤',earlyz:'Early-Z (얼리 제트) · 색을 계산하기 전에',ordering:'Front-to-Back (가까운 것부터) · 가려질 계산 줄이기',compute:'Compute Shader (컴퓨트 셰이더) · 많은 데이터의 같은 계산',height_grid:'Height Field (높이표) · 같은 물결의 실제 값',wave_update:'Wave Update (파동 갱신) · 읽는 표와 쓰는 표',handoff:'하나의 높이표 → 계산 → 물결 → 조명',compile:'Shader Compilation (셰이더 컴파일) · 내 GPU의 실행 코드',stutter:'필요한 코드가 준비되는 시점',cache:'Shader Cache (셰이더 캐시) · 준비한 결과의 재사용',recap:'정점 · 색 · 계산 · 후처리 → 실행 준비'};

export default makeScene2D(function*(view){
 const vars=useScene().variables;const mode=vars.get('mode','pipeline')();const seconds=vars.get('seconds',12)();
 const p=createSignal(0);view.fill(C.bg);
 const text=(value:string|(()=>string),pos:P,size=36,color=C.text)=>new Txt({text:value,position:pos,fontFamily:'Malgun Gothic',fontSize:size,fill:color});
 const box=(label:string,pos:P,w=300,h=108,color=C.a)=>{
  const n=new Node({position:pos});n.add(new Rect({width:w,height:h,fill:C.surface,stroke:color,lineWidth:3,radius:5}));n.add(text(label,[0,0],34));view.add(n);return n;
 };
 const arrow=(a:P,b:P,color=C.a)=>{const line=new Line({points:[a,b],stroke:color,lineWidth:5,endArrow:true,arrowSize:15});view.add(line);return line;};
 view.add(text(titles[mode]??mode,[-50,-445],48,C.title));view.add(text('원리 도식',[765,-385],26,C.muted));
 view.add(new Line({points:[[-864,-360],[864,-360]],lineWidth:1,stroke:C.line}));
 if(mode==='pipeline'||mode==='compute'||mode==='handoff'||mode==='recap'){
  const labels=mode==='compute'?['높이표','이웃 칸 계산','다음 높이표']:mode==='handoff'?['GPU 높이표','정점 높이 변화','표면의 기울기','빛과 반사']:mode==='recap'?['정점 · 표면','물결 계산','화면 후처리','내 GPU 실행 준비']:['정점 위치','화면 샘플','픽셀의 색','완성 이미지'];
  const xs=labels.length===3?[-560,0,560]:[-675,-225,225,675];
  labels.forEach((label,i)=>{const n=box(label,[xs[i],-90],labels.length===3?340:330);n.opacity(()=>Math.min(1,Math.max(.18,p()*5-i+.5)));if(i)arrow([xs[i-1]+(labels.length===3?170:165),-90],[xs[i]-(labels.length===3?170:165),-90]);});
  view.add(text(mode==='handoff'?'앞 단계에서 만든 같은 데이터를 다음 단계가 읽습니다.':mode==='compute'?'읽는 데이터 → 같은 규칙 → 각 칸의 결과':'한 장면을 유지하고, 필요한 계산을 차례로 연결합니다.',[0,300],36));
  if(mode==='pipeline'){box('깊이 비교',[210,130],330,84,C.b);arrow([225,-35],[225,85],C.b);}
 }
 if(mode==='projection'){
  const camera:P=[-680,215];const screenX=-350;view.add(new Circle({position:camera,width:40,height:40,fill:C.a}));view.add(text('카메라',[-680,275],30,C.a));
  view.add(new Line({points:[[screenX,-290],[screenX,260]],stroke:C.text,lineWidth:5}));view.add(text('화면',[-350,285],30));
  for(const [x,color,label] of [[-40,C.a,'가까운 기둥'],[650,C.b,'먼 기둥']] as const){
   const bottom:P=[x,215],top:P=[x,-240];view.add(new Line({points:[bottom,top],stroke:color,lineWidth:16}));view.add(text(label,[x,285],30,color));
   arrow(camera,top,color);const y=camera[1]+(top[1]-camera[1])*(screenX-camera[0])/(x-camera[0]);
   view.add(new Circle({position:[screenX,y],width:19,height:19,fill:color}));
   view.add(new Line({points:[[screenX+20,215],[screenX+20,y]],stroke:color,lineWidth:10}));
  }
  view.add(text('실제 높이가 같아도, 화면에 투영된 높이는 달라집니다.',[0,325],36));
 }
 if(mode==='coverage'||mode==='interpolation'){
  const a:P=[-600,230],b:P=[-170,-240],c:P=[250,220];
  const inside=(x:number,y:number)=>{const den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);const u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den;const v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den;return u>=0&&v>=0&&u+v<=1;};
  if(mode==='coverage'){
   let n=0;for(let y=-275;y<=275;y+=50)for(let x=-675;x<=325;x+=50){const chosen=inside(x,y);const order=n++;const r=new Rect({position:[x,y],width:48,height:48,fill:()=>chosen&&p()>order/270?C.a:'#11181c',stroke:C.line,lineWidth:1});view.add(r);view.add(new Circle({position:[x,y],width:4,height:4,fill:C.muted}));}
   view.add(text('픽셀 중심',[590,-160],32,C.a));view.add(text('안쪽 샘플만 선택',[590,-90],36));view.add(text('단일 샘플 설명 모형',[590,150],27,C.muted));
  }else{
   view.add(new Line({points:[a,b,c],closed:true,fill:'#243239',stroke:C.a,lineWidth:5}));
   [a,b,c].forEach((point,i)=>{view.add(new Circle({position:point,width:24,height:24,fill:[C.a,C.b,C.title][i]}));view.add(text(['UV A','UV B','UV C'][i],[point[0],point[1]+(i===1?-50:50)],32));});
   const selected:P=[-170,65];view.add(new Circle({position:selected,width:20,height:20,fill:C.text}));[a,b,c].forEach(point=>arrow(point,selected,C.line));
   box('세 꼭짓점의 UV',[590,-180],340);box('위치에 맞게 보간',[590,0],340);box('텍스처 색 읽기',[590,180],340);arrow([590,-125],[590,-55]);arrow([590,55],[590,125]);
   view.add(text('원근 보정은 거리 관계도 반영합니다.',[-170,330],32,C.muted));
  }
  view.add(new Line({points:[a,b,c],closed:true,stroke:C.b,lineWidth:6}));
 }
 if(mode==='painter'||mode==='depth_cell'){
  const labels=mode==='painter'?['하늘','산','건물','사람']:['사람 0.4','건물 0.8','벽 0.2'];
  const colors=mode==='depth_cell'?[C.a,C.line,C.b]:[C.line,C.a,C.b,C.title];
  labels.forEach((label,i)=>{const x=-630+i*350;box(label,[x,-210],290,95,colors[i]);arrow([x,-160],[x,10],colors[i]);});
  // R17's measured narration names the farther building at 4.50s and updates the closer wall at 7.80s.
  const state=()=>mode==='depth_cell'?(p()*seconds<4.5?0:p()*seconds<7.8?1:2):Math.min(labels.length-1,Math.floor(p()*labels.length));
  view.add(new Rect({position:[-80,100],width:180,height:180,fill:()=>mode==='depth_cell'?(state()<2?C.a:C.b):colors[state()],stroke:C.text,lineWidth:4}));
  view.add(text('같은 화면 샘플',[-80,240],34));
  if(mode==='depth_cell'){
   view.add(text(()=>['저장 깊이 0.4','0.8 → 더 멀어서 버림','0.2 → 더 가까워서 갱신'][state()],[500,100],36));
   view.add(text('가까울수록 작은 값인 설명 모형 · 불투명 표면',[0,330],28,C.muted));
  }else{
   view.add(text(()=>mode==='painter'?`이 칸에 색 계산 ${state()+1}회`:'가까운 벽의 깊이가 뒤쪽 표면을 막습니다.',[420,100],34));
   view.add(text('한 화면 샘플에 색을 차례로 덮는 설명 모형',[0,330],28,C.muted));
  }
 }
 if(mode==='ordering'){
  const rows=[{y:-180,labels:['건물','사람','벽'],count:'색 계산 3번'},{y:130,labels:['벽','사람','건물'],count:'벽의 색 1번'}];
  rows.forEach((row,rowIndex)=>{
   row.labels.forEach((label,i)=>{box(label,[-630+i*370,row.y],270,100,label==='벽'?C.b:C.a);if(i)arrow([-630+(i-1)*370+135,row.y],[-630+i*370-135,row.y]);});
   box(row.count,[650,row.y],330,110,rowIndex===0?C.line:C.b);
   arrow([245,row.y],[485,row.y],C.b);
  });
  view.add(text('같은 한 샘플에서 가장 가까운 벽의 색만 최종적으로 남습니다.',[0,275],32));
  view.add(text('Early-Z가 가능한 불투명 샘플의 처리 횟수 설명 모형',[0,330],26,C.muted));
 }
 if(mode==='earlyz'){
  const top=[[-620,-180],[-100,-180],[520,-180]] as P[];const bottom=[[-620,110],[-100,110],[520,110]] as P[];
  ['후보 샘플','색 계산','깊이 검사 → 버림'].forEach((label,i)=>{box(label,top[i],400,105,i===1?C.b:C.line);if(i)arrow([top[i-1][0]+200,-180],[top[i][0]-200,-180],C.line);});
  ['후보 샘플','먼 표면을 먼저 거름','색 계산을 건너뜀'].forEach((label,i)=>{box(label,bottom[i],400,105,i===1?C.a:C.line);if(i)arrow([bottom[i-1][0]+200,110],[bottom[i][0]-200,110],C.a);});
  view.add(text('가능한 조건에서는 깊이 검사를 앞당겨 같은 결과를 더 적은 계산으로 얻습니다.',[0,325],32));
 }
 if(mode==='height_grid'||mode==='wave_update'){
  const frames=vars.get('heightFrames',[] as {frame:number,windowSize:number,heights:number[]}[])();
  if(frames.length<3)throw new Error('Actual GPU height readback is required before rendering water diagrams.');
  const show=(frame:{frame:number,windowSize:number,heights:number[]},cx:number,label:string)=>{
   const size=frame.windowSize;view.add(text(label,[cx,-285],34,C.a));
   for(let y=0;y<size;y++)for(let x=0;x<size;x++){const v=frame.heights[y*size+x];const pos:P=[cx+(x-(size-1)/2)*72,-15+(y-(size-1)/2)*72];view.add(new Rect({position:pos,width:70,height:70,fill:v<0?'#243f4b':'#4b3624',stroke:C.line,lineWidth:1}));view.add(text(v.toFixed(2),pos,24,x===3&&y===3?C.title:C.text));}
  };
  if(mode==='height_grid'){show(frames[0],-350,'GPU 높이표 · 가운데 충격 직후');view.add(text('음수 높이 = 기준면 아래',[460,-70],36,C.a));view.add(text('이 값으로 실제 물 표면을 내립니다.',[460,30],30));}
  else{show(frames[0],-440,'현재 표');show(frames[1],440,'다음 표');arrow([-140,-15],[140,-15]);}
  view.add(text('같은 컴퓨트 결과에서 읽은 중앙 7×7칸',[0,330],28,C.muted));
 }
 if(mode==='compile'){
  box('배포된 중간 표현',[-580,-80],440);view.add(text('DXIL / SPIR-V',[-580,15],32,C.a));
  box('드라이버가 컴파일',[0,-80],400);arrow([-360,-80],[-200,-80]);
  box('GPU 실행 코드',[590,-80],380);arrow([200,-80],[400,-80]);
  box('GPU 세대 · 드라이버 버전',[0,150],510,90,C.b);arrow([0,105],[0,-25],C.b);
  view.add(text('실행할 코드와 필요한 파이프라인 상태를 준비합니다.',[0,305],36));
 }
 if(mode==='stutter'){
  box('필요한 효과가 처음 등장',[-550,-120],500);box('아직 준비 중인 코드',[150,-120],480,108,C.b);arrow([-300,-120],[-90,-120],C.b);
  box('준비 완료',[150,120],480);box('다음 화면',[710,120],260);arrow([150,-65],[150,65],C.b);arrow([390,120],[580,120]);
  view.add(text('필요한 순간 전에 준비를 끝내면 이 대기를 피할 수 있습니다.',[0,275],34));
  view.add(text('효과가 필요한 순간과 코드 준비 시점을 연결한 개념도',[0,330],27,C.muted));
 }
 if(mode==='cache'){
  box('이전에 준비한 결과',[-600,-70],400);box('현재 환경과 호환?',[-60,-70],430);arrow([-400,-70],[-275,-70]);
  box('재사용',[610,-190],340,105,C.a);box('필요한 부분 다시 준비',[610,110],440,105,C.b);arrow([155,-70],[440,-190]);arrow([155,-70],[390,110],C.b);
  view.add(text('게임 · GPU · 드라이버가 바뀌면 필요한 준비도 달라질 수 있습니다.',[0,330],32));
 }
 yield* tween(seconds,value=>p(value));
});
