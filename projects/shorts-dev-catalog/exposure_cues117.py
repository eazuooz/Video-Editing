"""Bilingual guides for #117's checked V3 panels. No voice or picture clocks here.

Call phrases(form) on the pinned draft. Match each returned phrase separately
with revision_clock.marker on accepted words. The first tuple member supplies
'spoken'. The optional second member supplies 'first' and must start earlier.
Pass the actual row from prep117_states.resolve, including its 43/61 redirects.
All text is outside the full-size sensors or on existing annotation chips.
"""
from functools import lru_cache
from PIL import ImageDraw

import explain117 as base
from guide117 import font, INK, WHITE, GOLD, MINT, text
from prep117_states import require
import score117 as score

FIRST = {49: "서른 장", 61: "서른 장이면", 62: "예순 장이면"}
RESULT = {49: "예순 장을", 61: "육 도", 62: "삼 도가"}


def phrases(form):
    """{cue: (main word candidate, earlier rate candidate or None)} for all 71 lines.

    This checks the script only. Neither a candidate nor a tick is ASR evidence.
    Refuse a rate and result mapped to a single ASR word in the calling clock.
    """
    lines, candidates = form["lines"], form["wordCandidates"]
    require(form["n"] == 117 and len(lines) == len(candidates) == 71, "Unexpected exposure script")
    out = {}
    for i, (line, candidate) in enumerate(zip(lines, candidates, strict=True), 1):
        phrase, first = candidate["phrase"], FIRST.get(i)
        ko = line["ko"]
        require(i == line["id"] == candidate["id"] and line["shot"] == candidate["shot"]
                and (i not in score.VIEWS or line["shot"] == f"D{score.VIEWS[i]}")
                and phrase and ko.count(phrase) == 1, ("Check cue phrase", i))
        if first:
            require(phrase == RESULT[i] and ko.count(first) == 1 and
                    ko.index(first) + len(first) < ko.index(phrase), ("Check rate and result", i))
        out[i] = (phrase, first)
    return out


