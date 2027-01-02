"""Animate a simplified three-dimensional dome from measured half-width and front/rear depth."""
from PIL import Image,ImageDraw
import math
def reveal(n):
 # Film the successive loops, then sweep bridges up the sides. Render guides at 2x.
 for frame in range(n):
  p=frame/max(n-1,1)
  im=Image.new('RGB',(1500,1040),'#0b1414')
  d=ImageDraw.Draw(im)
  turn=math.radians(30)*min(1,p/.90)
  def pt(level,k):
   a=k*math.pi/8
   h=level*math.pi/14
   x=131*math.cos(a)*math.cos(h)
   z=(148 if math.sin(a)>0 else 113)*math.sin(a)*math.cos(h)
   side=x*math.cos(turn)+z*math.sin(turn)
   depth=z*math.cos(turn)-x*math.sin(turn)
   return (round(750+4.40*side),round(793-617*math.sin(h)+1.25*depth))
  d.line((74,70,1426,70),fill='#243b36',width=4)
  d.line((74,70,74+round(1352*p),70),fill='#78ddc8',width=6)
  count=min(7,1+int(p*14))
  for i in range(count):
   pts=[pt(i,k*.125) for k in range(129)]
   d.line(pts,fill='#78ddc8' if i==count-1 and p<.55 else '#ffd166',width=8,joint='curve')
  if p>.5:
   length=7*min(1,(p-.5)/.35)
   for j in range(16):
    pts=[pt(i,j) for i in range(1+int(length))]+[pt(length,j)]
    d.line(pts,fill='#c28b38' if j>8 else '#ffe6ab',width=5,joint='curve')
  yield im.resize((750,520),Image.Resampling.LANCZOS).tobytes()
