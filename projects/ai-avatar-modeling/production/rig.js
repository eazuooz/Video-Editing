import * as T from 'three';
const {sin,cos,pow,PI,sqrt,max,min,abs,exp}=Math;
const tau=2*PI, rad=PI/180, lerp=(a,b,t)=>a+(b-a)*t;
const V=(x,y,z)=>new T.Vector3(x,y,z);
const skin='#ffdec0', ink='#291d38', gold='#ffcc6e';
const bell=(x,w)=>exp(-x*x/(w*w));
function fit(rows,y,col){
  let j=0;
  while(j+2<rows.length&&rows[j+1][0]<y)j++;
  const a=rows[max(0,j-1)],b=rows[j],c=rows[j+1],d=rows[min(rows.length-1,j+2)];
  const t=min(1,max(0,(y-b[0])/(c[0]-b[0])));
  const m=(c[col]-a[col])*(c[0]-b[0])/(c[0]-a[0]);
  const n=(d[col]-b[col])*(c[0]-b[0])/(d[0]-b[0]);
  return lerp(b[col],c[col],t*t*(3-2*t))+t*(1-t)*(m*(1-t)-n*t)
}
const jaw=[[-.92,.012,.56,.51],[-.89,.14,.64,.26],[-.80,.295,.705,.10],[-.65,.51,.735,-.14],[-.45,.697,.776,-.48],[-.26,.79,.806,-.67],[-.02,.844,.789,-.80],[.3,.893,.82,-.9],[.6,.88,.825,-.904],[.91,.738,.68,-.83],[1.12,.493,.42,-.565],[1.24,.04,.01,-.04]];

