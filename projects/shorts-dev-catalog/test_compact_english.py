from copy import deepcopy
import unittest

from catalog_edit import english_report, segments
from compact_english import SOURCES, options, source
from series import P, read


def draft(n):
    return read(P/f'drafts/{n}-pilot.json')['lines']


class CompactEnglish(unittest.TestCase):
    def test_all_originals_and_proposals(self):
        self.assertIsNone(source(109))
        self.assertIsNone(source(205))
        for episodes, path, pin in SOURCES:
            rows = read(path)['episodes']
            self.assertTrue(set(rows) <= set(map(str, episodes)))
            total = sum(len(v) for v in rows.values())
            self.assertEqual(total, {110:237, 133:352, 151:367, 169:488, 187:527}[episodes.start])
            for n in episodes:
                self.assertEqual(source(n), (path, pin))
                lines = draft(n)
                expected = {r['en'] for r in lines if len(r['en']) > 36}
                variants = rows.get(str(n), {})
                self.assertEqual(options(n, lines),
                                 {key:variants[key]['short'] for key in expected})
                # Some episodes also have revised drafts. Check those exact cues too.
                for key, row in variants.items():
                    cue = dict(row, en=key)
                    self.assertEqual(options(n, [cue]), {key:row['short']})

    def test_unchanged_tracks_and_speed_hold(self):
        rows = draft(114)
        before = deepcopy(rows)
        # Synthetic durations. The first cue deliberately has too little time.
        timeline = dict(cues=[],frames=0)
        for row in rows:
            frames = 10 if row['id']==1 else 120
            timeline['cues'].append(dict(id=row['id'],shot=row['shot'],start=timeline['frames'],count=frames))
            timeline['frames'] += frames
        result = segments(rows, timeline, options(114, rows))
        self.assertEqual(rows,before)
        self.assertEqual([r['ko'] for r in result],[r['ko'] for r in rows])
        self.assertEqual(result[-1]['end'],timeline['frames'])
        self.assertEqual(result[0]['end'],10)
        self.assertEqual(english_report(result,rows)['holds'],[1])

    def test_stale_or_ambiguous(self):
        first = draft(114)[0]
        self.assertTrue(options(114,[first]))
        for k in ('id','ko','shot','en'):
            changed = dict(first, **{k:'different'})
            self.assertFalse(options(114,[changed]))
        self.assertFalse(options(114,[first,dict(first, id=2)]))
        self.assertFalse(options(109,[first]))
