"""Replace only planned visual intervals. No resynthesis or timeline shifts."""
from render import *
import shutil
TOTAL=36077
CLEAN=DEST/'shader-journey.clean.mp4'
SUB=DEST/'shader-journey.captioned.mp4'
def run(cmd):
    sp.run(['ffmpeg','-nostdin','-y','-loglevel','error',*map(str,cmd)],cwd=OUT,check=True)
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
def build():
    DEST.mkdir(exist_ok=True)
    intervals={a:(b,n) for a,b,n in ranges()}
    assert len(intervals)==27
    ledger=[];end=0
    for cut in cuts:
        a=cut['startFrame']
        if a<end:continue
        assert a==end
        if a in intervals:
            end,s=intervals[a];p=OUT/f'{a}-{s}.mp4'
        else:
            end=cut['endFrame'];s=cut['key'];p=Path(cut['file'])
            assert sha(p)==cut['sha256']
        stream=probe(p)[0]
        assert int(stream['nb_frames'])==end-a,(s,end-a,stream['nb_frames'])
        ledger.append(dict(startFrame=a,endFrame=end,key=s,replaced=a in intervals,file=p.as_posix(),sha256=sha(p)))
    assert end==TOTAL
    save(OUT/'plan.json',dict(revision='visual-v3',frames=end,cuts=ledger))
    (OUT/'concat.txt').write_text(''.join("file '"+r['file']+"'\n" for r in ledger),'utf8')
    for ext in ['ko.srt','en.srt','ko.vtt','en.vtt']:
        n='shader-journey.'+ext;shutil.copyfile(OLD/'delivery'/n,DEST/n)
    for n in ['script.html','sources.json','fact-checks.json']:
        shutil.copyfile(OLD/'delivery'/n,DEST/n)
    shutil.copyfile(OLD/'edit/captions.ko.ass',OUT/'captions.ko.ass')
    run(['-f','concat','-safe','0','-i','concat.txt','-i',OLD/'delivery'/CLEAN.name,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',CLEAN])
    stream=probe(CLEAN)[0];print('clean',stream['nb_frames'],stream['duration'],flush=True)
    assert int(stream['nb_frames'])==TOTAL and abs(float(stream['duration'])-TOTAL/60)<.005
    run(['-threads','3','-i',CLEAN,'-filter_threads','2','-vf','ass=filename=captions.ko.ass','-c:v','libx264','-preset','veryfast','-threads','9','-crf','17','-g','120','-bf','0','-pix_fmt','yuv420p','-video_track_timescale','60000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','copy','-movflags','+faststart',SUB])
    print('captioned',probe(SUB)[0]['nb_frames'],flush=True)
if __name__=='__main__':build()
