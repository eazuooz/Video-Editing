"""Read-only tests. Geometry checks use synthetic counters, never captured frames."""
from copy import deepcopy
import unittest
from unittest.mock import Mock, patch
import checks122 as checks
import guide122 as guide
import score122 as score


def sample(row,frame=0):
    v=row['view']
    readings=[]
    for panel in (0,1):
        q=score.expected(row)
        kind=('mesh' if v==8 else 'map') if panel else ('cab' if v>=15 else 'train')
        a=[0]*22
        if kind=='mesh':
            a[6]=500
            a[10]=1200
        else:
            a[1]=500 if kind!='cab' else 0
            a[3]=120
            a[7]=1200
            a[5]=1000 if row['id']>=57 else 0
            a[8]=500 if kind=='cab' and row['id']>=57 and q['front']<16 else 0
            for j in range(q['trees']):
                a[10+j]=200
            for j in range(q['completed'] if kind=='map' and v>=15 else 6 if q['showNext'] else 0):
                a[16+j]=200
        a[0]=1080*540-sum(a)
        readings.append(dict(frame=frame,panel=panel,kind=kind,state=q,visible=a,
                             marks=score.map_marks(row,q) if kind=='map' else [],
                             **{k:row[k] for k in ('id','view','tick','mode','index')}))
    return readings


def frames(v):
    return [score.expected(p) for p in score.pilot() if p['view']==v]


class TestRailway(unittest.TestCase):
    def test_timing_and_coverage(self):
        rows=list(score.pilot())
        order=[(s['id'],s['tick']) for s in rows]
        self.assertEqual(sorted(set(order)),order)
        self.assertEqual({s['id'] for s in rows},set(range(4,54))|set(range(56,69)))
        self.assertEqual(len(rows),168)
        self.assertTrue(set(score.KEYS)<=set(order))
        for n,s in enumerate(rows):
            self.assertEqual(checks.assess(s,n,sample(s,n))[1],[])
        for i,t in ((54,30),(3,0),(14,-1),(30,61),(50,.2)):
            with self.assertRaises(ValueError):
                score.pose(i,t)

    def test_simulated_hitch_uses_the_same_pose(self):
        first,held,recovered=[score.expected(score.pose(11,t)) for t in (14,27,28)]
        self.assertAlmostEqual(first['front'],held['front'])
        self.assertGreater(held['reference']-held['front'],1.6)
        self.assertEqual((recovered['trees'],recovered['lateMs']),(6,0))
        self.assertGreater(recovered['front'],held['reference'])

    def test_budget(self):
        for v,totals in {5:[12,14,16,18,20,22,24],6:[16,16,16],7:[23,16,16],8:[23],9:[15,16,16,16]}.items():
            ticks={p['index']:score.expected(p) for p in score.pilot() if p['view']==v}
            self.assertEqual([q['total'] for q in ticks.values()],totals)
            self.assertEqual(sum(q['mesh'] for q in ticks.values()),7 if v>=7 else 0)
            for q in ticks.values():
                self.assertEqual(q['late'],q['total']*60>1000)

    def test_approach_same_probe(self):
        for v,n in ((11,6),(12,2)):
            path={p['index']:score.expected(p) for p in score.pilot() if p['view']==v}
            self.assertEqual([-q['front'] for q in path.values()],[11,9,11,9,11,9,11,13])
            self.assertEqual(path[7]['changes'],n)
            self.assertEqual(path[6]['active'],v==12)
            self.assertFalse(path[7]['active'])

    def test_pool(self):
        remove,keep=frames(13),frames(14)
        self.assertEqual((remove[-1]['created'],keep[-1]['created'],keep[-1]['reused']),(24,6,18))
        self.assertEqual(len({i for q in remove for i in q['ids']}),24)
        self.assertTrue(all(q['ids']==list(range(6)) for q in keep))
        self.assertTrue(all(q['trees']+q['stored']==6 for q in keep))
        self.assertEqual({q['stored'] for q in keep},{0,6})

    def test_cover_and_reveal(self):
        for v,n,early,gap in ((16,8,0,0),(17,4,0,2),(18,4,2,0)):
            path={p['index']:score.expected(p) for p in score.pilot() if p['view']==v}
            self.assertEqual(path[0]['completed'],early)
            self.assertEqual(sum(q['covered'] for q in path.values()),n)
            self.assertFalse(any(q['showNext'] for k,q in path.items() if k<=n))
            self.assertEqual(path[n+1]['missing'],gap)
            self.assertEqual(path[n+1]['showNext'],gap==0)
            self.assertTrue(all(q['covered']==(0<=q['front']<16) for q in path.values()))

    def test_detect_bad_readings(self):
        p=score.pose(60,60)
        rows=sample(p)
        for field,value in [('state',dict(rows[1]['state'],completed=7)),('marks',[0]*9),
                            ('frame',4),('panel',0),('visible',[0]*22)]:
            bad=deepcopy(rows)
            bad[1][field]=value
            with self.assertRaises(ValueError):
                checks.assess(p,0,bad)
        rows[0]['visible'][16]+=2
        rows[0]['visible'][0]-=2
        self.assertTrue(checks.assess(p,0,rows)[1])

    def test_phone_text(self):
        # Check font metrics at every pose and both languages without rasterizing
        # an image, compositing footage or saving any artifacts.
        rgb=Mock(size=(1080,1080))
        draw=Mock()
        draw.textbbox.side_effect=lambda xy,s,font,anchor: tuple(
            round(z+xy[j%2]) for j,z in enumerate(font.getbbox(s,anchor=anchor)))
        with patch.object(guide.Image,'new') as image,patch.object(guide.ImageDraw,'Draw',return_value=draw):
            for row in score.pilot():
                logs=sample(row)
                for lang in ('ko','en'):
                    guide.panel(rgb,row,logs,lang)
                draw.reset_mock()
            image.assert_called_with('RGB',(984,984),guide.INK)
            guide.contact_sheet([Mock(size=(984,984)) for _ in range(12)])
            image.assert_called_with('RGB',(1500,1125),guide.INK)
        with self.assertRaises(ValueError):
            guide.titles(score.pose(8,0),'fr')
