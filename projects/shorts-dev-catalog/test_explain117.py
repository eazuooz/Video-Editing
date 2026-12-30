import unittest
from PIL import Image
import explain117 as demo
import score117 as score


class ExposureGuideTests(unittest.TestCase):
    def test_spoken_numbers(self):
        for v,c,answer in [(2,8,'24장'),(2,9,'1/24초'),(3,11,'15°'),(4,16,'1/48초'),
                           (4,17,'7.5°'),(5,21,'30장'),(5,22,'12°'),(6,28,'모션 블러'),
                           (10,43,'16픽셀'),(10,44,'0픽셀'),(11,49,'60장'),(11,50,'6°'),
                           (12,52,'12°'),(13,59,'180°'),(14,61,'1/60초'),
                           (14,62,'1/120초'),(15,64,'90°'),(15,65,'1/120초')]:
            for i in range(score.CUES[v-1][0]-1,c):
                self.assertNotIn(answer,''.join(demo.labels(v,i)))
            self.assertIn(answer,''.join(demo.labels(v,c)))

    def test_tracking_one_post(self):
        prev=None
        for tick in range(61):
            row=score.pose(37,tick)
            x=demo.post_marker(row)
            self.assertEqual((x-score.validate(row)[0]['post'])%288,0)
            if prev is not None:
                self.assertEqual(prev-x,32 if tick%2==0 else 0)
            prev=x

    def test_match_only_the_same_exposure(self):
        a,b=Image.new('RGB',(1080,1080),'red'),Image.new('RGB',(1080,1080),'blue')
        for cue in (45,46):
            with self.assertRaises(ValueError):
                demo.panel(a,score.pose(cue,30),True,cue=cue,wrong=b)
            with self.assertRaises(ValueError):
                demo.panel(a,score.pose(43,30),True,cue=cue)
            frame=demo.panel(a,score.pose(43,30),True,cue=cue,wrong=b)
            self.assertEqual(frame.getpixel((276,768)),(0,0,255))
            self.assertEqual(frame.getpixel((708,768)),(255,0,0))
        self.assertEqual(score.pose(40,30)['lanes'],score.pose(43,30)['lanes'])
        self.assertNotEqual(score.pose(40,30)['lanes'],score.pose(46,30)['lanes'])

    def test_before_90_degree_shutter(self):
        def exposures(cue,spoken):
            row=score.pose(demo.source_cue(cue,spoken),30)
            return [p['sweep'] for p in score.validate(row)]
        self.assertEqual(exposures(63,True),[6,3])
        self.assertEqual(exposures(64,False),[6,3])
        self.assertEqual(exposures(64,True),[3,3])
        self.assertEqual(exposures(65,True),[3,3])

    def test_all_boundaries(self):
        raw=Image.new('RGB',(1080,1080))
        for i in score.VIEWS:
            for state in (False,True):
                frame=demo.panel(raw,score.pose(demo.source_cue(i,state),30),state,cue=i,wrong=raw)
                self.assertEqual(frame.size,(984,984))
        self.assertEqual(raw.getbbox(),None)


if __name__=='__main__':
    unittest.main()
