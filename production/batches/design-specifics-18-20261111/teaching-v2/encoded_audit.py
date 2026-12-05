"""Collect exact-master evidence without upgrading it to human approval."""
import argparse
import difflib
import json
import math
import re
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont
from config import FPS, ROOT, load, paths, save, sha
from sequence import shared
from render_episode import assert_input_hashes

def normalize(text): return re.sub(r'[^가-힣a-z0-9]','',text.lower())

def validate_receipt_plan(receipt, plan, plan_digest):
    assert receipt['renderPlanSha256'] == plan_digest, 'Current plan is not the encoded plan.'
    rows = plan['segments']
    assert rows[0]['kind'] == 'brand' and rows[0]['frames'] == 120
    assert rows[-1]['kind'] == 'member' and rows[-1]['frames'] == 600
    assert all(r['kind'] not in ('brand', 'member') for r in rows[1:-1])
    assert all(isinstance(r['frames'], int) and r['frames'] > 0 for r in rows)
    body = sum(r['frames'] for r in rows[1:-1])
    actual = sum(r['frames'] for r in rows if r['kind'] == 'game')
    assert (body, actual) == (receipt['bodyFrames'], receipt['gameFrames'])
    assert actual == round(body * .6), 'Actual gameplay/explanation contract changed.'
    assert receipt['bodyAlignment']['passed'] and receipt['bodyAlignment']['bodyFrames'] == body
    return body + 720


def validate_encoded_clock(video_data, audio_data, total_frames):
    """Check native packet clocks; a successful decode alone cannot prove continuity."""
    duration = total_frames / FPS
    videos = [s for s in video_data['streams'] if s['codec_type'] == 'video']
    audios = [s for s in audio_data['streams'] if s['codec_type'] == 'audio']
    assert len(videos) == len(audios) == 1
    v, a = videos[0], audios[0]
    assert (v['width'], v['height'], v['avg_frame_rate'], int(v['nb_frames'])) == (1920, 1080, '60/1', total_frames)
    assert abs(float(v['start_time'])) < .0001
    assert abs(float(v['duration']) - duration) < .0001
    packets = video_data['packets']
    assert len(packets) == total_frames, 'Missing/duplicated encoded video packets.'
    for index, packet in enumerate(packets):
        pts, dts, length = (float(packet[k]) for k in ('pts_time', 'dts_time', 'duration_time'))
        assert all(math.isfinite(n) for n in (pts, dts, length))
        assert abs(pts - index/FPS) < .0001, ('Video PTS gap or duplicate', index, pts)
        assert abs(dts - pts) < .0001, ('Unexpected reordered frame in no-B-frame master', index)
        assert abs(length - 1/FPS) < .0001, ('Nonuniform video packet duration', index)
    video_end = float(packets[-1]['pts_time']) + float(packets[-1]['duration_time'])
    assert abs(video_end - duration) < .0001
    assert a['codec_name'] == 'aac' and int(a['sample_rate']) == 48000 and a['channels'] == 2
    # AAC may retain one 1024-sample priming/padding frame; this is codec delay,
    # never permission for an edit-sized audio truncation or a silent tail.
    audio_tolerance = 1024 / 48000 + .001
    assert abs(float(a['start_time'])) < .001
    assert abs(float(a['duration']) - duration) <= audio_tolerance
    audio_packets = audio_data['packets']; assert audio_packets
    previous_end = None
    for index, packet in enumerate(audio_packets):
        pts, length = float(packet['pts_time']), float(packet['duration_time'])
        assert math.isfinite(pts) and math.isfinite(length) and length > 0
        if index == 0:
            assert -audio_tolerance <= pts <= .001, ('Unexpected audio lead-in', pts)
        elif previous_end is not None:
            assert abs(pts - previous_end) <= 2/48000 + .000002, ('Audio packet discontinuity', index)
        previous_end = pts + length
    assert abs(previous_end - duration) <= audio_tolerance, 'Audio does not reach the picture endpoint.'
    return {'passed': True, 'videoPackets': total_frames, 'audioPackets': len(audio_packets),
            'videoStartSeconds': 0, 'videoEndSeconds': video_end,
            'audioStreamDurationSeconds': float(a['duration']), 'audioPacketEndSeconds': previous_end,
            'expectedDurationSeconds': duration, 'audioCodecToleranceSeconds': audio_tolerance,
            'videoPts': 'continuous-60fps-no-duplicates', 'audioPts': 'continuous-with-AAC-priming'}


def media_clock(path, total_frames):
    reports = []
    for selector in ('v:0', 'a:0'):
        command = ['ffprobe', '-v', 'error', '-threads', '2', '-select_streams', selector,
                   '-show_streams', '-show_packets', '-show_entries',
                   'stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,start_time,duration,sample_rate,channels:packet=pts_time,dts_time,duration_time',
                   '-of', 'json', str(path)]
        reports.append(json.loads(subprocess.check_output(command, text=True,
                         creationflags=subprocess.CREATE_NO_WINDOW)))
    return validate_encoded_clock(*reports, total_frames)


