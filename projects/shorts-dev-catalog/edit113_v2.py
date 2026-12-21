"""Small text and reading-order changes to the checked water preview. Reuse the exact audio."""
import shutil
from PIL import ImageDraw
import edit113 as original
from edit113 import (N,GATE,CAPTURE,CAPTURE_SHA,STUDY,GAME_SHA,TITLE,PLAN,ROOT,SHORT,REACTIONS,
                     native,guide,clock,rush,cut,combined,samples,require)
from series import A,P,read,sha

EARLIER='155beffdcf18982fe37f'
OLD=ROOT/('edition-'+EARLIER)
LEVELS='5e04f8cf66de889b033d3d668718b6418cd4394d7cae15de1e1a1243a33435a7'
SCRIPTS=(*original.SCRIPTS,'edit113_v2.py','test_edit113_v2.py','trials/113-display-changes-v1.json')
BREAKS={**original.BREAKS,48:'물방울을 꺼도'}
DETAILS={**original.DETAILS,4:'두 사람을 같은 높이에서 떨어뜨려요',
         6:'같은 한 사람을 양쪽에 놓을게요',28:'배 양쪽에서 뭐가 보이나요?',
         52:'왼쪽 두 고리가 흰 점에 닿으면?',53:'오른쪽 흰 점도 보세요'}


def label(c,sub):
    i=c['id']
    return cut.label(TITLE,DETAILS.get(i,original.QUESTIONS[c['shot']]),sub['ko'],BREAKS.get(i),REACTIONS.get(i))


def inputs():
    plan,job,mapping,game,pins=original.inputs()
    require(read(OLD/'inputs.json')==pins and sha(OLD/'levels.json')==LEVELS
            and sha(OLD/'inspection.json')=='c0fcae80afc030245eeb955a032c3691ad24c020e42bf98652d8f41ea95ce661',
            'First inspection changed')
    return plan,job,mapping,game,dict(pins,sources=cut.check_sources(N,SCRIPTS),reuseMix=LEVELS)


def carry_mix(edition):
    require(edition.media!=A/'113'/EARLIER and not list(edition.media.iterdir())
            and sha(OLD/'levels.json')==LEVELS,'Check existing mix')
    levels=read(OLD/'levels.json')
    for name,field in [('voice.wav','voice'),('mix.wav','mix'),('master.m4a','aac')]:
        src=A/'113'/EARLIER/name
        target=edition.media/name
        require(sha(src)==levels[field],'Listen again. Audio changed')
        with src.open('rb') as f,target.open('xb') as out:
            shutil.copyfileobj(f,out)
        require(sha(target)==levels[field],'Different audio')
    cut.once(edition.qa/'levels.json',levels)
    require(sha(edition.qa/'levels.json')==LEVELS and edition.verify_mix()==levels,'Mix check')


def material(edition,c,n):
    panel=original.material(edition,c,n)
    if 24<=c['id']<=26:
        pose=edition.poses[c['views'][n-c['start']][2]]
        count=sum(p['waterTick']<=pose['frame'] for p in pose['panels'][0]['contacts'])
        draw=ImageDraw.Draw(panel)
        draw.rectangle((2,926,981,981),fill=guide.BLUE)
        words='첫 발자국에서 원이 커져요' if count==1 else '새 발자국에서 다음 원이 커져요'
        require(guide.text(draw,492,954,f'착지 {count}번   '+words,42,guide.white,940)>=37,'Footstep label')
    return panel
