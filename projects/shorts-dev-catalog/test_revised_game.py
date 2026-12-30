"""Metadata and generated color fixtures only. Never open production video or run a decoder."""
import unittest
from unittest.mock import patch
from hashlib import sha256

from PIL import Image

import revised_game as g


def job(n):
    plan = g._read(g.P/f'plans/{n}.json', g.PINS[n])
    cues, cursor, total = [], 0, 0
    for line in plan['lines']:
        name, i = line['shot'], line['id']
        c = dict(shot=name, id=i, start=cursor, count=1)
        if name.startswith('G'):
            slot = plan['gameShots'][name]
            pts = slot['cuts'][0]['pts']
            if n == 115:
                boundary = slot['anchors'][1]['sourceF60'][0]*g.STEP
                j = pts.index(boundary)
                pts = pts[:j] if i == slot['cues'][0] else pts[j:]
            c.update(count=len(pts), sourcePts=pts)
            total += len(pts)
        cursor += c['count']
        cues.append(c)
    return dict(n=n, plan=g.PINS[n], cues=cues, frames=cursor, gameFrames=total), plan


class CutTests(unittest.TestCase):
    def test_pins_clocks_and_each_distinct_source_once(self):
        for n, count, left in [(115, 736, [400, 340, 790]), (116, 605, [520]*3)]:
            timeline, plan = job(n)
            media = {g.D/'game'/s['clip']/'game.mp4': s['sha256'] for s in plan['gameShots'].values()}
            calls = []
            real_sha = g.sha
            def fake_sha(path):
                if path.suffix == '.mp4':
                    calls.append(path)
                    return media[path]
                return real_sha(path)
            with patch.object(g, 'sha', fake_sha):
                rows = g.prepare(timeline)
            self.assertCountEqual(calls, media.keys())
            self.assertEqual(len(rows), count)
            for (name, slot), x in zip(plan['gameShots'].items(), left, strict=True):
                cut, = slot['cuts']
                first, stop = cut['sourceF60']
                a = rows[name, first*256]
                b = rows[name, (stop-1)*256]
                self.assertEqual([a['sourceIndex'], b['sourceIndex']], [cut['first'], cut['stop']-1])
                self.assertEqual(a['viewport'], (x, 0, x+1080, 1080))
                self.assertEqual(b['frame']-a['frame']+1, slot['frames'])
                self.assertNotIn((name, stop*256), rows)

    def test_shift_between_adjacent_cues(self):
        for delta in (-256, 256, 1):
            j, plan = job(115)
            j['cues'][1]['sourcePts'][0] += delta
            with self.subTest(delta=delta), self.assertRaisesRegex(ValueError, 'Skipped or repeated'):
                g.index(j, plan, g._records(plan))

    def test_question_can_be_cut_short_only_around_the_event(self):
        for first, count, expected in [(0, 101, False), (92, 120, True), (139, 99, False)]:
            j, plan = job(116)
            cue = j['cues'][0]
            trim = cue['count']-count
            cue.update(sourcePts=[(200412+first+i)*256 for i in range(count)], count=count)
            for c in j['cues'][1:]:
                c['start'] -= trim
            j['frames'] -= trim
            j['gameFrames'] -= trim
            if expected:
                self.assertEqual(len(g.index(j, plan, g._records(plan))), j['gameFrames'])
            else:
                with self.assertRaisesRegex(ValueError, 'anchor interval|Outside approved'):
                    g.index(j, plan, g._records(plan))

    def test_prohibit_exchange_of_sources_or_clock(self):
        j, plan = job(115)
        logs = g._records(plan)
        j['cues'][45]['clip'] = plan['clip']
        with self.assertRaisesRegex(ValueError, 'game cue'):
            g.index(j, plan, logs)
        j['cues'][2]['sourcePts'] = [256]
        with self.assertRaisesRegex(ValueError, 'demo'):
            g.index(j, plan, logs)
        for field, value in [('n', 130), ('fps', 30), ('plan', g.PINS[116]), ('sourceAudio', True)]:
            with self.assertRaisesRegex(ValueError, 'Wrong plan'):
                g.prepare({**j, field: value})


class ColorFrame:
    def __init__(self, pts):
        self.pts = pts

    def to_image(self):
        image = Image.new('RGB', (1920, 1080), 'white')
        image.putpixel((400, 0), (9, 8, 7))
        return image


class ReaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rgb = ColorFrame(0).to_image()
        box = (400, 0, 1480, 1080)
        cls.shape = dict(viewport=box, full=sha256(rgb.tobytes()).hexdigest(),
                         crop=sha256(rgb.crop(box).tobytes()).hexdigest())

    def test_serial_reuse_repeated_output_and_second_source(self):
        starts, closed = [], []
        def fake(clip, start):
            starts.append((clip, start))
            try:
                yield ColorFrame(start)
                yield ColorFrame(start+256)
            finally:
                closed.append(clip)
        rows = {('G1', 512): dict(self.shape, frame=0, clip='a'),
                ('G1', 768): dict(self.shape, frame=1, clip='a'),
                ('G3', 256): dict(self.shape, frame=8, clip='b')}
        game = g.Reader(rows)
        with patch.object(g, 'frames', fake):
            pic = game('G1', 512)
            self.assertEqual((pic.size, pic.mode), ((1080, 1080), 'RGB'))
            pic.putpixel((0, 0), (0, 0, 0))
            self.assertEqual(game('G1', 512).getpixel((0, 0)), (9, 8, 7))
            game('G1', 768)
            game('G3', 256)
            with self.assertRaisesRegex(ValueError, 'Unplanned'):
                game('G1', 256)
            game.close()
        self.assertEqual(starts, [('a', 512), ('b', 256)])
        self.assertEqual(closed, ['a', 'b'])
        self.assertEqual(game.seen, {0, 1, 8})

    def test_bad_time_missing_frame_and_both_digests(self):
        for changed, tick in [('full', 512), ('crop', 512), ('clock', 768), ('missing', None)]:
            row = dict(self.shape, frame=0, clip='a')
            if changed in ('full', 'crop'):
                row[changed] = '0'*64
            game = g.Reader({('G1', 512): row})
            def fake(clip, start):
                if tick is not None:
                    yield ColorFrame(tick)
            with self.subTest(changed=changed), patch.object(g, 'frames', fake), self.assertRaises(ValueError):
                game('G1', 512)
            self.assertIsNone(game.cursor)
            self.assertFalse(game.seen)


if __name__ == '__main__':
    unittest.main()
