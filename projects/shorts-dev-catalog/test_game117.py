"""Use pinned JSON and synthetic cue clocks only. Never open, hash or decode a movie."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import game117 as g
import revised_game


def fixture(plan,trim=0):
    # One synthetic frame clock for the original full windows and shorter cuts.
    counts = {1:100-trim,2:100,3:160-trim,29:120-trim,30:120,31:120-trim,
              70:180-trim,71:240-trim}
    starts = {name:shot['cuts'][0]['sourceFrames'][0]+trim for name,shot in plan['gameShots'].items()}
    cues,game,cursor = [],0,0
    for row in plan['lines']:
        i,name = row['id'],row['shot']
        count = counts.get(i,1)
        c = dict(id=i,shot=name,start=cursor,count=count)
        if name in starts:
            shot = plan['gameShots'][name]
            anchor, = shot['anchors']
            src = starts[name]
            # Unobserved words need not coincide with a field-study sample.
            pos = anchor['sourceFrame'] if i==anchor['id'] else src+2
            at = cursor+pos-src
            phrase = plan['wordCandidates'][i-1]['phrase']
            words = phrase.split()
            c.update(sourcePts=list(range(src*256,(src+count)*256,256)),sourceSha=shot['sha256'],
                     viewport=shot['cuts'][0]['viewport'].copy(),sourceFrame=pos,sourceAudio=False,
                     firstWord=0,afterWord=len(words),start48=cursor*800,end48=(cursor+count)*800,
                     anchorFrame=at,captionStart=cursor,captionEnd=cursor+count,
                     changes=dict(phrase=phrase,words=words,firstWord=0,afterWord=len(words),
                                  start48=at*800,end48=(at+1)*800,frame=at))
            starts[name] += count
            game += count
        cues.append(c)
        cursor += count
    return dict(n=117,plan=g.PLAN,fps=60,frames=cursor,cues=cues,gameFrames=game,
                engineFrames=cursor-game,sourceAudio=False,localReviewOnly=True)


class Game117(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = g._read(g.binding.PLAN,g.PLAN)
        cls.log = g._records(cls.plan)

    def test_full_windows_and_trimmed_run_use_archived_pixels(self):
        self.assertIs(g.Reader,revised_game.Reader)
        for trim in (0,20):
            job = fixture(self.plan,trim)
            rows = g.index(job,self.plan,self.log)
            self.assertEqual(len(rows),1140-6*trim)
            self.assertEqual(len(set(r['frame'] for r in rows.values())),len(rows))
            for name,tag,x,cue,frame in [('G1','G1',420,2,29143),('G2','G2',420,29,36637),
                                         ('G3','G3c',260,70,23394)]:
                raw = self.log['shots'][tag]
                r = rows[name,frame*256]
                self.assertEqual((r['id'],r['frame']),(cue,job['cues'][cue-1]['anchorFrame']))
                self.assertEqual(r['viewport'],(x,0,x+1080,1080))
                i = frame-raw['firstFrame']
                self.assertEqual((r['sourceIndex'],r['crop'],r['full']),
                                 (i,raw['pixels'][i],raw['fullFrameHashes'][i]))
                self.assertNotIn((name,(raw['endExclusive']-trim)*256),rows)
            self.assertNotEqual(rows['G3',23394*256]['crop'],self.log['shots']['G3']['pixels'][114])
            self.assertEqual({k for k,v in rows},set(g.TARGETS))

    def test_prepare_hashes_one_local_copy_only_after_checking_job(self):
        calls = []
        def mock_hash(path):
            if path.suffix=='.mp4':
                calls.append(path)
                return self.log['source'] if len(calls)==1 else '0'*64
            return actual(path)
        actual = g.sha
        job = fixture(self.plan)
        with patch.object(g,'sha',mock_hash), patch.object(revised_game,'frames',side_effect=AssertionError):
            for field,value in [('n',116),('plan','0'*64),('fps',30),('sourceAudio',True),
                                ('localReviewOnly',False),('gameFrames',1139)]:
                with self.assertRaises(ValueError):
                    g.prepare(dict(job,**{field:value}))
            self.assertEqual(calls,[])
            self.assertEqual(len(g.prepare(job)),1140)
            with self.assertRaisesRegex(ValueError,'Changed local game source'):
                g.prepare(job)
        self.assertEqual(calls,[g.SOURCE,g.SOURCE])

    def test_sliding_whole_continuous_cut_cannot_replace_observed_anchor(self):
        for name in g.TARGETS:
            j = fixture(self.plan,20)
            for c in j['cues']:
                if c['shot']==name:
                    c['sourceFrame'] += 1
                    c['sourcePts'] = [p+256 for p in c['sourcePts']]
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,'Missed reviewed event'):
                g.index(j,self.plan,self.log)

    def test_wrong_crop_word_track_or_demo_rejected(self):
        for i,field,bad in [(70,'viewport',[420,0,1080,1080]),(70,'window','G3b'),(70,'shot','G3c'),
                            (1,'sourceSha','0'*64),(1,'sourceAudio',True),(3,'sourceFrame',29143),
                            (2,'start',101),(29,'anchorFrame',0),(31,'count',119),(32,'sourcePts',[256])]:
            j = fixture(self.plan)
            j['cues'][i-1][field] = bad
            with self.subTest(i=i,field=field),self.assertRaises(ValueError):
                g.index(j,self.plan,self.log)
        for field,value in [('frame',0),('phrase','왼쪽'),('words',['왼쪽']),('afterWord',1),('end48',0)]:
            j = fixture(self.plan)
            j['cues'][69]['changes'][field] = value
            with self.subTest(field=field),self.assertRaises(ValueError):
                g.index(j,self.plan,self.log)

    def test_discontinuity_even_at_cue_boundary(self):
        for delta in (1,-256,256):
            j = fixture(self.plan)
            j['cues'][1]['sourcePts'][0] += delta
            with self.assertRaisesRegex(ValueError,'Outside cut'):
                g.index(j,self.plan,self.log)

    def test_unreviewed_edges_and_an_extra_anchor_cannot_be_declared(self):
        for field in ('anchors','window','pointerFrames'):
            p = deepcopy(self.plan)
            slot = p['gameShots']['G3']
            if field=='anchors':
                slot['anchors'].append(dict(slot['anchors'][0],id=71))
            elif field=='window':
                slot['cuts'][0]['window'] = 'G3'
            else:
                slot['pointerFrames'][1] += 1
            with self.subTest(field=field),self.assertRaises(ValueError):
                g._records(p)


if __name__=='__main__':
    unittest.main()