# Reuse the conditional Korean headings from explain117. Translate the individual
# visible cells, not all the labels of a view at once, to preserve reveal order.
EN = {
    "같은 풍차  ·  같은 순간": "Same rotor at the same instant",
    "두 점을 8배 확대": "Both dots at 8×",
    "순간을 찍은 점": "A single instant",
    "잠깐 열린 셔터": "A brief exposure",
    "노란 점 한 바퀴": "One turn of the yellow dot",
    "같은 날개 끝을 확대": "Zoom in on the same blade tip",
    "한 바퀴  ·  사진 24장": "One turn in 24 shots",
    "한 장 간격은 1/24초": "1/24 s between shots",
    "이웃한 두 사진의 중심": "Dot centers in consecutive shots",
    "첫 사진": "First shot",
    "다음 사진": "Next shot",
    "중심 사이 15°": "15° between centers",
    "첫 사진의 흔적": "First trail",
    "셔터가 열려 있는 동안": "While the shutter is open",
    "순간": "Instant",
    "빛을 모은 결과": "Light collected",
    "한 장 간격 1/24초  ·  열린 시간 1/48초": "1/24 s per frame  ·  Open for 1/48 s",
    "날개가 간 길 7.5°": "Blade turns 7.5°",
    "두 순간을 따로 그리면": "Draw two separate instants",
    "첫 번째 점": "First dot",
    "그 다음 점": "Next dot",
    "초당 30장  ·  순간만 그리기": "30 fps  ·  Instant samples",
    "중심 사이 간격 12°": "Centers 12° apart",
    "같은 속도로 도는 두 날개": "Both blades spin at the same speed",
    "각 점을 따라가며 8배 확대": "Track each dot at 8×",
    "또렷한 점": "Sharp dot",
    "짧은 흔적": "Short streak",
    "순간만 그리기": "Instant sample",
    "모션 블러": "Motion blur",
    "차 옆의 별을 보세요": "Watch the star on the car",
    "별": "Star",
    "기둥": "Post",
    "카메라 고정  ·  차만 이동": "Fixed camera  ·  Moving car",
    "별은 제자리": "Star stays put",
    "기둥은 왼쪽으로": "Post moves left",
    "별 끝 5배 확대": "Star tips at 5×",
    "기둥 5배 확대": "Post at 5×",
    "기둥 왼쪽 16픽셀": "Post 16 px left",
    "별 0픽셀": "Star 0 px",
    "전체를 흐리면": "Uniform blur",
    "움직인 만큼만": "Per-object blur",
    "두 날개가 초당 한 바퀴": "Both spin once per second",
    "지금 점과 다음 점을 비교": "Compare the current and next dots",
    "초당 30장": "30 fps",
    "초당 60장": "60 fps",
    "간격 12°": "12° apart",
    "간격 6°": "6° apart",
    "둘 다 초당 60장": "Both at 60 fps",
    "다음 점은 어디일까요?": "Where will the next dot appear?",
    "초당 한 바퀴": "One turn per s",
    "초당 두 바퀴": "Two turns per s",
    "다음 장까지의 시간을 원으로": "One circle per frame interval",
    "한 장 간격": "Frame interval",
    "노란 점의 흔적": "Yellow dot trail",
    "다음 장까지 절반만 열기": "Open for half the interval",
    "셔터 각도 180°": "180° shutter",
    "셔터 각도 180°  ·  같은 회전 속도": "180° shutter  ·  Same rotation speed",
    "왼쪽": "Left",
    "오른쪽": "Right",
    "30장/초  ·  1/60초": "30 fps  ·  1/60 s",
    "60장/초  ·  1/120초": "60 fps  ·  1/120 s",
    "30장/초  ·  셔터 180°": "30 fps  ·  180° shutter",
    "60장/초  ·  셔터 180°": "60 fps  ·  180° shutter",
    "30장/초  ·  셔터 90°": "30 fps  ·  90° shutter",
    "한 장 안의 흔적은?": "How long is each streak?",
    "같은 노출 시간 1/120초": "Both exposed for 1/120 s",
    "차는 같은 속도  ·  셔터만 바꾸기": "Same car speed  ·  Vary the shutter",
    "위는 별  ·  아래는 기둥의 흔적": "Stars above  ·  Post trails below",
}


def _state(i, spoken, first):
    require(type(i) is int and i in score.VIEWS and type(spoken) is bool, "Expected demo and cue state")
    if i in FIRST:
        require(type(first) is bool and (first or not spoken), ("Need earlier spoken rate", i))
    else:
        require(first is None, "Unexpected rate marker")
    v = score.VIEWS[i]
    c = i if spoken else i-1
    return v, c if c >= score.CUES[v-1][0] else 0


def labels(cue, spoken, *, first=None, lang="ko"):
    """Headings for the two 60-pixel instrument strips. A bar splits equal columns."""
    require(lang in ("ko", "en"), "Use ko or en")
    v, c = _state(cue, spoken, first)
    top, lower = base.labels(v, c)
    if first and not spoken:
        if cue == 49:
            top = "초당 30장|오른쪽"
        elif cue == 61:
            lower = "초당 30장|오른쪽"
        else:
            lower = "30장/초  ·  1/60초|초당 60장"

    def translate(s):
        return s if lang == "ko" else "|".join(EN[part] for part in s.split("|"))

    # The rates are conditions of this model, not measurements of Forza.
    # Keep the two magnified regions intact. Do not add text over the road.
    if cue == 34 and spoken:
        return (("카메라 고정  ·  별은 오른쪽  ·  기둥은 제자리", "모형  ·  초당 30장  ·  노출 1/60초")
                if lang == "ko" else
                ("Fixed camera  ·  Star moves right, post stays", "Model  ·  30 fps  ·  1/60 s exposure"))
    if 35 <= cue <= 46:
        if v == 8:
            topic = ("같은 속도로 추적", "Same speed") if c >= 36 else ("추적 촬영", "Tracking")
        elif v == 9:
            topic = ("실패  ·  전체 흐림", "Uniform blur fails")
        elif c >= 45:
            topic = ("같은 순간  ·  별 5배", "Same instant  ·  Star 5×")
        elif c >= 42:
            topic = ("셔터가 열린 시간", "Shutter open")
        else:
            topic = ("따로 재기", "Measure separately")
        top = (topic[0] + "  ·  초당 30장  ·  노출 1/60초" if lang == "ko" else
               topic[1] + "  ·  30 fps  ·  1/60 s")
        return top, translate(lower)
    return translate(top), translate(lower)


