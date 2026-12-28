"""Render a reviewed, speech-aligned edit; never overwrite a previous revision."""
import argparse
from pathlib import Path
import os
import shutil
import subprocess
from config import BASE, FPS, HERE, ROOT, load, paths, save, sha
from sequence import VENC, shared, game, diagram, validate, verify_media

def validate_body_alignment(plan, narration, timing_proof, captions):
    """Pure metadata gate: a shorter edit must never trim narration into the outro."""
    rows = plan['segments']
    assert rows[0]['kind'] == 'brand' and rows[0]['frames'] == 120
    assert rows[-1]['kind'] == 'member' and rows[-1]['frames'] == 600
    body_rows = rows[1:-1]
    assert all(r['kind'] not in ('brand', 'member') for r in body_rows)
    body = sum(r['frames'] for r in body_rows)
    assert body == round(timing_proof['duration'] * FPS), 'Body must match the complete PCM clock.'
    ids = [str(s['id']) for s in narration['scenes']]
    assert set(timing_proof['scenes']) == set(ids)
    ranges, order, at = {}, [], 120
    for row in body_rows:
        sid = str(row['scene'])
        assert sid in ids and isinstance(row['frames'], int) and row['frames'] > 0
        if not order or order[-1] != sid:
            assert sid not in ranges, 'A scene cannot reappear after the next narration scene.'
            order.append(sid)
            ranges[sid] = [at, at]
        at += row['frames']
        ranges[sid][1] = at
    assert order == ids, 'Timeline scenes must follow the locked narration order.'
    tolerance = 1 / FPS + .001
    for index, sid in enumerate(ids):
        speech = timing_proof['scenes'][sid]
        expected_start = 2 + speech['start']
        expected_end = 2 + (timing_proof['scenes'][ids[index+1]]['start']
                            if index+1 < len(ids) else timing_proof['duration'])
        assert abs(ranges[sid][0]/FPS - expected_start) <= tolerance, (sid, 'scene start drift')
        assert abs(ranges[sid][1]/FPS - expected_end) <= tolerance, (sid, 'scene end drift')
        assert 2 + speech['end'] <= ranges[sid][1]/FPS + tolerance, (sid, 'speech enters next scene')
    cues = captions['cues']
    assert cues and {str(c['scene']) for c in cues} == set(ids)
    last = 2.0
    for cue in cues:
        sid = str(cue['scene']); start, end = float(cue['start']), float(cue['end'])
        speech = timing_proof['scenes'][sid]
        assert start >= last - .001 and end > start, ('caption overlap', cue)
        # captions.json uses centisecond rounding (<=5ms), not the separate
        # ceil-to-visible-frame bounds stored in caption-layout.json.
        assert start >= 2 + speech['start'] - .011, ('caption precedes its PCM', sid)
        assert end <= 2 + speech['end'] + .011, ('caption outlives its PCM', sid)
        assert end <= 2 + body/FPS + tolerance, 'Captions enter membership outro.'
        last = end
    return {'passed': True, 'bodyFrames': body, 'voiceDurationSeconds': timing_proof['duration'],
            'bodyEndSeconds': 2 + body/FPS, 'lastCaptionEndSeconds': last,
            'sceneFrameRanges': ranges, 'roundingToleranceSeconds': tolerance}


def reviewed_media_inputs(plan, registry, media_cache=None):
    """Pin only media used by this plan; expected hashes must precede rendering."""
    media_cache = {} if media_cache is None else media_cache
    unique = {}
    def add(path, expected, role):
        path = verify_media(path, expected, media_cache)
        key = str(path).casefold()
        if key in unique:
            assert unique[key]['sha256'] == expected, ('Conflicting plan media hash', path)
            unique[key]['roles'].append(role)
        else:
            unique[key] = {'path': str(path), 'sha256': expected, 'roles': [role]}
    add(plan['branding']['path'], plan['branding']['sha256'], 'branding')
    for index, row in enumerate(plan['segments']):
        if row['kind'] == 'game':
            item = registry[row['source']]
            add(item['file'], item['sha256'], f'game:{index}:{row["source"]}')
        elif row['kind'] in ('diagram', 'unity'):
            for step_index, step in enumerate(row['diagramSequence']):
                add(ROOT / step['asset'], step.get('assetSha256'), f'diagram:{index}:{step_index}')
        elif row['kind'] == 'plate':
            add(row['reviewedPlate'], row.get('plateSha256'), f'plate:{index}')
    return {f'media_{i:03}': value for i, value in enumerate(unique.values())}


