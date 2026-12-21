import unittest
import decode114 as verify
import mixed114 as words


class VerifyTank(unittest.TestCase):
    def test_cover_and_both_edges(self):
        self.assertEqual(verify.pointer(dict(shot='G1',sourceIndex=37,point=[914,587])),(651,906))
        for shot,first,end,xy in [('G1',24,72,[914,587]),('G2',48,90,[958,493])]:
            for index in (first-1,first,end-1,end):
                show=first<=index<end
                row=dict(shot=shot,sourceIndex=index,point=xy if show else None)
                self.assertEqual(bool(verify.pointer(row)),show)
                with self.assertRaises(ValueError):
                    verify.pointer(dict(row,point=None if show else xy))
        with self.assertRaises(ValueError):
            verify.pointer(dict(shot='G1',sourceIndex=37,point=[716,491]))

    def test_clock_edges_and_source_pts(self):
        job=verify.assembly()
        self.assertEqual(job['engineFrames'],5685)
        for cue,edge in [(43,5426),(45,5669)]:
            row=job['cues'][cue-1]
            self.assertEqual(row['start']+row['changes']['frame'],edge)
            self.assertEqual(row['start']+row['clockFrames'].index(60),edge)
        pts=[p for c in job['cues']for p in c.get('sourcePts',[])]
        self.assertEqual(pts[::2],pts[1::2])
        self.assertEqual(len(set(pts)),160)
        self.assertEqual(pts[verify.COVER],96228132)

    def test_projection(self):
        state=dict(id=43,tick=60,view=10)
        wide=dict(state,panel=0,centreXY=[540,359],pictureXY=[540,260],switchXY=[540,359],
                  lampXY=[543,450],surfaceXY=[540,161])
        near=dict(wide,panel=1,surfaceXY=[540,-5])
        self.assertEqual(len(verify.camera_points(state,[wide,near])),7)
        for failed in (dict(wide,tick=59),dict(wide,centreXY=[540,-5])):
            with self.assertRaises(ValueError):
                verify.camera_points(state,[failed,near])
        with self.assertRaises(ValueError):
            verify.camera_points(state,[near,wide])

    def test_no_approval(self):
        record=dict(n=114,encoded='a',assembly='b',sources=verify.PINS,verifier=words.SOURCES['decode114.py'],
                    localReviewOnly=True,registered=False,decodedListening=False,publicUseConfirmed=False,
                    humanApproved=False,fullPlayback=False,images=[0]*94,checks=[0]*47,audio=dict(takes=[0]*47))
        words.identity(record,'a','b')
        for field in ('humanApproved','publicUseConfirmed','registered','fullPlayback'):
            with self.assertRaises(ValueError):
                words.identity(dict(record,**{field:True}),'a','b')
