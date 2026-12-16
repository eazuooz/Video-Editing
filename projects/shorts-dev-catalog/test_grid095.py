from unittest import TestCase
from unittest.mock import patch
from PIL import Image, ImageDraw
import grid095 as layout
import score095 as scene


class PanelTest(TestCase):
    def test_card_clearance(self):
        pen=ImageDraw.Draw(Image.new('RGB',(902,902)))
        for s in scene.testposes():
            cam=s['below']
            def xy(pos):
                x,y=scene.project(cam,pos,1)
                return x*layout.scale,y*layout.scale
            points=dict(zip('pqr',map(xy,scene.markers(s,1))))
            boxes=[]
            def check(draw,x,y,text,color,n,w):
                l,b,r,t=draw.textbbox((0,0),text,font=layout.face(n))
                a=(r-l)//2+14
                z=n//2+9
                self.assertTrue(0<=x-a<x+a<=902)
                self.assertTrue(451<=y-z<y+z<=902)
                for h,k,m,d in boxes:
                    self.assertTrue(abs(x-h)>=a+m or abs(y-k)>=z+d,(text,s['id'],h,k,x,y))
                boxes.append((x,y,a,z))
                px,py=points['p']
                self.assertTrue(abs(px-x)>a+21 or abs(py-y)>z+21,(s['id'],text))
            with patch.object(layout,'tag',side_effect=check):
                layout.annotate(pen,s,1,points.get,xy)

    def test_count_scope(self):
        for state in scene.testposes():
            west,east,mid=layout.labels(state)
            self.assertTrue(west and east)
            if state['view']==30:
                self.assertIn('합계',east)
                self.assertEqual(mid,str(state['count'])+'번')
            if state['view']==6:
                self.assertEqual(west,'덮은 모습')
