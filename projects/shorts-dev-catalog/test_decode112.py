import unittest
from types import SimpleNamespace
from unittest.mock import patch
import decode112 as verify
import readback112 as words


class VerifyMine(unittest.TestCase):
    def test_arrow_exposures(self):
        for window, bounds in [('G1', [(96,118)]), ('G2a', [(69,95),(128,140)]), ('G3', [])]:
            for i in range(200):
                p=verify.pointer(dict(window=window,sourceIndex=i))
                self.assertEqual(bool(p),any(a<=i<b for a,b in bounds))
        self.assertEqual(verify.pointer(dict(window='G1',sourceIndex=108)),(731,182))

    def test_two_game_slots_are_one_picture(self):
        pair=[dict(frame=i,id=1,shot='G1',sourceIndex=96,sourcePts=4,phase=i,window='G1')
              for i in range(2)]
        game=SimpleNamespace(cues=[1]*55,timeline={'frames':6340},plan={},
                             gameIndex={r['frame']:r.copy() for r in pair},poses=[],engine={'frames':[]})
        with patch.object(verify.edit.f,'game',return_value={}),patch.object(verify.edit.rush,'layout',return_value=pair):
            t=verify.Tracking(game)
        c=dict(start=0,sourcePts=[4,4])
        self.assertTrue(t.positions(c,0))
        game.gameIndex[1]['phase']=0
        with self.assertRaises(ValueError):
            t.positions(c,1)
        game.gameIndex[1]['phase']=1
        self.assertTrue(t.positions(c,1))
        self.assertEqual(len(t.seen),1)
        with self.assertRaises(ValueError):
            t.positions(c,1)

    def test_invalid_projection(self):
        top=dict(panel=0,kind='work',tip=[400,400],helmet=[300,100])
        bottom=dict(panel=1,kind='detail',track=[604,392])
        self.assertEqual(verify.camera_points([top,bottom],5)[-1],(622,866))
        with self.assertRaises(ValueError):
            verify.camera_points([bottom,top],5)
        with self.assertRaises(ValueError):
            verify.camera_points([top,dict(bottom,track=[-1,200])],5)

    def test_no_approval(self):
        record=dict(n=112,encoded='a',assembly='b',sources=verify.PINS,verifier=words.SOURCES['decode112.py'],
                    localReviewOnly=True,registered=False,decodedListening=False,publicUseConfirmed=False,
                    humanApproved=False,fullPlayback=False,images=[0]*110,checks=[0]*55,audio=dict(takes=[0]*55))
        words.identity(record,'a','b')
        for field in ('humanApproved','publicUseConfirmed','registered','fullPlayback'):
            with self.assertRaises(ValueError):
                words.identity(dict(record,**{field:True}),'a','b')
