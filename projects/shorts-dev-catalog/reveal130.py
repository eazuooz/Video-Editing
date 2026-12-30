"""Show the question before the distance or record number. Same recorded clock."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import assembly130 as a
import guide130 as guide
from assembly130 import P,read,sha,digest,require,edit,encode
from frames130 import key as state

PASS='4b7b765fd71420889ae1936b6338abf0250544f886b0948380ed81ee5d7c1db7'
EN='It turned between updates.'


def subtitles(j):
    subs,prior=a.captions(j)
    require(subs[53]['id']==54 and subs[53]['en']=='The light turned between ticks.','Wrong line 54')
    subs[53]['en']=EN
    english=edit.english_report(subs,read(P/'plans/130.json')['lines'])
    require(not english['holds'],'Read time')
    return subs,english


def label(c,n):
    if c['id']==24:
        return '서버 34번  ·  얼마나 움직였죠?'
    if c['id']==44 or (c['id']==45 and n<c['changes']['frame']):
        return '서버 34번  ·  어느 기록을 볼까요?'
    return None


def key(c,n,rows):
    if c['shot'].startswith('G'):
        return ('game',n)
    i=c['views'][n-c['start']][2]
    return c['id'],c['captionStart']<=n<c['captionEnd'],state(rows[i]),label(c,n)


def pair(reel,c,n,rows):
    frame=reel.pair(n)
    question=label(c,n)
    if question:
        idx=c['views'][n-c['start']][2]
        row=rows[idx]
        require(row['view']==(8 if c['id']==24 else 14),'Wrong insert')
        image=guide.panel(reel._unity(*reel._matches[idx]),row)
        x,y,font=guide._text(question)
        start=1080-guide.BAND
        draw=ImageDraw.Draw(image)
        draw.rectangle((0,start,1079,1079),fill=guide.INK)
        draw.text((x,y+start),question,font=font,fill='#ffcb7a')
        frame.paste(image.resize((984,984),Image.Resampling.LANCZOS),a.compose130.PANEL)
    return frame


def revised(j):
    t=j['cues']
    onset=t[24]['captionStart']
    answer=t[44]['changes']
    require(t[23]['id']==24 and onset==2858 and answer['text']=='찾아야'
            and answer['frame']==5255,'Wrong answer time')
    return [2708,2767,2826,2857,onset,2951,5177,5178,5254,answer['frame'],5266,5355]


def preview(b):
    pin,meta,j,rows,pcm,q,media,d=b
    require(pin==PASS and not d.exists() and not (q/'reveal.json').exists(),'Check edition')
    a.verify(b)
    with a.resource('reveal-130'),a.editor(j,rows) as (reel,video):
        figs=Image.new('RGB',(1500,2001))
        ledger=[]
        for i,n in enumerate(revised(j)):
            c=next(c for c in j['cues'] if c['start']<=n<c['start']+c['count'])
            before=edit.captioned(reel.pair(n))
            after=edit.captioned(pair(reel,c,n,rows))
            require(before.crop((0,0,1080,1220))==after.crop((0,0,1080,1220)) and
                    before.crop((0,1380,1080,1920))==after.crop((0,1380,1080,1920)) and
                    (before!=after)==bool(label(c,n)), 'Unexpected modification')
            ledger.append(dict(n=n,id=c['id'],question=label(c,n),rgb=digest(after.tobytes())))
            figs.paste(after.resize((375,667),Image.Resampling.LANCZOS),(375*(i%4),667*(i//4)))
        with (q/'reveal.png').open('xb') as f:
            figs.save(f,format='PNG',compress_level=2)
        sub,en=subtitles(j)
        edit.once(q/'final-subtitles.json',sub)
        edit.once(q/'final-english.json',en)
        edit.once(q/'reveal.json',dict(n=130,source=sha(Path(__file__)),inputs=pin,frames=ledger,
                  sheet=sha(q/'reveal.png'),subtitles=sha(q/'final-subtitles.json'),english=sha(q/'final-english.json')))
        print(sha(q/'reveal.json'))


if __name__=='__main__':
    require(sys.argv[1:]==['--preview',PASS],'Choose the exact preview')
    preview(a.inputs())