def audit(episode):
    source,work,out=paths(episode)
    receipt=load(out/'delivery.json');plan_path=work/'render-plan.json';plan=load(plan_path)
    plan_digest=sha(plan_path)
    assert receipt['stage']=='encoded-sample-review-pending'
    assert receipt['narrationSha256']==sha(source/'narration.json')
    assert receipt['teachingPlanSha256']==sha(source/'teaching-plan.json')
    total_frames=validate_receipt_plan(receipt,plan,plan_digest)
    assert_input_hashes(receipt['renderInputs'])
    files={PathLike(entry['path']):entry for entry in receipt['files']}
    master=out/f'{episode}.captioned.mp4';clean=out/f'{episode}.clean.mp4'
    for path in (clean,master):
        assert sha(path)==files[path.name]['sha256']
        assert files[path.name]['fullDecode']=='passed'
    qa=work/'qa';qa.mkdir(exist_ok=True)
    audio_hashes=[]; clocks={}
    for path in (clean,master):
        clocks[path.name]={'sha256':files[path.name]['sha256'],**media_clock(path,total_frames)}
        value=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(path),
            '-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True,
            creationflags=subprocess.CREATE_NO_WINDOW).strip()
        audio_hashes.append(value)
    assert audio_hashes[0]==audio_hashes[1]
    levels=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-threads','2','-filter_threads','2','-i',str(master),
        '-vn','-af','volumedetect','-threads','2','-f','null','NUL'],capture_output=True,text=True,check=True,
        creationflags=subprocess.CREATE_NO_WINDOW)
    volume=dict(re.findall(r'(mean|max)_volume: (-?[\d.]+) dB',levels.stderr))
    assert -2.5<float(volume['max'])<0,volume
    caption_data=load(work/'captions/captions.json')
    samples=[]
    for i,cue in enumerate(caption_data['cues']):
        samples.append(((cue['start']+cue['end'])/2,f'caption {i+1}'))
    at=0
    for index,row in enumerate(plan['segments']):
        duration=row['frames']/FPS
        for t,label in [(min(.15,duration/2),'in'),(duration/2,'middle'),(max(0,duration-.15),'out')]:
            samples.append((at+t,f'{index+1} {row["scene"]} {label}'))
        at+=duration
    samples.sort()
    pages=[];font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',17)
    for page_index in range((len(samples)+23)//24):
        group=samples[page_index*24:(page_index+1)*24]
        board=Image.new('RGB',(1500,235*((len(group)+3)//4)),'#101713');draw=ImageDraw.Draw(board)
        for j,(t,label) in enumerate(group):
            still=qa/f'sample-{page_index*24+j:04}.jpg'
            shared.ff('-threads',2,'-filter_threads',2,'-ss',t,'-i',master,'-frames:v',1,'-q:v',3,'-threads',1,still)
            with Image.open(still) as native: thumb=native.convert('RGB').resize((375,211),Image.Resampling.LANCZOS)
            x=j%4*375;y=j//4*235;board.paste(thumb,(x,y))
            draw.text((x+5,y+212),f'{t:.2f}s {label}',fill='white',font=font)
        target=qa/f'captions-and-cuts-{page_index:02}.jpg';board.save(target,quality=93);pages.append(str(target))
    asr_file=qa/'final-mix-asr.json'
    audio=qa/'final-mix-body.wav'
    expected=' '.join(' '.join(s['lines']) for s in load(source/'narration.json')['scenes'])
    if not asr_file.exists() or load(asr_file).get('masterSha256')!=sha(master):
        shared.ff('-threads',2,'-filter_threads',2,'-ss',2,'-i',master,'-t',receipt['bodyFrames']/FPS,
                  '-vn','-ac',1,'-ar',16000,'-c:a','pcm_s16le','-threads',2,audio)
        sys.path.insert(0,str(ROOT/'production/batches/animation-18-20261031/contrast-v5/review-notes-20261110'))
        from read_observations import initialize
        recognize=initialize()
        result=recognize(str(audio),generate_kwargs={'language':'korean','task':'transcribe'},return_timestamps='word',batch_size=1)
        save(asr_file,{'masterSha256':sha(master),'renderPlanSha256':plan_digest,'text':result['text'],'expectedText':expected,
            'characterSimilarity':difflib.SequenceMatcher(None,normalize(expected),normalize(result['text']),autojunk=False).ratio(),
            'words':result.get('chunks',[]),'reviewed':False,'humanListened':False})
    else:
        cached=load(asr_file)
        assert cached['expectedText']==expected, 'Same-file ASR cache has a different narration target.'
        assert cached.get('renderPlanSha256') in (None,plan_digest), 'ASR cache references a different edit.'
        if cached.get('renderPlanSha256') is None:
            # Exact encoded audio is unchanged; bind its existing ASR without rerunning a model.
            cached['renderPlanSha256']=plan_digest
            save(asr_file,cached)
    assert sha(plan_path)==plan_digest, 'Plan changed while final evidence was collected.'
    assert_input_hashes(receipt['renderInputs'])
    for path in (clean,master):
        assert sha(path)==files[path.name]['sha256'], 'Master changed during evidence collection.'
    assert abs(at-total_frames/FPS)<.0001
    save(qa/'evidence.json',{'episode':episode,'masterSha256':sha(master),'renderPlanSha256':plan_digest,
        'stage':'evidence-collected-review-pending','mediaClocks':clocks,'ptsAndEndpointsPassed':True,
        'captionAndCutSamples':len(samples),'contactSheets':pages,'finalMixAsr':str(asr_file),
        'aacHashIdentical':True,'meanDbfs':float(volume['mean']),'peakDbfs':float(volume['max']),
        'visualReviewed':False,'finalMixAsrReviewed':False,'humanReviewed':False,'durationSeconds':at})
    print(episode,'encoded evidence collected; actual visual and ASR review remain',flush=True)

def PathLike(value):
    from pathlib import Path
    return Path(value).name

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('episode');audit(parser.parse_args().episode)
