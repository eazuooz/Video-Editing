"""Package the four outputs, cover, titles and descriptions for local review, and write the delivery record.
usage: package.py <ep>"""
import shutil, sys, datetime
from common import *
from PIL import Image, ImageDraw
import numpy as np
from compose import timeline, source_file, game_views, font, center, col, tw, W, H, CW, FPS
from voice import spoken
def channel_footer(): return (R / 'shared/publishing/youtube-channel-description.ko.txt').read_text(encoding='utf-8').split('📚 수업 노트')[0].strip().replace('\r\n', '\n')
FOOT_EN = """🎮 Build games with real programming skills.

YamYamCoding is a Korean game-programming channel covering DirectX, Unity, Unreal Engine and computer graphics.

Programming coaching
https://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328

Discord
https://discord.gg/wZuqe7fqkR

YouTube channel membership
https://www.youtube.com/channel/UCOgtkPoyC0VXhCs7Xk3jvjQ/join"""
def cover(ep, pl, out):   # coverOver: another picture of the same game, for example from a second trailer (src, crop, chip)
    sh = pl['shots'][pl.get('coverShot') or next(l['shot'] for l in pl['lines'] if pl['shots'][l['shot']]['type'] == 'game')]; sh = {**sh, **pl.get('coverOver', {})}; src, ev = source_file(sh['src']); t = pl.get('coverAt', sh['in'] + 1.5)
    views, split_y = game_views({k: v for k, v in sh.items() if k != 'inset'}); im = Image.new('RGB', (W, H), '#101d32'); d = ImageDraw.Draw(im)
    h1, h2 = pl.get('coverHeadline', pl['headline']); center(d, W / 2, 590, h1, font(70 if tw(d, h1, font(70))[0] <= 1000 else 60), col('white')); center(d, W / 2, 694, h2, font(56 if tw(d, h2, font(56))[0] <= 1000 else 48), col('gold'))
    y0 = 770; d.rectangle((48, y0, 1031, y0 + 64 + views[-1]['y'] + views[-1]['h'] - views[0]['y'] + 16), fill='#14233c')
    center(d, W / 2, y0 + 32, f"{sh.get('gameKo') or pl['gameKo']}  ·  {sh['chip']}", font(34), col('cyan'))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', str(src), *(['-vf', ','.join('eq=' + e for e in ([f"gamma={sh['gamma']}"] if sh.get('gamma') else []) + ([sh['look']] if sh.get('look') else []))] if sh.get('gamma') or sh.get('look') else []), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    frame = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3))
    for v in views:
        c = v['crop']; im.paste(frame.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])).resize((v['w'], v['h']), Image.Resampling.LANCZOS), (48 + v['x'], y0 + 64 + v['y'] - views[0]['y']))
    im.save(out / 'cover.jpg', quality=93); return dict(shot=sh['src'], seconds=t, sha256=sha(out / 'cover.jpg'))
