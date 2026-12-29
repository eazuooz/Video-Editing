"""Check both local cuts and subtitle timelines for all current review copies."""
import re
import av

from inventory import HERE, load
from review_local import cards, route


def milliseconds(stamp):
    h, m, s, ms = map(int, re.split('[:,]', stamp))
    assert 0 <= m < 60 and 0 <= s < 60 and 0 <= ms < 1000
    return (3600*h + 60*m + s)*1000 + ms


def timeline(path):
    blocks = re.split(r'\n\s*\n', path.read_text(encoding='utf-8-sig').strip())
    times = []
    for i, block in enumerate(blocks, 1):
        index, interval, content = block.split('\n', 2)
        assert int(index) == i and content.strip() and '\ufffd' not in content, (path, i)
        start, stop = interval.split(' --> ')
        a, b = milliseconds(start), milliseconds(stop)
        assert 0 <= a < b and (not times or times[-1][1] <= a), (path, i, a, b)
        times.append((a, b))
    return times


def inspect_pair(folder, episode, frames, count):
    def file(part):
        return folder / f'{episode}.{part}'
    for part in ('clean.mp4', 'captioned.mp4'):
        with av.open(str(file(part))) as media:
            video, = media.streams.video
            sound, = media.streams.audio
            assert (video.width, video.height, video.average_rate) == (1920, 1080, 60), episode
            assert video.frames == frames and sound.rate == 48000, (episode, video.frames, frames, sound.rate)
            assert abs(sound.duration * sound.time_base - frames/60) < 0.05, episode
    ko, en = (timeline(file(lang+'.srt')) for lang in ('ko','en'))
    assert len(ko) == count and ko == en, (episode, len(ko), len(en), count)
    assert ko[-1][1] <= frames*1000/60 + 1, episode


def validate_local():
    state = load(HERE/'state.json')
    records = [(route(c['id'])[2], c['id'], round(c['duration'] * 60), c['cues']) for c in cards()]
    for take in state['delivered'].values():
        episode = take['episode']
        records.append((HERE/take['folder']/'output'/episode, episode, take['frames'], take['cuePairs']))
    assert len(set(r[1] for r in records)) == len(records)
    for record in records:
        inspect_pair(*record)
    print('Local episodes, frames, cue pairs:', len(records), sum(x[2] for x in records), sum(x[3] for x in records))


if __name__ == '__main__':
    validate_local()
