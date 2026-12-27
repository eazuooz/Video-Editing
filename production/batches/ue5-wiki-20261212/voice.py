"""One approved Qwen voice, one guarded model at a time. Run under Invoke-ProductionJob."""
from pathlib import Path
import sys, json, hashlib, re, time, subprocess, os
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=Path('D:/YamyamProduction/ue5-wiki/v1')
ALIASES={'BeginPlay':'비긴 플레이','Print String':'프린트 스트링','Tick':'틱','Blueprint':'블루프린트','CameraActor':'카메라 액터','MyMap4':'마이 맵 포','MyGameMode1':'마이 게임 모드 원','Basic':'베이직','GameModeBase':'게임 모드 베이스','Player 0':'플레이어 제로','None':'넌','Movable':'무버블','Text':'텍스트','Duration':'듀레이션','In String':'인 스트링','Hello':'헬로','X':'엑스','Y':'와이','Z':'제트','C 키':'씨 키','2초':'이 초'}
def speech(s):
    for a,b in ALIASES.items():
        s=re.sub(r'(?<![A-Za-z])'+re.escape(a)+r'(?![A-Za-z])',b,s)
    return s
# Lessons read by the channel voice (VoxCPM2, 48 kHz takes); every other lesson keeps its 24 kHz Qwen takes.
NEW_VOICE=HERE/'new-voice.json'
def new_voice(key):return NEW_VOICE.is_file() and key in json.loads(NEW_VOICE.read_text(encoding='utf-8'))
def take_rate(key):return 48000 if new_voice(key) else 24000
def take_folder(key):return BASE/('audio-voxcpm2' if new_voice(key) else 'audio')/key
def read_aloud(key,line):
    """What the channel voice was given for a subtitle line. 6.1 is read like the other lessons, because that voice misreads English spellings."""
    from pronounce import speech as terms
    return terms('6.2',speech(line)) if key=='6.1' and new_voice(key) else terms(key,line)
def plan(key):
    shots=json.loads((HERE/'episodes'/(key+'.json')).read_text(encoding='utf-8'))['scenes']
    first=key=='6.1' and not new_voice(key) and not any('from' in s for s in shots)   # the longer 6.1 reads like the others
    lines=[speech(s['ko']) if first else read_aloud(key,s['ko']) for s in shots]
    return [(line,take_folder(key)/(str(i+1).zfill(2)+'-'+hashlib.sha256(line.encode()).hexdigest()[:12]+'.wav')) for i,line in enumerate(lines)]
if __name__=='__main__':
    sys.path.insert(0,str(ROOT/'qwen3-tts'))
    import render_narration as q
    from gpu_handoff_guard import schedule_gpu_handoff
    key=sys.argv[1]; items=plan(key); q.CHUNK_DIR=BASE/'audio'/key
    if len(sys.argv)>2: items=items[:int(sys.argv[2])]
    if not os.environ.get('TEMP','').lower().startswith('d:'): raise SystemExit('Use the D drive production launcher.')
    for n in range(25):
        try:
            schedule_gpu_handoff('ue5-wiki-'+key,'cuda:0',minimum_free_mib=8192)
            break
        except SystemExit as err:
            if not str(err).startswith(('GPU capacity','Unregistered GPU activity')): raise
            print('Waiting for other GPU work:',err,flush=True)
            if n==24: raise
            time.sleep(12)
    q.load_tts_dependencies()
    q.render_chunks([q.RenderItem(path.stem,text,path) for text,path in items],batch_size=1)
