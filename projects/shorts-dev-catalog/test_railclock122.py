import unittest
import railclock122 as r
from score122 import pose,expected


def words(*tokens):
    return dict(words=[dict(text=s,timestamp=[a/60,b/60]) for s,a,b in tokens])


class Clock(unittest.TestCase):
    def test_sources(self):
        d=r.inputs()
        self.assertEqual(len(d['lines']),68)
        self.assertTrue(all(d['lines'][i-1]['shot'].startswith('D')for i in r.EVENTS))
        pts=r.game_pts()
        self.assertEqual([len(v)for v in pts.values()],[310,160])
        self.assertEqual(pts['G2a'][94],4493489)
        for t in pts.values():
            self.assertEqual(t[::2],t[1::2])
            self.assertEqual(t[::2],sorted(set(t)))
        frames=[x for x in r.train.shade() if 62<=x['local']<=71]
        self.assertEqual(len(frames),10)
        self.assertTrue(all(x['track']<20 and x['upper']>100 for x in frames))

    def test_two_lines(self):
        raw=words(('십일',6,24),('미터에선',24,48),('남고,',48,62),('십삼',72,90),
                  ('미터에선',90,104),('꺼져요.',104,118))
        clock,k=r.timing(45,raw,48000,130)
        self.assertEqual(k['word'],3)
        self.assertEqual(clock.index(54),72)
        self.assertTrue(all(expected(pose(45,t))['front']==-11 for t in clock[6:24]))
        self.assertEqual([expected(pose(45,t))['front'] for t in (clock[6],clock[71],clock[72])],
                         [-11,-11,-13])
        self.assertEqual(clock[-1],60)
        for s in ('십삼','열','십일미터에선십삼'):
            bad=words((s,6,20),('십삼',60,80),('꺼져요',90,108))
            with self.assertRaises(ValueError):
                r.timing(45,bad,48000,120)
        raw['words'][3]['timestamp']=[1.2,1.2]
        with self.assertRaises(ValueError):
            r.timing(45,raw,48000,120)

    def test_tunnel(self):
        for i,term,name,before,after in (
                (61,'여섯','showNext',False,True),(63,'나와','missing',0,2),
                (66,'두','completed',1,2),(68,'다음','showNext',False,True)):
            data=words(('두',4,11),('박자',11,22),(term,72,83),('채',83,113))
            clock,mark=r.timing(i,data,48000,124)
            self.assertEqual(mark['word'],2)
            self.assertEqual([expected(pose(i,t))[name] for t in clock[71:73]],[before,after])
        raw=words(('기차만',0,12),('뒤처지죠.',60,106))
        clock,_=r.timing(11,raw,48000,120)
        self.assertGreater(expected(pose(11,clock[60]))['lateMs'],6.8)
        self.assertGreater(clock.index(28),60)
        self.assertTrue(all(expected(pose(11,t))['lateMs']==0 for t in clock[clock.index(28):]))
        self.assertTrue(all(expected(pose(11,t))['lateMs']>0
                            for t in clock[clock.index(14):clock.index(28)]))

    def test_shade(self):
        raw=words(('그늘이',6,34),('지죠.',34,58))
        result=r.shade_start(28800,5,24000,raw)
        self.assertEqual(result,dict(lead=11,start55=88,shadeFrame=94,word=0,originalIndex=65))
        for a,b in ((42000,24000),(30000,40000),(12000,45000)):
            with self.assertRaises(ValueError):
                r.shade_start(a,5,b,raw)
        with self.assertRaises(ValueError):
            r.shade_start(28800,5,24000,words(('그늘이지죠.',6,58)))


if __name__=='__main__':
    unittest.main()
