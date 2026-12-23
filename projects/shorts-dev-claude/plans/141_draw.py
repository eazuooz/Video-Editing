"""Labels for 141: the cloud and the bush cut from the footage and laid over each other, the numbered picture, one drawer."""
import math, subprocess
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image
CLIP = Path('D:/YamyamProduction/shorts-dev-claude/v1/game/FfaduU85IB4/game.mp4'); CX, CY = 1353 / 256, 4.2; SKY = np.array([98, 88, 211.]); _cache = {}
SC = 984 / 1046; LINE2 = 3.67   # LINE2: when the second line starts inside G1 (seconds)
def ease(v): v = min(1, max(0, v)); return v * v * (3 - 2 * v)
def sprites():
    """Read both shapes dot by dot from the 28.2 s frame of the footage; only sky connected to the outside becomes transparent."""
    if _cache: return _cache
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '28.2', '-i', str(CLIP), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout; a = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3).astype(float)
    for name, x0, y0, h in (('cloud', 580, 162, 26), ('bush', 918, 838, 17)):
        g = np.zeros((h, 34, 4), np.uint8)
        for j in range(h):
            for i in range(34): x, y = int(x0 + (i - 0.5) * CX), int(y0 + (j + 0.5) * CY); c = a[y - 1:y + 2, x - 1:x + 2].mean((0, 1)); g[j, i, :3] = np.clip(255 * (c / 255) ** (1 / 1.25), 0, 255); g[j, i, 3] = 255 if np.abs(c - SKY).sum() > 90 else 1
        q = deque((j, i) for j in range(h) for i in range(34) if (j in (0, h - 1) or i in (0, 33)) and g[j, i, 3] == 1)
        if name == 'bush': q = deque(p for p in q if p[0] < h - 1); g[h - 1:, :, 3] = 0
        while q:
            j, i = q.popleft()
            if g[j, i, 3] != 1: continue
            g[j, i, 3] = 0; q.extend((b, c) for b, c in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)) if 0 <= b < h and 0 <= c < 34 and g[b, c, 3] == 1)
        g[g[..., 3] == 1, 3] = 255; _cache[name] = Image.fromarray(g)
    return _cache
def stamp(K, name, x, y, k, alpha=1.0):
    """Paste a shape with its first dot column at x and top row at y; k is stage pixels per footage pixel."""
    s = sprites()[name]; w, h = max(1, round(s.width * CX * k)), max(1, round(s.height * CY * k)); im = s.resize((w, h), Image.NEAREST); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha))); K.d._image.paste(im, (round(x - 0.5 * CX * k), round(y)), im)
def corners(K, x0, y0, x1, y1, color):
    n = 26
    for px, py, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): K.line((px, py), (px + sx * n, py), color, 7); K.line((px, py), (px, py + sy * n), color, 7)
