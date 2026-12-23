"""Timestamped overview sheet of a downloaded source. usage: sheet.py <id> [start=0] [dur=whole] [cols=10] [rows=8]"""
import sys
from common import *
def sheet(sid, start=0.0, dur=None, cols=10, rows=8):
    d = next((r for r in (GAME / sid, GPT / 'game' / sid) if r.exists()), None); assert d, sid
    src = next(f for f in d.iterdir() if f.stem.startswith('game') and f.suffix in ('.mp4', '.webm', '.mkv'))
    tot = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(src)]).decode().strip())
    dur = dur or tot - start; n = cols * rows; step = dur / n; out = REV / 'leads'; out.mkdir(parents=True, exist_ok=True); o = out / f'{sid}-{int(start)}-{int(dur)}.jpg'
    vf = f"fps={1 / step:.6f},scale=320:180,drawtext=text='%{{eif\\:t+{start}\\:d}}':fontcolor=yellow:fontsize=26:x=6:y=6:box=1:boxcolor=black@0.6,tile={cols}x{rows}"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{start}', '-t', f'{dur}', '-i', str(src), '-vf', vf, '-frames:v', '1', '-q:v', '4', str(o)], check=True, stderr=subprocess.DEVNULL); print(o, f'step {step:.2f}s')
if __name__ == '__main__':
    a = sys.argv[1:]; sheet(a[0], float(a[1]) if len(a) > 1 else 0.0, float(a[2]) if len(a) > 2 else None, int(a[3]) if len(a) > 3 else 10, int(a[4]) if len(a) > 4 else 8)
