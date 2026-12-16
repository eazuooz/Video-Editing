from unittest import TestCase
from unittest.mock import patch
from PIL import Image, ImageDraw
import grid094 as layout
import score094 as scene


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

    def test_slice_clear_of_head_on_board(self):
        for tick in range(scene.TICKS[36]+1):
            s=scene.pose(36,tick)
            center=scene.project(s['above'],(-1,1.47,0),0)
            contact=scene.project(s['above'],s['bread'],0)
            self.assertGreater(contact[0]-center[0],70)