def game(K, shot, t):
    if shot == 'G1':
        off = 94 * min(1, max(0, (t - 2.1) / 0.4)); cx, cy, bx, by = (580 - 480 - off) * SC, (162 - 70) * SC, (918 - 480 - off) * SC, (838 - 70) * SC
        if t > 0.15 and t < LINE2 + 0.25: corners(K, cx - 12, cy - 6, cx + 172, cy + 112, 'yellow'); K.tag(cx + 80, cy + 146, '구름', 'white', 50)
        if t > 1.15 and t < LINE2 + 0.25: corners(K, bx - 12, by - 8, bx + 172, by + 76, 'mint'); K.tag(bx + 80, by - 44, '덤불', 'mint', 50)
        s = t - LINE2
        if s > 0:
            q = ease(s / 0.7); j = ease((s - 1.15) / 0.45); big = 2.45; k = SC + (big - SC) * q; hit = s - 1.60; bump = 10 * math.exp(-hit * 9) * math.cos(hit * 40) if hit > 0 else 0
            tx, ty = 492 - 16 * CX * big, 292; lx, rx = 40, 530; ax = cx + (lx - cx) * q + (tx - lx) * j; ay = cy + (ty - cy) * q; ex = bx + (rx - bx) * q + (tx - rx) * j; ey = by + (ty - by) * q + bump
            stamp(K, 'cloud', ax, ay, k); blink = 1 if hit < 0.6 else 0.5 + 0.5 * math.cos((hit - 0.6) * 5.2); stamp(K, 'bush', ex, ey, k, max(0.0, blink))
            if hit > 0:
                K.tag(492, 238, '딱!' if hit < 0.95 else '윗부분이 똑같다!', 'yellow', 66 if hit < 0.95 else 56)
                if hit < 0.3:
                    for i in range(12): a = i * math.tau / 12; r = 250 + 420 * hit; K.line((492 + r * math.cos(a), 400 + 0.62 * r * math.sin(a)), (492 + (r + 46) * math.cos(a), 400 + 0.62 * (r + 46) * math.sin(a)), 'yellow', 8)
                if hit > 0.95: K.tag(492, 640, '어긋난 도트 0개', 'mint', 50)
    if shot == 'G2':
        cx, cy, bx, by = (G2C[0] - 302) * SC, (G2C[1] - 70) * SC, (G2B[0] - 302) * SC, (G2B[1] - 70) * SC; s = t - 0.75; T = 0.85
        if t < 0.9: corners(K, cx - 12, cy - 6, cx + 172, cy + 112, 'yellow'); K.tag(cx + 90, cy + 146, '구름', 'white', 50)
        if 0 < s < T + 0.05:
            q = min(1, s / T); f = q * q; x, y = cx + (bx - cx) * q, cy + (by - cy) * f; g = ease((q - 0.45) / 0.4); stamp(K, 'cloud', x, y, SC, 1 - g); stamp(K, 'bush', x, y, SC, g)
        if s >= T: corners(K, bx - 12, by - 8, bx + 172, by + 76, 'mint'); K.tag(bx + 80, by - 46, '떨어진 구름?', 'mint', 54)
G2C, G2B = (406, 162), (744, 838)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900)
    if shot == 'D1':
        n = int(v('count')); K.tag(492, 48, f'그림 서랍 12칸 중 {n}칸 참!' if n < 11 else '남은 서랍은 딱 한 칸!', 'yellow' if n < 11 else 'red', 54)
        if v('fight'):
            x, y = at('cloud'); K.tag(x - 30, y - 60, '내 자리야!', 'white', 50); x, y = at('bush'); K.tag(x + 30, y - 60, '내 거라고!', 'mint', 50)
    if shot == 'D2':
        st, hot = int(v('st')), int(v('hot')); K.tag(492, 48, ['색은 없고 번호만!', '하얀색으로 쓱쓱', '구름이다!', '초록색으로 쓱쓱', '덤불이다!'][st], ['yellow', 'white', 'white', 'mint', 'mint'][st], 60)
        ink = [('grey', '#e9edf4', '#bfc8d6'), ('#2b3a52', '#ffffff', '#8fcaff'), ('#154220', '#6fd043', '#2f9e3c')][0 if st == 0 else 1 if st < 3 else 2]
        for i, name in enumerate(('테두리', '몸통', '그늘')):
            x = 172 + 320 * i; on = hot == i + 1; K.box(x - 142, 808, x + 142, 884, 'yellow' if on else 'grey', 6 if on else 3, 'ink'); K.text(x - 104, 846, str(i + 1), 'yellow', 52); K.text(x + 8, 846, name, 'white', 40)
            if st: K.box(x + 84, 822, x + 128, 870, 'white', 3, ink[i])
    if shot == 'D3':
        n = int(v('made')); K.tag(492, 48, (f'같은 그림을 {n}번 찍었다!' if n else '한 칸이면 끝!') if v('in') else '번호 그림 한 장만 쏙!', 'mint' if v('in') else 'yellow', 58)
