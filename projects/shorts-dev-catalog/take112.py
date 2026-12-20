"""Production poses and contrasting tool material for the two mine cameras.

Only computes the shot list and the exact C# source to stage. The pilot
remains untouched. No editor, capture or voice work runs in this module.
"""
from statistics import median
import json

import checks112
import guide112_v2 as guide
import pilot112 as pilot
import score112 as score
from series import P, read, sha

STORY = P/'drafts/112-story-v1.json'
REVIEW = P/'trials/112-guide-review-v2.json'
TARGET = 'MineTake112.cs'
SHAFT = 0xa3fffc
PINS = {
    STORY:'19419afa3e2cdbe814df509fada6b9844e96ce6b2d94350439bfbdcbbc0e65b8',
    REVIEW:'1551577382b13cde1d7480e5ac3d3691d006ad825af3a7717ca5c04368d69be3',
    P/'pilot112.py':'96698be0dce7189d1d0b6e100299d919b9069986699565c854e6594e1147ffb1',
    P/'guide112_v2.py':'9ec19dca7206ee796c3d8d9f33abb8cb503c25285dfdeae005762e14b583df1d'
}


def camera(source):
    """Compile under a separate class. Tint the shaft after reading the two material slots."""
    for before, after in (
        ('public static class MineLab112 {','public static class MineTake112 {'),
        ('"MINE112_KEY"','"MINE112_TAKE_KEY"'),
        ('/work/mine112-','/work/mine-take112-'),
        ('tints[j]=src.GetColor("_BaseColor");',
         f'tints[j]=j==1 ? ColorOf(0x{SHAFT:06x}) : src.GetColor("_BaseColor");')
    ):
        if source.count(before)!=1:
            raise ValueError(('Check the original Unity class',before))
        source=source.replace(before,after)
    return source.encode('utf8')


def samples():
    """Keep all event ticks, including the brief overlap of four resident chunks."""
    for i in score.VIEWS:
        for tick in (range(61) if i in score.MOVING else (30,)):
            yield score.pose(i,tick)


def prepare():
    if not __debug__ or any(sha(path)!=digest for path,digest in PINS.items()):
        raise ValueError('Mine sources or script changed')
    key,cfg,settings,_=pilot.prepare()
    trial=read(guide.CHECK)
    review=read(REVIEW)
    if ('mine112-'+key!=guide.STEM or cfg!=trial['inputs'] or sha(guide.CHECK)!=review['pilotCheck']
            or sha(guide.verify_overview())!=review['guideCheck']
            or review['draft']!=sha(STORY) or review['guideFrames']!=list(guide.KEYFRAMES)):
        raise ValueError('Camera review differs from pilot')
    for name,digest in cfg['unity'].items():
        if sha(pilot.editor/name)!=digest:
            raise ValueError(('Original Unity camera changed',name))
    code=camera((P/'MineLab112.cs.txt').read_text('utf8'))
    rows=list(samples())
    by_key={(row['id'],row['tick']):row for row in rows}
    if len(by_key)!=len(rows) or any(by_key[r['id'],r['tick']]!=r for r in score.pilot()):
        raise ValueError('Lost or changed a pilot sample')
    spec=read(STORY)
    if {x['id']:x['shot'] for x in spec['lines'] if x['shot'].startswith('D')}!={
            i:f'D{v}' for i,v in score.VIEWS.items()}:
        raise ValueError('Reconcile script with the mine')
    for row in rows:
        score.expected(row)
        for lang in guide.LANGS:
            guide.captions(row,lang)
        for panel in (0,1):
            checks112.anchors(row,panel)
    data=''.join(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n' for row in rows).encode()
    meta=dict(driver=sha(P/'take112.py'),script=sha(STORY),review=sha(REVIEW),pilot=guide.CHECK_SHA,
              source=pilot.digest(code),poses=pilot.digest(data),count=len(rows),demoLines=len(score.VIEWS),
              settings=pilot.digest(settings),unity=cfg['unity'],shader=cfg['shader'],assets=cfg['assets'])
    return meta,code,data


def shaft_delta(rgb):
    """Signed BT.709 luma difference from the wall, above the helmet in D11."""
    if rgb.mode!='RGB' or rgb.size!=(1080,1080):
        raise ValueError('Measure the native unmarked camera pair')
    def luma(x,y):
        r,g,b=rgb.getpixel((x,y))
        return .2126*r+.7152*g+.0722*b
    delta=[]
    for y in range(236,255):
        wood=median(luma(x,y) for x in range(577,581))
        wall=median(luma(x,y) for x in (566,567,568,587,588,589))
        delta.append(wood-wall)
    return round(min(delta),3),round(median(delta),3)


def check_handle(rgb,row,trace):
    """Require a brighter shaft at save and release. Keep the unmodified camera coordinates."""
    if (row not in (score.pose(47,16),score.pose(48,16)) or trace['panel']!=0
            or trace['kind']!='work' or trace['id']!=row['id'] or trace['tick']!=row['tick']):
        raise ValueError('Use D11 save and release frames only')
    projected=checks112.anchors(row,0)
    for k in ('tip','helmet'):
        if any(abs(a-b)>.035 for a,b in zip(trace[k],projected[k],strict=True)):
            raise ValueError('Wrong D11 camera')
    low,mid=shaft_delta(rgb)
    if low<75:
        raise ValueError(('Handle fades into the wall',row['id'],low))
    return dict(minimum=low,median=mid)


if __name__=='__main__':
    info,_,_=prepare()
    print('Unity shot list only',info['count'],info['source'],info['poses'])
