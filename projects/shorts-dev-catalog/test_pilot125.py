"""Synthetic readbacks and type measurements only. No image or video is created."""
from copy import deepcopy
from unittest.mock import Mock, patch
import unittest
import checks125 as checks
import guide125 as guide
import score125 as score


def sample(row,frame=0):
    readings=[]
    for j in (0,1):
        q=score.expected(row)
        marks=score.projection(row,q,j)
        for record in [q,*q['legs']]:
            for key,value in list(record.items()):
                if isinstance(value,list) and len(value)==3:
                    record[key]=dict(zip('xyz',value))
        a=[2000]*16
        a[9]=0
        a[0]=1080*540-sum(a[1:])
        readings.append(dict(frame=frame,panel=j,kind=score.kind(row,j),marks=marks,state=q,
                             visible=a,**{k:row[k] for k in ('id','tick','view','clock')}))
    return readings


class TestWalker(unittest.TestCase):
    def test_sequence(self):
        rows=list(score.pilot())
        order=[(r['id'],r['tick']) for r in rows]
        self.assertEqual(len(order),168)
        self.assertEqual(order,sorted(set(order)))
        self.assertTrue(set(score.KEYS)<=set(order))
        self.assertEqual(set(score.VIEWS),set(range(4,33))|set(range(35,63)))
        probes=[]
        for i,row in enumerate(rows):
            probe,flags=checks.assess(row,i,sample(row,i))
            self.assertEqual(flags,[],row)
            probes.append(probe)
        pairs=checks.comparisons({k:i for i,k in enumerate(order)},probes)
        self.assertEqual(pairs['slip'],[12,0])
        self.assertEqual(pairs['edgeGap'],[-2,12])

    def test_trigger_to_second_tripod(self):
        r=[score.pose(i,t) for i,t in ((22,0),(22,60),(26,60),(27,60),(32,20))]
        self.assertEqual([p['clock'] for p in r],[23,24,32,40,48])
        q=[score.expected(p) for p in r]
        self.assertEqual([p['lag'] for p in q],[11.5,12,4,-4,0])
        self.assertEqual([p['goal'][0] for p in q],[48,72,72,72,72])
        self.assertEqual(q[3]['body'][0]-q[1]['body'][0],8)
        for event,group in ((q[1],{'LF','RM','LR'}),(q[4],{'RF','LM','RR'})):
            self.assertEqual({l['name'] for l in event['legs'] if l['phase']=='launch'},group)

    def test_two_solutions(self):
        a,b=[score.expected(score.pose(i,30)) for i in (48,49)]
        self.assertLess(a['legs'][0]['knee'][1],b['legs'][0]['knee'][1])
        for p in (a,b):
            l=p['legs'][0]
            for k,n in [('upper',30),('lower',40),('requested',50),('angle',90)]:
                self.assertAlmostEqual(l[k],n)
            self.assertEqual(l['foot'],[48,0,46])
        for u,w in zip(a['other'],b['legs'][0]['knee']):
            self.assertAlmostEqual(u,w)

    def test_loss_of_contact_and_recovery(self):
        straight=score.expected(score.pose(52,30))['legs'][0]
        self.assertEqual(straight['foot'],[66,6,46])
        self.assertFalse(straight['contact'])
        self.assertEqual(straight['gap'],-2)
        safe=score.expected(score.pose(54,45))['legs'][0]
        self.assertGreater(safe['foot'][0],66)
        self.assertEqual(safe['gap'],12)
        self.assertFalse(safe['contact'])
        self.assertTrue(score.expected(score.pose(55,60))['legs'][0]['contact'])
        failed,end=[score.expected(score.pose(59,t))['legs'][0] for t in (0,60)]
        self.assertEqual(failed['target'],end['target'])
        self.assertEqual((failed['requested'],failed['miss'],failed['contact']),(80,10,False))
        self.assertEqual(end['foot'],failed['target'])
        self.assertTrue(end['contact'])

    def test_malformed(self):
        for i,t in ((33,30),(3,30),(63,30),(12,False),(5,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        r=score.pose(52,30)
        with self.assertRaises(ValueError):
            score.expected(dict(r,clock=37))
        base=sample(r)
        for key,value in [('clock',35),('marks',[0]*38),('visible',[0]*16),('panel',0)]:
            logs=deepcopy(base)
            logs[1][key]=value
            with self.assertRaises(ValueError):
                checks.assess(r,0,logs)
        logs=deepcopy(base)
        logs[1]['state']['legs'][0]['gap']=0
        with self.assertRaises(ValueError):
            checks.assess(r,0,logs)
        a=base[1]['visible']
        a[0]+=a[7]
        a[7]=0
        self.assertTrue(checks.assess(r,0,base)[1])
        r=score.pose(4,0)
        logs=sample(r)
        for j in (1,0):
            a=logs[j]['visible']
            a[0]+=a[3]
            a[3]=0
            self.assertEqual(bool(checks.assess(r,0,logs)[1]),j==0)

    def test_phone_labels(self):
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
            guide.titles(score.pose(5,30),'es')
