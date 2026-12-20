"""Closed-world pixel, motion and input policy checks for the sprout."""
import json
import unittest

import pet177 as m


class Sprout(unittest.TestCase):
    def test_clipping_and_layer_order(self):
        self.assertEqual(m.frame('embedded',0)['window'],None)
        for t in range(m.END+1):
            clip,below,front=[m.frame(case,t) for case in ('embedded','behind','clear')]
            self.assertEqual(clip['ellipses'],front['ellipses'])
            self.assertEqual(below['ellipses'],front['ellipses'])
            self.assertEqual(front['center'],[60+3*t,144])
            self.assertEqual(front['visible'],front['pixels'])
            self.assertEqual(clip['visible']==0,t>=60)
            self.assertEqual(clip['visible']==clip['pixels'],t<=36)
            self.assertEqual(below['visible']==0,t<=36 or t>=84)
            if t<=60:
                self.assertEqual(clip['visible']+below['visible'],front['visible'])
        self.assertEqual([m.frame(k,48)['visible'] for k in ('embedded','behind','clear')],[1392,1443,2835])
        self.assertEqual(m.frame('behind',60)['visible'],2835)

    def test_raster_union_no_overdraw(self):
        for t in (0,48,60,72,100,120):
            scene=m.frame('clear',t)
            px,py=scene['center']
            pixels=set()
            for x,y,w,h,_ in scene['ellipses']:
                for i in range(-w,w+1):
                    for j in range(-h,h+1):
                        if (i/w)**2+(j/h)**2<=1+1e-12:
                            pixels.add((px+x+i,py+y+j))
            self.assertEqual(len(pixels),scene['pixels'])
            game=sum(24<=x<204 and 44<=y<234 for x,y in pixels)
            work=sum(276<=x<456 and 66<=y<234 for x,y in pixels)
            self.assertEqual(game,m.frame('embedded',t)['visible'])
            self.assertEqual(len(pixels)-game-work,m.frame('behind',t)['visible'])

    def test_frame_background_alpha_and_order(self):
        p=m.report()['probes']
        self.assertNotEqual(p['panel']['rim']['rgb'],p['bare']['rim']['rgb'])
        self.assertEqual(p['panel']['empty'],p['bare']['empty'])
        self.assertEqual(p['bare']['empty']['alpha'],1)
        self.assertEqual(p['clear']['empty']['alpha'],0)
        self.assertEqual(p['clear']['empty']['rgb'],[40,84,160])
        self.assertEqual(p['clear']['center']['rgb'],[244,172,64])
        self.assertEqual(p['half']['center']['rgb'],[142,128,112])
        self.assertEqual(p['half']['center']['effective'],.5)
        self.assertEqual(p['behind']['center']['alpha'],1)
        self.assertEqual(p['behind']['center']['effective'],0)
        self.assertEqual(p['behind']['center']['rgb'],[40,84,160])
        self.assertEqual(p['behind']['center']['target'],'work')

    def test_identical_picture_different_clicks(self):
        probes=m.report()['probes']
        for k,want in [('clear',['pet','pet']),('shape',['pet','work']),('through',['work','work'])]:
            self.assertEqual([probes[k][q]['target'] for q in ('center','empty')],want)
            for q in probes[k]:
                self.assertEqual(probes[k][q]['rgb'],probes['clear'][q]['rgb'])
        for k,span in [('clear',range(86,115)),('shape',range(90,111)),('through',range(0))]:
            seen=[t for t in range(121) if m.sample(k,t,360,144)['target']=='pet']
            self.assertEqual(seen,list(span))
        # The right edge of a rectangle belongs to the layer behind it.
        self.assertEqual(m.sample('clear',100,316,144)['target'],'pet')
        self.assertEqual(m.sample('clear',100,404,144)['target'],'work')
        self.assertEqual(m.sample('through',48,204,144)['target'],'desk')
        self.assertEqual(m.sample('through',72,276,144)['target'],'work')

    def test_feet_and_input_notifications_are_independent(self):
        for t in range(120):
            a,b=[m.frame('through',j) for j in (t,t+1)]
            foot=1 if t%12<6 else 4
            x,y=a['ellipses'][foot][:2]
            u,v=b['ellipses'][foot][:2]
            self.assertEqual(a['center'][0]+x,b['center'][0]+u)
            self.assertEqual((y,v),(30,30))
        for t,side in ((72,'left'),(78,'right'),(84,'left')):
            f=m.frame('through',t)
            self.assertTrue(f['state']['notice'])
            self.assertEqual(f['state']['gesture'],side)
            self.assertEqual(f['probes']['cursor']['target'],'work')
            self.assertEqual(f['state'],m.frame('shape',t)['state'])
        self.assertEqual(m.response(95)['gesture'],'left')
        self.assertEqual(m.response(96)['gesture'],'rest')
        self.assertEqual(m.response(96)['gaze'],[1,0])

    def test_gaze_and_hysteresis(self):
        directions={tuple(m.response(t)['gaze']) for t in range(55)}
        self.assertEqual(directions,{(x,y) for x in (-1,0,1) for y in (-1,0,1)})
        self.assertEqual(m.report()['jitter']['changes'],dict(raw=22,gaze=1))
        for sign in (-1,1):
            self.assertEqual(m._axis(sign*21,0),0)
            self.assertEqual(m._axis(sign*22,0),sign)
            self.assertEqual(m._axis(sign*15,sign),sign)
            self.assertEqual(m._axis(sign*14,sign),0)
            self.assertEqual(m._axis(-sign*22,sign),-sign)

    def test_json_and_guards(self):
        report=m.report()
        self.assertEqual(report['compareTick'],100)
        self.assertEqual(report['petClicks']['through'],dict(first=None,last=None,count=0))
        for data in [report]+[m.frame(k,84) for k in m.CASES]:
            self.assertEqual(data,json.loads(json.dumps(data,allow_nan=False)))
        for k,t in (('unknown',60),('shape',True),('shape',1.2),('shape',-1),('shape',121)):
            with self.assertRaises(ValueError):
                m.frame(k,t)
        for x,y in ((-1,2),(480,1),(479,270),(False,0),(0,.5)):
            with self.assertRaises(ValueError):
                m.sample('shape',0,x,y)


if __name__=='__main__':
    unittest.main()
