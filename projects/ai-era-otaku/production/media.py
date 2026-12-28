"""Inventory of every gameplay clip, store trailer and derived comparison used in the edit -> sources/media.json (hash, size, rights, credit).
usage: media.py            (hashes are reused while size and time stamp are unchanged)"""
from pathlib import Path
import json, hashlib, subprocess, sys
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; OUT = P / 'sources/media.json'
CAT, CL, MH = 'E:/YamyamProduction/shorts-dev-catalog/v1/game', 'E:/YamyamProduction/shorts-dev-claude/v1/game', 'E:/Github/VideoEditing/production/batches/animation-18-20261031/contrast-v5/footage'
CC = 'Creative Commons Attribution (YouTube reuse label recorded at acquisition)'
Y = 'https://www.youtube.com/watch?v='
M = {
 'slotbound': dict(file='E:/YamyamProduction/ai-era-otaku/v1/official/slotbound-trailer.mp4', game='Slotbound', genre='slot machine + auto battler + roguelike defence', nintendo=False, by='Optima Arch', title='Slotbound - Official Trailer', url='https://store.steampowered.com/app/4459590/', rights="Official trailer from the game's public Steam store page, quoted in short excerpts to explain the game that the news item is about; its music is not used", kind='스팀 공식 트레일러'),
 'aoe2': dict(file=CAT + '/GugdOTf4h1s/game.mp4', game='Age of Empires II: Definitive Edition', genre='real-time strategy', nintendo=False, by='NickSturzz', title='Introducing the 6-7 Dark Age Build Order - Easy Build Orders', url=Y + 'GugdOTf4h1s', rights=CC),
 'factorio-hand': dict(file=CAT + '/SozuVdkxdE8/game.mp4', game='Factorio', genre='factory automation', nintendo=False, by='FlyMaker Raw Footage', title='Crash – Tutorial Pt.1 | Factorio – First time playing | No Commentary', url=Y + 'SozuVdkxdE8', rights=CC),
 'factorio-mega': dict(file=CL + '/uSQk0BJNvU8/game.mp4', game='Factorio', genre='factory automation', nintendo=False, by='hotzst', title='Mastering Factorio: Building the Megabase', url=Y + 'uSQk0BJNvU8', rights=CC),
 'pikmin4': dict(file='E:/Github/VideoEditing/projects/making-game-sequels/production/local/reference-preserving-v2/media/pikmin4-day2.mp4', game='Pikmin 4', genre='command and puzzle strategy', nintendo=True, by='Royalty Free Gameplay Footage', title='Pikmin 4 gameplay (day 2)', url=Y + 'P35tlRGBEBY', rights='Recorder dedicates the recording to the public domain; Nintendo network service guideline https://www.nintendo.co.jp/networkservice_guideline/en/index.html', sound=True),
 'totk': dict(file=CL + '/6VZ-lduq8Qs/game.mp4', game='The Legend of Zelda: Tears of the Kingdom', genre='open-world adventure', nintendo=True, by='PhillyBeatzU', title='Building Death Machines in Tears Of The Kingdom (Step - By - Step)', url=Y + '6VZ-lduq8Qs', rights=CC + '; Nintendo network service guideline. Parts with the face camera are cropped out; the clips of other players inside the video are not used'),
 'splatoon3': dict(file=CL + '/8GH5z9peQbA/game.mp4', game='Splatoon 3', genre='team shooter', nintendo=True, by='StormCoder', title='Turf War in 2026: Splatoon 3 No Commentary', url=Y + '8GH5z9peQbA', rights=CC + '; Nintendo network service guideline'),
 'mhw-hammer': dict(file=MH + '/team-b/local/mhw-hammer.mp4', game='Monster Hunter: World', genre='hunting action', nintendo=False, by='MidTier Gamer', title='MONSTER HUNTER WORLD - Black Diablos Hammer Solo #26', url=Y + '9zssOW7d6XM', rights=CC + '; Capcom video policy https://www.capcomusa.com/video-policy/', sound=True),
 'mhw-longsword': dict(file=MH + '/local/mhw-longsword.mp4', game='Monster Hunter World: Iceborne', genre='hunting action', nintendo=False, by='RayNoS', title='Long Sword vs Ruiner Nergigante MHW IB', url=Y + 'xfIAKZ_dwwg', rights=CC + '; Capcom video policy https://www.capcomusa.com/video-policy/'),
 'mhw-bowgun': dict(file=MH + '/team-b/local/mhw-hbg-shots.mp4', game='Monster Hunter: World', genre='hunting action', nintendo=False, by='Completing Coop', title='Low Rank Anjanath Hunt w/ Heavy Bowgun | Monster Hunter World Gameplay', url=Y + 'NyDCgFju20M', rights=CC + '; Capcom video policy https://www.capcomusa.com/video-policy/', sound=True),
 'polybridge': dict(file=CAT + '/jVKRIy8TdK8/game.mp4', game='Poly Bridge', genre='physics construction puzzle', nintendo=False, by='MMX Gaming', title='Poly Bridge # 3 | I Am A FAILURE', url=Y + 'jVKRIy8TdK8', rights=CC),
}
DERIVED = {  # two moments of the same recording side by side, both running
 'aoe2-compare': dict(parent='aoe2', seconds=9.0, left=(141.2, '640:720:653:143'), right=(390.2, '640:720:640:240')),
}
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def main():
    old = json.loads(OUT.read_text(encoding='utf8'))['media'] if OUT.exists() else {}; out = {}
    der = Path('E:/YamyamProduction/ai-era-otaku/v1/game'); der.mkdir(parents=True, exist_ok=True)
    for k, d in DERIVED.items():
        f = der / (k + '.mp4'); note = json.dumps(d); mark = f.with_suffix('.json')
        if not (f.exists() and mark.exists() and mark.read_text() == note):
            src = M[d['parent']]['file']; (la, lc), (ra, rc) = d['left'], d['right']
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(la), '-t', str(d['seconds']), '-i', src, '-ss', str(ra), '-t', str(d['seconds']), '-i', src, '-filter_complex', f'[0:v]crop={lc},scale=956:1080:flags=lanczos,fps=60,pad=960:1080:0:0:0x0b0d13[l];[1:v]crop={rc},scale=956:1080:flags=lanczos,fps=60,pad=960:1080:4:0:0x0b0d13[r];[l][r]hstack=2,setsar=1[v]', '-map', '[v]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-video_track_timescale', '60000', str(f)], check=True); mark.write_text(note)
        M[k] = dict({q: M[d['parent']][q] for q in ('game', 'genre', 'nintendo', 'by', 'title', 'url', 'rights')}, file=f.as_posix(), derivedFrom=d)
    for k, m in M.items():
        p = Path(m['file']); st = p.stat(); stamp = [st.st_size, int(st.st_mtime)]; prev = old.get(k, {})
        if prev.get('stamp') == stamp and prev.get('file') == m['file']: tech = {q: prev[q] for q in ('sha256', 'width', 'height', 'fps', 'duration', 'stamp')}
        else:
            v = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate:format=duration', '-of', 'json', str(p)])); s = v['streams'][0]
            tech = dict(sha256=sha(p), width=s['width'], height=s['height'], fps=s['avg_frame_rate'], duration=float(v['format']['duration']), stamp=stamp)
        assert tech['width'] >= 1920 and tech['height'] >= 1080, k; out[k] = {**m, **tech}
    OUT.write_text(json.dumps({'policy': 'independent recordings of the games themselves; no finished lesson, reference video or its narration is used', 'media': out}, ensure_ascii=False, indent=2) + '\n', encoding='utf8'); print(len(out), 'files recorded')
if __name__ == '__main__': main()
