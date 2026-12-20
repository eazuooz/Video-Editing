"""Keep the lab separate from game footage. Label the two methods above their room views."""
from PIL import Image,ImageDraw
from guide110_v2 import font
from flight110 import require


def badge(draw,x,caption,color):
    face=font(38)
    w=round(face.getlength(caption)/2)+18
    require(x-w>=8 and x+w<=976 and w<=213,'Guide would be clipped')
    draw.rounded_rectangle((x-w,10,x+w,72),radius=11,fill='#0b1422')
    draw.text((x,40),caption,anchor='mm',font=face,fill=color)


def panel(src,pose):
    require(src.size==(1080,1080),'Use a complete native frame')
    pic=src.convert('RGB').resize((984,984),Image.Resampling.LANCZOS)
    draw=ImageDraw.Draw(pic)
    if pose['view'] in (7,8):
        badge(draw,246,'화면 속 창','#7edcff')
        badge(draw,738,'공간 속 먼지','#ffe38a')
    else:
        badge(draw,135,'원리 시연','#95eddf')
        if 49<=pose['id']<=55:
            require(pose['rows'] in (8,64),'Unknown sample grid')
            badge(draw,844,'세로 '+str(pose['rows'])+'줄','#ffe38a')
    return pic
