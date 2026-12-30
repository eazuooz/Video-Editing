import unittest

import shutter_clock117 as clock


class ShutterClockTests(unittest.TestCase):
    def setUp(self):
        self.p = clock.takes_plan()
        self.phrases = clock.exposure_cues117.phrases(self.p)

    def cue(self,i,hit=50,count=124):
        return dict(self.p['lines'][i-1],start=0,count=count,captionStart=2,
                    captionEnd=count-1,anchorFrame=hit)

    def test_moving_poses_once_in_real_time(self):
        for i in clock.score117.VIEWS:
            ts = clock.ticks(self.cue(i))
            self.assertEqual(len(ts),124)
            self.assertTrue(all(b-a in (0,1) for a,b in zip(ts,ts[1:])))
            if clock.score117.VIEWS[i] in (1,6,8,9,10,11,12,16):
                self.assertEqual([(a,b) for a,b in zip(ts,ts[1:]) if a!=b], [(a,a+1) for a in range(59)])
            if i in (6,10,16,21,56):
                self.assertEqual(ts[50],30)
                self.assertEqual(ts[-1],60)

    def test_short_line_no_compression(self):
        ts = clock.ticks(self.cue(51,40,47))
        self.assertEqual(ts,[0]*40+list(range(7)))

    def test_stopped_camera(self):
        for i in (32,33):
            self.assertEqual(set(clock.ticks(self.cue(i))),{0})
        ts = clock.ticks(self.cue(34))
        self.assertEqual(ts[50],20)
        self.assertEqual(max(ts),40)

    def test_rates_not_merged(self):
        c = dict(self.cue(49),firstWord=0,afterWord=2,start48=0,end48=24000)
        clock.mark(c,[('서른장',200,4500),('예순장을',5000,8000)],self.phrases,0)
        self.assertLess(c['firstFrame'],c['anchorFrame'])
        c['afterWord']=1
        with self.assertRaises(ValueError):
            clock.mark(c,[('서른장예순장을',200,8000)],self.phrases,0)

    def group(self,name):
        record = self.p['gameShots'][name]
        return [dict(self.cue(i),start=j*60,count=60,anchorFrame=j*60+10,
                     changes={'phrase':self.phrases[i][0]}) for j,i in enumerate(record['cues'])]

    def test_three_observed_frames_at_their_words(self):
        for name,record in self.p['gameShots'].items():
            group = self.group(name)
            clock.attach_game(group,record)
            anchor, = record['anchors']
            cue, = [c for c in group if c['id']==anchor['id']]
            self.assertEqual(cue['sourcePts'][10],anchor['sourcePts'])
            pts = [f for c in group for f in c['sourcePts']]
            self.assertTrue(all(b-a==256 for a,b in zip(pts,pts[1:])))
            self.assertTrue(all(c['sourceAudio'] is False for c in group))
            if name=='G3':
                self.assertEqual(cue['viewport'],[260,0,1080,1080])

    def test_never_repeat_the_end_of_a_game_window(self):
        group = self.group('G3')
        group[-1]['count'] = 1200
        with self.assertRaises(ValueError):
            clock.attach_game(group,self.p['gameShots']['G3'])

    def test_no_missing_frames(self):
        group = self.group('G2')
        record = self.p['gameShots']['G2']
        del record['cuts'][0]['pts'][0]
        with self.assertRaises(ValueError):
            clock.attach_game(group,record)


if __name__=='__main__':
    unittest.main()
