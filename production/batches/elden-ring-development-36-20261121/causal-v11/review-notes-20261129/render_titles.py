"""Rebuild only changed picture cuts, preserving the current approved audio packets."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import sys

import av
import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import render_reference as reference
from prepare_reference_edit import read, save, sha, pin


class FaceCardLabels(reference.BeatPainter):
    def base(self, label):
        from PIL import ImageDraw
        image = super().base(label)
        draw = ImageDraw.Draw(image)
        for x, text in [(214, '색'), (492, '상처 위치'), (770, '법선')]:
            draw.text((x, 1250), text, font=self.painter.label.font_variant(size=30),
                      anchor='mm', fill='#f5f5f5')
        return image


def audio_identity(path):
    digest = hashlib.sha256()
    stamps = []
    with av.open(str(path)) as container:
        stream = container.streams.audio[0]
        extra = (stream.codec_context.extradata or b'').hex()
        for packet in container.demux(stream):
            if not packet.size:
                continue
            digest.update(bytes(packet))
            stamps.append([packet.pts, packet.dts, packet.duration, packet.size])
        return dict(payloadSha256=digest.hexdigest(), packets=len(stamps),
                    timelineSha256=hashlib.sha256(json.dumps(stamps).encode()).hexdigest(),
                    extradata=extra, timeBase=str(stream.time_base),
                    sampleRate=stream.rate, channels=stream.channels)


def run(number, capture_path=None, execute=False):
    assert number in ('15', '18', '28')
    changes = read(HERE / 'plan.json')
    baseline = Path(changes['baselineManifest']['path'])
    assert sha(baseline) == changes['baselineManifest']['sha256']
    entry = next(e for e in read(baseline)['episodes'] if e['id'] == number)
    prior = Path(entry['sourceRenderFolder'])
    old_path = prior / 'render-proof.json'
    old = read(old_path)
    edit_path = baseline.parent / entry['files']['edit']['path']
    assert sha(edit_path) == entry['files']['edit']['sha256']
    plan = read(edit_path)
    inputs = [Path(__file__), HERE / 'plan.json', old_path, edit_path,
              Path(reference.legacy.__file__), reference.film.FORMAT, Path(reference.film.__file__)]
    native = {}
    if number == '03':
        assert capture_path is not None
        cap = read(capture_path)
        assert cap['finalTimedCapture']
        native = {r['id']: r for r in cap['captures']}
        assert set(native) == {'03-1', '03-3'}
        for row in native.values():
            assert sha(Path(row['video'])) == row['videoSha256']
        inputs.append(capture_path)
    for row in old['cuts']:
        assert sha(Path(row['path'])) == row['sha256']
    for flavor in ('clean', 'captioned'):
        assert sha(prior / old[flavor]['path']) == old[flavor]['sha256']
    identity = {str(p): sha(p) for p in inputs}
    fp = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    out = reference.legacy.WORK / 'review-note-corrections' / number / fp[:12]
    print(json.dumps(dict(episode=number, output=str(out), fingerprint=fp)), flush=True)
    if not execute:
        return out
    if (out / 'render-proof.json').exists():
        complete = read(out / 'render-proof.json')
        for f in ('clean', 'captioned'):
            assert sha(out / complete[f]['path']) == complete[f]['sha256']
        print('Exact completed picture correction preserved.', flush=True)
        return out
    out.mkdir(parents=True, exist_ok=True)
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    with reference.legacy.reservation(out):
        contract = read(reference.film.FORMAT)
        if number in ('15', '18', '28'):
            contract['titles'][number]['titleLines'] = changes['changes'][number]['openingTitleLines']
        painter = reference.film.compositor(contract, number)
        if number in ('15', '18', '28'):
            assert all(painter.title.getlength(t) <= 940 for t in contract['titles'][number]['titleLines'])
        rows = []
        for i, prior_row in enumerate(old['cuts']):
            change = number == '03' and prior_row['nativeUnity'] or number in ('15', '18', '28') and i == 0
            if not change:
                rows.append(deepcopy(prior_row))
                continue
            beat = plan['cuts'][i]
            if number == '03':
                capture = native[beat['nativeId']]
                assert capture['decodedFrames'] == beat['frames']
                source, offset = Path(capture['video']), 0
            else:
                source, offset = Path(prior_row['source']), prior_row['sourceStart']
            p = reference.BeatPainter(painter, None if i == 0 else plan['compactBodyTitle'])
            if number == '03' and beat.get('nativeId') == '03-3':
                p = FaceCardLabels(painter, plan['compactBodyTitle'])
            row = reference.legacy.compose_cut(p, i, beat['frames'], source, offset,
                                              prior_row['phases'], out, prior_row['nativeUnity'])
            row['storyBeat'] = beat
            rows.append(row)
            print(f'{number}: changed picture cut {i} completed', flush=True)
        frames = old['clean']['frames']
        assert sum(r['frames'] for r in rows) == frames
        listing = out / 'visual.ffconcat'
        listing.write_text(''.join(f"file '{Path(r['path']).as_posix()}'\n" for r in rows), 'utf8')
        clean = out / 'clean.mp4'
        reference.edit.ffmpeg('-f', 'concat', '-safe', 0, '-i', listing,
            '-i', prior / old['clean']['path'], '-map', '0:v:0', '-map', '1:a:0',
            '-c', 'copy', '-movflags', '+faststart', clean)
        clean_info = reference.edit.validate(clean, frames)
        captions, cues = reference.film.caption_track(number, painter, plan['paragraphs'], frames, out)
        captioned = out / 'captioned.mp4'
        reference.edit.ffmpeg('-threads', 2, '-i', clean, '-f', 'concat', '-safe', 0, '-i', captions,
            '-filter_complex_threads', 2, '-filter_complex', '[0:v][1:v]overlay=0:1470:eof_action=pass:shortest=1[out]',
            '-map', '[out]', '-map', '0:a:0', '-c:v', 'libx264', '-threads', 4,
            '-preset', 'ultrafast', '-crf', 19, '-c:a', 'copy', '-frames:v', frames,
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', captioned)
        caption_info = reference.edit.validate(captioned, frames)
        shutil.copyfile(prior / 'en.srt', out / 'en.srt')
        for lang in ('ko', 'en'):
            assert sha(out / f'{lang}.srt') == sha(prior / f'{lang}.srt')
        audio = audio_identity(prior / old['clean']['path'])
        assert audio_identity(clean) == audio_identity(captioned) == audio
        reuse = dict(priorRender=pin(old_path), priorClean=pin(prior / old['clean']['path']),
                     clean=pin(clean), captioned=pin(captioned), identicalAudioPacketsAndTimeline=audio,
                     newAsrPerformed=False, scope='Retain prior source/mix/level evidence for identical encoded audio and timing.')
        save(out / 'audio-reuse-proof.json', reuse)
        proof = deepcopy(old)
        proof.pop('audioRepair', None)
        proof.update(version='v11-user-picture-correction-20261129', fingerprint=fp,
            sourceInputs=identity, clean=clean_info, captioned=caption_info, cuts=rows,
            captionPixelReview=reference.film.caption_pixels(captioned, cues, out),
            audioReuse=pin(out / 'audio-reuse-proof.json'), finalMixAsr='prior evidence: identical packets and timestamps',
            movingVisualReview='pending changed picture review', actualHumanListening=False,
            finalEpisodeComplete=False)
        save(out / 'render-proof.json', proof)
        print(f'Picture correction rendered: {out}', flush=True)
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--episode', choices=['15', '18', '28'], required=True)
    p.add_argument('--capture', type=Path)
    p.add_argument('--execute', action='store_true')
    args = p.parse_args()
    run(args.episode, args.capture, args.execute)
