"""110. Pure metadata and synthetic clock checks. Never decode or touch the MP4."""
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import select110 as s


class ReplayCandidates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = s.read(s.CANDIDATES)
        cls.prior = cls.record['excluded']
        cls.items = cls.record['candidates']
        cls.index = s.read(s.D/'review/024/survey-n-K89JlUang-aa2c6a0b2b50.json')

    def candidate_windows(self):
        draft = s.read(s.P/'drafts/110-pilot.json')
        return {name:dict(s.window(item,self.prior,self.index),
                          holds=self.record['notes'][name]['holds'],
                          notes=self.record['notes'][name]['use'],
                          observe=draft['gameCandidates'][name]['observe'])
                for item in self.items for name in [item['shot']]}

    def test_read_only_mode_and_reserved_status(self):
        original = Path.open
        def check(path, mode='r', *args, **kwargs):
            self.assertIn(mode, ('r', 'rb'))
            self.assertIn(path.suffix, ('.json', '.jpg', '.py'))
            return original(path, mode, *args, **kwargs)
        with patch.object(Path, 'open', check), patch.object(s, 'reserve') as reserve, \
                patch.object(s.survey.Image, 'open') as image, patch('builtins.print'):
            if (s.P/'plans/110.json').exists():
                # After locking, even read-only selection must reject the obsolete candidates.
                for entry in (s.prepare,s.run):
                    with self.assertRaisesRegex(ValueError,'locked 110 edit supersedes'):
                        entry()
                cuts = self.candidate_windows()
            else:
                cuts = s.prepare()
                s.run()
            reserve.assert_not_called()
            image.assert_not_called()
        self.assertEqual(list(cuts), ['G1', 'G2'])
        self.assertEqual([(c['start'], c['end'], len(c['expectedPts']), c['viewport'][0])
                          for c in cuts.values()], [(20.15, 23.55, 204, 540), (43.9, 49.9, 360, 228)])
        self.assertEqual([c['cues'] for c in cuts.values()], [[1, 2], [30, 31, 32]])
        self.assertTrue(all(c['holds'] and not c['confirmed'] and 'pts' not in c for c in cuts.values()))
        self.assertEqual(len(self.prior), 10)
        used = {j for item in self.prior for j in range(*item['frames'])}
        self.assertEqual(len(used), 3399)
        upcoming = {p//s.STEP for cut in cuts.values() for p in cut['expectedPts']}
        self.assertEqual(len(upcoming), 564)
        self.assertTrue(used.isdisjoint(upcoming))

    def test_context_and_thumbnail_hints(self):
        for item in self.items:
            c = s.window(item, self.prior, self.index)
            pts = c['expectedPts']
            self.assertEqual(len(c['detailIndices']), 12)
            self.assertEqual([c['detailIndices'][0], c['detailIndices'][-1]], [0, len(pts)-1])
            self.assertEqual(len(set(s.context_indices(len(pts)))), 24)
            for sample in c['anchors']:
                self.assertIn(sample['local'], c['detailIndices'])
                self.assertEqual(sample['pts'], pts[sample['local']])
                for l, t, r, b in sample['approximateCropBoxes'].values():
                    self.assertTrue(0 <= l < r <= 1080 and 0 <= t < b <= 1080)
            for change in [dict(confirmed=True), dict(nominalCount=len(pts)+1),
                           dict(nominalPtsBounds=[pts[0], pts[-1]]), dict(anchors=item['anchors'][1:]),
                           dict(proposedViewport=[420, 0, 1080, 1080]), dict(gapAfter=1)]:
                self.assertRaises(ValueError, s.window, dict(item, **change), self.prior, self.index)

    def test_reject_overlap_including_six_frame_handles(self):
        for item in self.items:
            a, b = item['frames']
            for old in ([a-4, a+1], [b-1, b+1], [a+9, b-1], [a-s.GUARD, a], [b, b+s.GUARD]):
                self.assertRaises(ValueError, s.window, item, self.prior+[dict(frames=old)], self.index)
            extra = [dict(frames=[a-12, a-s.GUARD]), dict(frames=[b+s.GUARD, b+12])]
            c = dict(item, gapBefore=s.GUARD, gapAfter=s.GUARD)
            self.assertEqual(s.window(c, self.prior+extra, self.index)['firstFrame'], a)

    def test_silent_fhd_only(self):
        video = dict(type='video', width=1920, height=1080, average_rate=60, base_rate=60,
                     time_base=Fraction(1, s.SCALE))
        st = SimpleNamespace(**video)
        self.assertIs(s.video_stream(SimpleNamespace(streams=[st])), st)
        self.assertRaises(ValueError, s.video_stream, SimpleNamespace(streams=[st, 'audio']))
        for key, bad in [('type', 'audio'), ('width', 1280), ('height', 720), ('time_base', 1),
                         ('average_rate', Fraction(60000, 1001)), ('base_rate', 30)]:
            faulty = SimpleNamespace(**{**video, key: bad})
            self.assertRaises(ValueError, s.video_stream, SimpleNamespace(streams=[faulty]))

    def test_packet_order_distinct_from_presentation_order(self):
        timeline = list(range(0, s.TOTAL*s.STEP, s.STEP))
        mixed = timeline.copy()
        mixed[4:7] = mixed[4:7][::-1]
        a, b = s.check_packets(timeline), s.check_packets(mixed)
        self.assertEqual(a['presentationSha'], b['presentationSha'])
        self.assertNotEqual(a['demuxOrderSha'], b['demuxOrderSha'])
        for bad in (timeline[:-1], [0, *timeline], [None, *timeline[1:]], [256, *timeline[1:]]):
            self.assertRaises(ValueError, s.check_packets, bad)

    def test_reuse_rejects_an_altered_receipt_or_sheet(self):
        cuts = self.candidate_windows()
        shots = {}
        for name, cut in cuts.items():
            pts = cut['expectedPts']
            count = len(pts)
            hashes = [s.digest(t) for t in pts]
            handles = [dict(local=j, pts=pts[0]+j*s.STEP, full=hashes[0], crop=hashes[-1])
                       for j in [*range(-s.GUARD, 0), *range(count, count+s.GUARD)]]
            row = dict(**s.metadata(cut), pts=pts, fullFrameHashes=hashes, pixels=hashes,
                       adjacentEqualFrames=[], adjacentEqualCrops=[], context=handles,
                       edgeIndices=s.context_indices(count),
                       boundaryMatches=s.boundary_matches(handles, hashes, hashes),
                       fullLumaDelta96x54=[[j, 5] for j in range(1-s.GUARD, count+s.GUARD)])
            self.assertTrue(row['boundaryMatches']['entry']['full'])
            self.assertTrue(row['boundaryMatches']['exit']['crop'])
            for field, hashed in s.SHEETS:
                row[field] = f'{name}-{field}.jpg'
                row[hashed] = s.digest(row[field])
            shots[name] = row
        folder = Path('synthetic')
        identity = dict(selected=False)
        record = dict(**identity, shots=shots, shotsSha=s.digest(shots))
        with patch.object(s, 'read', return_value=record), patch.object(s, 'sha',
                          side_effect=lambda path: s.digest(path.name)):
            s.verify(folder, identity, cuts)
            shots['G1']['detailSha'] = '0'*64
            self.assertRaises(ValueError, s.verify, folder, identity, cuts)
            record['shotsSha'] = s.digest(shots)
            self.assertRaises(ValueError, s.verify, folder, identity, cuts)
            shots['G1']['detailSha'] = s.digest('G1-detail.jpg')
            shots['G2']['confirmed'] = True
            record['shotsSha'] = s.digest(shots)
            self.assertRaises(ValueError, s.verify, folder, identity, cuts)

    def test_synthetic_decode_guards_never_retime(self):
        for item in self.items:
            expected = s.window(item, self.prior, self.index)['expectedPts']
            timestamps = list(range(expected[0]-s.GUARD*s.STEP,
                                    expected[-1]+(s.GUARD+1)*s.STEP, s.STEP))

            def check(values, base=Fraction(1, s.SCALE)):
                fake = (SimpleNamespace(pts=t, time_base=base) for t in values)
                return [(j, f.pts) for j, f in s.checked_frames(fake, expected)]

            seen = check([0, *timestamps, timestamps[-1]+s.STEP])
            self.assertEqual([j for j, _ in seen], list(range(-s.GUARD, len(expected)+s.GUARD)))
            self.assertEqual([t for j, t in seen if 0 <= j < len(expected)], expected)
            self.assertRaises(ValueError, check, timestamps, Fraction(1, 60))
            for j in (0, s.GUARD-1, s.GUARD, len(timestamps)//2, len(timestamps)-s.GUARD-1,
                      len(timestamps)-s.GUARD, len(timestamps)-1):
                self.assertRaises(ValueError, check, timestamps[:j]+timestamps[j+1:])
                self.assertRaises(ValueError, check, timestamps[:j]+[None]+timestamps[j+1:])
            self.assertRaises(ValueError, check, timestamps[:30]+timestamps[29:])
            self.assertRaises(ValueError, check, timestamps[:30]+timestamps[31:29:-1]+timestamps[32:])
        self.assertEqual(s.duplicates(['a', 'a', 'b', 'a', 'a']), [1, 4])


if __name__ == '__main__':
    unittest.main()
