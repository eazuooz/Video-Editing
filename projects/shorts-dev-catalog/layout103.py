"""Episode 103 phone layout. The final 240 rows are a separate Korean subtitle tile."""
import math
from PIL import Image, ImageDraw
from layout100 import cat, font, text, mint, white, gold

title = ('커벌 스페이스 프로그램에서', '하늘이 검어져도 파란 띠가 남는 이유')
sections = {
    'G1':'로켓이 막 떠올랐을 때',
    'G2':'로켓 오른쪽 하늘을 보세요',
    'D1':'같은 자리에서 본 두 방향',
    'D2':'흰 원 안은 왜 검을까요?',
    'D3':'마름모 쪽으로 시선을 내리면?',
    'D4':'햇빛이 카메라에 닿기까지',
    'D5':'하늘과 땅이 만나는 곳',
    'D6':'하늘 그림을 고정해 본다면?',
    'D7':'카메라가 높이 올라갈수록',
    'D8':'높이가 같아도 방향이 다르면?',
    'G3':'다시 로켓 옆을 보세요',
}

# Use authored phrase breaks for the longest lines. A revised line is always
# measured again, never sliced at an old character index.
BREAKS = {
    1:'로켓이 막 떠올랐을 땐', 2:'더 올라가니 위쪽은', 7:'그 위를 감싼',
    8:'카메라는 이 층', 26:'여러 방향으로', 33:'조금만 더 내리니',
    35:'땅을 딱 스치는', 39:'게임에서 파란 하늘', 47:'높은 곳일수록',
    50:'흩어져 오는 빛이 줄어서', 52:'여전히 공기가 많은', 53:'높이와 방향이',
    55:'위는 검어도',
}


def subtitle_lines(i, s):
    if not s or s != ' '.join(s.split()):
        raise ValueError((i,'Empty or malformed subtitle'))
    face = font(49,False)
    lines = [s]
    if face.getlength(s)>731:
        preferred = BREAKS.get(i)
        if preferred and s.startswith(preferred+' '):
            lines = [preferred,s[len(preferred)+1:]]
        else:
            choices = [[s[:j],s[j+1:]] for j,ch in enumerate(s) if ch==' ']
            if choices:
                pairs = [p for p in choices if not p[1].startswith(('수 ', '줄 ', '번 ', '쪽 ', '칸'))]
                lines = min(pairs or choices,key=lambda p:max(map(face.getlength,p)))
    for size in range(49,43,-1):
        width = max(map(font(size,False).getlength,lines))
        if width <= 790:
            return lines,size,math.ceil(width/2)+24
    raise ValueError((i,'Rephrase for a 375 px screen',s))


def label(c, sub):
    im = Image.new('RGB',(1080,2160))
    d = ImageDraw.Draw(im)
    for y,s,z,colour in [(137,title[0],60,white),(238,title[1],51,gold),
                         (345,sections[c['shot']],41,mint)]:
        if text(d,540,y,s,z,colour,884) < 40:
            raise ValueError('Check phone title size')
    lines,z,w = subtitle_lines(c['id'],sub['ko'])
    ht = 32*len(lines)+14
    d.rectangle((554-w,2062-ht,554+w,2062+ht),'#074c32')
    d.rectangle((540-w,2040-ht,540+w,2040+ht),'white','#161b18',3)
    for j,line in enumerate(lines):
        text(d,540,2040+(2*j-len(lines)+1)*32,line,z,'#080b09',790,False)
    if c['id'] in (2,55):
        reaction = cat('puzzled' if c['id']==2 else 'relief').resize((88,88),Image.Resampling.LANCZOS)
        im.paste(reaction,(496,1386),reaction.getchannel('A'))
    return im


def captioned(frame):
    if frame.size != (1080,2160) or frame.mode != 'RGB':
        raise ValueError('Expected a vertical frame with a separate subtitle tile')
    result = frame.crop((0,0,1080,1920))
    result.paste(frame.crop((0,1920,1080,2160)),(0,1480))
    return result