def checked_inputs(source, work, plan, media_cache=None):
    from timing_integrity import validate_voice_timing
    from unity_review import validate_unity_usage
    unity_inputs = validate_unity_usage(source, plan)
    manifest = load(work/'tts-manifest.json')
    voice_dir = work/'voice'; stem = manifest['tts']['filenameStem']
    voice = voice_dir/(stem+'.wav'); timing = voice_dir/(stem+'.timing.json')
    tracked = {'voice': voice, 'voiceTiming': timing, 'ttsManifest': work/'tts-manifest.json',
               'sourceReview': source/'source-review.json',
               'captionData': work/'captions/captions.json',
               'captionAlignment': work/'captions/caption-alignment.json',
               'captionLayout': work/'captions/caption-layout.json'}
    for language in ('ko', 'en'):
        for extension in ('ass', 'srt'):
            tracked[f'{language}_{extension}'] = work/f'captions/captions.{language}.{extension}'
    hashes = {key: {'path': str(path), 'sha256': sha(path)} for key, path in tracked.items()}
    hashes.update(unity_inputs)
    assert hashes['voice']['sha256'] == plan['voiceSha256']
    assert hashes['ko_ass']['sha256'] == plan['captionAssSha256']
    narration = load(source/'narration.json')
    registry = load(source/'source-review.json')
    hashes.update(reviewed_media_inputs(plan, registry, media_cache))
    for key in {row['source'] for row in plan['segments'] if row['kind'] == 'game'}:
        item = registry[key]
        assert not item.get('sourceRecovery', {}).get('sourceWindowReviewPending'), (key, 'Recovered source needs a current-media window review.')
        audio_review = item.get('nativeAudioReview', {})
        assert audio_review.get('sourceSha256') == item['sha256'], (key, 'Review native sound from the current source.')
        if item.get('useNativeAudio', True):
            assert audio_review.get('status') == 'retain-synchronized-game-sound', key
        else:
            assert audio_review.get('status') in ('source-has-no-audio', 'specific-audio-exclusion'), key
            assert audio_review.get('reason'), (key, 'Do not blanket-mute gameplay in this revision.')
    proof = validate_voice_timing(load(timing), narration, voice, voice_dir/'chunks')
    aligned = load(tracked['captionAlignment'])['paragraphs']
    assert len(aligned) == len(proof['scenes'])
    assert {str(p['scene']) for p in aligned} == set(proof['scenes'])
    for paragraph in aligned:
        current = proof['scenes'][str(paragraph['scene'])]
        assert paragraph['audioSha256'] == current['chunkSha256'], 'Captions belong to an earlier voice take.'
        assert abs(paragraph['originSeconds'] - 2 - current['start']) < .001
        assert abs(paragraph['measuredPcmDuration'] - current['duration']) < .001
        assert paragraph['audioHashVerification'] == 'pass'
    assert load(tracked['captionLayout'])['geometryPassed']
    alignment = validate_body_alignment(plan, narration, proof, load(tracked['captionData']))
    return voice, hashes, alignment


def assert_input_hashes(entries):
    for entry in entries.values():
        assert sha(entry['path']) == entry['sha256'], ('Input changed after alignment', entry['path'])


def write_delivery(episode, rows, body, parts, files, mix, captions, output):
    """Revision-local copy of delivery encoding using the bounded VENC settings."""
    listing = parts/'picture.txt'
    listing.write_text(''.join(f"file '{p.as_posix()}'\n" for p in files),encoding='utf-8')
    clean, captioned = output/f'{episode}.clean.mp4', output/f'{episode}.captioned.mp4'
    shared.ff('-threads',2,'-f','concat','-safe',0,'-i',listing,'-threads',2,'-i',mix,
              '-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',clean)
    ass=(captions/'captions.ko.ass').resolve().as_posix().replace(':','\\:')
    shared.ff('-threads',2,'-filter_threads',2,'-filter_complex_threads',2,'-i',clean,
              '-vf',f"ass='{ass}'",*VENC,'-c:a','copy','-movflags','+faststart',captioned)
    proof=[]
    for path in (clean,captioned):
        shared.check_picture(path,body+720)
        shared.ff('-threads',2,'-filter_threads',2,'-i',path,'-threads',2,'-f','null','-')
        proof.append({'path':str(path),'sha256':sha(path),'fullDecode':'passed'})
    for language in ('ko','en'):
        target=output/f'{episode}.{language}.srt'
        shutil.copyfile(captions/f'captions.{language}.srt',target)
        proof.append({'path':str(target),'sha256':sha(target)})
    save(output/'delivery.json',{'episode':episode,'stage':'encoded-sample-review-pending',
         'technicalQa':True,'humanReviewed':False,'platformChanged':False,'bodyFrames':body,
         'gameFrames':sum(r['frames'] for r in rows if r['kind']=='game'),'files':proof})


