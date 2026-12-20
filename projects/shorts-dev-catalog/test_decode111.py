import unittest
from types import SimpleNamespace
from unittest.mock import patch
import decode111 as verify
import readback111 as words


class VerifyBellows(unittest.TestCase):
    def test_arrow_exposures(self):
        for shot,frame,start,first,count in [('G1',0,9,39,52),('G2',3831,6,91,74),('G3',5021,16,57,80)]:
            for j in range(count):
                p=verify.pointer(dict(shot=shot,frame=frame+j,sourceIndex=first+j//2))
                self.assertEqual(bool(p),j>=start)
        self.assertEqual(verify.pointer(dict(shot='G1',sourceIndex=52,frame=26)),(728,536))

    def test_two_game_slots_are_one_picture(self):
        pair=[dict(frame=i,id=1,shot='G1',sourceIndex=39,sourcePts=4,phase=i,window='open')
              for i in range(2)]
        game=SimpleNamespace(cues=[1]*44,timeline={'frames':5420},plan={},pins={'marks':{'1':[[9,'hand']]}},
                             gameIndex={r['frame']:r.copy() for r in pair},poses=[],engine={'native':[]})
        with patch.object(verify.edit.f,'game',return_value={}),patch.object(verify.edit.rush,'layout',return_value=pair):
            t=verify.Tracking(game)
        c=dict(id=1,start=0,sourcePts=[4,4])
        self.assertEqual(t.positions(c,0),[])
        game.gameIndex[1]['phase']=0
        with self.assertRaises(ValueError):
            t.positions(c,1)
        game.gameIndex[1]['phase']=1
        self.assertEqual(t.positions(c,1),[])
        self.assertEqual(len(t.seen),1)
        with self.assertRaises(ValueError):
            t.positions(c,1)

    def test_invalid_projection(self):
        wide=dict(leftPalm=(450,420),rightPalm=(390,430))
        bottom=dict(leftWrist=(379,711),target=(205,730),leftHandle=(270,745))
        pose=dict(id=7,view=1)
        with patch.object(verify.edit.guide.score.ref,'geometry',side_effect=[wide,bottom]):
            self.assertEqual(verify.camera_points(pose)[-1],(187,665))
        with patch.object(verify.edit.guide.score.ref,'geometry',side_effect=[wide,dict(bottom,target=(190,510))]):
            with self.assertRaises(ValueError):
                verify.camera_points(pose)

    def test_no_approval(self):
        record=dict(n=111,encoded='a',assembly='b',sources=verify.PINS,verifier=words.SOURCES['decode111.py'],
                    localReviewOnly=True,registered=False,decodedListening=False,publicUseConfirmed=False,
                    humanApproved=False,fullPlayback=False,images=[0]*88,checks=[0]*44,audio=dict(takes=[0]*44))
        words.identity(record,'a','b')
        for field in ('humanApproved','publicUseConfirmed','registered','fullPlayback'):
            with self.assertRaises(ValueError):
                words.identity(dict(record,**{field:True}),'a','b')
