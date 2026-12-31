"""Assemble the language edits. Timings are in the delivered picture, including the two-second ident."""
from pathlib import Path
from source import WORK, OUT, ROOT, ROSTER, CODES, load, save
from lesson_sound import mix_prepared_audio, _alignment, integrated_gain
from lesson_video import write_ass
import numpy as np
import soundfile as sf
import subprocess, sys, re
from scipy.signal import resample_poly

# IDs refer to the previous subtitle numbers. Every cut starts and ends in a reviewed voice gap.
REGIONS = {
    'B12': [(15,20,29.97,42.56,[('a',30.01,1),('b',34.80,1),('c',38.98,1)],[
        (30,32.03,'상대를 쓰러뜨리면\n웃을 것 같죠?', 'You’d expect a smile after a win, right?'),
        (32.36,34.72,'땀은 났는데,\n웃는 근육은 잠잠했어요.', 'They sweated, but their smile muscles were quiet.'),
        (34.8,37.03,'연구진은 이 반응을', 'The researchers interpreted this'),
        (37.03,38.93,'기쁨보다 불안에 가깝다고 해석했어요.', 'as closer to anxiety than joy.'),
        (38.98,40.86,'반대로 내 캐릭터가 쓰러지자', 'When their own character fell,'),
        (40.86,42.34,'웃는 근육이 움직였죠.', 'their smile muscles moved.')])],
    'B14': [(11,16,20.78,33.1,[('a',20.8,1),('b',27.43,1)],[
        (20.8,22.26,'먼저 그 시간을 재 볼게요.', 'Let’s time it.'),
        (22.35,24.87,'떨어진 걸 알아챈 순간에\n시계를 누르고,', 'Start the clock when we see the fall.'),
        (24.87,27.14,'다시 서는 모습이 보이면\n멈춥니다.', 'Stop it when we see her standing again.'),
        (27.43,28.92,'1.6초예요.', 'That’s 1.6 seconds.'),
        (28.92,30.05,'2초도 안 걸렸습니다.', 'Under two seconds.'),
        (30.05,32.20,'이걸 재도전 시간이라고\n불러 볼게요.', 'Let’s call this the retry time.')])],
    'B18': [
        (5,5,13.50,18.055,[('a',13.60,1.10)],[
         (13.60,15.78,'클래식 조작으로\n승룡권을 쓰려면,', 'For a Shoryuken with Classic controls,'),
         (15.78,18.03,'방향을 세 번 넣고 버튼을 눌러요.', 'enter three directions, then press a button.')]),
        (102,103,302.13,306.33,[('b',302.22,1.115)],[
         (302.22,303.74,'처음 질문으로 돌아갈게요.', 'Back to our question.'),
         (303.74,306.19,'클래식 조작에선 왜\n승룡권을 이렇게 넣을까요?', 'Why this input for a Shoryuken in Classic mode?')])],
    'B20': [
        (76,80,207.50,217.855,[('a',207.66,1),('b',211.04,1)],[
          (207.65,210.78,'벼랑 끝에서 겨우 발을 멈출 때도\n아찔하죠.', 'Stopping just short of a cliff gives you a rush.'),
          (211.04,214.35,'힘겹게 버티던 상대를\n마지막에 멀리 날려 보낼 때도,', 'When you finally send a tough opponent flying,'),
          (214.35,216.36,'몸이 먼저 반응합니다.', 'your body reacts first.'),
          (216.78,218.03,'설명할 필요가 없어요.', 'No explanation needed.'),
          (218.27,221.23,'시원하다거나 짜릿하다는 말은\n대개 여기서 나옵니다.', 'That’s often what we mean by “thrilling.”')]),
        (99,104,275.03,290.50,[('c',275.24,1),('d',281.66,1)],[
          (275.24,278.43,'그저 재미있어서 하는 일에도\n충분한 의미가 있습니다.', 'Doing something just for fun matters in itself.'),
          (278.43,281.19,'사람은 아이일 때도,\n나이가 들어서도 놀아요.', 'We play as children and in old age.'),
          (281.66,283.75,'지친 하루 끝에 잠깐 놀고 나면,', 'After a break to play on a tiring day,'),
          (283.75,286.07,'다시 움직일 힘이 나기도 하죠.', 'you may have the energy to get going again.'),
          (286.07,289.88,'게임을 만드는 일은\n그런 시간을 만드는 일이에요.', 'Making games means making time like that.')])],
    'B26': [(5,5,11.035,15.08,[('a',11.11,1.105)],[
        (11.11,12.70,'방금은 두 기술이 달랐죠.', 'Those were two different moves.'),
        (12.70,15.08,'이제 같은 병력으로\n자리만 바꿔 볼게요.', 'Now let’s move the very same units.')])],
    'E15': [(54,54,210.49,214.80,[('a',210.53,1)],[
        (210.53,212.02,'예상은 2시간이었는데,', 'We estimated two hours.'),
        (212.02,214.84,'가구 걸림을 고치느라\n총 4시간이 들었어요.', 'Fixing furniture snags brought the total to four.')])],
    'J09': [(9,10,31.41,36.65,[('a',31.62,1)],[
        (31.62,33.62,'첫 곡에서 아홉 번째 곡까지,', 'From song one to song nine,'),
        (33.62,36.20,'한 칸씩 여덟 번입니다.', 'that’s eight single steps.')])],
    'M26': []
}

