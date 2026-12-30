"""Read the approved silent FHD cuts for 115 and 116. Call prepare inside the media guard."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

import scene_windows as field
from scene_windows import require
from series import D, P, Q, R, sha

PINS = {
    115: '55445a2900a1406bba4dff5a9134e69bfe8acddc53649c2459a4ddf36f6e3076',
    116: 'b84c7685588ae2187b50345578d2fe6aed9de74e4073a74d2ed9fe04e6686b8f',
}
BASE = Fraction(1, 15360)
STEP = 256


def _read(path, expected):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == expected, f'Changed local record {path.name}')
    return json.loads(data)


def _records(plan):
    n = plan['n']
    study = P/f'trials/{n}-revision-source-study-v1.json'
    pins = plan['inputs'] if n == 115 else plan['inputsSha256']
    study = _read(study, pins[study.relative_to(R).as_posix()])
    sources = study['sources']
    require(study['n'] == n and study['localReviewOnly'] and not study['publicUseConfirmed']
            and set(sources) == {s['clip'] for s in plan['gameShots'].values()}, 'Game study scope')
    logs = {}
    for clip, entry in sources.items():
        log_path = Path(entry['frameLog'])
        root = D/'game'/clip
        require(log_path.resolve().is_relative_to(Q.resolve()/str(n)) and log_path.name == 'frames.json'
                and Path(entry['file']) == root/'game.mp4'
                and (root/'game.mp4').resolve() == D.resolve()/'game'/clip/'game.mp4', 'Check game path')
        log = _read(log_path, entry['frameLogSha'])
        ev = _read(root/'evidence.json', log['evidence'])
        stream, = ev['probe']['streams']
        require(log['n'] == n and log['clip'] == ev['id'] == clip and ev['name'] == 'game.mp4'
                and log['source'] == ev['sha256'] == entry['sourceShaRecorded']
                and log['credit'] == entry['credit'] == {k: ev[k] for k in ('title', 'url', 'author', 'license')}
                and all(x['localReviewOnly'] and not x['publicUseConfirmed'] for x in (ev, log))
                and ev['silentVideoOnly'] and not log['sourceAudio']
                and (stream['width'], stream['height'], stream['avg_frame_rate']) == (1920, 1080, '60/1'),
                'Wrong footage or public scope')
        clock = log['clock']
        require(log['decoded'] and log['sourceRehashed'] and not clock['repeatedPts']
                and clock['timeBase'] == [1, 15360] and clock['firstPts'] == clock['streamStartPts'] == 0
                and clock['intervals'] == [[STEP, clock['packetCount']-1]]
                and log['method'] == sha(P/'scene_windows.py') and log['driver'] == sha(P/'revision_windows.py')
                and log['shotsSha'] == entry['shotsSha'] == field.digest(log['shots']), 'Source clock or method')
        logs[clip] = log
    return logs


def index(job, plan, logs):
    """Pair every requested (shot, PTS) with both pixel digests and its output frame."""
    slots = plan['gameShots']
    require(set(slots) == {'G1', 'G2', 'G3'} and len(job['cues']) == len(plan['lines']), 'Missing cuts or cues')
    rows, last = {}, {}
    cursor = 0
    for c, line in zip(job['cues'], plan['lines'], strict=True):
        name, count = c['shot'], c['count']
        require(type(c['id']) is int and c['id'] == line['id'] and name == line['shot']
                and type(c['start']) is int and c['start'] == cursor and type(count) is int and count > 0,
                'Changed cue order or frame coverage')
        cursor += count
        if name not in slots:
            require(name.startswith('D') and 'sourcePts' not in c, 'Game frames substituted for demo')
            continue
        slot = slots[name]
        clip = slot['clip']
        log = logs[clip]
        raw = log['shots'][name]
        cut, = slot['cuts']
        a, b = cut['first'], cut['stop']
        x, y, w, h = cut['viewport']
        require(slot['confirmed'] and slot['localScopeChecked'] and not slot['sourceAudio']
                and not slot['publicApproval'] and slot['sha256'] == log['source'] and slot['credit'] == log['credit']
                and slot['cues'] == raw['cues'] and c['id'] in slot['cues']
                and name == cut['window'] == raw['shot'] and cut['viewport'] == raw['viewport']
                and 0 <= x <= 840 and (y, w, h) == (0, 1080, 1080)
                and cut['timeBase'] == [1, 15360] and 0 <= a < b <= len(raw['pts'])
                and b-a == slot['frames'] == cut['frames'] and cut['pts'] == raw['pts'][a:b]
                and cut['sourceF60'] == [raw['firstFrame']+a, raw['firstFrame']+b], 'Wrong inspected cut')
        pts = c['sourcePts']
        require(len(pts) == count and c.get('sourceAudio', False) is False and c.get('clip', clip) == clip,
                'Wrong game cue')
        anchor, = (target for target in slot['anchors'] if target['id'] == c['id'])
        lo, hi = anchor['sourceF60']
        first, stop = cut['sourceF60']
        require(first <= lo <= anchor.get('sourceFrame', lo) < hi <= stop
                and cut['pts'][0] == first*STEP and cut['pts'][-1] == (stop-1)*STEP,
                'Check anchor or source endpoints')
        for j, tick in enumerate(pts):
            require(type(tick) is int and tick % STEP == 0 and
                    (name not in last or tick == last[name]+STEP), 'Skipped or repeated game frame')
            i = tick//STEP - raw['firstFrame']
            require(a <= i < b and tick == raw['pts'][i], 'Outside approved cut')
            last[name] = tick
            rows[name, tick] = dict(frame=c['start']+j, id=c['id'], clip=clip, viewport=(x, y, x+w, y+h),
                                    sourceIndex=i, full=raw['fullFrameHashes'][i], crop=raw['pixels'][i])
        # The edit clock separately checks the word against its actual spoken interval.
        require(pts[0] < hi*STEP and pts[-1] >= lo*STEP, 'Missing anchor interval')
    require(set(last) == set(slots) and cursor == job.get('frames', cursor)
            and len(rows) == job.get('gameFrames', len(rows)), 'Incomplete coverage')
    return rows


def prepare(job):
    """Validate the job before hashing each distinct source file once. Reuse the returned rows."""
    n = job['n']
    require(type(n) is int and n in PINS and job['plan'] == PINS[n]
            and job.get('fps', 60) == 60 and job.get('sourceAudio', False) is False
            and job.get('localReviewOnly', True) is True, 'Wrong plan or local playback policy')
    plan = _read(P/f'plans/{n}.json', PINS[n])
    require(plan['n'] == n and plan['status'] == 'locked' and plan['localReviewOnly']
            and not plan['publicUseConfirmed'] and not plan['sourceAudio'], 'Recheck locked edition')
    logs = _records(plan)
    rows = index(job, plan, logs)
    for clip, log in logs.items():
        require(sha(D/'game'/clip/'game.mp4') == log['source'], 'Changed game source')
    return rows


def frames(clip, first):
    import av
    with av.open(str(D/'game'/clip/'game.mp4')) as media:
        video = field.stream(media)
        require(video.time_base == BASE and video.average_rate == 60, 'Wrong decoder time base')
        video.thread_count = 1
        media.seek(first, stream=video, backward=True)
        for item in media.decode(video):
            require(type(item.pts) is int and item.time_base == BASE, 'Unclocked game frame')
            if item.pts >= first:
                yield item


class Reader:
    """One streaming decoder, one cached square for repeated clean/captioned requests."""

    def __init__(self, rows):
        self.rows = rows
        self.seen = set()
        self.cursor = self.last = self.cached = None

    def close(self):
        if self.cursor is not None:
            self.cursor.close()
        self.cursor = self.last = self.cached = None

    def __call__(self, shot, pts):
        key = shot, pts
        require(type(pts) is int and key in self.rows, 'Unplanned game frame')
        entry = self.rows[key]
        if self.last == key:
            return self.cached.copy()
        if self.last is None or self.last != (shot, pts-STEP):
            self.close()
            self.cursor = frames(entry['clip'], pts)
        try:
            item = next(self.cursor, None)
            require(item is not None and item.pts == pts, 'Missing or shifted frame')
            rgb = item.to_image()
            require(rgb.mode == 'RGB' and rgb.size == (1920, 1080)
                    and sha256(rgb.tobytes()).hexdigest() == entry['full'], 'Changed game pixels')
            crop = rgb.crop(entry['viewport'])
            require(crop.size == (1080, 1080) and sha256(crop.tobytes()).hexdigest() == entry['crop'],
                    'Changed game crop')
        except Exception:
            self.close()
            raise
        self.last, self.cached = key, crop
        self.seen.add(entry['frame'])
        return crop.copy()
