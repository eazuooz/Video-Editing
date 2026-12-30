"""C13. Absolute decisions tied to the spoken line, then to the game's recorded input."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'production/batches/sakurai-258'))
from inventory import load, save
from inspect_design import TEACH, sha

BASE = Path('D:/YamyamProduction/sakurai-audit-20261230')
GAME, VOICE, OUT = (BASE / ('c13-' + name) for name in ('game', 'voice', 'cut'))
OUT.mkdir(exist_ok=True)
SCRIPT = [line.split('\t') for line in Path(__file__).with_name('script.tsv').read_text(encoding='utf8').splitlines()]
CARD = TEACH / 'local/DS01/branding-and-membership.mp4'
assert sha(CARD) == 'a6c30d9b0d9d142ad5f9adc3dbf3ea07548a6706591b741ca0438b7d71815ac4'

# The source seconds surround a specific response. Holds let a short action stay visible.
REPEAT = 'repeat-unasked'
SEAL = 'seal-access'
NOTE = 'note-first'
FRIEND = 'observe-companion-return'
FEED, DETOUR = 'route-feed', 'route-detour'
DRIVE = 'drive-west'
SKIP, READ = 'skip-essential', 'read-essential'
DONE = 'observe-finished-event'
TITLE = 'harbor-title'
TAKES = {t['id']:t for t in load(GAME/'takes.json')}

# Top-left dialogue, a single choice, ownership, party, supplies and elapsed time.
BOXES = {
    'speech': (35,32,1306,216), 'owner': (1354,48,1866,119), 'ally': (1354,109,1866,175),
    'travel': (1352,178,1867,265), 'food': (1353,180,1591,264),
    'answers': (1350,329,1871,586), 'road':(803,495,1027,708),
    'people':(365,387,575,596), 'locker':(185,223,553,431), 'note':(530,336,762,530),
}
for i in range(6):
    BOXES[str(i+1)] = (1354,335+i*81,1868,419+i*81)

CLIPS = {
  1: (SEAL,11.7,15.28,'owner'), 4:(NOTE,1.2,6.0,'note'), 5:(TITLE,0,3.56,''),
  6:(REPEAT,2.36,6.89,'speech'), 7:(REPEAT,1.4,5.6,''), 8:(REPEAT,4.06,8.28,'speech'),
  9:(REPEAT,7.96,11.81,''), 10:(REPEAT,11.95,16.5,'speech'),
  11:(REPEAT,16.67,19.7,''), 12:(REPEAT,19.74,23.5,'speech'), 13:(REPEAT,24.13,31,'speech'),
  21:(NOTE,.18,3.81,''), 22:(NOTE,3.82,7.9,'speech'), 23:(NOTE,6.42,10.13,'note'),
  24:(NOTE,10.33,13.4,'speech'),25:(NOTE,13.42,16.4,'1'),
  26:(NOTE,15.89,18.63,''),27:(NOTE,18.66,22.32,'speech'),
  34:(SEAL,.73,2.94,'locker'),35:(SEAL,2.99,5.54,'owner'),36:(SEAL,6.06,10.31,'2'),
  37:(SEAL,11.29,16.48,''),38:(SEAL,17.05,21,'2'),39:(SEAL,21.77,27.97,''),
  40:(SEAL,28.08,31.81,'2'),41:(SEAL,32.78,38.75,'speech'),42:(SEAL,39.25,49.66,''),
  43:(FRIEND,6.9,12.08,'ally'),44:(FRIEND,12.64,20.12,''),
  54:(FEED,1.18,4.82,'road'),55:(FEED,4.86,9.09,'answers'),56:(FEED,9.0,12.74,'food'),
  57:(FEED,12.75,16.33,'travel'),58:(DETOUR,8.25,13.95,''),59:(DETOUR,13.96,17.87,'travel'),
  61:(DRIVE,2.53,8.59,''),62:(DRIVE,8.65,10.83,'travel'),63:(DRIVE,13.65,17.75,'speech'),
  72:(TITLE,0,3.29,''),73:(TITLE,3.3,7.23,''),74:(SKIP,3.58,8.60,'1'),
  75:(SKIP,9.57,15.8,'speech'),76:(SKIP,16.55,23.58,'speech'),77:(READ,8.48,14.40,'1'),
  79:(DONE,3.61,7.37,''),80:(DONE,7.39,11.95,''),81:(DONE,12.01,17.82,'speech'),
  84:(READ,.73,5.41,'speech'),85:(READ,1.82,6.53,'speech'),86:(SKIP,18.59,23.39,'speech'),
  88:(SKIP,8.12,14.85,'speech'),89:(READ,14.59,19.70,'speech'),
  92:('verify-unknown-path',.95,7.77,''),93:('verification-absent',12.39,23.45,''),
  94:('verify-feed-again',4.93,16.79,'travel'),97:(SEAL,6.64,10.5,'2'),
}
# long jumps require separate cuts: never play a character at two or three times normal speed.
SPLIT = {
  42:[(SEAL,39.6,40.94,''),(SEAL,45.15,50.66,'2')],
  44:[(FRIEND,13.06,15.95,''),(FRIEND,18.65,23.92,'2')],
  91:[('verification-standard',1.52,4,'speech'),('verification-standard',7.38,10.25,'owner'),
      (DONE,7.1,10.4,'speech')],
  93:[('verification-absent',12.65,16.69,'ally'),('verification-absent',19.54,25.74,'2')],
  94:[('verify-feed-again',5.2,8.95,'food'),('verify-feed-again',13.93,17.78,'travel')],
}

def clock():
    import soundfile as sf
    recs = load(VOICE/'timing.json')
    wave = sf.info(VOICE/'voice.wav')
    assert len(recs)==len(SCRIPT)==100 and wave.samplerate==48000 and wave.channels==1
    total = round(wave.frames/800)
    starts = [round(r['start']*60) for r in recs] + [total]
    starts[0] = 0
    lines, scenes = [], []
    for n,(r, (scene,ko,en)) in enumerate(zip(recs,SCRIPT,strict=True),1):
        assert str(r['scene']).zfill(2)==scene and starts[n]>starts[n-1]
        a,b = starts[n-1]+120,starts[n]+120
        lines.append(dict(id=n,scene=scene,start=a,end=b,ko=ko,en=en))
        if not scenes or scenes[-1]['id']!=scene:
            scenes.append(dict(id=scene,startFrame=a))
        scenes[-1].update(endFrameExclusive=b,actionEndFrameExclusive=b)
    assert len(scenes)==16
    result = dict(scenes=scenes,lines=lines,bodyFrames=total,channelVoice='VoxCPM2',
                  narrationSha256=sha(VOICE/'voice.wav'),fps=60)
    save(OUT/'clock.json',result)
    return result

def mix():
    from lesson_sound import _alignment, integrated_gain, mix_prepared_audio
    import soundfile as sf
    import subprocess as sp
    timing = clock()
    mixdir=OUT/'audio'
    mixdir.mkdir(exist_ok=True)
    music=ROOT/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
    assert music.with_suffix('.LICENSE.md').is_file()
    # Overlap the quiet tail with the next start. Keep the same channel ducking.
    seconds=(timing['bodyFrames']+720)/60
    assert 280<seconds<550
    bed=mixdir/'joined.flac'
    sp.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(music),'-i',str(music),'-filter_complex',
            '[0:a]atrim=end=278.5[a];[a][1:a]acrossfade=d=3.0:c1=qsin:c2=qsin',
            '-t',str(seconds+1),'-ar','48000',str(bed)],check=True)
    # The original playtest has no native audio.
    sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','lavfi','-i','anullsrc=r=48000:cl=stereo',
            '-t',str(seconds),str(mixdir/'game.flac')],check=True)
    listing=mixdir/'ambient-list.txt'
    listing.write_text("file 'game.flac'\n",encoding='utf8')
    voice=VOICE/'voice.wav'
    dub=mixdir/'music-and-effects.flac'
    target=mixdir/'mix.m4a'
    gain=integrated_gain(voice)
    mix_prepared_audio(voice,bed,listing,timing['bodyFrames'],target,bed=dub,voice_gain_db=gain)
    assert sf.info(dub).frames==(timing['bodyFrames']+720)*800
    scores=_alignment(target,voice,timing)
    save(mixdir/'mix.json',dict(sha256=sha(target),music=str(music),voiceGain=gain,
                                musicLength=seconds,alignment=scores,bedSha256=sha(dub)))
    assert all(s['passed'] for s in scores),scores

if __name__=='__main__':
    mix()
