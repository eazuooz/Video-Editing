import {makeScene2D,Node,Txt,Rect,Line,Img,Circle} from '@motion-canvas/2d';
import {waitFor} from '@motion-canvas/core';

export default makeScene2D(function*(view){
  view.fill('#fffdf7');
  const text=(s:string,x:number,y:number,size:number,color='#151713') => <Txt text={s} x={x} y={y} fontFamily={'Malgun Gothic'} fontWeight={900} fontSize={size} lineHeight={size*1.15} fill={color}/>;
  view.add(<Node>
    <Rect y={-454} width={1920} height={172} fill={'#ffd940'}/>
    {text('인디게임 퍼블리싱의 함정',0,-454,77)}
    {text('50% 준다는데',-220,-235,133)}
    {text('내 몫은 왜 줄지?',-180,-78,130,'#d52e26')}
    <Node x={-420} y={292} rotation={-7}>
      <Rect x={14} y={15} width={680} height={365} fill={'#e9e3d5'} radius={12}/>
      <Rect width={680} height={365} fill={'#ffffff'} stroke={'#252620'} lineWidth={6} radius={12}/>
      {text('PUBLISHING AGREEMENT',0,-130,31)}
      <Line points={[[-275,-85],[275,-85]]} stroke={'#b9b9b0'} lineWidth={3}/>
      {text('개발사 50%',-30,-12,97)}
      <Rect x={0} y={102} width={584} height={80} fill={'#fff2c0'}/>
      {text('비용 회수 후 배분',0,102,55,'#bc2d27')}
    </Node>
    <Img src={'/@fs/D:/Github/VideoEditing/shared/assets/branding/cat-reactions-v1/puzzled.png'} x={570} y={215} width={650} height={650}/>
    <Circle x={170} y={215} size={100} fill={'#ffd940'} stroke={'#252620'} lineWidth={4}/>
    {text('?',170,210,80)}
    <Rect x={640} y={455} width={345} height={82} fill={'#151713'} radius={12}/>
    {text('얌얌코딩',640,455,54,'#ffffff')}
  </Node>);
  yield* waitFor(1);
});
