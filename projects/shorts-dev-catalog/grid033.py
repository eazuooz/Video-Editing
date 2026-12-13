from grid032 import caption,points,sample,Image,ImageDraw,white,gold,mint,navy
pink='#ff9594'
def grid(c,t,engine):
 label,v,index=c['views'][t]
 i=c['id']
 assert label==c['shot'] and t==v
 name=f'{index:05}.png'
 im=sample(engine['folder'],name,engine['hashes'][name])
 panel=im.resize((902,902),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(panel)
 r=points(engine['folder'],engine['trace'])[index]
 assert int(r['id'])==i and int(r['view'])==int(label[1:])
 state=r['state'];faces=int(r['faces'])
 a=float(r['t'])
 def top(s,color=white,y=63):caption(d,451,y,s,color,43)
 def bottom(s,color=white):caption(d,451,835,s,color,39)
 if i<=8:
  if i<5:bottom('가로 × 세로' if i==3 else '그림 한 칸  =  픽셀',gold)
  elif i==5:bottom('앞에서 뒤로 쌓기',white)
  elif i==6:bottom('공간 한 칸  =  복셀',gold)
  else:
   hole=state=='hollow'
   assert hole==(i==8 and t>=c['edges']['change'])
   bottom('공기  ·  이웃 면이 드러남' if hole else '흙  ·  노란 칸',mint if hole else gold)
 elif i<=15:
  if i==11:top('안쪽의 빨간 면을 보세요',pink)
  elif i==12:top('6면   +   6면   =   12면',gold)
  elif i==13:top('12면   -   2면   =   10면' if faces==10 else '아직 떨어져 있어요',mint if faces==10 else white)
  elif i==14:top('맞닿은 두 면은 생략',mint)
  else:top('공기에 닿은 면   10개',gold)
  caption(d,532,719,'크기 비교용 상자  ·  개수에서 제외',white,32,618,False)
 elif i<=25:
  if i==16:top('각진 칸에서 둥근 경계로')
  elif i==17:bottom('원을 잘게 나누는 격자')
  elif i==18:bottom('안쪽은  -    바깥쪽은  +',gold)
  elif i in (19,20,21):
   if i==19:bottom('부호가 바뀌는 두 변',gold)
   else:
    caption(d,633,633,'두 접선' if i==20 else '새 꼭짓점',pink if i==20 else white,41)
    if i==20:caption(d,586,762,'하늘색은 법선',mint,34)
  elif i==22:bottom('칸마다 하나씩 이어 보기',gold)
  elif i==23:top('듀얼 컨투어링의 단면',white)
  else:bottom('색만 섞기' if i==24 else '윤곽은 그대로',gold)
 elif i<=32:
  if i==28:top('안쪽 칸은 한 묶음에서',mint)
  elif i==29:
   top('한 묶음  =  16 × 16 × 16',gold)
   bottom('마인테스트의 저장 단위')
  else:
   gone=state=='rightGone'
   assert gone==(i>=31 or t>=c['edges']['change'])
   if i==30:top('빈자리' if gone else '노란 칸을 빼면?',mint if gone else gold)
   elif i==31:top('왼쪽 묶음에도 새 면이 생김',mint)
   else:top('이 실험에선 두 묶음 갱신',mint)
   bottom('점선  =  두 묶음의 경계')
 elif i<=39:
  assert faces in (24,48)
  if i==33:top('나무토막 8개')
  elif i==34:top('8개  ×  6면  =  48면',gold)
  elif i==35:top('붙이면 24면' if faces==24 else '떨어져 있을 땐 48면',gold)
  elif i==36:top('한 칸을 빼면 몇 면일까요?',gold)
  elif i==37:
   assert (state=='seven')==(t>=c['edges']['change'])
   top('빨간 세 면은 사라져요',pink)
   bottom('24  -  3  +  ?',white)
  elif i==38:
   top('새로 드러난 세 면',mint)
   bottom('24  -  3  +  3',white)
  else:
   top('바깥 면은 여전히 24개',gold)
   bottom('보이지 않는 뒷면도 세요')
 else:raise ValueError(i)
 return panel