def audio_mix(rows, sources, body_frames, work, voice, destination, media_cache=None):
    from narration_levels import prepare as balance_narration
    narration_receipt=balance_narration(voice,Path(voice).with_suffix('.timing.json'),work/'narration-balanced.wav')
    balanced_voice=Path(narration_receipt['output'])
    music = ROOT / 'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
    assert music.is_file() and music.with_suffix('.LICENSE.md').is_file()
    games = []
    for index, row in enumerate(rows):
        if row['kind'] in ('brand', 'member'):
            continue
        duration = row['frames'] / FPS
        target = work / f'audio-{index:03}.wav'
        if row['kind'] == 'game' and sources[row['source']].get('useNativeAudio', True):
            verify_media(sources[row['source']]['file'], sources[row['source']]['sha256'], media_cache)
            rate = row.get('rate', 1)
            tempo = {1:'anull',.5:'atempo=0.5',.25:'atempo=0.5,atempo=0.5'}[rate]
            shared.ff('-threads', 2, '-filter_threads', 2, '-ss', row['offset'], '-t', duration*rate,
                '-i', sources[row['source']]['file'], '-map','0:a:0', '-af',
                f'{tempo},loudnorm=I=-23:TP=-4:LRA=10,aresample=48000,apad,atrim=duration={duration}',
                '-ac',2,'-c:a','pcm_s16le','-threads',2,target)
        else:
            shared.ff('-threads',2,'-filter_threads',2,'-f','lavfi','-i','anullsrc=r=48000:cl=stereo',
                      '-t',duration,'-c:a','pcm_s16le','-threads',2,target)
        games.append(target)
    listing = work / 'ambient-list.txt'
    listing.write_text(''.join(f"file '{p.as_posix()}'\n" for p in games),encoding='utf-8')
    mix_prepared_audio(balanced_voice, music, listing, body_frames, destination)
    return narration_receipt


def mix_prepared_audio(balanced_voice, music, listing, body_frames, destination, *, music_pauses=(), bed=None, voice_gain_db=None):
    """Mix sample-aligned retained stems, including the two-second branding."""
    total = body_frames/FPS + 12
    # Music backs out of timestamped listening exercises. Leave the
    # sidechains and the phase of the looping bed untouched.
    dips = ''
    for start, stop in music_pauses:
        if not 0 <= start < stop <= total:
            raise ValueError(f'Invalid music pause: {start}..{stop}')
        dips += f"volume='clip(max({start}-t,t-{stop})/0.45,0,1)':eval=frame,"
    # Canonical sample clocks are required after loudnorm/resampling/delay.
    # Without them, mixed FFmpeg 9 inputs discarded nearly two seconds of the
    # intended narration lead-in despite apparently correct stream endpoints.
    # A pre-balanced voice can use one measured gain across long listening gaps.
    voice_filter = ('loudnorm=I=-16:TP=-2:LRA=8' if voice_gain_db is None
                    else f'volume={voice_gain_db:.3f}dB')
    graph = (f'[0:a]{voice_filter},aresample=48000,pan=stereo|c0=c0|c1=c0,'
       f'adelay=2000:all=1,asetpts=N/SR/TB,apad,atrim=duration={total},asplit=3[voice][music_side][game_side];'
       f'[1:a]loudnorm=I=-31:TP=-9:LRA=9,volume=-1dB,aresample=48000,asetpts=N/SR/TB,atrim=duration={total},'
       f'{dips}afade=t=in:d=0.6,afade=t=out:st={total-2}:d=2[music];'
       '[music][music_side]sidechaincompress=threshold=0.045:ratio=3.2:attack=14:release=250[under];'
       f'[2:a]volume=-5dB,adelay=2000:all=1,asetpts=N/SR/TB,apad,atrim=duration={total}[games];'
       '[games][game_side]sidechaincompress=threshold=0.045:ratio=3.2:attack=15:release=350[game_under];'
       + ('[under]asplit=2[music_out][music_dub];[game_under]asplit=2[game_out][game_dub];'
          '[music_dub][game_dub]amix=inputs=2:normalize=0[bed];[voice][music_out][game_out]'
          if bed is not None else '[voice][under][game_under]') +
       'amix=inputs=3:normalize=0,alimiter=limit=0.79:level=false:latency=true[mix]')
    shared.ff('-threads',2,'-filter_threads',2,'-filter_complex_threads',2,
        '-i',balanced_voice,'-threads',2,'-stream_loop',-1,'-i',music,
        '-threads',2,'-f','concat','-safe',0,'-i',listing,
        '-filter_complex',graph,'-map','[mix]','-t',total,'-c:a','aac','-b:a','256k',
        '-ar',48000,'-ac',2,'-threads',2,destination,
        *(['-map','[bed]','-t',total,'-ar',48000,'-ac',2,'-c:a','flac',bed] if bed is not None else []))

