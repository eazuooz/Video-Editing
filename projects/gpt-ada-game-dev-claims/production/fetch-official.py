"""Download the demonstration videos OpenAI published on its two announcement pages
(user request 2026-12-22). Media files only; the game .zip downloads are not fetched.
Each file is probed and recorded in sources/official-media.json."""
from pathlib import Path
import json, hashlib, subprocess, datetime, sys
R = Path(__file__).resolve().parents[3]; P = R / 'projects/gpt-ada-game-dev-claims'
OUT = P / 'production/local/official'; OUT.mkdir(parents=True, exist_ok=True)
probe = json.loads((P / 'production/local/probe/voyager.json').read_text(encoding='utf8'))
V = 'https://openai.com/ko-KR/index/voyager/'; G = 'https://openai.com/ko-KR/index/next-generation-game-development/'
by_top = {v['top']: v['src'] for v in probe['videos']}
ITEMS = [
 ('voyager-intro', by_top[985], V, 'OpenAI Voyager 소개 영상 (페이지 설명: GPT-Ada가 단 하나의 프롬프트로 한 번의 실행에 만든 영상)'),
 ('critterz-gameplay', by_top[9796], V, 'CRITTERZ 섬 게임플레이 영상 (두 페이지 공통, Vimeo 1256886992)'),
 ('voyager-clip-4226', by_top[4226], V, 'Voyager 페이지 9.5초 클립'),
 ('rally-final', [v['src'] for v in probe['videos'] if v['near'].startswith('최종 렌더링')][0], V, 'Blender 랠리카 장면 최종 렌더링 (Voyager 후보 모델)'),
 ('rally-mesh', [v['src'] for v in probe['videos'] if v['near'].startswith('메시')][0], V, 'Blender 랠리카 장면 메시 보기'),
 ('voyager-clip-11745', by_top[11745], V, 'Voyager 페이지 114.6초 클립'),
 ('voyager-clip-13782', by_top[13782], V, 'Voyager 페이지 58초 클립'),
 ('voyager-clip-14757', by_top[14757], V, 'Voyager 페이지 68.9초 클립 (Vimeo 1256635417)'),
 ('voyager-clip-17805', by_top[17805], V, 'Voyager 페이지 25초 클립'),
 ('skye-character-studio', 'https://cdn.openai.com/ctf-cdn/3639f2a8-e709-4bc0-ae6f-a9454b8983be/db0fe19694199d6adb0f3b85ee011f1a.mp4', G, '스카이 캐릭터·Character Studio 영상 (51초)'),
 ('bite-size-town', 'https://cdn.openai.com/ctf-cdn/9a996f82-281c-4bc5-a26c-28a329acef6f/3c1af2dacf3b726847c06b2b3cceddea.mp4', G, 'Bite Size Town 게임플레이 (39초)'),
 ('behind-the-scenes', 'vimeo:https://player.vimeo.com/video/1256622246?h=9edcb69e68', G, '게임 제작 비하인드 영상 (4분 12초)'),
]
def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
inv = {}
for name, url, page, note in ITEMS:
    out = OUT / (name + '.mp4')
    if not (out.exists() and out.stat().st_size > 100000):
        if url.startswith('vimeo:'):
            r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--no-playlist', '--referer', 'https://openai.com/', '-f', 'bv*[height<=1080]+ba/b[height<=1080]/b', '--merge-output-format', 'mp4', '-o', str(out), url[6:]], cwd=R)
        else:
            r = subprocess.run(['curl', '-L', '--fail', '--silent', '--show-error', '-e', page, '-o', str(out), url], cwd=R)
        if r.returncode or not out.exists(): print('FAILED', name, r.returncode); continue
    v = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate:format=duration', '-of', 'json', str(out)]))
    vs = [s for s in v['streams'] if s['codec_type'] == 'video'][0]; au = [s for s in v['streams'] if s['codec_type'] == 'audio']
    inv[name] = {'file': out.relative_to(R).as_posix(), 'sha256': sha(out), 'bytes': out.stat().st_size, 'width': vs['width'], 'height': vs['height'], 'fps': vs['r_frame_rate'], 'duration': float(v['format']['duration']), 'hasAudio': bool(au),
                 'sourceUrl': url.replace('vimeo:', '').split('?loc=')[0], 'page': page, 'note': note, 'publisher': 'OpenAI',
                 'role': 'official-announcement-media', 'rights': 'Third-party announcement media published by OpenAI on its public pages; shown as the subject of news commentary with our own narration and marks; no license obtained; credited in the description'}
    print(name, vs['width'], vs['height'], vs['r_frame_rate'], round(float(v['format']['duration']), 1), 'audio' if au else 'silent', out.stat().st_size)
(P / 'sources/official-media.json').write_text(json.dumps({'updatedAt': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'requestedBy': 'user 2026-12-22 ("홈페이지 들어가서 시연영상 … 가져와서 만들어주면 돼")', 'media': inv}, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
