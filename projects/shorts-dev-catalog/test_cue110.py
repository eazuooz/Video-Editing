"""Attic timing tests. In-memory durations only. No plan, capture or audio is written."""
from copy import deepcopy
import unittest

import catalog_edit as cut
import cue110 as cue
from series import read


def fixture():
    draft = cue.script()
    log = read(cue.flight.LOG)
    observed = read(cue.flight.STUDY)['frameReview']['shots']
    game = {}
    for key,row in log['shots'].items():
        part = dict(window=key,pts=list(row['pts']),viewport=row['viewport'],anchors=observed[key]['anchors'])
        game[key] = dict(clip=log['clip'],sha256=log['source'],start=row['start'],end=row['end'],
                         cuts=[part],localScopeChecked=True,confirmed=True,sourceAudio=False,
                         frames=len(part['pts']))
    plan = dict(n=110,clip=log['clip'],lines=draft['lines'],gameShots=game,status='locked')
    items,checks,transcripts = [],[],[]
    for row in draft['lines']:
        i = row['id']
        digest = f'{i:064x}'
        samples = 36000+i
        items.append(dict(id=i,shot=row['shot'],sampleRate=24000,samples=samples,
                          file=f'c{i:03}.wav',sha256=digest))
        checks.append(dict(id=i,seconds=samples/24000,firstActiveMs=10,lastActiveMs=1450,
                           expected=row['ko'],sha256=digest))
        transcripts.append(dict(scene=f'c{i:03}',audio_sha256=digest,words=[
            dict(text='시작',timestamp=[.02,.58]),
            dict(text='예순네' if i==52 else '중간',timestamp=[.69,1.08]),
            dict(text='끝',timestamp=[1.10,1.46])]))
    return plan,dict(items=items),dict(items=checks),transcripts,log


class AtticTiming(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = fixture()
        cls.job = cue.build(*cls.args)

    def test_boundaries(self):
        job = self.job
        self.assertEqual(job['gameFrames'],564)
        self.assertEqual(job['nativeImages'],1074)
        for c in job['cues']:
            self.assertEqual(c['samples']+c['silence'],400*c['count'])
            self.assertGreaterEqual(c['silence'],400*c['lead'])
            if c['id'] in cue.flight.MOVING:
                self.assertEqual(set(c['clockFrames']),set(range(61)))
            if c['id'] in cue.flight.HOLDS:
                self.assertEqual(set(c['clockFrames']),{30})
        row = job['cues'][51]
        self.assertEqual(row['changes']['changeTo64'],dict(word=1,frame=41))
        self.assertEqual(row['clockFrames'][40:42],[29,30])
        self.assertEqual(job['cues'][36]['changes']['event']['tick'],57)
        self.assertEqual(job['cues'][24]['changes']['event']['tick'],55)
        self.assertEqual(job['cues'][55]['changes']['event']['tick'],56)

    def test_not_a_substring_or_guess(self):
        for invalid in ['예순','예순네번째','164','6.4','네','64.5']:
            with self.assertRaises(ValueError):
                cue.row_change([(1,invalid,61,90)])
        self.assertEqual(cue.row_change([(2,'예순',55,61),(3,'네',62,70)]),(2,55))
        with self.assertRaises(ValueError):
            cue.row_change([(2,'64',55,61),(3,'예순네',62,70)])
        with self.assertRaises(ValueError):
            cue.motion(52,94,dict(start=1,release=85),[(1,'64',21,45)])
        with self.assertRaises(ValueError):
            cue.motion(6,94,dict(start=12,release=70),[])

    def test_invalid_narration_and_clips(self):
        args = deepcopy(self.args)
        args[3][25]['words'][1]['timestamp'] = [.7,.7]
        with self.assertRaises(ValueError):
            cue.build(*args)
        args = deepcopy(self.args)
        args[0]['gameShots']['G1']['cuts'][0]['pts'][5] += 1
        with self.assertRaises(ValueError):
            cue.build(*args)
        with self.assertRaises(ValueError):
            cue.insert('G1',{1:100,2:105},self.args[2]['items'])

    def test_bilingual_story_cards(self):
        draft = cue.script()
        self.assertEqual(len(draft['short']),59)
        for row in draft['lines']:
            hint = draft['breaks'].get(str(row['id']))
            lines,size,_ = cut.subtitle_lines(row['ko'],hint)
            self.assertEqual(' '.join(lines),row['ko'])
            self.assertEqual(size,49)
            if hint:
                self.assertEqual(lines[0],hint)
            self.assertLess(len(draft['short'][row['en']]),len(row['en']))
            self.assertLessEqual(len(row['en']),36)
            cut.label(draft['header'],draft['questions'][row['shot']],row['ko'],hint)


if __name__=='__main__':
    unittest.main()
