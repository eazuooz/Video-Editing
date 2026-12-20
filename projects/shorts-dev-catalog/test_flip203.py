"""State, independent-clock, geometry and colour controls for the courier maze."""
import json
import unittest

import flip203 as lab


class Maze(unittest.TestCase):
    def test_one_update_per_clock_and_two_views(self):
        s=lab.START
        for tick in range(lab.END+1):
            for case in ('pixel','solid','cut','fade'):
                f=lab.frame(case,tick)
                self.assertEqual(f['pixel'],s._asdict())
                self.assertEqual(f['solid'],s._asdict())
                self.assertEqual(f['shown'],s._asdict())
                for j,k in enumerate(('pixel','solid')):
                    self.assertEqual(f['centre'][k]['part'],'roof')
                    self.assertEqual(f['centre'][k]['rgb'],list(lab.ROOF[j]))
            s=lab.advance(s)
        self.assertEqual(lab.report()['matching'],241)

    def test_motion_door_and_contact(self):
        for t in range(lab.END+1):
            s=lab.frame('cut',t)['shown']
            x,z=s['x'],s['z']
            self.assertEqual(x,min(1800,max(-1800,(t-120)*30)))
            self.assertEqual(z,min(0,(t-60)*30)+max(0,(t-180)*30))
            self.assertEqual(s['hp'],3 if t<123 else 2)
            self.assertEqual(s['latched'],t>=135)
            self.assertEqual(s['door'],max(0,min(1800,(t-135)*120)))
            for rect in (*lab.WALLS,lab.shutter(s['door'])):
                self.assertGreaterEqual(lab.distance2(x,z,rect),lab.RADIUS**2)
        # Closed-door counterfactual: the next centre step would cross the face.
        touch=lab.State(152,960,0,2,False,0)
        self.assertEqual(lab.advance(touch).x,960)
        opened=touch._replace(latched=True,door=1800)
        self.assertEqual(lab.advance(opened).x,990)
        self.assertEqual(lab.distance2(0,0,(30,40,60,90)),2500)

    def test_skipped_simulation_steps_on_one_copy_only(self):
        for t in range(lab.END+1):
            f=lab.frame('drift',t)
            held=min(30,max(0,t-60))
            self.assertEqual(f['pixel'],lab.frame('cut',t)['shown'])
            self.assertEqual(f['solid'],lab.frame('cut',t-held)['shown'])
            self.assertEqual(f['shown'],f['pixel'] if t<150 else f['solid'])
        a,b=lab.report()['drift']
        self.assertEqual((a['x'],a['hp'],a['door']),(870,2,1680))
        self.assertEqual((b['x'],b['hp'],b['door']),(0,3,0))
        good=lab.report()['cut'][1]
        self.assertEqual((good['x'],good['hp'],good['door']),(900,2,1800))
        sample=lab.frame('drift',150)['centre']
        self.assertEqual((sample['x'],sample['z']),(900,0))
        self.assertEqual(sample['pixel']['part'],'roof')
        self.assertEqual(sample['solid']['part'],'floor')
        self.assertEqual(lab.probe('drift',150,0,0)['solid']['part'],'roof')

    def test_output_sampling_and_animation(self):
        view=lab.probe('solid',0,-1624,-1624)
        self.assertEqual(view['pixel']['part'],'roof')
        self.assertEqual(view['solid']['part'],'floor')
        self.assertEqual(lab.probe('fade',0,-1600,-1800)['solid']['part'],'rim')
        for t in (0,123,135,149,150,180,240):
            for style in ('pixel','solid'):
                wall=lab.probe('cut',t,0,960)[style]
                self.assertEqual((wall['part'],wall['height']),('wall',720))
        q=lab.probe('fade',120,1260,0)
        r=lab.probe('fade',150,1260,0)
        for style in ('pixel','solid'):
            self.assertEqual(q[style]['part'],'door')
            self.assertEqual(r[style]['part'],'floor')
            self.assertEqual(lab.probe('pixel',150,1260,1800)[style]['part'],'door')
            plate=lab.probe('pixel',134,450,-480)[style]
            after=lab.probe('pixel',135,450,-480)[style]
            self.assertEqual(plate['part'],'plate')
            self.assertNotEqual(plate['rgb'],after['rgb'])
            self.assertEqual(lab.probe('solid',135,90,-480)[style]['part'],'heat')

    def test_mix_and_cut_are_display_only(self):
        self.assertEqual(lab.frame('cut',149)['weight60'],0)
        self.assertEqual(lab.frame('cut',150)['weight60'],60)
        self.assertEqual([r['rgb'] for r in lab.report()['fade']],
                         [[240,160,48],[192,172,92],[144,184,136],[96,196,180],[48,208,224]])
        self.assertEqual(lab.mix([0,1,2],[1,2,3],30),[1,2,3])
        for t in range(lab.END+1):
            f=lab.frame('fade',t)
            w=f['weight60']
            self.assertEqual(w,min(60,max(0,t-120)))
            self.assertEqual(f['centre']['rgb'],lab.mix(*lab.ROOF,w))
            self.assertEqual(f['centre']['rgb'],lab.mix(*lab.ROOF[::-1],60-w))
        p=lab.probe('fade',150,0,960)
        self.assertEqual(p['rgb'],[84,93,137])

    def test_inputs_and_json(self):
        for k,t in [('other',0),('cut',True),('drift',-1),('solid',241),('pixel',2.0),([],0)]:
            with self.assertRaises(ValueError):
                lab.frame(k,t)
        for w in (-1,61,True,.5):
            with self.assertRaises(ValueError):
                lab.mix(*lab.ROOF,w)
        for a in ([0,1,256],[0,-1,0],[0,1],[0,1,False]):
            with self.assertRaises(ValueError):
                lab.mix(a,lab.ROOF[0],30)
        with self.assertRaises(ValueError):
            lab.probe('solid',60,3000,0)
        for data in (lab.report(),lab.frame('cut',100),lab.frame('drift',150)):
            self.assertEqual(data,json.loads(json.dumps(data,allow_nan=False)))
        f=lab.frame('cut',123)
        f['pixel']['hp']=9
        f['centre']['solid']['rgb'].clear()
        self.assertEqual(f['solid']['hp'],2)
        self.assertEqual(lab.frame('cut',123)['pixel']['hp'],2)
        self.assertEqual(lab.frame('cut',123)['centre']['solid']['rgb'],list(lab.ROOF[1]))


if __name__=='__main__':
    unittest.main()
