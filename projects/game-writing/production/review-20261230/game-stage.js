// Presentation layer for the recorded playtest. The original document owns every event and response.
(() => {
  const screen = document.createElement('canvas');
  screen.width=1920;screen.height=1080;
  const pen=screen.getContext('2d',{alpha:false,willReadFrequently:true});
  const ink='#102f37', dark='#0c242f', gold='#ffd688', ivory='#fff5db', mint='#86e8cc';
  const font='"Noto Sans KR","Malgun Gothic",sans-serif';
  const pill=(x,y,w,h,r,col,border=null,size=2,c=pen)=>{
    c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=col;c.fill();
    if(border){c.lineWidth=size;c.strokeStyle=border;c.stroke();}
  };
  function label(str,x,y,size,col=ivory,weight=700,align='left',c=pen){
    c.textAlign=align;c.textBaseline='middle';c.font=weight+' '+size+'px '+font;
    c.fillStyle=col;c.fillText(str,x,y);
  }
  function line(x,y,xx,yy,col,w=2,c=pen){
    c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(xx,yy);c.stroke();
  }
  function dot(x,y,r,col,c=pen){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();}
  function card(x,y,w,h){
    pill(x,y+6,w,h,17,'#08293455');pill(x,y,w,h,17,'#102c33f7','#315962',2);
  }
  function star(x,y,r,c){
    pen.fillStyle=c;pen.beginPath();
    for(let i=0;i<8;i++){
      const a=i*Math.PI/4,b=i%2?r*.4:r;
      pen.lineTo(x+b*Math.cos(a),y+b*Math.sin(a));
    }
    pen.fill();
  }
  // Enrich the original game's own houses, characters and trees at their live positions.
  const oldHouse=house;
  const savedPolygon=polygon;
  polygon=(points,fill,border)=>{
    if(fill==='#886f50'&&state.gateOpen){
      // Unfold the upper landing onto the existing pier when the gate opens.
      savedPolygon([[1300,409],[1350,341],[1759,461],[1710,538]],'#856e4e','#5e5e46');
      for(let i=0;i<14;i++){
        const x=1310+i*28;
        line(x,414+(x-1310)*.30,x+47,347+(x-1310)*.30,'#b39a76',3,ctx);
      }
    }
    savedPolygon(points,fill,border);
    if(fill==='#a7b187'){
      ctx.save();ctx.clip();
      for(let i=0;i<248;i++){
        const x=(i*231.07+Math.cos(i*42)*90)%1580;
        const y=250+(i*73+Math.sin(i*3.5)*100)%668;
        ellipse(x,y,8+12*Math.sin(i)**2,3,'#546a3733');
        line(x,y,x-5,y-8,'#6d8e50aa',2,ctx);
        line(x,y,x+4,y-5,'#618c49aa',2,ctx);
        if(i%6===0)dot(x-4,y-9,3,i%4===0?'#fff3b5':'#f9b787',ctx);
      }
      ctx.restore();
    }
  };
  house=(x,y,w,h,color)=>{
    oldHouse(x,y,w,h,color);
    const roof=x===385?'#b84a3a':'#346272';
    polygon([[x-w*.7,y-h],[x+w*.1,y-h*1.5],[x+w*.75,y-h*.65],[x-w*.05,y-h*.2]],roof,'#293b42');
    for(let a=.1;a<.98;a+=.14){
      line(x+w*(-.7+.8*a),y-h*(1+.5*a),x+w*(-.05+.8*a),y-h*(.2+.45*a),'#ffe6b04d',3,ctx);
    }
    line(x-w*.7,y-h,x-w*.05,y-h*.2,'#ffdda4',4,ctx);
    line(x-w*.05,y-h*.2,x+w*.75,y-h*.65,'#f0c580',4,ctx);
    if(x===385){
      polygon([[x-27,y-200],[x+26,y-200],[x+32,y-126],[x-33,y-126]],'#fff1c6','#8d5043');
      polygon([[x-28,y-173],[x+27,y-173],[x+30,y-151],[x-30,y-151]],'#c65343');
      pill(x-27,y-219,54,29,3,'#ffdc88','#334950',4,ctx);
      polygon([[x-37,y-219],[x,y-245],[x+37,y-219]],'#a04232','#443d3b');
      line(x-10,y-219,x-10,y-191,'#394c50',3,ctx);line(x+10,y-219,x+10,y-191,'#394c50',3,ctx);
    }
  };
  const oldTree=tree;
  tree=(x,y,s)=>{
    if((x<800&&y>445&&x>255)||(x>739&&y>400&&y<749)||x<165&&y<420)return;
    oldTree(x,y,s);
    for(let i=0;i<10;i++){
      const a=x+i*22.2;
      dot(x+Math.cos(a)*s*.74,y-s*(1.87+.72*Math.sin(a)),s*.38,i%2?'#48865d':'#4b8a67',ctx);
    }
    ellipse(x-8,y-s*2.32,s*.6,s*.57,'#72a865');
    ellipse(x-12,y-s*2.53,s*.34,s*.29,'#91bd73');
  };
  function nameplate(str,x,y,col){
    ctx.font='bold 22px '+font;
    const w=ctx.measureText(str).width+24;
    pill(x-w/2,y-18,w,37,8,dark,col,1.6,ctx);
    label(str,x,y,22,col,700,'center',ctx);
  }
  text=(str,x,y)=>{
    if(str==='등대 보관함')return nameplate(str,260,295,ivory);
    if(str==='항구 입구')return;
    if(str==='통행 허가')return nameplate(str,1330,315,mint);
    if(str==='항구 길')return;
    if(str==='통행 안내'){
      pill(x-61,y-26,122,51,6,'#66482f','#efc687',3,ctx);
      return label(str,x,y,21,'#fff2ca',700,'center',ctx);
    }
  };
  person=(x,y,color,name,step=0)=>{
    const me=name==='플레이어',friend=name.includes('동료'),guard=name==='문지기';
    color=me?'#237695':friend?'#9464b3':guard?'#345055':'#c57a3a';
    const bias=me?(actor.tx<700?-1:1):-1;
    ellipse(x,y+5,30,10,'#172d384d');
    if(me){
      ellipse(x,y+4,32,11,'#ffef995c');
      ctx.strokeStyle='#ffef99';ctx.lineWidth=2.7;ctx.stroke();
    }
    ctx.save();ctx.translate(x,y);ctx.scale(bias,1);
    const leg=step*1.9;
    for(const z of [-1,1]){
      const xx=z*(8+leg);
      line(z*9,-30,xx,-5,'#2b454e',10,ctx);
      ellipse(xx+2,-4,8,5,'#4d3933');
    }
    ctx.translate(0,-Math.abs(step)*.75-Math.sin(clock*2.7+x)*1.2);
    polygon([[-15,-56],[14,-56],[20,-24],[-21,-24]],color,dark);
    line(-11,-47,-19-leg,-33,color,10,ctx);
    line(11,-47,18+leg,-33,color,10,ctx);
    dot(-19-leg,-31,5,'#edb482',ctx);dot(18+leg,-31,5,'#edb482',ctx);
    line(-17,-36,16,-36,'#493932',5,ctx);
    pill(-1,-40,8,8,1,'#edbf6e',null,0,ctx);
    line(-8,-56,13,-55,me?'#e86445':'#eed189',6,ctx);
    if(me)polygon([[-12,-57],[-35,-48+Math.sin(clock*3)*3],[-28,-56],[-34,-62]],'#d84f3c');
    ellipse(0,-70,20,19,'#ffca90');
    ellipse(-6,-79,18,12,friend?'#75423d':'#654033');
    ellipse(-16,-70,6,10,'#654033');
    dot(5,-70,2.5,'#3b2a29',ctx);dot(16,-70,2.2,'#3b2a29',ctx);
    ellipse(2,-64,4,2,'#e49270');
    if(guard||me){
      ellipse(0,-84,21,11,color);
      pill(-21,-86,49,7,3,me?'#fed781':'#ddae5d',null,0,ctx);
    }
    if(friend)ellipse(-20,-82,11,14,'#75423d');
    ctx.restore();
    if(!me){
      const ox=friend?-18:guard?27:0,oy=name==='쉬는 동료'?-119:-130;
      nameplate(name,x+ox,y+oy,friend?'#efc8ff':ivory);
    }else{
      const up=actor.y<550?-7:3;
      polygon([[x-9,y-117+up],[x+9,y-117+up],[x,y-103+up]],'#ffe28c',dark);
    }
  };
  function decorate(){
    const light=ctx.createRadialGradient(383,233,0,383,233,74);
    light.addColorStop(0,'#ffef95a6');light.addColorStop(1,'#ffff8000');
    ellipse(383,233,74,74,light);
    const ax=animal.x,ay=animal.y;
    polygon([[ax-9,ay-21],[ax-1,ay-35],[ax+4,ay-15]],'#bd7543');
    ellipse(ax-21,ay-12,17,15,'#d28b4f');
    ellipse(ax-30,ay-5,12,7,'#ffdfab');
    dot(ax-38,ay-8,4,'#463831',ctx);dot(ax-24,ay-15,3,'#453029',ctx);
    line(ax+17,ay-5,ax+35,ay-16+Math.sin(clock*7)*8,'#ab6435',10,ctx);
    dot(ax+36,ay-16+Math.sin(clock*7)*8,6,'#ffe5b0',ctx);
    if(!state.gateOpen){
      for(let x=1285;x<1330;x+=13)line(x,401+(x-1285)*.29,x,498+(x-1285)*.29,'#40523e88',3,ctx);
      line(1189,367,1330,408,'#ffe7ab',5,ctx);
    }
    if(state.sealOwner){
      const [x,y]=state.sealOwner==='player'?[actor.x+30,actor.y-41]:state.sealOwner==='guard'?[1273,435]:state.companionPresent?[505,507]:[371,432];
      dot(x,y,15+Math.sin(clock*4)*1.5,'#ffda6977',ctx);
      dot(x,y,12,'#7f5324',ctx);dot(x,y,10,'#ffdb65',ctx);dot(x,y,6,'#91601b',ctx);dot(x,y,3,'#fff5a8',ctx);
    }
  }
  function wrap(s,x,y,max,size){
    let row='';
    pen.font='bold '+size+'px '+font;
    for(const w of s.split(' ')){
      const test=row?row+' '+w:w;
      if(pen.measureText(test).width>max){label(row,x,y,size);y+=49;row=w;}else row=test;
    }
    if(y>189)throw Error('Subtitle overflow: '+s);
    label(row,x,y,size);
  }
  function hud(next,action,held){
    const d=state.dialogue;
    card(40,38,1260,172);
    if(d){
      const who=$('speaker').textContent;
      label(who,78,75,27,gold);
      if(who!=='항구의 봉인')label('항구의 봉인',1260,75,22,'#abcdc3',500,'right');
      wrap($('line').textContent.replace(/^동료: /,''),78,122,1180,36);
    }else{
      label('항구의 봉인',78,87,38,gold);
      label('관리인의 증표를 찾아 항구 문을 여세요.',78,150,32);
    }
    const x=1340;
    card(x,38,540,818);
    label('증표를 가진 사람',x+32,84,27,'#aacdc4');
    const owner={player:'플레이어',companion:'동료',guard:'문지기'}[state.sealOwner]||'없음';
    label(owner,x+508,84,32,gold,700,'right');
    label('동료',x+32,141,26,'#aacdc4');
    label(state.companionPresent?'함께 있음':'등대에서 휴식 중',x+508,141,29,state.companionPresent?mint:gold,700,'right');
    line(x+32,181,x+508,181,'#4c6c6a');
    label('식량',x+32,222,27,'#aacdc4');label(state.rations+'개',x+125,222,32,ivory);
    label('이동',x+275,222,27,'#aacdc4');label(state.minutes+'분',x+380,222,32,ivory);
    line(x+32,264,x+508,264,'#4c6c6a');
    label(d?'선택지':'어디로 갈까요?',x+32,309,26,mint);
    const buttons=[...(d?$('choices'):$('interactions')).children];
    buttons.forEach((button,i)=>{
      const by=342+i*81,bx=x+22;
      const id=button.dataset.action;
      const target=id===next?.action&&next.clickFrame-gameFrame<=50;
      const chosen=id===action?.action&&held;
      const active=target||chosen;
      pill(bx,by,496,70,10,chosen?gold:active?'#30514c':'#1b4045',active?gold:'#406464',active?3:1);
      if(active)label('›',bx+23,by+32,43,chosen?ink:gold,700,'center');
      const str=button.textContent;
      let size=30;
      pen.font='bold '+size+'px '+font;
      while(pen.measureText(str).width>435){size--;pen.font='bold '+size+'px '+font;}
      if(size<25||by+70>856)throw Error('Choice overflow: '+str);
      label(str,bx+42,by+35,size,chosen?ink:active?gold:ivory);
    });
  }
  function title(next){
    pen.fillStyle='#082432a8';pen.fillRect(0,0,1920,1080);
    card(585,238,750,547);
    star(960,309,25,gold);
    label('항구의 봉인',960,406,87,ivory,800,'center');
    label('얌얌코딩  ·  이야기 게임',960,498,28,mint,600,'center');
    for(const [i,id] of ['start-read','start-skip'].entries()){
      const hot=next?.action===id&&next.clickFrame-gameFrame<50;
      pill(696,557+i*94,528,76,11,hot?gold:'#23484c',hot?gold:'#568783');
      label($(id).textContent,960,595+i*94,32,hot?ink:ivory,700,'center');
    }
  }
  let actions,seq,prior,snapshots,takeId;
  window.startCapture=(steps,id)=>{
    takeId=id;
    window.takeResults=[];actions=steps;seq=0;
    snapshots=new Set([3,...steps.flatMap(k=>[k.clickFrame-6,k.resultFrame+8])]);
  };
  window.grabFrames=(first,last,sample)=>{
    const images=[];
    for(let i=first;i<last;i++){
      window.gameFrame=i;
      advanceTimers();
      if(actions[seq]?.clickFrame===i){
        prior=actions[seq++];
        const id=prior.action;
        const b=id.startsWith('start-')?$(id):document.querySelector('[data-action="'+id+'"]');
        if(!b||!b.getClientRects().length||b.disabled)throw Error('Invalid input '+id);
        prior.label=b.textContent;
        b.click();
        // The road choice moves the animal. Use the game's normal movement control
        // for the player's approach, so the recorded shot shows both actions.
        if(id==='drive'){
          canvas.dispatchEvent(new MouseEvent('click',{clientX:966,clientY:649,bubbles:true}));
        }
        if(id==='talk-guard'&&takeId==='drive-west'){
          canvas.dispatchEvent(new MouseEvent('click',{clientX:1100,clientY:518,bubbles:true}));
        }
      }
      if(state.events.length>takeResults.length){
        takeResults.push({resultFrame:i,button:prior.label,line:state.dialogue?.text||null,
          choices:state.dialogue?.choices||[],event:state.events.at(-1)});
      }
      drawGame(i*1000/60);
      if(sample&&!snapshots.has(i))continue;
      decorate();
      pen.fillStyle='#4b797c';pen.fillRect(0,0,1920,1080);
      // Pan with the trip through the gate so the HUD never hides the arrival.
      const pan=Math.round(Math.max(0,Math.min(200,(actor.x-1050)*.5)));
      pen.drawImage(canvas,-pan,45);
      pen.drawImage(canvas,0,0,1920,1,0,0,1920,45);
      if(pan)pen.drawImage(canvas,1918,0,1,1080,1920-pan,45,pan,1080);
      const shade=pen.createLinearGradient(0,760,0,1080);
      shade.addColorStop(0,'#0b202b00');shade.addColorStop(1,'#081822db');
      pen.fillStyle=shade;pen.fillRect(0,760,1920,320);
      if(!state.started)title(actions[seq]);else hud(actions[seq],prior,prior?.resultFrame>i);
      images.push([i,screen.toDataURL('image/jpeg',.97).split(',')[1]]);
    }
    return images;
  };
})();
