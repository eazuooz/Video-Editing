"""Balatro #121, pre-lock game timing study. Text only, no reader or release path.

preview(group) takes one complete game shot with hypothetical clock rows in the
catalogue's 48 kHz / 60 fps convention. Its bounds are inclusive possible source
starts. preview(group, first=f) traces one such placement without choosing it.
Sample/phrase overlaps are diagnostic only, not inferred click or ASR times.
"""
import json
from pathlib import Path
import re

import bind121 as binding
from prep121 import CLIP, need, read


BIND = 'de8ad8ef750560efd3f53a73026e00168509ce3783e21cf99322db352bd09255'
PROPOSAL = 'ebf12f78569e5eb8e22cc2dc1611f8bcf2305558140b64fa98ec74d4a61ab45e'
WINDOWS = {'G1':'G1b','G2':'G2a'}
MAPPING = {'sourceFrame','sourcePts','sourceSha','sourceAudio','clip','viewport','window'}


def _study():
    read(Path(binding.__file__), BIND)
    proposal = binding.build()  # Includes the existing pre-lock scope and source checks.
    plan = proposal['plan']
    need(proposal['proposalSha']==PROPOSAL and not proposal['canBind']
         and plan['status']=='draft' and not plan['voiceTimed'], 'Revisit the #121 proposal')
    src = plan['gameSource']
    log = json.loads(read(Path(src['field']),src['fieldSha']))
    clock = log['clock']
    need(log['n']==121 and log['source']==src['videoRecordSha'] and log['clip']==CLIP
         and log['evidence']==src['evidenceSha'] and not log['sourceAudio']
         and clock['timeBase']==[1,15360] and clock['streamStartPts']==clock['firstPts']==0
         and not clock['repeatedPts'] and clock['intervals']==[[256,clock['packetCount']-1]],
         'Changed source or native cadence')
    return plan,log


def _row(log,name,number,frame=None,cue=None):
    window = WINDOWS[name]
    raw = log['shots'][window]
    i = number-raw['firstFrame']
    need(raw['shot']==name and 0<=i<len(raw['pts']) and
         raw['pts'][i]==log['clock']['packetPts'][number]==number*256, 'Unobserved game packet')
    x,y,w,h = raw['viewport']
    return dict(frame=frame,id=cue,shot=name,window=window,clip=CLIP,scale='1/15360',
                sourceFrame=number,sourceIndex=i,pts=raw['pts'][i],viewport=(x,y,x+w,y+h),
                full=raw['fullFrameHashes'][i],crop=raw['pixels'][i])


def cover_row():
    """Independent cover candidate. Lower card choices and prompt still need a layout check."""
    plan,log = _study()
    return _row(log,'G1',plan['gameShots']['G1']['coverCandidate'])


def _word(c):
    m = c.get('changes')
    need(isinstance(m,dict) and m.get('phrase')==c['spokenKo']
         and all(type(c.get(k)) is int for k in ('start','count','start48','end48','anchorFrame',
                 'captionStart','captionEnd','firstWord','afterWord'))
         and all(type(m.get(k)) is int for k in ('frame','start48','end48','firstWord','afterWord'))
         and 0<=c['firstWord']<=m['firstWord']<m['afterWord']<=c['afterWord']
         and isinstance(m.get('words'),list) and len(m['words'])==m['afterWord']-m['firstWord']
         and 0<=c['start48']<=m['start48']<m['end48']<=c['end48']
         and 0<=c['start']<=c['captionStart']==(c['start48']+799)//800<=c['anchorFrame']
         and c['anchorFrame']==m['frame']==(m['start48']+799)//800<(m['end48']+799)//800
         <=c['captionEnd']==(c['end48']+799)//800<=c['start']+c['count'], 'Invalid word clock')
    # Require whole supplied words. Neither a partial word nor a neighbouring word is a target.
    words = [re.sub(r'[^0-9a-zA-Z가-힣]','',w) for w in m['words']]
    need(all(words) and ''.join(words)==m['phrase'].replace(' ',''), 'Check the complete phrase')
    return m['frame'],(m['end48']+799)//800


def preview(group, *, first=None):
    """Keep all nine mandatory moments inside their own visible captions.

    A word may fall between observed detail samples. Report that gap rather than
    assigning the nearest observed event, repeating frames or changing speed.
    """
    plan,log = _study()
    need(group and group[0]['shot'] in WINDOWS, 'One Balatro game shot required')
    name = group[0]['shot']
    slot = plan['gameShots'][name]
    candidate = plan['gameCandidates'][name]
    need([c['id'] for c in group]==slot['cues'] and slot['candidate']==WINDOWS[name],
         'Missing or reordered game cues')
    lo,hi = binding.start_range(slot,[c['count'] for c in group])
    origin = cursor = group[0]['start']
    events = []
    for c,target,seen in zip(group,slot['anchors'],candidate['cueAnchors'],strict=True):
        ident = c['id']
        line = plan['lines'][ident-1]
        need(type(ident) is int and ident==seen['cue']==target['id'] and c['start']==cursor
             and all(c.get(k)==v for k,v in line.items()) and not MAPPING.intersection(c),
             'Changed draft, interrupted or already mapped shot')
        a,b = _word(c)
        left,right = c['captionStart']-origin,c['captionEnd']-origin
        need(right-left>=target['minEnglishFrames'], 'Short visible English caption')
        # first + left <= each mandatory frame < first + right
        lo = max(lo,target['framePts'][-1][0]-right+1)
        hi = min(hi,target['framePts'][0][0]-left)
        samples = [slot['sourceFrames'][0]+j for j in seen['offsets']]
        events.append((ident,a-origin,b-origin,samples))
        cursor += c['count']
    need(lo<=hi,'Mandatory action outside visible captions')
    result = dict(n=121,proposalSha=PROPOSAL,shot=name,window=slot['candidate'],bounds=[lo,hi],
                  sourceSha=log['source'],fieldSha=plan['gameSource']['fieldSha'],credit=log['credit'],
                  guide=candidate['guide'],checks=candidate['reshoot'],sourceAudio=False,
                  localReviewOnly=True,mediaRead=False,voiceTimed=False,canBind=False,selected=False)
    result['sampleMatches'] = {
        f:{i:[s for s in samples if f+a<=s<f+b] for i,a,b,samples in events}
        for f in range(lo,hi+1)
    }
    if first is None:
        return result
    need(type(first) is int and lo<=first<=hi, 'Outside the possible continuous cut')
    rows = [_row(log,name,first+j-origin,j,c['id'])
            for c in group for j in range(c['start'],c['start']+c['count'])]
    result.update(sourceFrames=[first,first+len(rows)],rows=rows,
                  phraseFrames={i:[first+a,first+b] for i,a,b,_ in events},
                  unsampled=[i for i,v in result['sampleMatches'][first].items() if not v])
    return result
