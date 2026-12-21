from copy import deepcopy
import json
import unittest
from unittest.mock import patch
import edit113 as e
import score113 as display
from series import read


class WaveEdit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.j=read(e.ROOT/'timing-df7856bfd02b93f267f0-bdd0948c1ae2.json')
        cls.poses=[json.loads(x) for x in e.CAPTURE.with_name('poses.jsonl').read_bytes().splitlines()]
        cls.study=read(e.rush.OBS)
        cls.log=read(e.rush.LOG)

    def end(self,i):
        return self.poses[self.j['cues'][i-1]['views'][-1][2]]

    def test_water_clock(self):
        rows=e.rush.index(self.j,self.study,self.log)
        self.assertEqual(len(rows),569)
        self.assertEqual(rows[117]['sourceIndex'],169)
        self.assertEqual(rows[117]['sourcePts'],4904704)
        self.assertEqual([(r['shot'],r['sourceIndex']) for r in rows],
            [(k,n)for k,a,b in [('G1',52,235),('G2',205,334),('G3',102,359)]for n in range(a,b)])

    def test_bad_trim_and_source_audio(self):
        for key,v in [('sourceOffset',1),('sourceAudio',True),('scale','1/60'),('window','rings')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                job=deepcopy(self.j)
                job['cues'][2][key]=v
                e.rush.index(job,self.study,self.log)

    def test_duplicates(self):
        job=deepcopy(self.j)
        job['cues'][26]['sourcePts'][2]=job['cues'][26]['sourcePts'][1]
        with self.assertRaises(ValueError):
            e.rush.index(job,self.study,self.log)

    def test_seek_missing(self):
        class F:
            pts=101
        with patch.object(e.rush,'frames',return_value=iter([F()])),self.assertRaises(ValueError):
            e.rush.Reader().get({'sourcePts':100})

    def test_spray_and_height(self):
        for i,text in [(32,'+1.94'),(36,'+3.87'),(39,'-0.02'),(45,'+1.41')]:
            self.assertIn(text+' mm',display.bands(self.end(i))[1][0])
        self.assertEqual(display.bands(self.end(47))[0],('물방울 끔','물방울 켬'))
        self.assertEqual(display.bands(self.end(48))[0],('물방울 끔','물방울 끔'))
        copy=deepcopy(self.end(36))
        copy['panels'][0]['partsMm'][0]+=.01
        with self.assertRaises(ValueError):
            display.bands(copy)

    def test_neighbours(self):
        self.assertIn('-6.49',display.cross_section(self.end(21)))
        copy=deepcopy(self.end(22))
        copy['probe']['inertia']=0
        with self.assertRaises(ValueError):
            display.bands(copy)
        self.assertIn('1.28',display.cross_section(self.end(22)))

    def test_frame_mapping(self):
        seen=set()
        for c in self.j['cues']:
            for j,(shot,local,i) in enumerate(c.get('views',())):
                row=self.poses[i]
                self.assertEqual((shot,local,row['frame'],row['id']),(c['shot'],j,c['clockFrames'][j],c['id']))
                seen.add(i)
                for band in display.bands(row):
                    for s in band:
                        self.assertLessEqual(e.cut.font(37,True).getlength(s),984//len(band)-44)
        self.assertEqual(seen,set(range(641)))

    def test_caption_and_boundaries(self):
        lines=e.PLAN['lines']
        subs=e.cut.segments(lines,self.j,e.SHORT)
        self.assertFalse(e.cut.english_report(subs,lines)['holds'])
        keys=e.samples(self.j['cues'])
        self.assertEqual(len(keys),len(set(map(tuple,keys))))
        for c,s in zip(self.j['cues'],subs,strict=True):
            self.assertEqual(e.label(c,s).size,(1080,2160))
            for j in [0,c['count']-1,c['edges']['start']]:
                self.assertIn([s['id'],c['start']+j],keys)
        self.assertIn([3,117],keys)
        self.assertIn([3,182],keys)
