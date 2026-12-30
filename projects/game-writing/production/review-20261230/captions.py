"""Synchronized C13 caption tracks for the two-second intro and voice.py clock.

Run with no arguments after voice.py assembles c13-voice/timing.json.
--preview uses an estimated clock in a separate caption-test directory.
"""
import argparse
import json
import re
import wave
from contextlib import nullcontext
from pathlib import Path

import numpy as np
from PIL import ImageFont

BASE = Path("D:/YamyamProduction/sakurai-audit-20261230")
SCRIPT = Path(__file__).with_name("script.tsv")
RATE = 48_000
INTRO = 2

# First phrase of the second cue in each language. Some translations move
# clauses around, so keep these intact (e.g. 69 and 87) on two lines.
CUT = {
    1: ("왜", "How"),
    4: ("게시판부터", "or read"),
    5: ("항구의", "It's"),
    6: ("대본 옆에", "and see"),
    13: ("통행 규칙은", "Now he"),
    15: ("언제", "I'd wonder"),
    16: ("두 번이면", "Visit two"),
    19: ("게임의 상태라고", "is part"),
    20: ("둘이", "Have they"),
    23: ("그런데", "But the"),
    28: ("세 칸으로", "and put"),
    29: ("항구", "The harbor"),
    30: ("증표가", "I need"),
    31: ("내가", "I said"),
    33: ("이 빈칸부터", "look for"),
    38: ("동료가", "My companion"),
    39: ("저 혼자", "and return"),
    41: ("동료와", "He suggests"),
    43: ("이번엔", "This time"),
    44: ("왼쪽과", "Compare"),
    46: ("달라진", "What changed"),
    48: ("맡긴", "stays there"),
    50: ("누가 들고", "I need"),
    51: ("물건을", "write down"),
    52: ("플레이어가", "from leaving"),
    53: ("대본이", "how long"),
    55: ("천천히", "or gently"),
    56: ("남은", "Watch"),
    57: ("걸린", "It took"),
    58: ("이번에는", "I'll take"),
    60: ("그런데", "but his"),
    61: ("천천히", "I move"),
    64: ("시간은", "would get"),
    65: ("분기의 합류", "the branches"),
    66: ("지나온", "and changed"),
    67: ("두 경우", "Both paths"),
    68: ("오른쪽은", "On the right"),
    70: ("산길에", "We found"),
    71: ("두 이야기가", "and both"),
    72: ("플레이어가", "can go unread"),
    74: ("이제 뭘", "What now"),
    76: ("게시판에서", "the notice"),
    77: ("관리인의", "and I can"),
    78: ("다른 쪽은", "and the other"),
    80: ("이번엔", "Instead of"),
    81: ("항구 안으로", "Please go"),
    83: ("이미", "The difference"),
    85: ("항구의", "adds color"),
    88: ("다시 물어볼", "leave someone"),
    89: ("다음 행동을", "a short"),
    90: ("서로 다른", "and test"),
    91: ("문이", "The gate"),
    92: ("필요한", "Can I"),
    93: ("지금 꺼낼", "The option"),
    94: ("항구에", "Is the food"),
    95: ("내가 누른", "the choice"),
    96: ("물건을", "check who"),
    97: ("내가 증표를", "I show"),
    98: ("지금 내가", "I'm holding"),
    99: ("누가 알고", "Who knows"),
    100: ("이 말이", "What has"),
}

# Wrap at these words (not between a modifier and the word it describes).
KO_WRAP = {
    2: "방금까지", 18: "처음처럼", 63: "물러나게", 82: "처음 왔을",
    69: "이제 영웅님", 71: "승리했다는", 75: "찾을 장소를",
    76: "다시 찾을", 83: "다른 쪽은", 84: "놓쳐도",
    87: "그걸 모를", 99: "어떤 선택을",
}
EN_WRAP = {
    3: "decides", 7: "without", 8: "to enter", 10: "he gives",
    12: "in the lighthouse", 14: "on the second", 17: "whether",
    18: "he can", 22: "where", 25: "that's", 26: "I'll choose", 27: "“So",
    32: "The last", 34: "the seal", 35: "from", 37: "and talk", 39: "at the",
    40: "has disappeared", 41: "or taking", 45: "lets my", 47: "to miss",
    49: "to say", 50: "and whether", 54: "the road",
    63: "to move", 64: "even if", 66: "to match", 67: "waking up",
    69: "just because", 71: "from winning", 73: "I'll skip",
    74: "the storm", 75: "and where", 76: "to the lighthouse",
    78: "one player", 80: "I'll close", 82: "I didn't", 83: "The other", 84: "a player",
    87: "leaves", 91: "collect", 93: "with an", 94: "when",
    95: "and the next", 96: "but still", 99: "and what", 100: "for that",
}


