"""Evidence for a local human review. Never changes a YouTube or wiki account."""
from course_scope import *
import qa61 as qa
import difflib, html
from pronounce import speech
from walk_control import boundary
def setup(key,folder):
    qa.D=folder; qa.V=folder/f'{key}.captioned.mp4'; qa.U=folder/f'{key}.clean.mp4'
    proof=read(folder/'verification.json')
    assert proof['episode']==key and proof['allTimestamps']
    for f,info in proof['files'].items():assert sha(folder/f)==info['sha256']
    return proof,read(folder/'timeline.json')
def check(key,folder,test=False):
    if not test:boundary()
    proof,rows=setup(key,folder)
    size=sum(len(row['cues']) for row in rows)
    times=qa.timeline_check(rows,proof,key,len(rows) if test else len(plan(key)),size)
    if key=='6.1' and not test:
        approved=read(HERE/'episodes'/'6.1-cues.json')
        for row in rows:
            assert [cue[1:] for cue in row['cues']]==approved[str(row['scene'])]
    elif not test:
        script=lesson(key)
        if proof.get('followAlong') and key=='6.2':
            from walk_cut import current
            script=current(key)
        for scene,row in zip(script['scenes'],rows,strict=True):
            for channel,lang in [(1,'ko'),(2,'en')]:
                assert ' '.join(c[channel] for c in row['cues'])==' '.join(scene[lang].split())
    levels=qa.mixed(proof,{})
    visual=qa.picture(times)
    # A zoomed annotation near the subtitle plate can affect the compression
    # above it. Review material changes only when the subtitle strip is absent
    # or there is a substantial difference above it.
    assert not visual['blankFrames'] and not visual['anomalies'],(visual['blankFrames'][:5],visual['anomalies'])
    assert min(b-a for a,b in times)>=740
    assert abs(levels['meter']['lufs']+16)<.5 and levels['meter']['truePeakDbtp']<=-1
    save(folder/'decoded-qa.json',dict(audio=levels,video=visual,sha256=sha(qa.V),cueCount=size,
          shortestMs=min(b-a for a,b in times),manualReview='pending'))
    print('Decoded both videos:',key,proof['frames'],size,levels['meter'])
def rate(key,s):
    def norm(x):
        try:x=speech(key,x)
        except (ValueError,KeyError):pass
        return re.sub('[^가-힣0-9a-z]+','',x.lower())
    a,b=map(norm,[s['expected'],s['recognized']])
    return max(s['ratio'],difflib.SequenceMatcher(None,a,b,autojunk=False).ratio())
def finish(key,folder=None):
    boundary()
    if folder is None:folder=dest(key)
    proof,rows=setup(key,folder)
    script=lesson(key);takes=plan(key)
    if proof.get('followAlong') and key=='6.2':
        from walk_cut import current,voice_items
        script=current(key);takes=voice_items(key)
    decoded=read(folder/'decoded-qa.json')
    assert decoded['sha256']==sha(qa.V)
    qa.transcribe(rows,decoded['sha256'],key,takes)
    result=read(folder/'asr.json')
    assert len(result['items'])==len(rows)==len(plan(key)) and result['sourceSha256']==decoded['sha256']
    notes=[];points=[];issues=[]
    base='<html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{font:16px/1.65 Malgun Gothic,sans-serif;max-width:900px;margin:2em auto;padding:0 4%;word-break:keep-all}video{width:100%;max-height:52vh;position:sticky;top:0;background:#092824}button{padding:.7em;font-weight:bold;color:#03574b}article{border-top:1px solid #aed1c7;padding:1em 0}small{color:#435450}</style>'
    base+=f'<title>{html.escape(script["title"])} 검수</title><h1>{html.escape(script["title"])}</h1><p>장면별 청취와 자막 검수</p><p>자동 전사에서는 영어 노드 이름과 숫자가 다르게 표기될 수 있습니다. 구간을 눌러 직접 확인하세요.</p><video controls playsinline id="v" src="{key}.captioned.mp4"></video>'
    for item,row,scene,level in zip(result['items'],rows,script['scenes'],decoded['audio']['scenes'],strict=True):
        assert row['scene']==item['scene']
        i=row['scene'];match=round(rate(key,item),3);t=row['start']/60
        flags=sorted({f['kind'] for f in decoded['audio']['reviewRanges'] if f['scene']==i})
        if match<.83:flags.append('transcript')
        if level['effectiveSyllablesPerSecond']>8:flags.append('pace')
        if match<.50 or not item['recognized'].strip():issues.append(i)
        if flags:notes.append(dict(scene=i,seconds=round(t,3),flags=flags,match=match))
        points.append(dict(number=i,start=round(t,3),end=round((row['start']+row['frames'])/60,3),
             label=scene['label'],reference=proof['scenes'][i-1]['source'],evidence=proof['scenes'][i-1]['type']))
        base+=f"""<article><button onclick="let v=document.getElementById('v');v.currentTime={t};v.play()">{int(t//60)}:{int(t%60):02}　{html.escape(scene['label'])}</button>
        <p>{html.escape(scene['ko'])}</p><small>자동 전사　{html.escape(item['recognized'])}</small></article>"""
    save(folder/'listen.html',base+'</html>')
    save(folder/'learning.json',dict(outcome=lesson(key)['outcome'],opening=rows[0]['cues'][0][1],recap=lesson(key)['scenes'][-1]['ko'],
        points=points,listening=notes,learnerTest='not performed',manualReview='pending',upload=False))
    if issues:
        save(folder/'asr-concerns.json',issues)
        raise RuntimeError('Divergent audio. Check '+key+' scenes '+repr(issues))
    save(folder/'review-ready.json',dict(episode=key,checked=now(),files=proof['files'],voiceReview=notes,stage='pending local user review',
         sourceSha256=decoded['sha256'],autoQaPassed=True,humanApproval=False,publish=False))
if __name__=='__main__':
    rootcheck()
    key=sys.argv[1];assert key in NEW
    if sys.argv[2]=='check':check(key,dest(key))
    elif sys.argv[2]=='asr':finish(key)
    else:raise SystemExit(2)