def main(episode):
    source, work, output = paths(episode)
    temporary = work / 'temp'
    subprocess.run(['node', str(ROOT/'scripts/production-storage.cjs'),
                    str(work), str(output), str(temporary)], check=True)
    temporary.mkdir(parents=True, exist_ok=True)
    os.environ.update(TEMP=str(temporary), TMP=str(temporary))
    plan_path = work / 'render-plan.json'
    plan_digest = sha(plan_path)
    plan = load(plan_path)
    assert plan['stage'] == 'speech-and-evidence-timeline-reviewed', 'Review the edit against actual speech before rendering.'
    assert plan['narrationSha256'] == sha(source/'narration.json')
    assert plan['teachingPlanSha256'] == sha(source/'teaching-plan.json')
    sources = load(source/'source-review.json')
    rows = plan['segments']
    assert rows[0]['kind']=='brand' and rows[0]['frames']==120
    assert rows[-1]['kind']=='member' and rows[-1]['frames']==600
    body = sum(r['frames'] for r in rows[1:-1])
    actual = sum(r['frames'] for r in rows if r['kind']=='game')
    assert 0 <= actual <= body and body > 0
    media_cache = {}
    voice, inputs, alignment = checked_inputs(source, work, plan, media_cache)
    validate(rows,sources,media_cache)
    assert shutil.disk_usage(work).free > 8*1024**3, 'Keep at least8GiB free before this episode.'
    parts = work/'assembly';parts.mkdir(exist_ok=True)
    brand = plan['branding']
    verify_media(brand['path'], brand['sha256'], media_cache)
    files=[]
    for index,row in enumerate(rows):
        destination = parts/f'{index:03}-{row["scene"]}-{row["kind"]}.mp4'
        if row['kind']=='game':
            game(row,sources,destination,media_cache)
        elif row['kind'] in ('diagram', 'unity'):
            diagram(row,destination,parts,media_cache)
        elif row['kind']=='plate':
            assert row.get('reviewedPlate') and Path(row['reviewedPlate']).is_file()
            verify_media(row['reviewedPlate'], row.get('plateSha256'), media_cache)
            options = []
            if row.get('classification') == 'observed-game-frame-explanation':
                options = ['-vf', ("drawtext=fontfile='C\\:/Windows/Fonts/malgunbd.ttf':"
                    "text='설명용 정지 화면':fontsize=30:fontcolor=0xf5f4ec:"
                    "box=1:boxborderw=10:boxcolor=0x0a110d@0.92:x=w-tw-50:y=140")]
            shared.ff('-threads',2,'-filter_threads',2,'-loop',1,'-i',row['reviewedPlate'],
                      *options,'-frames:v',row['frames'],*VENC,destination)
            shared.check_picture(destination,row['frames'])
        else:
            verify_media(brand['path'], brand['sha256'], media_cache)
            offset = 0 if row['kind']=='brand' else brand['memberOffset']
            shared.ff('-threads',2,'-filter_threads',2,'-ss',offset,'-i',brand['path'],
                      '-an','-vf','fps=60,setsar=1','-frames:v',row['frames'],*VENC,destination)
            shared.check_picture(destination,row['frames'])
        files.append(destination)
        print(episode,index,row['scene'],row['kind'],'encoded',flush=True)
    mix = parts/'final-mix.m4a'
    assert sha(plan_path) == plan_digest, 'Edit plan changed during rendering.'
    assert_input_hashes(inputs)
    narration_receipt=audio_mix(rows,sources,body,parts,voice,mix,media_cache)
    inputs['balancedNarration']=dict(path=narration_receipt['output'],sha256=narration_receipt['outputSha256'])
    write_delivery(episode,rows,body,parts,files,mix,work/'captions',output)
    assert sha(plan_path) == plan_digest, 'Edit plan changed during final encoding.'
    assert_input_hashes(inputs)
    receipt=load(output/'delivery.json')
    receipt.update(revision='teaching-v2',narrationSha256=plan['narrationSha256'],
        teachingPlanSha256=plan['teachingPlanSha256'],voiceSha256=plan['voiceSha256'],
        renderPlanSha256=plan_digest, renderInputs=inputs, bodyAlignment=alignment,
        status='full-encoded-review-pending',humanReviewed=False,narrationLevelPreparation=narration_receipt)
    save(output/'delivery.json',receipt)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('episode')
    main(parser.parse_args().episode)
