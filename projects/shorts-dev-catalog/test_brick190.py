import unittest
import brick190 as tile


class Stone(unittest.TestCase):
    def test_directions(self):
        self.assertEqual(tile.sample(.08,.5,0,'lit')['rgb'],[52,128,230])
        self.assertEqual(tile.sample(.92,.5,0,'lit')['rgb'],[204,128,230])
        self.assertEqual(tile.sample(.5,.02,0,'lit')['rgb'],[128,52,230])
        self.assertEqual(tile.sample(.5,.5,0,'lit')['rgb'],[128,128,255])
        self.assertEqual(tile.normal(.16,.5),[0,0,1])

    def test_light(self):
        for t in range(61):
            r=tile.frame('lit',t)
            self.assertEqual(r['left']['percent'],tile.frame('lit',60-t)['right']['percent'])
            self.assertEqual(r['left'],tile.frame('reversed',t)['right'])
            self.assertEqual(r['mid'],tile.frame('plain',t)['right'])
            self.assertEqual(r['left']['rgb'],[52,128,230])
            self.assertEqual(tile.frame('sticker',t)['right'],tile.frame('plain',t)['left'])
        self.assertEqual([tile.frame('lit',t)['left']['percent']for t in (0,30,60)],[96,80,0])
        self.assertEqual(tile.frame('plain',0)['left']['percent'],60)

    def test_edge(self):
        self.assertEqual(tile.report()['edgeMm'],[125,304])
        for t in range(61):
            self.assertGreaterEqual(tile.frame('carved',t)['width'],tile.frame('turn',t)['width'])
            self.assertEqual(tile.frame('turn',t)['depth'],0)

    def test_input(self):
        for t in (0.1,-1,61,True):
            with self.assertRaises(ValueError):tile.frame('lit',t)
        with self.assertRaises(ValueError):tile.normal(3,0)
        with self.assertRaises(ValueError):tile.unit((0,0,0))