CHANGES = {
 'B12': [(34.8,'피부 전도도와 근육은 실제 측정값, 불안은 연구진의 해석으로 구분했다.')],
 'B14': [(24.87,'1.6초의 끝을 다시 서는 모습으로 바꾸고 초시계의 설명도 맞췄다.'),(113.2,'같은 방에서 화면이 다 보이는 때와 조작이 풀리는 때를 각각 표시했다.')],
 'B18': [(13.6,'승룡권의 방향 입력을 클래식 조작으로 한정했다.'),(303.74,'결론도 클래식 조작을 기준으로 첫 질문에 답한다.')],
 'B20': [(207.65,'벼랑과 마지막 일격의 순서를 바꿔 몸이 먼저 반응하는 이유를 장면에 맞췄다.'),(275.24,'마무리에서 재미 자체가 갖는 의미를 먼저 들려주고 연령과 휴식으로 이어 간다.')],
 'B26': [(5,'피해 9와 17은 사용한 기술이 달랐음을 먼저 보인다.'),(11.11,'같은 병력에서 자리만 바꾸는 실험과 기술 비교의 조건을 구분했다.')],
 'E15': [(210.53,'첫 집 예상 2시간, 가구 문제 해결을 포함한 총 4시간으로 대사와 시간표를 통일했다.')],
 'J09': [(31.62,'1번에서 9번까지 한 칸씩 총 여덟 번을 세고 바퀴 조작과 비교한다.')],
 'M26': [(77.28,'제목을 1986년의 장기 모험으로 좁히고 드래곤 퀘스트의 암호와 젤다의 디스크 저장을 견줬다.')]
}
TITLE = '1986년, 젤다와 드래곤 퀘스트는 긴 모험을 어떻게 이어 갔을까?'

def caption_stamp(frame):
    ms=round(frame*1000/60)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def update_subtitles(code,clock):
    old=clock['cues']
    replaced={n for first,last,*_ in REGIONS[code] for n in range(first,last+1)}
    cues=[c for c in old if c['cue'] not in replaced]
    for first,last,_,_,_,script in REGIONS[code]:
        scene=old[first-1]['scene']
        assert old[last-1]['scene']==scene
        for start,end,ko,en in script:
            cues.append(dict(scene=scene,startFrame=round(start*60),endFrameExclusive=round(end*60),ko=ko,en=en))
    cues.sort(key=lambda c:c['startFrame'])
    prev=0
    for i,cue in enumerate(cues,1):
        cue['cue']=i
        assert prev<=cue['startFrame']<cue['endFrameExclusive'],(code,prev,cue)
        prev=cue['endFrameExclusive']
    clock['cues']=cues
    out=OUT/code
    for lang in ('ko','en'):
        lines=[]
        for c in cues:
            lines.extend([str(c['cue']),caption_stamp(c['startFrame'])+' --> '+caption_stamp(c['endFrameExclusive']),c[lang],''])
        (out/f'{code}.{lang}.srt').write_text('\n'.join(lines)+'\n',encoding='utf8')
    write_ass(clock,WORK/code/'captions.ass')
    save(WORK/code/'recut-cues.json',cues)

