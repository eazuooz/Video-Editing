"""Offline checks. No rendered frames or actual gameplay required."""
from copy import deepcopy
from itertools import product
import json
import unittest

import checks199 as checks
import guide199 as guide
import lap199 as model
import pilot199 as pilot
import score199 as score


def geo(i,k=60):
    return checks.geometry(score.pose(i,k))


def values(i,key,k=60):
    return [s[key] for s in geo(i,k)[0]['cars']]


class Lap(unittest.TestCase):
    def test_prepare(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],345)
        self.assertEqual(len(set(score.KEYS)),70)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(cfg['source'],'B69')
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertEqual(len(spec['refmap']['B69']),6)
        self.assertTrue(spec['title'].endswith('#그란투리스모7'))
        self.assertFalse(any(r['confirmed'] for r in spec['gameCandidates'].values()))
        samples=[json.loads(row) for row in data.splitlines()]
        self.assertEqual([row['pose'] for row in samples],score.poses())
        self.assertTrue(all(set(row)=={'pose'} for row in samples[1:]))
        tape=samples[0]['record']
        self.assertEqual(tape['start'],list(model.START))
        self.assertEqual((tape['rules'],tape['hz']),(model.RULES,60))
        self.assertEqual([(e['stamp'],'R' if e['right'] else 'L',e['down']) for e in tape['events']],
                         list(model.EDGES))
        for i in score.SWITCH:
            self.assertNotEqual(geo(i,29),geo(i,30))

    def test_cut_and_still(self):
        self.assertEqual(values(5,'t',29),[120])
        self.assertEqual(values(5,'view',29),['stand'])
        self.assertEqual(values(5,'view',30),['top'])
        self.assertEqual(values(8,'t'),[120,142])
        self.assertEqual(values(8,'x'),[0,350])
        for i,t in product((54,55,56),range(61)):
            for n in ('x','z','vx','steer','edges','t','lane','held','roll','yaw'):
                a,b=values(i,n,t)
                self.assertEqual(a,b)
        self.assertEqual(values(55,'projected'),[[.8*6,.6*(.6*6)],[0,6]])

    def test_tape(self):
        self.assertEqual(geo(10,29)[1],[8])
        self.assertEqual(geo(10,30)[1],[8,14,15,16,17,18,19])
        gold,mint=checks.GOLD,checks.MINT
        self.assertEqual(geo(13)[2][1],gold)
        self.assertEqual(geo(14)[2][1:3],[mint,gold])
        self.assertEqual(geo(16)[2][3:5],[gold,gold])
        self.assertEqual(geo(17)[2][5:],[gold,gold])
        self.assertEqual(values(13,'edges'),[[1]])
        self.assertEqual(values(14,'edges'),[[-1]])
        self.assertEqual(values(16,'edges'),[[1,2]])
        self.assertEqual(values(17,'edges'),[[-1,-2]])
        self.assertEqual(values(20,'step'),[210,210])
        self.assertIn('211 / 211',guide.words(score.pose(20,60),'ko')[-1])

    def test_rail_and_offset(self):
        self.assertEqual(values(22,'lane',29),[0])
        self.assertEqual(values(22,'lane',30),[1])
        self.assertEqual(values(24,'t',0),values(24,'t'))
        self.assertEqual(values(24,'t'),[120])
        self.assertEqual(values(25,'t',0),[0,0])
        self.assertEqual(values(26,'x',29),[0,0])
        self.assertEqual(values(26,'x',30),[0,-1])
        self.assertEqual(geo(26)[0]['probes'][-4:],[280,790,740,790])
        self.assertEqual(values(27,'crossing'),[0,-1])
        self.assertEqual(geo(27)[1][-4:],[11,12,11,12])
        self.assertEqual(geo(27)[2][-4:],[0x688394,checks.MINT,checks.MINT,0x688394])
        self.assertEqual(values(29,'x'),[1200,-1200])

    def test_order_rate_rounding_and_alternative(self):
        self.assertEqual(values(32,'held',29),[[1,2],[1,2]])
        self.assertEqual(values(32,'held',30),[[1,2],[2,1]])
        self.assertEqual(values(33,'x',29),[-600,-600])
        self.assertEqual(values(33,'x',30),[-598,-602])
        self.assertEqual(values(35,'crossing'),[0,-1200])
        self.assertEqual(values(38,'step'),[30,15])
        self.assertEqual(values(40,'step'),[60,30])
        self.assertEqual(values(41,'crossing'),[0,-1120])
        self.assertEqual(geo(45,29)[2],[checks.MINT]*2)
        self.assertEqual(geo(45,30)[2],[checks.MINT,0xf87856])
        self.assertEqual(geo(48)[2],[checks.MINT]*2)
        self.assertEqual(values(52,'t',29),[120])
        self.assertEqual(values(52,'t',30),[0,90,120,210])
        self.assertEqual(values(53,'vx'),[0,1200,0,0])
        self.assertEqual(values(51,'x'),values(35,'x'))

    def test_framing(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            state,tags,tones=geo(i,t)
            self.assertEqual(len(tags)*2,len(state['probes']))
            self.assertEqual(len(tones),len(tags))
            for x,y in zip(state['probes'][::2],state['probes'][1::2]):
                self.assertTrue(45<x<1035 and 164<y<903)
            for j,cam in enumerate(score.layout(row)):
                _,_,view,_,_,scale,l,u,r,b=cam
                x,y=state['probes'][2*j:2*j+2]
                # Half-width of the toy with yaw limited by the lateral speed.
                width=(.8 if view=='stand' else .635)*scale
                self.assertTrue(l+width<x<r-width,(i,t,x,width))
                self.assertTrue(u+1.35*scale<y<b-1.35*scale)

    def test_phone_labels(self):
        seen=set()
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            for lang in ('ko','en'):
                key=(guide.words(row,lang),tuple(guide.boards(row,lang)))
                if key in seen:
                    continue
                seen.add(key)
                bounds=[]
                for word,x,y,face,_ in guide.layout(row,lang):
                    a,b,c,d=face.getbbox(word)
                    left,top,right,bottom=x+a,y+b,x+c,y+d
                    self.assertTrue(28<=left<right<=1052 and 0<=top<bottom<=1080)
                    self.assertGreaterEqual(face.size*375/1080,12.8)
                    if len(bounds)<3:
                        self.assertTrue(bottom<150 or top>930)
                    else:
                        self.assertTrue(150<top<bottom<930)
                        for c in score.expected(row):
                            l,u,h,w=c['clip']
                            self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_reject_invalid_frame_and_false_reads(self):
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        r=score.pose(27,60)
        for change in (dict(view=1),dict(clock=42)):
            with self.assertRaises(ValueError):
                score.expected(dict(r,**change))
        state,tags,tones=checks.geometry(r)
        checks.validate(deepcopy(state),state)
        for key in ('x','z','vx','yaw','roll','crossing','lane','hz','t','step'):
            fake=deepcopy(state)
            fake['cars'][1][key]+=.1
            with self.assertRaises(AssertionError):
                checks.validate(fake,state)
        fake=deepcopy(state)
        fake['floatBits'][1]=0
        with self.assertRaises(AssertionError):
            checks.validate(fake,state)
        rec=dict(frame=0,pose=r,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=r['clock']/60,state=state,tags=[0]*len(tags),tones=[0]*len(tones),
                 pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Orientation fiducial','Unexpected lamp colour','Hidden instruments or roof',
                         'Hidden roof centre','Track missing','Missing switch at six metres'}
                        <={q[1] for q in flags})
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),r)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),r)


if __name__=='__main__':
    unittest.main()
