import unittest
from flame092 import *


class HeatTransport(unittest.TestCase):
    def test_grid(self):
        a=scalar()
        a[4,11,8]=1
        v=np.zeros_like(grid)
        v[2]=1
        result=advect(a,grid-v)
        self.assertEqual(result[4,11,9],1)
        self.assertEqual(result.sum(),1)
        a[4,11,0]=1
        self.assertEqual(translate(a,2,-1).sum(),1)

    def test_block(self):
        for name in ('pot','steak','ball'):
            prop=Prop(name,cx=2.,cy=18.,drift=-.4 if name=='ball'else 0)
            v=np.random.default_rng(7).normal(size=grid.shape).astype('float32')
            blocked=prop.cells()
            before,after=project(v,blocked,prop.drift)
            self.assertLess(after,.25*before)
            for k in range(3):
                around=blocked | translate(blocked,k,-1)
                self.assertTrue(np.all(v[k,around]==(prop.drift if k==2 else 0)))

    def test_heat(self):
        p=Plume()
        self.assertEqual(p.lamp(),(0,0,0,0))
        for i in range(4):p.step(Prop(),False,False)
        self.assertEqual(p.heat[y>3].sum(),0)
        self.assertGreater(p.lamp()[-1],0)
        self.assertGreater(p.smoke.sum(),0)
        p.step(Prop('ball',cy=4),True,False)
        for field in (p.smoke,p.fuel,p.heat):
            self.assertEqual(field[Prop('ball',cy=4).cells()].sum(),0)

    def test_exit(self):
        p=Plume()
        p.heat.fill(1.)
        self.assertEqual(p.emission()[:,-1,:].max(),0)
        self.assertEqual(p.emission()[:,0,:].min(),1)

    def test_compare(self):
        a,b=Plume(),Plume()
        for i in range(8):
            a.step(curl=False)
            b.step()
        self.assertGreater(float(a.heat[y>3].sum()),0)
        self.assertGreater(np.sum((a.v-b.v)**2),0)
        self.assertLess(a.div[1],a.div[0])

if __name__=='__main__':unittest.main()