def package(ep):
    check_storage(); pl, cues, runs, total = timeline(ep); w = WORK / f'{ep:03}'; out = OUT / f'{ep:03}'; out.mkdir(parents=True, exist_ok=True); edit = read(w / 'edit.json'); assert edit['frames'] == total
    for f in ('captioned.mp4', 'clean.mp4', 'ko.srt', 'en.srt'): shutil.copyfile(w / f, out / f)
    (out / 'title.ko.txt').write_text(pl['title']['ko'] + '\n', encoding='utf-8'); (out / 'title.en.txt').write_text(pl['title']['en'] + '\n', encoding='utf-8')
    tags = [x for x in pl['title']['ko'].split() if x.startswith('#')]; assert len(tags) == 5 and len(set(tags)) == 5 and len(pl['title']['ko']) <= 100, ('title needs exactly five unique hashtags within 100 chars', tags, len(pl['title']['ko']))
    srcs = []
    for k in dict.fromkeys([s['src'] for s in pl['shots'].values() if s['type'] == 'game'] + [x for x in [pl.get('coverOver', {}).get('src')] if x]): _, ev = source_file(k); srcs.append(ev)
    VOICE = 'VoxCPM2' if pl.get('voice') == 'voxcpm2' else 'Qwen3-TTS'; ref = pl['reference']; trailer = lambda e: e['id'].startswith('steam-')   # store trailers carry no licence; the description says so in plain words
    ref_ko = ref.get('label', '주제 참고 영상') + '\n' + ' · '.join(x for x in (ref['channel'], ref['url']) if x) + ''.join('\n' + u for u in ref.get('more', [])); ref_en = ref.get('labelEn', 'Topic reference') + '\n' + ' · '.join(x for x in (ref.get('channelEn', ref['channel']), ref['url']) if x)
    game_ko = '\n'.join(f"{e['author']} · {e['title']}\n{e['url']}\n{'공식 스토어 예고편의 일부를 소리 없이 발췌했으며 권리는 제작사에 있습니다' if trailer(e) else e['license']}" for e in srcs)
    ko = '\n\n'.join([pl['description']['ko'], channel_footer(), '출처·자료 및 제작 도구\n얌얌코딩 자체 Unity 시연과 도해 · ' + VOICE + ' 내레이션 · FFmpeg 편집', ref_ko,
                      '게임 화면 출처\n' + game_ko + '\n' + pl['description']['useKo'], '기술 자료\n' + '\n'.join(pl['description']['tech']), '배경음악　일부 발췌, 음량 조절, 발화 중 감쇠 및 시작과 끝 페이드\nNimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'])
    en = '\n\n'.join([pl['description']['en'], FOOT_EN, 'Sources, assets and production tools\nOur own Unity demonstration and diagrams · ' + VOICE + ' narration · FFmpeg editing', ref_en,
                      'Gameplay footage\n' + '\n'.join(f"{e['author']} · {e['title']}\n{e['url']}\n{'Short silent excerpts of the official store trailer; all rights remain with its makers' if trailer(e) else e['license']}" for e in srcs) + '\n' + pl['description']['useEn'], 'Technical references\n' + '\n'.join(pl['description']['tech']), 'Music (excerpt, level adjusted, ducked under speech, faded)\nNimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'])
    assert len(ko) <= 5000 and len(en) <= 5000; (out / 'description.ko.txt').write_text(ko + '\n', encoding='utf-8'); (out / 'description.en.txt').write_text(en + '\n', encoding='utf-8')
    cv = cover(ep, pl, out)
    (out / 'player.html').write_text(f"""<!doctype html><meta charset="utf-8"><title>{ep:03} · {pl['headline'][0]}</title><body style="margin:0;background:#0b1220;color:#e8eef8;font-family:'Malgun Gothic',sans-serif;display:flex;gap:24px;justify-content:center;padding:24px">
<video src="captioned.mp4" controls style="height:92vh;background:#000"></video><div style="max-width:420px"><h2>{ep:03} · {pl['headline'][0]} {pl['headline'][1]}</h2><p>{pl['title']['ko']}</p><p><a style="color:#79e3ce" href="clean.mp4">클린본</a> · <a style="color:#79e3ce" href="ko.srt">KO 자막</a> · <a style="color:#79e3ce" href="en.srt">EN 자막</a> · <a style="color:#79e3ce" href="cover.jpg">표지</a></p></div></body>\n""", encoding='utf-8')
    mixrec = read(AUD / f'{ep:03}' / 'mix.json'); files = {f.name: dict(sha256=sha(f), bytes=f.stat().st_size) for f in sorted(out.iterdir())}
    rec = dict(n=ep, code=pl['code'], producedBy='Claude', packagedAt=datetime.datetime.now().astimezone().isoformat(timespec='seconds'), title=pl['title'], headline=pl['headline'], game=pl['game'], question=pl['question'], payoff=pl['payoff'],
               seconds=round(total / FPS, 3), frames=total, cues=len(cues), takes=len(read(AUD / f'{ep:03}' / 'takes.json')), shots=edit['shots'], gameShare=edit['gameShare'], demoShots=sum(1 for s in edit['shots'] if s['type'] == 'demo'), gameShots=sum(1 for s in edit['shots'] if s['type'] == 'game'),
               audio=dict(lufs=mixrec['finalLufs'], peakDbfs=mixrec['finalPeakDbfs'], cueLevelRangeDb=mixrec['cueLevelRangeDb'], adjacentMaxStepDb=mixrec['adjacentMaxStepDb']), sources=[dict(id=e['id'], url=e['url'], author=e['author'], license=e['license'], sha256=e['sha256']) for e in srcs],
               planSha=sha(P / 'plans' / f'{ep:03}.json'), cover=cv, output=str(out), files=files, uploaded=False, userApproved=False, humanListening='pending')
    store(P / 'records' / f'{ep:03}.json', rec); print('packaged', out, rec['seconds'], 's')
if __name__ == '__main__': package(int(sys.argv[1]))