def speech_db(mono):
    # Median of active 100 ms windows. Long pauses should not turn into a gain boost.
    rms=np.sqrt((mono[:len(mono)//4800*4800].reshape(-1,4800)**2).mean(axis=1))
    return float(20*np.log10(np.median(rms[rms>np.max(rms)*.1])))

def punch_ins(code,ref,clock):
    voice,sr=sf.read(ref/'voice.wav',dtype='float32')
    if sr==24000:
        voice=resample_poly(voice,2,1)
    else:
        assert sr==48000
    assert len(voice)==clock['bodyFrames']*800
    proof=[]
    takes=load(WORK/'voice/takes.json')
    for first,last,lo,hi,inserts,script in REGIONS[code]:
        begin,stop=[round((p-2)*48000) for p in (lo,hi)]
        target=speech_db(voice[begin:stop])
        voice[begin:stop]=0
        if begin>0:
            voice[begin-240:begin]*=np.linspace(1,0,240)
        voice[stop:stop+144]*=np.linspace(0,1,144)
        for tag,t,rate in inserts:
            name=code+'-'+tag
            assert takes[name]['off']<=1
            source=WORK/'voice'/(name+'.wav')
            signal=sf.read(source,dtype='float32')[0]
            if rate!=1:
                cmd=['ffmpeg','-nostdin','-v','error','-i',str(source),'-af',f'atempo={rate}','-f','f32le','-']
                signal=np.frombuffer(subprocess.check_output(cmd),dtype='<f4').copy()
            i=round((t-2)*48000);j=i+len(signal)
            assert begin<=i<j<=stop,(code,name,j-stop)
            gain=target-speech_db(signal)
            signal*=10**(gain/20)
            signal[:144]*=np.linspace(0,1,144)
            signal[-144:]*=np.linspace(1,0,144)
            voice[i:j]=signal
            proof.append(dict(take=name,offset=t,end=t+len(signal)/48000,gain=gain,pace=rate,peak=float(np.abs(signal).max()),readback=takes[name]['heard']))
    if code=='B20':
        # Bring the original two-sentence coda back after the pause in the cliff example.
        at=lambda t:round((t-2)*48000)
        tail=voice[at(217.855):at(222.22)].copy()
        voice[at(217.855):at(222.22)]=0
        voice[at(216.78):at(216.78)+len(tail)]=tail
    print(code,[(e['take'],round(e['gain'],1),round(e['peak'],2)) for e in proof],flush=True)
    work=WORK/code
    path=work/'narration.wav'
    sf.write(path,voice,48000,subtype='FLOAT')
    save(work/'inserts.json',proof)
    mix=load(ref/'mix.json')
    gain=integrated_gain(path) if clock.get('channelVoice') else None
    output=work/'mix.m4a'
    music=ROOT/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
    assert music.name==Path(mix['music']).name and music.with_suffix('.LICENSE.md').is_file()
    mix_prepared_audio(path,music,ref/'ambient-list.txt',clock['bodyFrames'],output,
                       music_pauses=mix['musicPausesSeconds'],bed=work/'music-and-effects.flac',voice_gain_db=gain)
    scores=_alignment(output,path,clock)
    save(work/'alignment.json',scores)
    assert all(x['passed']for x in scores),scores
    print(code,'alignment',min(x['correlation'] for x in scores),flush=True)

def edit(code):
    ref=WORK/code/'source'
    out=OUT/code
    out.mkdir(exist_ok=True)
    clock=load(ref/'clock.json')
    update_subtitles(code,clock)
    save(out/'changes.json',[dict(at=at,change=change)for at,change in CHANGES[code]])
    (out/'title.txt').write_text((TITLE if code=='M26' else ROSTER[code]['title'])+'\n',encoding='utf8')
    if REGIONS[code]:
        punch_ins(code,ref,clock)

if __name__=='__main__':
    for k in sys.argv[1:] or CODES: edit(k)
