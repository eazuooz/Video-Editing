from copy import deepcopy
import unittest

from catalog_edit import english_report, segments
from compact_english import FILE, options
from series import P, read


def draft(n):
    return read(P/f'drafts/{n}-pilot.json')['lines']


class CompactEnglish(unittest.TestCase):
    def test_all_originals_and_proposals(self):
        count = 0
        for n, pairs in read(FILE)['episodes'].items():
            for en, row in pairs.items():
                choice = options(int(n), [dict(row, en=en)])
                self.assertEqual(choice, {en:row['short']})
                count += 1
        self.assertEqual(count, 237)
        for n in range(110,133):
            rows = draft(n)
            self.assertEqual(set(options(n, rows)), {r['en'] for r in rows if len(r['en'])>36})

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
