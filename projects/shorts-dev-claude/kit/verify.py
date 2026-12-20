"""Checks on the encoded outputs of one episode: stream/frame/PTS integrity, full decode, loudness,
final-mix read-back per take, cue-by-cue contact sheets (1080 and 375 px wide) and the review ledger.
usage: verify.py <ep>"""
import re, sys, datetime
from difflib import SequenceMatcher
from common import *
import numpy as np
from PIL import Image
from compose import timeline, HEAD, FPS
from voice import takes_of, take_text, norm
def probe(f):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_name,codec_type,width,height,r_frame_rate,nb_read_frames,pix_fmt,sample_rate,channels:format=duration', '-of', 'json', str(f)]))
def verify(ep):
    check_storage(); pl, cues, runs, total = timeline(ep); out = OUT / f'{ep:03}'; q = REV / f'{ep:03}'; q.mkdir(parents=True, exist_ok=True); rec = read(P / 'records' / f'{ep:03}.json'); checks = []
    def add(cid, status, method, evidence, limits=''): checks.append(dict(checkId=cid, status=status, method=method, evidence=evidence, limitations=limits))
    # 1 streams + full decode
    info = {}
    for name in ('captioned.mp4', 'clean.mp4'):
        f = out / name; assert sha(f) == rec['files'][name]['sha256']; p = probe(f); v = next(s for s in p['streams'] if s['codec_type'] == 'video'); a = next(s for s in p['streams'] if s['codec_type'] == 'audio')
        ok = (v['codec_name'], v['width'], v['height'], v['r_frame_rate'], int(v['nb_read_frames'])) == ('h264', 1080, 1920, '60/1', total) and a['codec_name'] == 'aac'
        err = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-f', 'null', '-'], capture_output=True).stderr.decode('utf8', 'replace').strip()
        info[name] = dict(frames=int(v['nb_read_frames']), duration=float(p['format']['duration']), video=v['codec_name'], pix=v['pix_fmt'], audio=a['codec_name'], decodeErrors=err[:300]); assert ok and not err, (name, v, err[:200])
    add('decode-pts-audio-integrity', 'pass', f'ffprobe counted {total} frames at 60/1, 1080x1920 h264 + aac in both files; full ffmpeg decode without errors', info)
    # 2 loudness
    s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(out / 'captioned.mp4'), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True).stderr.decode('utf8', 'replace'); tail = s[s.rindex('Summary'):]
    I = float(tail.split('I:')[1].split('LUFS')[0]); pk = float(tail.split('Peak:')[1].split('dBFS')[0]); lra = float(tail.split('LRA:')[1].split('LU')[0]); mixrec = read(AUD / f'{ep:03}' / 'mix.json')
    add('loudness-and-level-continuity', 'pass' if abs(I + 16) <= 1.0 and pk <= -1.0 and mixrec['adjacentMaxStepDb'] <= 3.5 else 'issue', 'ebur128 on the encoded AAC; per-cue speech-frame medians measured on the final mix',
        dict(lufs=I, truePeakDbfs=pk, lra=lra, cueLevelRangeDb=mixrec['cueLevelRangeDb'], adjacentMaxStepDb=mixrec['adjacentMaxStepDb']), 'meters only; human listening pending')
    # 3 final-mix read-back per sentence
    import torch
    from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
    mid = 'openai/whisper-large-v3-turbo'; model = AutoModelForSpeechSeq2Seq.from_pretrained(mid, dtype=torch.float16, low_cpu_mem_usage=True).to('cuda:0'); proc = AutoProcessor.from_pretrained(mid)
    asr = pipeline('automatic-speech-recognition', model=model, tokenizer=proc.tokenizer, feature_extractor=proc.feature_extractor, device='cuda:0')
    wav = q / 'final-16k.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'captioned.mp4'), '-vn', '-ac', '1', '-ar', '16000', str(wav)], check=True)
    import soundfile as sf
    x, sr = sf.read(wav, dtype='float32'); byid = {c['id']: c for c in cues}; rows = []
    for i, tk in enumerate(takes_of(pl), 1):
        a = max(0, byid[tk[0]['id']]['a'] / FPS - 0.12); b = min(len(x) / sr, byid[tk[-1]['id']]['b'] / FPS + 0.12); seg = x[int(a * sr):int(b * sr)]
        heard = asr(dict(raw=seg, sampling_rate=sr), generate_kwargs={'language': 'korean', 'task': 'transcribe'})['text'].strip(); expect = take_text(pl, tk)
        rows.append(dict(take=i, start=round(a, 2), end=round(b, 2), similarity=round(SequenceMatcher(None, norm(expect), norm(heard), autojunk=False).ratio(), 3), expect=expect, heard=heard))
    wav.unlink(); low = [r for r in rows if r['similarity'] < 0.8]; store(q / 'final-mix-asr.json', dict(model=mid, takes=rows, mean=round(float(np.mean([r['similarity'] for r in rows])), 4)))
    add('final-mix-asr', 'pass' if not low else 'issue', 'whisper-large-v3-turbo on each sentence window of the encoded mix (complete context, no chunk stitching) against the script', dict(mean=round(float(np.mean([r['similarity'] for r in rows])), 4), minimum=min(r['similarity'] for r in rows), low=[r['take'] for r in low], file=str(q / 'final-mix-asr.json')), 'number and loan-word spellings differ in ASR; pronunciation needs human listening')
    # 4 contact sheets: the middle frame of every cue, plus a 375 px wide mobile strip
    mids = [(c['a'] + c['b']) // 2 for c in cues]; sel = '+'.join(f'eq(n\\,{m})' for m in mids); tmp = q / 'cue-%03d.jpg'
    for old in q.glob('cue-*.jpg'): old.unlink()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'captioned.mp4'), '-vf', f"select='{sel}',scale=540:960", '-fps_mode', 'vfr', '-q:v', '3', str(tmp)], check=True)
    files = sorted(q.glob('cue-*.jpg')); assert len(files) == len(cues), (len(files), len(cues)); sheets = []
    for k in range(0, len(files), 12):
        part = files[k:k + 12]; sheet = Image.new('RGB', (540 * 6, 960 * 2), (20, 20, 20))
        for j, f in enumerate(part): sheet.paste(Image.open(f), ((j % 6) * 540, (j // 6) * 960))
        name = q / f'sheet-{k // 12 + 1:02}.jpg'; sheet.save(name, quality=84); sheets.append(name.name)
    strip = Image.new('RGB', (375 * 4, 667), (0, 0, 0))
    for j, idx in enumerate(np.linspace(0, len(files) - 1, 4).astype(int)): strip.paste(Image.open(files[idx]).resize((375, 667), Image.Resampling.LANCZOS), (j * 375, 0))
    strip.save(q / 'mobile-375.jpg', quality=88)
    for f in files: f.unlink()
    add('caption-cut-overlay-sheets', 'pending-review', f'middle frame of all {len(cues)} cues on contact sheets and four frames at 375 px width', dict(sheets=sheets, mobile='mobile-375.jpg'), 'sheets must be looked at; sampled frames are not continuous playback')
    store(q / 'checks.json', dict(ep=ep, at=datetime.datetime.now().astimezone().isoformat(timespec='seconds'), captionedSha=rec['files']['captioned.mp4']['sha256'], cleanSha=rec['files']['clean.mp4']['sha256'], checks=checks, humanListening='pending', userApproved=False))
    print('verify', ep, [(c['checkId'], c['status']) for c in checks]); print('asr mean', read(q / 'final-mix-asr.json')['mean'], 'low', [r['take'] for r in low])
if __name__ == '__main__': verify(int(sys.argv[1]))
