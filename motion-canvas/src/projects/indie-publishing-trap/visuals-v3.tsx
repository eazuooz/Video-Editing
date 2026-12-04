import {Img,Line,Node,Rect,Txt,type View2D} from '@motion-canvas/2d';
import {createSignal,linear} from '@motion-canvas/core';
const C={bg:'#000000',ink:'#f5f5f5',muted:'#b8b8b8',gold:'#e8cf83',teal:'#73c7c2',red:'#f08b7e',panel:'#101715',line:'#58616b'};
const text=(s:string,x:number,y:number,size=38,color=C.ink)=><Txt text={s} x={x} y={y} fontFamily={'Malgun Gothic'} fontSize={size} fontWeight={600} lineHeight={size*1.34} fill={color}/>;
export function* visual(view:View2D,d:any){
 const t=createSignal(0),show=(i:number)=>()=>{let x=Math.min(1,Math.max(0,(t()-(d.cueTimes[i]??0))/.55));return x*x*(3-2*x)};
 const add=(i:number,n:any)=>view.add(<Node opacity={show(i)}>{n}</Node>);
 const box=(x:number,y:number,w:number,h:number,title:string,note:string,i:number,col=C.teal)=>add(i,<Node><Rect x={x} y={y} width={w} height={h} fill={C.panel} stroke={col} lineWidth={3}/>{text(title,x,y-24,title.length>22?30:38,col)}{text(note,x,y+43,27,C.muted)}</Node>);
 view.fill(C.bg);view.add(text(d.headline,0,-443,d.headline.length>32?49:54,C.gold));view.add(<Line points={[[-860,-375],[860,-375]]} stroke={C.line} lineWidth={2}/>);view.add(text(d.kicker,-325,-339,26,C.muted));view.add(text('얌얌코딩',749,-339,26,C.muted));
 if(d.kind==='catalog-v3'){
  box(0,-232,1590,130,'현재 Steam에서 확인한 외부 개발명 출시 본편 9편','역대 전체 계약 수와 구분',1,C.gold);
  ['스컬 · 산나비 · 메탈유닛','댄디 에이스 · 사망여각 · 블레이드 어썰트','언소울드 · 아카 · 셰이프 오브 드림즈'].forEach((s,i)=>add(1,text(s,0,-102+i*64,36)));
  box(-430,170,790,130,'플레비 퀘스트 / Kill The Shadow','입사 또는 배급 표기 변경 · 별도 확인',2,C.teal);
  box(430,170,790,130,'모바일 · 온라인 · 출시 예정작','계약·서비스 범위별 분리',3,C.red);
 }else if(d.kind==='team-years-v3'){
  d.labels.forEach((s:string,i:number)=>{const x=-570+i*570;add(i,<Node><Img src={d.images[i]} x={x} y={-110} width={510} height={287}/>{text(s,x,81,i===2?34:40,[C.teal,C.gold,C.red][i])}{text(d.notes[i],x,151,27,C.muted)}</Node>)});
 }else if(d.kind==='labor-budget-v3'){
  box(-520,-176,650,180,'월 2,156,880원','2026년 · 월 209시간 환산',0,C.teal);
  box(430,-176,650,180,'3명 × 36개월','동일 월급을 받는 가상 팀',1,C.gold);
  add(1,text('×',-45,-178,60,C.gold));
  box(0,68,1590,200,'임금만 232,943,040원','사업주 부담 보험 · 퇴직금 · 외주 · 장비 비용 추가',2,C.red);
 }else if(d.kind==='new-labels-v3'){
  box(-430,-172,790,230,'레드브릭하우스','100억 유치 인터뷰 · 지스타 8종',0,C.gold);
  box(430,-172,790,230,'INDIECATER','공식 목록에 2027년 예정작 다수',1,C.teal);
  box(0,120,1640,160,'누가 · 얼마를 · 언제까지 실행하는가','담당 인력 / 실제 예산 / 완료 기한 / 정산 기준',2,C.red);
 }else if(d.kind==='publisher-value-v3'){
  box(-540,-145,480,220,'외부 게임 발굴','개발팀의 창작 역량',0,C.teal);
  box(0,-145,480,220,'글로벌 판권 확보','ZAKAZANE · $800만 계약',1,C.gold);
  box(540,-145,480,220,'장기 사업으로 확장','게임과 팬층 · 다음 투자',2,C.red);
  add(3,text('내 게임이 상대 사업에 보태는 가치',0,150,43,C.ink));
 }else if(d.kind==='cash-labor-v3'){
  box(-550,-220,470,150,'선급금 2억','개발 중 수령',0,C.teal);
  add(1,text('+',-250,-220,55,C.gold));box(40,-220,460,150,'추가 정산 1.5억','출시 후 수령',1,C.teal);
  add(2,text('=',345,-220,55,C.gold));box(640,-220,430,150,'총유입 3.5억','선급금 1회 포함',2,C.gold);
  box(-450,30,700,180,'임금 기준 약 2.33억','3명 × 3년 · 2026년 급여 수준',3,C.red);
  box(450,30,700,180,'남은 약 1.17억','외주 · 장비 · 운영 · 추가 고용비용 전',3,C.gold);
  add(3,text('매출 10억 → 총유입 3.5억 → 노동값 확보 후 약 1.17억',0,211,37,C.ink));
 }
 add(3,text(d.bottom,0,302,d.bottom.length>42?30:36,C.gold));
 yield* t(d.duration,d.duration,linear);
}
