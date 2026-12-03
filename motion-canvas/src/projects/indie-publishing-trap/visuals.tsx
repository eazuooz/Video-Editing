import {Img,Line,Node,Rect,Txt,Circle,type View2D} from '@motion-canvas/2d';
import {createSignal,linear} from '@motion-canvas/core';
const C={bg:'#000000',ink:'#f5f5f5',muted:'#b8b8b8',gold:'#e8cf83',teal:'#73c7c2',red:'#f08b7e',green:'#b8d795',line:'#58616b',panel:'#101715'};
const txt=(s:string,x:number,y:number,size=40,color=C.ink)=><Txt text={s} x={x} y={y} fontFamily={'Malgun Gothic'} fontSize={size} fontWeight={600} lineHeight={size*1.34} fill={color}/>;
export function* visual(view:View2D,d:any){
 const t=createSignal(0),smooth=(x:number)=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
 const show=(i:number)=>()=>smooth((t()-(d.cueTimes[i]??0))/.55);
 const add=(i:number,node:any)=>view.add(<Node opacity={show(i)}>{node}</Node>);
 const arrow=(a:[number,number][],i:number,col=C.teal)=>view.add(<Line points={a} stroke={col} lineWidth={6} end={show(i)} endArrow arrowSize={18} lineCap={'round'} lineJoin={'round'}/>);
 const card=(x:number,y:number,w:number,h:number,s:string,n='',i=0,col=C.teal)=>add(i,<Node><Rect x={x} y={y} width={w} height={h} stroke={col} lineWidth={3} fill={C.panel} radius={5}/>{txt(s,x,y-(n?22:0),s.length>18?34:40,col)}{n?txt(n,x,y+40,28,C.muted):null}</Node>);
 const person=(x:number,y:number,i=0,col=C.teal)=>add(i,<Node><Circle x={x} y={y-34} size={50} fill={col}/><Rect x={x} y={y+23} width={75} height={64} radius={15} fill={col}/></Node>);
 const paper=(x:number,y:number,s:string,i=0,col=C.teal)=>add(i,<Node><Rect x={x} y={y} width={186} height={168} fill={C.panel} stroke={col} lineWidth={3}/><Line points={[[x-60,y-36],[x+60,y-36]]} stroke={col} lineWidth={5}/><Line points={[[x-60,y-10],[x+26,y-10]]} stroke={col} lineWidth={5}/>{txt(s,x,y+46,26,col)}</Node>);
 const image=(x=-465,y=-80,w=750)=>{if(d.image)add(0,<Node><Img src={d.image} x={x} y={y} width={w} height={w*9/16}/>{txt(d.imageLabel,x,y+w*9/32+30,25,C.muted)}</Node>)};
 const summary=(i=3)=>add(i,txt(d.bottom,0,302,d.bottom.length>35?34:41,C.gold));
 const triple=()=>{d.labels.forEach((s:string,i:number)=>{card(-570+i*570,-70,460,240,s,d.notes[i],i,[C.teal,C.gold,C.green][i]);if(i<2)arrow([[-326+i*570,-70],[-245+i*570,-70]],i+1)});summary()};
 view.fill(C.bg);view.add(txt(d.headline,0,-443,d.headline.length>32?49:54,C.gold));view.add(<Line points={[[-860,-375],[860,-375]]} stroke={C.line} lineWidth={2}/>);view.add(txt(d.kicker,-325,-339,26,C.muted));view.add(txt('얌얌코딩',749,-339,26,C.muted));
 if(d.kind==='negotiation-gap'){
  card(-510,-180,650,205,'첫 계약의 개발팀','개발 경험 ≠ 계약 경험',0,C.teal);
  card(510,-180,650,205,'계약을 반복한 회사','조건·정산·협상 경험 축적',1,C.gold);
  arrow([[-150,-180],[145,-180]],1,C.red);
  card(0,88,1380,160,'자금 압박 → 검토·수정 요구를 포기할 위험','비교할 제안 · 독립적인 검토 · 운영 자금의 여유',2,C.red);
  summary();
 }else if(d.kind==='companies'){
  [['레드브릭하우스','퍼블리싱','100억 유치: 경영진 인터뷰'],['INDIECATER','개발사 지원','NDUS 레이블 · 자체 개발 병행'],['Smilegate','테스트 지원','INDIE BOOST LAB ≠ STOVE 퍼블리싱']].forEach((r,i)=>{paper(-570+i*570,-160,r[1],i,[C.teal,C.gold,C.green][i]);add(i,<Node>{txt(r[0],-570+i*570,5,39,[C.teal,C.gold,C.green][i])}{txt(r[2],-570+i*570,88,25,C.muted)}</Node>)});summary();
 }else if(d.kind==='neowiz-catalog'){
  card(-560,-210,390,140,'본편 14편','현재 Steam 출시작',0,C.gold);card(0,-210,440,140,'NEOWIZ 개발 4편','상점 개발사 표기',1,C.teal);card(560,-210,440,140,'다른 개발사명 10편','소유관계 판정 아님',1,C.green);
  const games=['스컬','산나비','메탈유닛','댄디 에이스','사망여각','블레이드 어썰트','언소울드','아카','플레비 퀘스트','셰이프 오브 드림즈'];
  games.forEach((s,i)=>add(2,txt(s,(i%2===0?-430:430),-66+Math.floor(i/2)*63,33,C.ink)));summary();
 }else if(d.kind==='neowiz-hits'){
  d.labels.forEach((s:string,i:number)=>{const x=-570+i*570;add(i,<Node><Img src={d.images[i]} x={x} y={-110} width={510} height={287}/>{txt(s,x,81,i===2?31:39,[C.teal,C.gold,C.green][i])}{txt(d.notes[i],x,146,25,C.muted)}</Node>)});summary();
 }else if(d.kind==='developer-finance'){
  add(0,<Node>{txt('개발사',-570,-232,32,C.muted)}{txt('매출액',40,-232,32,C.muted)}{txt('영업이익',580,-232,32,C.muted)}</Node>);
  [['리자드스무디','52.4억 원','46.5억 원'],['사우스포게임즈','10.44억 원','1,113만 원']].forEach((r,i)=>{add(i,<Node><Rect x={0} y={-115+i*172} width={1620} height={137} fill={C.panel} stroke={C.line} lineWidth={2}/>{txt(r[0],-570,-115+i*172,39,C.teal)}{txt(r[1],40,-115+i*172,45)}{txt(r[2],580,-115+i*172,47,C.gold)}</Node>)});
  add(2,txt('급여 · 원가 · 판관비를 지출한 뒤 남은 영업이익',0,204,34,C.muted));summary();
 }else if(d.kind==='neowiz-business'){
  card(-480,-160,650,205,'자체 개발 6 프로젝트','2026년 3분기 신작 목록',0,C.teal);card(480,-160,650,205,'퍼블리싱 3 프로젝트','역대 누적 출시작 수가 아님',1,C.gold);
  card(0,115,1360,170,'ZAKAZANE 신작 · 800만 달러 계약','2024.11 발표 · 글로벌 퍼블리싱 권리',2,C.green);summary();
 }else if(d.kind==='dragon-dispute'||d.kind==='dragon-exit'){
  d.labels.forEach((s:string,i:number)=>{const x=-570+i*570;card(x,-90,490,220,s,d.notes[i],i,[C.teal,C.red,C.gold][i]);if(i<2)arrow([[x+255,-90],[x+305,-90]],i+1,C.gold)});
  add(2,txt(d.kind==='dragon-dispute'?'웹젠: 추가 투자·서비스 정상화 협의 중이었다':'하운드13 자체 배급 · 웹젠은 항고 의사 표명',0,132,35,C.muted));summary();
 }else if(d.kind==='leverage'){
  card(-600,-20,390,220,'쌓인 경험 · 판매망','매체 / 현지화 / 스토어',0,C.gold);['게임 A','게임 B','게임 C'].forEach((s,i)=>{paper(500,-210+i*210,s,i===0?1:2);arrow([[-380,-20],[50,-20],[50,-210+i*210],[390,-210+i*210]],i===0?1:2,C.teal)});add(3,txt('같은 역량을 다음 작품에도 활용',-350,215,38,C.green));summary();
 }else if(d.kind==='risk'){
  card(-460,-180,630,170,'퍼블리셔','여러 작품의 투자금을 회수',0,C.gold);card(460,-180,630,170,'작은 개발팀','한 작품에서 다음 개발비 확보',1,C.teal);
  ['A','B','C'].forEach((s,i)=>paper(-700+i*230,80,s,0,i===2?C.red:C.gold));person(430,70,1,C.teal);paper(650,90,'다음 작품',2,C.red);arrow([[-50,-180],[55,-180]],2,C.red);add(2,txt('회수 전에는 추가 정산 0일 수도',380,234,35,C.red));summary();
 }else if(d.kind==='portfolio'){
  person(-675,-110);card(-675,110,300,145,'개발팀','한 작품에 집중',0,C.teal);paper(-310,0,'한 게임',0);arrow([[-620,-110],[-430,-20]],0);
  person(150,-110,1,C.gold);['A','B','C','D'].forEach((s,i)=>paper(420+(i%2)*260,-160+Math.floor(i/2)*250,s,1,i===3?C.red:C.teal));
  arrow([[205,-110],[293,-160]],1,C.gold);arrow([[205,-110],[293,90]],1,C.gold);add(2,txt(d.kind==='risk'?'한 작품의 생존 ≠ 여러 투자의 회수':'경험 · 판매망을 여러 게임에 재사용',0,220,40,C.ink));summary();
 }else if(d.kind==='terms'){
  card(-550,-170,450,205,'RS · 수익 배분율','어떤 금액의 몇 %인가',0);card(0,-170,450,205,'MG · 최소보장금','계약에 따라 선지급',1,C.gold);card(550,-170,450,205,'Recoupment','정산에서 비용 회수',2,C.red);
  ['선지급','개발에 사용','정산에서 회수'].forEach((s,i)=>{card(-520+i*520,160,380,115,s,'',i===0?1:2,i===2?C.red:C.gold);if(i<2)arrow([[-310+i*520,160],[-205+i*520,160]],2,C.gold)});summary();
 }else if(d.kind==='waterfall-a'){
  const values=[10,9,6.3],labels=['소비자 결제','환불·거래 세금 제외','플랫폼 비용 제외'];
  values.forEach((v,i)=>{let x=-580+i*580;add(i,<Node><Rect x={x} y={160-v*18} width={300} height={v*36} fill={[C.muted,C.teal,C.gold][i]}/>{txt(v+'억',x,160-v*36-45,57,[C.muted,C.teal,C.gold][i])}{txt(labels[i],x,215,31)}</Node>);if(i<2){arrow([[x+170,-30],[x+395,-30]],i+1);add(i+1,txt(i===0?'− 1억':'− 2.7억',x+290,-86,32,C.red))}});add(2,txt('수수료 30% × 9억',580,-295,29,C.muted));summary();
 }else if(d.kind==='waterfall-b'){
  card(-620,-145,390,195,'입금 6.3억','회수 전',0,C.muted);card(0,-145,550,195,'먼저 회수 3.3억','선급 2억 + 합의 비용 1.3억',1,C.red);arrow([[-400,-145],[-290,-145]],1,C.red);
  card(635,-145,340,195,'잔액 3억','배분 기준',2,C.gold);arrow([[300,-145],[440,-145]],2,C.gold);
  card(330,165,420,130,'개발사 1.5억','출시 후 추가 정산',3,C.teal);card(-330,165,420,130,'퍼블리셔 1.5억','회수 이후 배분 몫',3,C.muted);arrow([[635,-35],[635,50],[330,50],[330,86]],3);arrow([[635,50],[-330,50],[-330,86]],3,C.muted);summary();
 }else if(d.kind==='cash-profit'){
  card(-560,-150,420,180,'선급금 2억','개발 중 이미 받음',0);add(1,txt('+',-260,-150,64,C.gold));card(45,-150,450,180,'추가 정산 1.5억','출시 후 받음',1);add(2,txt('=',350,-150,62,C.gold));card(645,-150,380,180,'총수입 3.5억','개발사 누적 현금 유입',2,C.gold);
  ['팀 급여','외주 · 장비','운영비 · 세금'].forEach((s,i)=>card(-540+i*540,160,430,130,s,'여기서 별도 부담',3,C.red));summary();
 }else if(d.kind==='cost-control'){
  add(0,txt('매출과 배분율은 같은 조건',0,-254,37,C.muted));
  [['합의 비용 1.3억','배분 잔액 3억','개발사 1.5억'],['합의 비용 2.3억','배분 잔액 2억','개발사 1억']].forEach((r,i)=>{let y=-90+i*220;r.forEach((s,k)=>{card(-560+k*560,y,430,140,s,'',i?2:k===2?1:0,i?C.red:C.teal);if(k<2)arrow([[-325+k*560,y],[-240+k*560,y]],i?2:1,i?C.red:C.teal)})});summary();
 }else if(d.kind==='northend'||d.kind==='industry'){
  image(-460,-80,770);let vals=d.kind==='northend'?['총매출 $560,000','회사 세전 약 $172,000','개인 몫 약 $73,000']:['회사 수입 약 $1,500,000','운영 뒤 부채 $140,000','IP 매각 $5,000'];
  vals.forEach((s,i)=>{card(470,-226+i*175,670,126,s,'',i,[C.muted,C.gold,C.red][i]);if(i<2)arrow([[470,-159+i*175],[470,-121+i*175]],i+1,C.gold)});summary();
 }else if(d.kind==='rights'){
  paper(-620,-80,'개발사 소유 IP',0);person(-620,140,0);card(0,-160,530,160,'독점 이용권','지역 · 플랫폼 · 기간',1,C.red);arrow([[-500,-80],[-290,-160]],1,C.red);['후속작','상품화','영상화'].forEach((s,i)=>card(610,-210+i*170,350,110,s,'',2,C.gold));arrow([[285,-160],[405,-160]],2,C.gold);summary();
 }else if(d.kind==='milestones'){
  add(0,<Line points={[[-780,0],[780,0]]} stroke={C.line} lineWidth={6}/>);['빌드 제출','검수 · 답변','수정 범위','최종 출시'].forEach((s,i)=>{let x=-690+i*460;add(Math.min(i,2),<Node><Circle x={x} y={0} size={25} fill={i===3?C.gold:C.teal}/>{txt(s,x,-70,36)}{txt(['명확한 기준','답변 기한','비용 담당','최종 기한'][i],x,73,29,C.muted)}</Node>)});add(2,<Node><Line points={[[-600,180],[720,180]]} endArrow arrowSize={22} stroke={C.red} lineWidth={8}/>{txt('일정이 늘어나는 동안 → 급여 · 운영비 지출',0,235,35,C.red)}</Node>);summary();
 }else if(d.kind==='scope'){
  ['PC','콘솔','모바일'].forEach((s,i)=>{card(-600,-200+i*180,300,125,s,'',i);arrow([[-435,-200+i*180],[65,-200+i*180]],i,i===0?C.teal:C.red);card(370,-200+i*180,550,125,['출시 완료','이식 대기','출시 지연'][i],'',i,i===0?C.teal:C.red)});add(3,txt('전체 완료 때 잔금?   다른 플랫폼 비용까지 회수?',0,300,38,C.gold));
 }else if(d.kind==='accounting'||d.kind==='checklist'){
  const rows=d.kind==='accounting'?[['판매량 · 환불','지역 / 플랫폼별'],['수수료 · 회수 비용','증빙 / 합의 한도'],['지급액 · 지급일','검증 / 이의 제기']]:[['돈','선급금 / 회수 / 지급 시점'],['권리 · 의무','IP / 독점 / 출시와 지원'],['나오는 조건','지연 / 미지급 / 권리 반환']];
  rows.forEach((r,i)=>{add(i,<Node><Rect x={0} y={-200+i*165} width={1530} height={128} fill={C.panel} stroke={C.line} lineWidth={2}/>{txt(r[0],-510,-200+i*165,37,C.teal)}{txt(r[1],260,-200+i*165,37,C.ink)}</Node>)});summary();
 }else if(d.kind==='marketing'||d.kind==='exit'){
  paper(-650,-100,d.kind==='marketing'?'“2억 상당” 약속':'장기 미출시',0,C.red);arrow([[-530,-100],[-330,-100]],1,C.gold);
  d.labels.forEach((s:string,i:number)=>{card(290,-215+i*170,1030,125,s,d.notes[i],i+1,i===2?C.green:C.teal)});summary();
 }else if(d.image){
  image();d.labels.forEach((s:string,i:number)=>{card(470,-220+i*177,650,132,s,d.notes[i],i,i===2?C.gold:C.teal);if(i<2)arrow([[470,-148+i*177],[470,-115+i*177]],i+1)});summary();
 }else{triple()}
 yield* t(d.duration,d.duration,linear);
}