def split_at(text, token):
    pos = text.index(" " + token)
    return text[:pos], text[pos + 1:]


def wrap(text, key, breaks):
    word = breaks.get(key)
    if word and " " + word in text:
        return "\n".join(split_at(text, word))
    return text


def clock(timing_file, preview):
    script = [line.split("\t") for line in SCRIPT.read_text(encoding="utf-8-sig").splitlines() if line]
    if preview:
        rows = []
        sample = 0
        for i, (scene, ko, en) in enumerate(script, 1):
            end = sample + round(len(ko) * RATE / 8.5)
            rows.append(dict(id=f"{i:03d}", scene=scene, ko=ko, en=en, startSample=sample, endSample=end))
            sample = end + round(0.15 * RATE)
        return rows

    rows = json.loads(timing_file.read_text(encoding="utf-8-sig"))
    previous = 0
    for i, (row, values) in enumerate(zip(rows, script, strict=True), 1):
        if int(row["id"]) != i or [row["scene"], row["ko"], row["en"]] != values:
            raise ValueError(f"Line {i} does not match script.tsv")
        if not previous <= row["startSample"] < row["endSample"]:
            raise ValueError(f"Invalid voice clock at line {i}")
        previous = row["endSample"]
    return rows


def boundary(voice, start, end, ko, en):
    # Let speech lead. Nudge the estimate toward the longer English phrase,
    # then snap to a quiet spot close to this split in the Korean recording.
    def share(parts):
        x, y = [len(re.sub(r"\W", "", text)) for text in parts]
        return x / (x + y)

    duration = end - start
    target = start + round(duration * (share(ko) * .85 + share(en) * .15))
    minimum = min(round(1.2 * RATE), duration // 3)
    lo, hi = start + minimum, end - minimum
    target = max(lo, min(target, hi))
    if voice is None:
        return target
    hop = RATE // 100
    radius = min(round(.46 * RATE), duration // 7)
    a, b = max(lo, target - radius), min(hi, target + radius)
    n = (b - a) // hop
    if n < 8:
        return target
    voice.setpos(a)
    samples = np.frombuffer(voice.readframes(n * hop), "<i2").astype(float).reshape(n, hop)
    energy = np.convolve(np.mean(samples ** 2, axis=1), np.ones(5) / 5, mode="valid")
    centers = a + np.arange(n - 4) * hop + hop * 5 // 2
    score = 10 * np.log10(energy + 2) + 16 * ((centers - target) / radius) ** 2
    pause = int(centers[score.argmin()])
    # If a translated clause would flash past, allow up to 150 ms of
    # reading time either side of the detected pause, within this take.
    slack = round(.15 * RATE)
    first = max(lo, pause - slack, start + round(len(en[0]) * RATE / 21.5))
    last = min(hi, pause + slack, end - round(len(en[1]) * RATE / 21.5))
    return max(first, min(last, pause)) if first <= last else pause


def make_cues(rows, voice):
    for row in rows:
        key = int(row["id"])
        start, end = row["startSample"], row["endSample"]
        ko, en = [row["ko"]], [row["en"]]
        edges = [start, end]
        if key in CUT:
            a, b = CUT[key]
            ko, en = split_at(ko[0], a), split_at(en[0], b)
            edges.insert(1, boundary(voice, start, end, ko, en))
        for j, (korean, english) in enumerate(zip(ko, en, strict=True)):
            ko_text, en_text = wrap(korean, key, KO_WRAP), wrap(english, key, EN_WRAP)
            if max(map(len, en_text.splitlines())) > (45 if key == 69 else 42):
                raise ValueError(f"English line too long at {key} / {en_text}")
            yield INTRO + edges[j] / RATE, INTRO + edges[j + 1] / RATE, ko_text, en_text


def stamp(seconds, ass=False):
    units = 100 if ass else 1000
    hours, rest = divmod(round(seconds * units), units * 3600)
    minutes, rest = divmod(rest, units * 60)
    sec, frac = divmod(rest, units)
    if ass:
        return f"{hours}:{minutes:02}:{sec:02}.{frac:02}"
    return f"{hours:02}:{minutes:02}:{sec:02},{frac:03}"


HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Malgun Gothic,48,&H00090B08,&H00090B08,&H00181B16,&H00323C07,0,0,0,0,134,134,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""


# Highlight only a few terms when the narration defines or recalls them.
FOCUS = ("게임의 상태", "상대에게 알린 사실", "지금 곁에", "분기의 합류", "이미 건넸는지", "직후의 소유자", "이 말이 참이려면")


def keyword(line):
    for phrase in FOCUS:
        if phrase in line:
            return line.replace(phrase, rf"{{\1c&H666B0B&\b700}}{phrase}{{\1c&H090B08&\b500}}", 1)
    return line


def render_ass(cues):
    font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 48)
    yield HEADER
    for start, end, ko, _ in cues:
        lines = ko.splitlines()
        length = max(font.getlength(line) for line in lines)
        if len(lines) > 2 or length > 1570:
            raise ValueError(f"Caption too wide: {ko}")
        width = 2 * round(length / 2) + 44
        height = 62 * len(lines) + 22
        left, top = 960 - width // 2, 970 - height // 2
        timing = f"{stamp(start, True)},{stamp(end, True)},Default,,0,0,0,,"
        box = f"m 0 0 l {width} 0 {width} {height} 0 {height}"
        for layer, offset, border, color in ((0, 14, 0, "323C07"), (1, 0, 3, "FFFFFF")):
            pos = rf"\an7\clip(0,875,1920,1054)\pos({left + offset},{top + offset})\p1\bord{border}\shad0\fscx100\fscy100"
            yield rf"Dialogue: {layer},{timing}{{{pos}\1c&H{color}&\3c&H181B16&}}{box}"
        for index, line in enumerate(lines):
            y = top + 42 + index * 62
            yield rf"Dialogue: 2,{timing}{{\an5\pos(960,{y})\b500\bord0\shad0}}{keyword(line)}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--timing", type=Path, default=BASE / "c13-voice/timing.json")
    parser.add_argument("--out", type=Path, default=BASE / "c13-cut")
    args = parser.parse_args()
    target = args.out / "caption-test" if args.preview else args.out
    rows = clock(args.timing, args.preview)
    source = args.timing.with_name("voice.wav")
    with nullcontext() if args.preview else wave.open(str(source), "rb") as voice:
        if voice and voice.getparams()[:4] != (1, 2, RATE, rows[-1]["endSample"]):
            raise ValueError("Expected a matching 48 kHz mono PCM16 narration")
        cues = list(make_cues(rows, voice))
    tracks = {"ko.ass": "\n".join(render_ass(cues)) + "\n"}
    for channel, lang in enumerate(("ko", "en"), 2):
        tracks[lang + ".srt"] = "\n".join(
            f"{i}\n{stamp(cue[0])} --> {stamp(cue[1])}\n{cue[channel]}\n"
            for i, cue in enumerate(cues, 1))
    target.mkdir(exist_ok=True, parents=True)
    for ext, content in tracks.items():
        (target / f"C13.{ext}").write_text(content, encoding="utf-8")
    print(f"{len(rows)} lines, {len(cues)} cues, {stamp(cues[0][0])} - {stamp(cues[-1][1])} | {target}")
    for i, (start, end, ko, en) in enumerate(cues, 1):
        if end - start < 1 or len(en) > 22 * (end - start):
            print(f"Review cue {i}: {end-start:.2f}s, {len(en)/(end-start):.1f} EN chars/s / {ko!r}")


if __name__ == "__main__":
    main()