// A continuous surface parameterized from chin to crown. The cheek is sampled
// at the same XY coordinates for the lashes, skin rings and iris boundary.
export function drawPortrait(renderer,opt={}){
  const {blink=0,bad=false,angle=0,offset=0,grid=false,clay=false,zoom=false,mask=false,near=false,brow=.55,deform=0,illum=1,pieces=0,wave=0,gaze=0,errors=false,lock=false,flat=false}=opt;
  const scene=new T.Scene(), group=new T.Group();
  scene.add(group);
  const mats=new Map();
  function mat(color,base=false) {
    const id=color+base;if(mats.has(id))return mats.get(id);
    const m=base||mask?new T.MeshBasicMaterial({color,side:T.DoubleSide}):
        new T.ShaderMaterial({
          side:T.DoubleSide,uniforms:{albedo:{value:new T.Color(color)},key:{value:illum},solid:{value:clay?1:0}},
          vertexShader:`varying vec3 n;
            void main(){n=normalize(normalMatrix*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
          fragmentShader:`varying vec3 n;
            uniform vec3 albedo; uniform float key,solid;
            void main(){
              vec3 N=normalize(n);
              float l=dot(N,normalize(vec3(-.64,.8,.72)));
              float edge=pow(1.0-clamp(abs(N.z),0.,1.),3.);
              float shift=.35+.65*smoothstep(-.3,.76,l);
              vec3 ramp=mix(vec3(.59,.48,.65),vec3(1.03,1.01,.97),smoothstep(.025,.098,l))*(.92+.09*l);
              vec3 shade=mix(ramp,vec3(shift),.20+solid*.8);
              if(solid<.5&&albedo.r>.9&&albedo.g>.52)shade=mix(shade,vec3(1.,.96,.95),.52);
              vec3 c=albedo*shade+vec3(.05,.088,.07)*edge;
              gl_FragColor=vec4(mix(albedo,c,key),1.);
              #include <colorspace_fragment>
            }`});
    mats.set(id,m);return m
  }
  function mesh(geo,col,base=false){
    const o=new T.Mesh(geo,mat(col,base));group.add(o);return o
  }
  function sheet(n,m,point,col,orient=1,base=false){
    const list=[],tri=[];
    for(let v=0;v<=m;v++)for(let u=0;u<=n;u++){
      list.push(...point(u/n,v/m).toArray());
      if(u<n&&v<m){
        const a=v*(n+1)+u,b=a+n+1;
        if(orient==1)tri.push(a,a+1,b,a+1,b+1,b);else tri.push(a,b,a+1,a+1,b,b+1);
      }
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(list,3));
    g.setIndex(tri);g.computeVertexNormals();return mesh(g,col,base);
  }
  function ball(center,scale,col,base=false){
    const obj=mesh(new T.SphereGeometry(1,36,24),col,base);
    obj.position.copy(center);obj.scale.set(...scale);return obj
  }
  function path(coords,width,col,base=true,n=24){
    if(coords.length===2)coords.splice(1,0,coords[0].clone().lerp(coords[1],.5));
    return mesh(new T.TubeGeometry(new T.CatmullRomCurve3(coords),n,width,7,false),col,base)
  }
  const samples=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n));
  function profile(y){
    const r=fit(jaw,y,1),z=fit(jaw,y,2),back=fit(jaw,y,3),cz=(z+back)/2;
    return {r,z,back,cz}
  }
  function relief(x,y){
    return .078*bell(x,.092)*bell(y+.125,.236)+.12*bell(x,.088)*bell(y+.266,.085)
       +.035*bell(x,.21)*bell(y+.51,.12)+.043*bell(abs(x)-.49,.26)*bell(y+.228,.155)
       -.044*bell(abs(x)-.37,.24)*bell(y,.136)+deform*.186*bell(x,.29)*bell(y+.50,.135)
  }
  function Z(x,y){
    const {r,z,cz}=profile(y);
    return cz+(z-cz)*pow(max(.000001,1-pow(abs(x/r),2.45)),1/2.45)+relief(x,y);
  }
  const P=(x,y,d=0)=>V(x,y,Z(x,y)+d);
  function head(){
    sheet(150,126,(u,v)=>{
      const y=lerp(-.92,1.24,v),{r,z,cz}=profile(y),x=r*sin(tau*u);
      return V(x,y,cos(tau*u)>0?Z(x,y):cz+(z-cz)*cos(tau*u))
    },clay?'#e5dbcc':skin);
    for(const s of [-1,1]){
      const ear=ball(V(s*.845,-.127,.075),[.137,.208,.086],clay?'#ded3c2':skin);
      ear.rotation.z=-s*.35;
      if(clay)continue;
      ball(V(s*.889,-.124,.137),[.082,.14,.038],'#e59280').rotation.z=-s*.35;
      ball(V(s*.889,-.289,.152),[.047,.047,.038],gold);
      path([V(s*.89,-.3,.15),V(s*.895,-.47,.15)],.012,gold);
      const gem=mesh(new T.OctahedronGeometry(.067),'#39c9b1');
      gem.position.set(s*.895,-.484,.15);gem.scale.y=1.6;
      for(let i=0;i<3;i++){
        const x=.467+.042*i;
        path([P(s*x,-.226,.007),P(s*(x-.024),-.274,.007)],.006,'#e78e86',true,6);
      }
    }
    if(!clay) {
      path(samples(15,t=>P((t-.5)*.31,-.535+.046*pow(2*t-1,2),.006)),.0102,'#9a4f52');
      path([P(-.047,-.58,.006),P(.012,-.58,.006)],.007,'#fff8df');
      path([P(.013,-.306,.006),P(.047,-.286,.006)],.008,'#ca8272');
    }
  }
  function eye(s) {
    const center=s*(.367+offset*.05);
    const w=.235, f=blink;
    const upper=(u,b=f)=>.008+.032*s*u+(.158-.272*b)*Math.pow(max(0,1-u*u),.71);
    const lower=(u)=>.008+.032*s*u-.114*Math.pow(max(0,1-u*u),.71);
    const on=(u,y,d=0)=>P(center+w*u,y,d);
    const bump=u=>.019+.029*(1-u*u);
    const lidZ=(u,t)=>bump(u)+.022+.002*t;
    const irisX=.002+s*gaze*.058;
    if(pieces>0||opt.pieces===0){
      // Cutaway view of three physical surfaces, laid out horizontally.
      if(s===1)return;
    }
    const scleraY=(x,t)=>lerp(lower(x),upper(x),t);
    const white=(x,t)=>on(x,scleraY(x,t),bump(x));
    const move=(q,k)=>q.add(V(pieces*k*.64,0,.048+pieces*k*.43));
    const part=opt.pieces!==undefined;
    if(f<.9999||part){
      sheet(60,18,(u,v)=>{
        const q=white(2*u-1,v);
        return part?move(q,-1):q
      },mask?'#000000':'#fff8f1',1,true);
      // Clip each iris layer to the current opening, preserving the circular outline.
      function oval(dx,dy,rx,ry,color,d){
        sheet(50,12,(u,v)=>{
          const h=(u-.5)*2,x=dx+rx*h,k=x/w;
          const radius=ry*sqrt(max(0,1-h*h));
          const y=max(lower(k),min(upper(k),lerp(dy-radius,dy+radius,v)));
          const point=on(k,y,bump(k)+d);
          return part?move(point,0):point;
        },color,1,true)
      }
      oval(irisX,.020,.125,.152,mask?'#ffffff':'#162738',.004);
      if(!mask){
        oval(irisX,.028,.112,.145,'#105363',.006);
        oval(irisX,-.017,.106,.098,'#158479',.008);
        oval(irisX,-.038,.092,.073,'#47c2a7',.010);
        oval(irisX,-.059,.069,.042,'#abf0cf',.012);
        oval(irisX,.034,.052,.090,'#142339',.014);
        oval(irisX-.052,.084,.035,.032,'#ffffff',.016);
        oval(irisX-.082,.034,.011,.011,'#fffcea',.018);
        oval(irisX+.050,-.03,.016,.013,'#ffdc8d',.020);
      }
    }
    if(mask)return;
    // The bad lid floats across a stationary piece of skin. On the corrected
    // face, rings above the moving margin deform with a smooth falloff.
    const ring=(u,t)=>{
      const y=lerp(upper(u,bad?0:f),.267+.034*s*u,t);
      return on(u,y,lerp(lidZ(u,t),.002,pow(t,.83)))
    }
    if(!part){
      sheet(44,12,(a,b)=>ring(2*a-1,b),skin);
      if(bad&&f>.01){
        sheet(52,7,(a,b)=>{let u=2*a-1;return on(u,lerp(upper(u),upper(u,0),b),bump(u)+.024+.007*sin(b*PI))},'#f2b595');
        path(samples(36,a=>{const u=(2*a-1)*.98;return on(u,upper(u,0),bump(u)+.029)}),.009,'#aa635c');
      }
      if(grid){
        const color=bad?'#b54847':'#007277';
        for(let j=0;j<6;j++)path(samples(24,a=>ring(2*a-1,j/5).add(V(0,0,.005))),.0026,color,true,24);
        for(let i=-6;i<=6;i++)path(samples(15,a=>ring(sin(i*.231),a).add(V(0,0,.005))),.0023,color,true,16);
      }
    }
    function lashes(x,y,d){
      const v=on(x,y,d);
      return part?move(v,1):v
    }
    sheet(58,2,(a,b)=>{
      const u=2*a-1,y=upper(u);
      return lashes(u,y+b*(.025+.017*s*u+.01*sqrt(max(0,1-u*u)))-.008,bump(u)+.039)
    },ink,1,true);
    for(const [u,len,dy] of [[.96,.093,.065],[.84,.055,.077]]){
      const y=upper(u*s)+.012;
      sheet(16,2,(t,b)=>lashes((u+t*len/w)*s,y+dy*t*t+b*(1-t)*.043,bump(u)+.045),ink,1,true);
    }
    if(!part) {
      path(samples(24,a=>{const u=s*(a*.68+.27);return on(u,lower(u)-.008,bump(u)+.027)}),.007,ink);
      sheet(30,2,(a,b)=>{
        const t=2*a-1;
        return on(t,.269+.094*(1-brow)+.048*(1-t*t)-.011*s*t+.041*b*(1-s*t*.73),.019)
      },'#422744',1,true);
    }
  }
  function body(){
    const neck=mesh(new T.CylinderGeometry(.244,.299,.80,44),clay?'#ddd2bf':'#efaf8f');
    neck.position.set(0,-1.052,.006);
    const surface=(u,v)=>{const t=tau*u,d=pow(v,.68);
      return V(sin(t)*lerp(.34,1.27,d),-1.188-.55*v-.172*abs(sin(t))+.04*cos(t),lerp(.36,.63,d)*cos(t))}
    sheet(56,16,surface,clay?'#b4aa9f':'#155767',-1);
    if(clay)return;
    const yoke=mesh(new T.CylinderGeometry(.313,.36,.25,64),'#f5e7cd');
    yoke.position.set(0,-1.187,.012);
    for(const s of [-1,1]){
      path(samples(21,t=>surface(s*(.041+t*.147),.254+.44*t).multiplyScalar(1.005)),.017,'#66cdbc');
      sheet(34,6,(u,v)=>{
        const a=.07+.43*u+.18*v*(1-u);
        return V(s*a,-1.512+.305*u+.24*v*(1-u),.58-.26*u-.06*v)
      },'#ffe8bf');
    }
    ball(V(0,-1.408,.62),[.102,.115,.045],gold);
    ball(V(0,-1.408,.661),[.066,.08,.03],'#059a96');
  }
  // Elliptic cross sections along a curved axis keep each lock volumetric in profile.
  function strand(nodes,width,depth,col,mark=false,broke=false,roll=0){
    const line=new T.CatmullRomCurve3(nodes.map(p=>V(...p)));
    function at(t,u,extra=0){
      const a=line.getPoint(t),b=line.getTangent(t),theta=u*tau;
      const k=(.115+pow(sin(t*PI),.47))*(1-.51*t)+.01;
      const across=V(-b.y,b.x,0).normalize().applyAxisAngle(b,roll);
      const normal=across.clone().cross(b).normalize().negate();
      return a.addScaledVector(across,cos(theta)*(width*k+extra)).addScaledVector(normal,sin(theta)*(depth*k+extra))
    }
    const hair=sheet(24,42,(x,y)=>at(y,x),col);
    // Normals face out even when the strip curves away from the viewer.
    const N=hair.geometry.getAttribute('normal'),pos=hair.geometry.getAttribute('position');
    for(let j=0;j<N.count;j++){
      const row=Math.floor(j/25),t=row/42;
      const diff=V(pos.getX(j),pos.getY(j),pos.getZ(j)).sub(line.getPoint(t));
      const n=V(N.getX(j),N.getY(j),N.getZ(j));
      if(n.dot(diff)<0)n.negate();
      if(broke&&row>=21&&row<=28&&j%25<=10&&j%25>=4)n.set(.56,-.82,.08);
      N.setXYZ(j,n.x,n.y,n.z)
    }
    if(mark){
      for(const [a,b,w,k] of [[.29,.76,.018,.306],[.365,.495,.043,.214],[.391,.464,.015,.167]]){
        sheet(6,24,(x,y)=>at(lerp(a,b,y),k+(x-.5)*w*pow(sin(PI*y),.7),.0026),'#9679ad',1,true);
      }
    }
  }
  function haircut(){
    const colors=['#413353','#483860','#533e65','#372e4e','#59476e'];
    // Back cap, lower curls and front brim are separate, so they can be hidden together.
    ball(V(0,.033,-.483),[1.028,1.226,.665],'#302443');
    sheet(96,48,(a,b)=>{
      const t=tau*a,phi=(.01+b*(1.95-.731*cos(t)));
      return V(1.02*sin(t)*sin(phi),.138+1.191*cos(phi),-.065+1.017*cos(t)*sin(phi))
    },colors[0],-1);
    for(let k=0;k<12;k++){
      const t=tau*k/12,s=sin(t),c=cos(t);
      if(c>.7)continue;
      strand([[.06*s,1.28,.05*c],[.85*s,.825,.81*c],[1.009*s,.15,1.005*c],[1.032*s,-.635,.955*c],[.843*s+.3*wave,-1.12+.115*c,.72*c]],.321,.216,colors[k%4],true);
    }
    for(const s of [-1,1]){
      strand([[s*.05,1.222,.09],[s*.673,.985,.423],[s*.91,.57,.463],[s*.986,-.512,.082],[s*1.144+wave*.221,-.77,.288]],.201,.188,colors[2],true);
      strand([[s*.024,1.235,.457],[s*.579,.95,.719],[s*.753,.444,.674],[s*.803,-.158,.491],[s*.747+.188*wave,-.68,.524]],.148,.142,colors[1],true);
      strand([[s*.64,.899,.527],[s*.716,.592,.695],[s*.701,.308,.694],[s*.781+.066*wave,-.116,.599]],.052,.07,colors[4],false);
      strand([[s*.04,1.253,.405],[s*.469,1.045,.731],[s*.71,.654,.758],[s*.746,.393,.601]],.193,.121,colors[0],true);
    }
    strand([[-.149,1.22,.321],[-.419,1.014,.691],[-.491,.718,.892],[-.642+wave*.056,.217,.742]],.199,.153,colors[2],true);
    strand([[-.11,1.266,.179],[-.115,1.125,.661],[-.241,.786,.87],[-.462+wave*.057,.42,.848]],.257,.152,colors[1],true);
    strand([[-.099,1.249,.223],[.106,1.095,.659],[.31,.804,.91],[.583+wave*.054,.401,.828]],.242,.141,colors[4],true);
    strand([[-.107,1.241,.158],[.004,1.075,.735],[.081,.764,.942],[.257+wave*.045,.278,.87]],.158,.122,colors[1],true,errors);
    strand([[-.058,1.2,.329],[-.142,.953,.848],[-.086,.633,.949],[-.197+wave*.043,.412,.878]],.112,.10,colors[2],false);
    // Looped tuft plus two gold clips visually anchor rotation.
    path([V(-.17,1.214,-.07),V(.077,1.422,-.123),V(.341,1.43,-.112),V(.382,1.328,-.073),V(.242,1.261,0)],.024,colors[2]);
    for(let i=0;i<2;i++){
      path([V(-.812+i*.032,.482+i*.105,.663),V(-.684+i*.046,.564+i*.114,.88),V(-.538+i*.049,.63+i*.121,.99)],.024,i?'#ffd36b':'#62e3ca');
    }
    const gem=mesh(new T.OctahedronGeometry(.081),gold);
    gem.position.set(-.548,.628,1.001);gem.scale.y=1.45;
  }
  if(lock){
    strand([[0,1.08,-.19],[-.219,.578,.144],[-.113,-.21,.172],[.233,-1.1,.119]],.40,flat?.035:.2,'#5e4976',true);
  }else if(opt.pieces!==undefined){
    eye(-1);
  }else{
    head();
    if(!clay&&!mask&&!opt.bare)haircut();
    if(opt.bare)ball(V(0,.37,-.33),[.874,.931,.68],'#40364f')
    if(!clay){eye(-1);eye(1)}
    if(!mask)body();
  }
  group.rotation.y=angle*rad;
  const size=opt.pieces!==undefined?1.006:zoom?.372:lock?1.25:1.60;
  const z=near?2.54:6.6;
  const cam=near?new T.PerspectiveCamera(2*Math.atan(size/(z-.537))/rad,1,.01,50):
      new T.OrthographicCamera(-size,size,size,-size,.01,50);
  cam.position.set(opt.pieces!==undefined||zoom?-.367:0,opt.pieces!==undefined?0:zoom?.043:lock?0:-.11,z);
  renderer.render(scene,cam);
  group.traverse(o=>o.geometry?.dispose());
  for(const m of mats.values())m.dispose()
}