def _chips(row, v, c):
    """Locations of the Korean labels inside explain117's pre-existing diagrams."""
    if v == 4:
        ko, en = (("열림", "Open") if c < 16 else ("중간", "Middle") if c < 17 else ("닫힘", "Close"))
        yield 708, 640, ko, en, GOLD, 36, 410, True
    elif (v == 11 and c >= 49) or (v == 12 and c >= 51):
        for x in (276, 708):
            yield x-98, 610, "지금", "Now", GOLD, 33, 172, False
            yield x+98, 610, "다음", "Next", MINT, 33, 172, False
    elif v in (14, 15):
        for j, lane in enumerate(score.validate(row)):
            if (v == 14 and c >= 61+j) or (v == 15 and c >= 65):
                n = lane["sweep"]
                yield 276+432*j, 640, f"날개가 간 길 {n:g}°", f"Blade turns {n:g}°", GOLD, 36, 410, True
    elif v == 16:
        for j, lane in enumerate(score.validate(row)):
            if c >= 66+j:
                n = abs(lane["postTravel"])
                ko, en = (f"흔적 {n:g}픽셀", f"{n:g} px trail") if n else ("번짐 없음", "No blur")
                yield 204+288*j, 766, ko, en, MINT, 34, 265, True


@lru_cache(384)
def _bbox(x, y, s, size):
    a, b, u, v = font(size).getbbox(s, anchor="mm")
    return x+a, y+b, x+u, y+v


def bands(cue, spoken, *, first=None, lang="ko"):
    """Tuples (x, y, text, size, room, local glyph bounds), in 984x984 tile space."""
    result = []
    for k, line in enumerate(labels(cue, spoken, first=first, lang=lang)):
        y = 28 + 492*k
        parts = line.split("|")
        columns, room = ((492,), 850) if len(parts) == 1 else ((276, 708), 410)
        size = 38 if cue == 34 and spoken and k == 1 else 36
        for x, s in zip(columns, parts, strict=True):
            bounds = _bbox(x, y, s, size)
            a, b, u, v = bounds
            require(u-a <= room and 60 <= a and u <= 924 and
                    492*k+6 <= b and v <= 492*k+54, ("Check guide bounds", cue, lang, s, bounds))
            result.append((x, y, s, size, room, bounds))
    return result


def panel(rgb, row, spoken, *, cue=None, wrong=None, lang="ko", first=None):
    """Decorate only a verified, native 1080-square pair, returning an RGB 984-square tile."""
    i = cue if cue is not None else row["id"]
    v, c = _state(i, spoken, first)
    cells = bands(i, spoken, first=first, lang=lang)
    if 34 <= i <= 46:
        lane, = row["lanes"]
        require(lane["fps"] == 30 and lane["shutter"] == 180, "Different driver exposure")
    tile = base.panel(rgb, row, spoken, cue=i, wrong=wrong)
    if lang == "ko" and not (34 <= i <= 46 or first and not spoken):
        return tile

    pen = ImageDraw.Draw(tile)
    for y in (0, 492):
        pen.rectangle((0, y, 983, y+59), fill=INK)
    for x, y, s, size, room, _ in cells:
        color = MINT if i == 34 and spoken and y == 520 else WHITE
        text(pen, x, y, s, color, size, room, False)
    if lang == "en":
        for x, y, ko, en, color, size, room, chip in _chips(row, v, c):
            a, b, u, bottom = _bbox(x, y, ko, size)
            pen.rectangle((a-1, b-1, u+1, bottom+1), fill=INK)
            text(pen, x, y, en, color, size, room, chip)
    return tile
