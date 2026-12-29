"""Join the three independent checks without attaching an old pass to a new file."""
from review_frames import *
import review_sound as sound
import review_english as en
import second_pass as sp
import course_delivery as audit
from collections import Counter

CHANGED=('5.1','5.2','5.3','4.3','7.3')
OLD=WORK/'prior-board-20261229'
def backup():
    OLD.mkdir(parents=True,exist_ok=True)
    for name in ('second-pass.json','course-complete.json','delivery-audit.json','REVIEW.md','course.html','status.json','index.html','video-titles.json'):
        if (BASE/name).exists() and not (OLD/name).exists():shutil.copy2(BASE/name,OLD/name)
def completed(k):
    d=read(OUT/k/'delivery.json')
    return (d['files'][k+'.captioned.mp4']['sha256']!=read(OLD/'second-pass.json')['lessons'][k]['delivery'][k+'.captioned.mp4'])==(k in CHANGED)
def stage(k):
    directory=OUT/k
    rec,tl,rows=plan_for(k)
    assert rec['parts']==dict(brandingFrames=120,lessonFrames=rec['frames']-720,memberEndingFrames=600)
    assert not rec['published'] and not rec['trialOnly'] and not rec['humanApproval']
    script=read(dest(k)/'script.json')
    assert script['videoTitle']==rec['videoTitle'] and script['title']==lesson(k)['title']
    assert rec['sceneStarts']==[[round((r['start']+120)/60,3),s['label']] for r,s in zip(tl,script['scenes'],strict=True)]
    assert len(tl)==len(plan(k)) and ready_audio(k)
    assert all(' '.join(c[i] for c in r['cues'])==' '.join(s[lang].split()) for r,s in zip(tl,script['scenes']) for i,lang in [(1,'ko'),(2,'en')])
    if k in CHANGED:
        en.refresh(k,True)
        rec=read(directory/'delivery.json')
    ko,eng=[en.parse((directory/(k+'.'+lang+'.srt')).read_text(encoding='utf-8-sig')) for lang in ['ko','en']]
    _,approved=en.revised(k)
    assert en.parse(approved)==eng
    for (u,v,caption),(a,b,sub),(sn,x,y,kr,_) in zip(ko,eng,rows,strict=True):
        assert (u,v)==(a,b) and abs(u-x*1000/60)<=.51 and abs(v-y*1000/60)<=.51
        assert v-u>=900 and caption==kr and not re.search('[\uFFFD\x00]',caption+sub)
    assert ko[0][0]==2000 and abs(ko[-1][1]-(rec['frames']-600)*1000/60)<.6
    en_cps=max(len(t)*1000/(b-a) for a,b,t in eng)
    assert en_cps<=25.01
    print(now(),k,'timeline',len(tl),len(rows),flush=True)
    proof=read(dest(k)/'verification.json')
    checked=audit.inspect(k)
    for name,entry in rec['files'].items():
        assert sha(directory/name)==entry['sha256'],name
    assert all(checked['files'][name]==v for name,v in rec['lessonSource'].items())
    if k in CHANGED:
        for kind,ext in [('frames','json'),('frames','jpg'),('sound','json'),('sound','wav')]:
            f=A/kind/(k+'.'+ext)
            target=OLD/kind/f.name
            target.parent.mkdir(parents=True,exist_ok=True)
            if f.exists() and not target.exists():shutil.copy2(f,target)
        print(now(),check(k),flush=True)
        print(now(),sound.audit(k),flush=True)
    scan=read(A/'frames'/(k+'.json'))
    listening=read(A/'sound'/(k+'.json'))
    hashes={name:v['sha256'] for name,v in rec['files'].items()}
    assert len(hashes)==4
    for index,kind in enumerate(['captioned','clean']):
        f=k+'.'+kind+'.mp4'
        assert scan['files'][f]==listening['signature'][index]==hashes[f]
        assert rec['files'][f]['fullDecode']
        v,a=rec['files'][f]['streams']
        assert v['avg_frame_rate']=='60/1' and (v['width'],v['height'],int(v['nb_frames']))==(1920,1080,rec['frames'])
        assert a['sample_rate']=='48000' and abs(float(a['duration'])-rec['frames']/60)<.05
        m=rec['files'][f]['meter'];assert abs(m['lufs']+16)<.5 and m['truePeakDbtp']<=-1.
    assert not scan['comparisonErrors'] and not scan['oneFrame']
    assert rec['frames']==scan['framesPerStream'] and len(scan['cueMatch'])==len(rows)==len(listening['perCue'])
    assert len(listening['perScene'])==len(tl) and listening['minMatch']>=.99
    assert listening['quietest']>-40 and max(listening['introPeak'],listening['endingPeak'])<=-70
    assert listening['signature'][2]==proof['files'][k+'.captioned.mp4']['sha256']
    black=[(a,b) for a,b in scan['black'][0] if b-a>10]
    assert not black or (k=='2.1' and black==[(5016,5104)]),(k,black)
    assert all(on<=8 and off>=80 for _,_,_,on,off in scan['cueMatch'])
    assert sha(dest(k)/'timeline.json')==scan['logic'][0]==listening['signature'][4]
    if k=='7.3':assert read(dest(k)/'audio-qa.json')['sceneLevels'][9]['pauseCleanup']
    if k=='4.3':assert len(tl[-1]['cues'])==3 and '큐브' in tl[-1]['cues'][1][1]
    if k.startswith('5.') and k in CHANGED:assert proof['reviewIntro']
    q=dict(key=k,checked=now(),frames=rec['frames'],files=hashes,scenes=len(tl),cues=len(rows),maxEnglishCps=round(en_cps,2),
           changedEN=len(en.EDITS.get(k,[])),loudness=m,shortestMs=min(b-a for a,b,t in ko),lowestAudioCorrelation=listening['minMatch'],
           longestPause=round(listening['maxPause'],3),dark=black,asr=checked['compareByEar'],plateWorst=max(i[3] for i in scan['cueMatch']),
           audioSpotChecks=sorted(set([int(x.split('-')[0]) for x in read(WORK/(k+'-voice-ready.json'))['unclearLines']]+[read((OLD if k in CHANGED else A)/'sound'/(k+'.json'))['excerptScenes'][0]])))
    save(A/'results'/(k+'.json'),dict(summary=q,assembly=checked))
    print(now(),k,'checked',flush=True)
def run():
    with hold('three-pass-local-check'):
        backup()
        sp._quiet_controls()
        pending=list(sys.argv[1:] or sorted(ALL))
        assert set(pending)<=set(ALL)
        while pending:
            todo=[]
            for k in pending:
                if not completed(k):continue
                prev=A/'results'/(k+'.json')
                if prev.exists() and read(prev)['summary']['files']=={n:e['sha256'] for n,e in read(OUT/k/'delivery.json')['files'].items()}:
                    todo.append(k);continue
                if room()<2.:break
                try:
                    with hold('second-'+k):stage(k)
                except OSError as exc:
                    if exc.errno not in (13,36):raise
                    print('busy',k,exc,flush=True);continue
                todo.append(k)
            pending=[k for k in pending if k not in todo]
            if pending and not todo:
                print('waiting for delivery or memory',pending,flush=True)
                time.sleep(20)
if __name__=='__main__':run()
