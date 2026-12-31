"""Frame-matched cards for local captions and explanatory comparisons."""
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from common import *
import io
@lru_cache(None)
def font(size,weight):
    f=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',size,layout_engine=ImageFont.Layout.BASIC)
    f.set_variation_by_axes([weight]);return f
dark='#07110F';paper='#fffefe';ink='#142126';gold='#F6D582';mint='#7DD2C1';blue='#295D8A'
def text(d,x,y,s,size=40,col=ink,w=1690,anchor='mm',weight=660):
    f=font(size,weight)
    while d.textlength(s,font=f)>w:
        size-=1;f=font(size,weight)
    d.text((x,y-2),s,fill=col,font=f,anchor=anchor)
def snap(k,at):
    b=run(['-ss',at,'-i',input_file(k),'-an','-frames:v',1,'-f','image2pipe','-c:v','bmp','-'],stdout=sp.PIPE).stdout
    return Image.open(io.BytesIO(b)).convert('RGB')
def cap(txt,width=0,ht=0,y=966,back=None):
    canvas=Image.new('RGBA',(1920,1080))
    draw=ImageDraw.Draw(canvas)
    if back:draw.rectangle(back[:4],fill=back[-1])
    lines=wrap(txt,30 if y==998 else 23).splitlines()
    width=max(width, 100+max(int(draw.textlength(s,font=font(43,540)))for s in lines))
    ht=max(ht,90 if len(lines)==1 else 150)
    x=960-width//2;y0=y-ht//2
    draw.rectangle((x+12,y0+12,x+width+12,y0+ht+12),fill='#073c32')
    draw.rectangle((x,y0,x+width,y0+ht),fill=paper,outline=ink,width=4)
    for j,line in enumerate(lines):text(draw,960,y+(j-(len(lines)-1)/2)*62,line,43,ink,width-45,weight=540)
    return canvas
class Paint:
    def __init__(self,k):
        self.k=k;self.inputs=[input_file(k)];self.ops=[]
    def add(self,pic,a,b,x=0,y=0):
        a=round(a*60);b=round(b*60)
        p=STAGE/f'{self.k}-{len(self.inputs)}.png'
        box=pic.getbbox()
        pic.crop(box).save(p)
        x+=box[0];y+=box[1]
        self.ops.append(f'[{len(self.inputs)}:v]overlay={x}:{y}:enable=\'between(n,{a},{b-1})\'')
        self.inputs.append(p)
    def finish(self,prefix='[0:v]setsar=1',audio='0:a:0'):
        args=prefix
        for j,op in enumerate(self.ops):args+=f'[p{j}];[p{j}]'+op
        args+='[result]'
        deliver(self.k,self.inputs,args,audio)
def lesson():
    pic=Image.new('RGB',(1920,704),dark);d=ImageDraw.Draw(pic)
    text(d,96,72,'친구에게 가르칠 두 줄',55,gold,anchor='lm')
    for j,(label,quote) in enumerate([('할 행동','“던져 보세요.”'),('나올 질문','“얼마나 가까이 가야 해요?”')]):
        y=209+176*j
        d.line((92,y-74,945,y-74),fill='#3b5753',width=3)
        text(d,97,y,f'0{j+1}',44,mint,anchor='lm')
        text(d,201,y,label,38,paper,anchor='lm')
        text(d,425,y,quote,44,paper,519,anchor='lm')
    text(d,97,550,'질문에 답하는 모습을 직접 보여 주세요.',37,mint,anchor='lm')
    frame=snap('L07',147.5).crop((328,193,1591,783)).resize((775,384),Image.Resampling.LANCZOS)
    pic.paste(frame,(1040,132))
    text(d,1427,70,'시연으로 답하기',42,mint)
    text(d,1427,578,'다가가서 잡는 순간까지',43,paper)
    return pic
def replay():
    # Line 1 gets the approach, line 2 gets the bite and catch. Replace only the window.
    return ("[0:v]split=3[a][b][c];[b]trim=start_frame=210:end_frame=341,setpts=PTS-STARTPTS[swim];"
            "[c]trim=start_frame=455:end_frame=565,setpts=PTS-STARTPTS[reel];[swim][reel]concat=n=2:v=1:a=0,"
            "crop=1090:614:415:145,setpts=PTS+438/(60*TB)[cast];"
            "[a][cast]overlay=414:144:enable='between(n,438,678)':eof_action=pass")
def modify(k):
    for lang in ('ko','en'):
        lines=cues(k,lang)
        if k=='C15':lines=lines[:219]
        if k=='C23':
            lines=lines[:171] if lang=='ko' else lines[:68]+[(314.76,317.68,'Try explaining the labels and baselines in your own interface.',69)]
        subfile(k,lang,lines)
    if k=='C02':
        title='모자 하나로 첫 플레이를 가르치는 법 | 마리오 오디세이의 튜토리얼 디자인'
        (out(k)/'title.txt').write_text(title,encoding='utf8')
        deliver(k,[input_file(k)])
        notes(k,(0,'제목의 주제를 모자를 던지며 첫 조작을 배우는 과정으로 좁혔다.'),(126.4,'모자를 던질 때와 공룡으로 변신할 때를 나눠 번역했다.'))
    elif k in ('C15','C23'):
        # Keep the complete last sentence, cut before the promotional voice and splice to the existing last page.
        a,b=(836.45,842.80) if k=='C15' else (317.83,322.90)
        a=round(a*60)/60;b=round(b*60)/60
        conv="scale=1920:1080:flags=lanczos,fps=60,drawbox=x=392:y=804:w=1136:h=44:c=black:t=fill:enable='between(n,18880,19069)'," if k=='C23' else ''
        graph=(f'[0:v]{conv}split=2[l][r];[l]trim=end_frame={round(a*60)},setpts=PTS-STARTPTS[body];'
               f'[r]trim=start_frame={round(b*60)},setpts=PTS-STARTPTS[tail];[body][tail]concat=n=2:v=1:a=0[result];'
               f'[0:a]asplit=2[u][v];[u]atrim=end={a},asetpts=PTS-STARTPTS,afade=t=out:st={a-.085}:d=.08[bodya];'
               f'[v]atrim=start={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.09[taila];[bodya][taila]concat=n=2:v=0:a=1[cut]')
        deliver(k,[input_file(k)],graph.replace('d=.08','d=0.08'),'[cut]')
        notes(k,(a-3,'마지막 실습 질문에서 설명을 마쳤다. 음성과 한영 자막에서 과외 안내를 덜어내고 원래 엔딩에 링크를 남겼다.'))
    else:
        page=Paint(k)
        if k=='B15':
            # Use the matching clean picture only in the two affected cues.
            page.inputs.append(input_file(k,True))
            for a,b,s,i in cues(k)[-2:]:
                page.add(cap(' '.join(s.split()),y=688 if i==97 else 998),a,b)
            page.finish("[0:v][1:v]overlay=0:0:enable='between(n,14691,14989)'")
            notes(k,(245.17,'아래 영어 대사를 남기고 두 줄의 한글 해설을 위로 옮겼다.'))
        if k=='L07':
            page.add(lesson(),149.23,159.23,y=122)
            page.finish()
            notes(k,(149.23,'친구에게 건넬 행동과 예상 질문을 두 줄로 적고 그 답을 실제 잡기 화면과 따로 묶었다.'))
        if k=='M16':
            page.finish(replay())
            notes(k,(7.3,'앞부분의 음악과 낚시 화면을 유지하고, 첫 해설부터 물고기가 접근해 찌를 무는 구간을 다시 보여 준다.'))
if __name__=='__main__':
    for k in sys.argv[1:]:modify(k)
