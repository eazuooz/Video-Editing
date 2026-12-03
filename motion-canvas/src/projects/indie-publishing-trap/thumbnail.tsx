import {makeScene2D,Node,Txt,Rect,Line} from '@motion-canvas/2d';
import {waitFor} from '@motion-canvas/core';
export default makeScene2D(function*(view){
 view.fill('#090e0c');
 const tx=(s:string,x:number,y:number,size:number,c='#f5f5f5')=><Txt text={s} x={x} y={y} fontFamily={'Malgun Gothic'} fontWeight={900} fontSize={size} lineHeight={size*1.2} fill={c}/>;
 view.add(<Node><Rect x={-705} y={-399} width={330} height={65} fill={'#e8cf83'}/>{tx('퍼블리싱 계약',-705,-400,36,'#090e0c')}{tx('50% 준다는데',-190,-240,139)}{tx('내 돈은 왜 없지?',-90,-42,140,'#e8cf83')}
 <Line points={[[-700,215],[720,215]]} stroke={'#58616b'} lineWidth={4}/>
 {['매출','공제','비용 회수','배분'].map((s,i)=><Node><Rect x={-665+i*440} y={215} width={i===2?360:290} height={130} fill={'#15231b'} stroke={i===2?'#f08b7e':'#73c7c2'} lineWidth={5}/>{tx(s,-665+i*440,215,i===2?48:56,i===2?'#f08b7e':'#f5f5f5')}{i<3?<Line points={[[(-665+i*440)+195,215],[(-665+i*440)+235,215]]} stroke={'#e8cf83'} lineWidth={7} endArrow arrowSize={20}/>:null}</Node>)}
 {tx('50%는 어느 금액의 절반일까',-170,390,57)}{tx('얌얌코딩',735,425,32,'#b8b8b8')}
 </Node>);yield* waitFor(1);
});
