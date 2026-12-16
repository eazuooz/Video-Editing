from unittest import TestCase
from unittest.mock import patch
from PIL import Image, ImageDraw
import grid096 as layout
import score096 as scene


class PanelTest(TestCase):
    def test_card_clearance(self):
        pen=ImageDraw.Draw(Image.new('RGB',(902,902)))
        for s in scene.testposes():
            cameras=(s['above'],s['below'])
            def xy(pos):
                x,y=scene.project(cameras[1],pos,1)
                if s['dual']:return x*layout.small+61,(y-540)*layout.small+509
                return x*layout.scale,y*layout.scale
            points=dict(zip('pqr',map(xy,scene.markers(s,1))))
            boxes=[]
            def check(draw,x,y,text,color,n,w):
                l,b,r,t=draw.textbbox((0,0),text,font=layout.face(n))
                a=(r-l)//2+14
                z=n//2+9
                self.assertTrue(r-l<=w and 0<=x-a<x+a<=902)
                self.assertTrue(58<=y-z<y+z<=902)
                for h,k,m,d in boxes:
                    self.assertTrue(abs(x-h)>=a+m or abs(y-k)>=z+d,(text,s['id'],h,k,x,y))
                boxes.append((x,y,a,z))
                for px,py in points.values():
                    self.assertTrue(abs(px-x)>a+15 or abs(py-y)>z+15,(s['id'],text,px,py))
            with patch.object(layout,'tag',side_effect=check):
                layout.annotate(pen,s,1,points.get,xy)

    def test_distance_and_rotation(self):
        for state in scene.testposes():
            main,side=layout.labels(state)
            if state['view']==40:
                self.assertIn('4 m',layout.titles[state['id']])
                self.assertEqual(side,'2 m 이동')
            if state['view']==2:
                self.assertEqual('숨긴다' in main,state['t']>.45)
            if state['view']==15 and state['t']==1:
                self.assertEqual(side,'2.01 m')
            if state['view']==36:
                self.assertEqual(state['other'],state['x'])
