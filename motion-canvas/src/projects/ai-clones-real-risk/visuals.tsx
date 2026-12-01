import {Img,Line,Node,Rect,Txt,Circle,makeScene2D,type View2D} from '@motion-canvas/2d';
import {createSignal,linear} from '@motion-canvas/core';
const C={bg:'#080e0b',ink:'#f0f3ec',muted:'#afbcb3',gold:'#efcf79',teal:'#7bcdc1',red:'#f08b7e',green:'#b8d795',line:'#46564b'};
const text=(s:string,x:number,y:number,size=43,color=C.ink)=> <Txt text={s} x={x} y={y} fontFamily={'Malgun Gothic'} fontSize={size} fontWeight={600} lineHeight={size*1.35} fill={color}/>;
export function* visual(view:View2D,d:any){
 const t=createSignal(0),smooth=(x:number)=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
 const at=(i:number)=>d.cueTimes?.[i]??([.2,d.duration*.3,d.duration*.56,d.duration*.76][i]??0);
 const show=(i:number)=>()=>smooth((t()-at(i))/.55);
 const add=(i:number,node:any)=>view.add(<Node opacity={show(i)}>{node}</Node>);
 const arrow=(points:[number,number][],i:number,color=C.teal)=>view.add(<Line points={points} stroke={color} lineWidth={7} end={show(i)} endArrow arrowSize={19} lineCap={'round'} lineJoin={'round'}/>);
 const box=(x:number,y:number,w:number,h:number,title:string,sub:string,col=C.teal,i=0)=>add(i,<Node><Rect x={x} y={y} width={w} height={h} stroke={col} lineWidth={3} fill={'#101c15'} radius={5}/>{text(title,x,y-22,43,col)}{text(sub,x,y+43,29,C.muted)}</Node>);
 const picture=(src:any,x:number,y:number,w:number,i=0)=>add(i,<Node><Img src={src} x={x} y={y} width={w} height={w*9/16}/><Rect x={x} y={y} width={w} height={w*9/16} stroke={C.line} lineWidth={3}/>{d.imageLabel?text(d.imageLabel,x,y+w*9/32+36,26,C.muted):null}</Node>);
 const file=(x:number,y:number,s:string,col:string,i=0)=>add(i,<Node><Rect x={x} y={y} width={330} height={75} fill={'#142319'} stroke={col} lineWidth={3}/><Rect x={x-130} y={y} width={22} height={32} stroke={col} lineWidth={3}/>{text(s,x+18,y,30,col)}</Node>);
 view.fill(C.bg);view.add(text(d.headline,0,-442,57,C.gold));
 view.add(<Line points={[[-865,-375],[865,-375]]} stroke={C.line} lineWidth={2}/>);
 view.add(text(d.kicker??'AI 시대의 게임 개발',-610,-340,27,C.muted));
 view.add(text('얌얌코딩',752,-340,27,C.muted));
 const image=d.image;
 if(d.kind==='risk'){
  add(0,<Node>{text('피드에서 본 사건',-490,-245,42,C.red)}<Rect x={-490} y={-10} width={620} height={340} stroke={C.red} lineWidth={4}/>{text('복제 소식\n반복 노출',-490,-10,59,C.ink)}</Node>);
  add(1,<Node>{text('내 게임에서 확인할 것',440,-245,42,C.teal)}{text('영상만으로 규칙이 보이나?',440,-110,38)}{text('한 기능에 재미가 몰려 있나?',440,20,38)}{text('그 다음 경험은 준비됐나?',440,150,38)}</Node>);
  arrow([[-130,-10],[52,-10]],1,C.gold);add(2,text('눈에 잘 띄는 사건 ≠ 전체 발생 확률',0,300,45,C.gold));
 }else if(d.kind==='demo'){
  add(0,text('버튼만 숨긴 데모',-465,-240,46,C.red));add(1,text('필요한 파일만 담은 데모',465,-240,46,C.teal));
  add(0,<Rect x={-465} y={10} width={640} height={410} stroke={C.red} lineWidth={4}/>);add(1,<Rect x={465} y={10} width={640} height={410} stroke={C.teal} lineWidth={4}/>);
  ['첫 지역','공용 캐릭터','마지막 보스','결말 영상'].forEach((s,i)=>file(-465,-120+i*91,s,i<2?C.ink:C.red));
  ['첫 지역','공용 캐릭터'].forEach((s,i)=>file(465,-120+i*91,s,C.teal,1));
  add(2,text('뒤쪽 보스 · 결말은 제외',465,115,34,C.green));
  arrow([[-100,5],[95,5]],1,C.gold);add(3,text('메뉴를 잠그기 → 배포 묶음을 점검하기',0,295,44,C.gold));
 }else if(d.kind==='compile'){
  ['C# 중간 코드','C++ 코드','네이티브 코드'].forEach((s,i)=>{box(-580+i*580,-95,440,200,s,['IL','변환','대상 플랫폼'][i],i===2?C.green:C.teal,i);if(i<2)arrow([[-345+i*580,-95],[-240+i*580,-95]],i+1)});
  box(0,205,1230,145,'코드 컴파일과 에셋 보호는 별도','이미지 · 소리 · 데모 포함 파일을 각각 확인',C.gold,3);
 }else if(d.kind==='engines'){
  box(-575,-135,420,190,'Godot','PCK 자원 묶음',C.teal,0);box(350,-135,1050,190,'키를 포함한 내보내기 템플릿','직접 컴파일 → 같은 키로 암호화·실행',C.teal,1);arrow([[-350,-135],[-200,-135]],1);
  box(-575,145,420,190,'Unreal Engine','pak 인덱스 · 데이터',C.green,2);box(350,145,1050,190,'목차와 내용의 보호 범위 선택','실행 때 필요한 키·데이터에 접근',C.green,3);arrow([[-350,145],[-200,145]],3,C.green);
  add(3,text('목표: 추출과 분석에 필요한 수고를 늘린다',0,328,39,C.gold));
 }else if(d.kind==='rights'){
  box(-560,-140,490,220,'규칙 · 아이디어','물고기를 종류별로 분류',C.muted,0);box(20,-140,490,220,'구체적 표현','코드 · 그림 · 소리 · 구성',C.teal,1);box(600,-140,490,220,'상표','이름 · 로고 등',C.gold,1);
  add(2,text('국내 게임 판례의 검토',0,92,39,C.muted));
  ['선택','배열','조합'].forEach((s,i)=>{box(-500+i*500,225,310,110,s,'',C.teal,2);if(i<2)arrow([[-328+i*500,225],[-183+i*500,225]],2)});
 }else if(d.kind==='evidence'){
  ['작업 원본','변경 기록','배포 기록'].forEach((s,i)=>{box(-570+i*570,-105,440,230,s,['그림 · 코드','언제 · 무엇을 변경','날짜 · 파일 식별'][i],i===1?C.gold:C.teal,i);if(i<2)arrow([[-335+i*570,-105],[-235+i*570,-105]],i+1)});
  box(0,220,1500,155,'원본 + 비교 부분 + 상대 페이지','주장할 대상과 증거를 하나로 연결',C.green,3);
 }else if(d.kind==='path'||d.kind==='recap'){
  const labels=d.labels??['경험 완성','선택해서 공개','파일 · 기록 관리'];
  labels.forEach((s:string,i:number)=>{box(-580+i*580,-95,470,265,s,d.notes?.[i]??'',i===0?C.teal:i===1?C.gold:C.green,i);if(i<2)arrow([[-330+i*580,-95],[-245+i*580,-95]],i+1)});
  add(3,text(d.bottom??'지키면서 완성하기',0,220,57,C.gold));
 }else if(d.kind==='localization'){
  if(image)picture(image,-485,-52,740);
  add(0,text('버리기와 팔기는 다른 행동',430,-240,39,C.gold));
  add(0,text('설명용 번역 버튼 예시',425,-160,27,C.muted));
  box(250,-35,330,160,'Discard','버리기',C.red,0);box(640,-35,330,160,'Sell','팔기',C.teal,1);
  add(2,text('용어 · 버튼 폭 · 목표 설명',425,170,38,C.ink));
  add(3,text('번역문을 실제 화면에서 확인',0,325,46,C.green));
 }else if(d.kind==='feedback'){
  if(image)picture(()=>d.phaseImages?.[t()<at(1)?0:t()<at(2)?1:2]??image,-430,-55,850);
  ['기다림','입력 순간','성공 반응'].forEach((s,i)=>{box(525,-210+i*185,560,130,s,'',i===2?C.gold:C.teal,i);if(i<2)arrow([[525,-136+i*185],[525,-100+i*185]],i+1)});
  add(3,text('결과뿐 아니라 과정도 기억에 남는다',0,324,45,C.gold));
 }else{
  if(image)picture(image,-440,-50,850);
  const labels=d.labels??['플레이어가 보는 장면','그 다음 행동의 이유','계속하고 싶은 경험'];
  labels.slice(0,3).forEach((s:string,i:number)=>{box(505,-215+i*180,620,130,s,d.notes?.[i]??'',i===2?C.gold:C.teal,i);if(i<2)arrow([[505,-140+i*180],[505,-108+i*180]],i+1)});
  add(3,text(d.bottom??'작은 결정들을 같은 방향으로 연결',0,328,43,C.green));
 }
 yield* t(d.duration,d.duration,linear);
}
