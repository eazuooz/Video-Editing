"""CPU only. Synthetic 24 kHz words, pinned text traces, no media or approvals."""
from hashlib import sha256
import json
from pathlib import Path
import unittest

import arm119
import state_map119 as states
import ticks119 as t


def checked(path,pin):
    data = path.read_bytes()
    if sha256(data).hexdigest()!=pin:
        raise ValueError(f'Changed evidence {path.name}')
    return data


def fixture(line):
    offset = 77*800+4
    words = [('앞',0,2000)]+[(t.clean(w),2400+i*4800,7200+i*4800)
                            for i,w in enumerate(line['ko'].split())]
    a,b = offset+2*words[1][1],offset+2*words[-1][2]
    c = dict(line,firstWord=1,afterWord=len(words),start48=a,end48=b,
             captionStart=t.frame(a),captionEnd=t.frame(b),start=t.frame(offset),
             count=t.frame(b)-t.frame(offset)+3)
    t.mark(c,words,offset)
    return c


class Ticks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for name,pin in t.SOURCES.items():
            checked(states.P/name,pin)
        plan = json.loads((states.P/'plans/119.json').read_bytes())
        cls.lines = {r['id']:r for r in plan['lines']}
        cls.guide = plan['guideEvidence']
        starts = cls.starts = dict(t.support.STARTS,carry=5)
        poses = [dict(pose=r,physicsTick=states.score.resolve(r,starts)) for r in states.score.pilot()]
        cls.bank = states.cover(starts,poses)
        pins = plan['inputsSha256']
        note = json.loads((states.P/'trials/119-model-check-f45665188fb99102.json').read_bytes())
        pilot = states.PILOT/'trace.jsonl'
        cls.traces = {}
        for key,file,pin in [('pilot',pilot,pins[pilot.as_posix()]),
                             ('new',Path(note['capture'])/'trace.jsonl',note['trace'])]:
            cls.traces[key] = [json.loads(r) for r in checked(file,pin).splitlines()]
        cls.archive = {}
        for key in ('loose','joined','rest','shoulder'):
            file = states.BASE/(key+'.jsonl')
            meta,*rows = [json.loads(r) for r in checked(file,pins[file.as_posix()]).splitlines()]
            cls.archive[key] = {r['tick']:r for r in rows}

    def cams(self,i,k):
        source,serial = self.bank['route'][str(i)][k]
        return self.traces[source][4*serial:4*serial+4]

    def interval(self,i):
        c = fixture(self.lines[i])
        return t.ticks(c),c['anchorFrame']-c['start'],t.frame(c['changes']['end48'])-c['start']

    def test_all_67_markers(self):
        self.assertEqual(t.PHRASES.keys(),states.score.VIEWS.keys())
        self.assertEqual(set(t.PHRASES)|set(t.GAME_PHRASES),set(range(1,68)))
        for i,line in self.lines.items():
            with self.subTest(i=i):
                c = fixture(line)
                self.assertEqual(c['anchorFrame'],t.frame(c['changes']['start48']))
                if i in t.GAME_PHRASES:
                    self.assertRaises(ValueError,t.ticks,c)
                    continue
                out = t.ticks(c)
                self.assertEqual(len(out),c['count'])
                self.assertEqual(out,sorted(out))
                self.assertEqual((out[0],out[-1]),(0,60))
                if i in t.support.PHRASES:
                    self.assertEqual(out,t.support.ticks(c))
                else:
                    self.assertEqual(out[c['anchorFrame']-c['start']],t.HIT.get(i,0))

    def test_native_routes(self):
        self.assertEqual(self.bank['scoreSha'],self.guide['score'])
        self.assertEqual(self.bank['counts'],self.guide['counts'])
        self.assertEqual([len(rows) for rows in self.traces.values()],[4*208,4*1169])
        for i in t.PHRASES:
            for k in range(61):
                row,time = states.prep.scheduled(i,k,self.starts)
                cams = self.cams(i,k)
                left,right,u,v,_,_ = states.visual_key(row,time)
                self.assertEqual([(c['trial'],c['time']) for c in cams],[(left,u),(right,v)]*2)
                self.assertEqual(v,self.bank['ticks'][str(i)][k])

    def test_transitions(self):
        for i,first in [(7,0),(9,5),(15,5),(34,33),(39,35),(40,36),(41,48),
                        (46,1),(48,1),(51,1),(55,0),(57,0),(61,1),(64,55)]:
            out,a,b = self.interval(i)
            clock = self.bank['ticks'][str(i)]
            self.assertLess(clock[out[a-1]],first)
            self.assertEqual(clock[out[a]],first)
        out,a,_ = self.interval(12)
        self.assertTrue(self.cams(12,out[a-1])[1]['skin'])
        self.assertFalse(self.cams(12,out[a])[1]['skin'])
        for i,start,end in [(9,5,6),(15,5,6),(37,40,41),(41,48,55)]:
            out,a,b = self.interval(i)
            clock = self.bank['ticks'][str(i)]
            self.assertEqual((clock[out[a]],clock[out[b]]),(start,end))
            self.assertLess(max(clock[k] for k in out[a:b]),end)

    def test_exact_pilot_and_arm_values(self):
        for i,serial,time in [(18,49,95),(19,52,172),(52,157,1),(62,197,113),(65,207,600)]:
            out,a,b = self.interval(i)
            self.assertEqual(self.bank['route'][str(i)][out[a]],('pilot',serial))
            self.assertEqual(self.cams(i,out[a])[1]['time'],time)
            if i==52:
                self.assertEqual(set(out[a:b]),{2})
                self.assertEqual(self.cams(52,30)[1]['time'],5)
        for i,k,expected in [(18,60,['39.0 cm','30.2 cm']),(19,60,['105.8 cm','30.0 cm']),
                             (52,2,['0.14 m/s','0.55 m/s']),(52,30,['0.52 m/s','0.09 m/s'])]:
            row,_ = states.prep.scheduled(i,k,self.starts)
            labels = arm119.labels(row,self.cams(i,k),self.archive,'ko')
            self.assertEqual([s.split('  ')[1] for s in labels[2:]],expected)

    def test_reject_wrong_shot_early_or_padded_marker(self):
        c = fixture(self.lines[18])
        self.assertRaises(ValueError,t.ticks,dict(c,shot='D5'))
        self.assertRaises(ValueError,t.ticks,dict(c,anchorFrame=c['anchorFrame']-1))
        m = c['changes']
        padded = dict(m,words=['두면',*m['words']],firstWord=m['firstWord']-1)
        self.assertRaises(ValueError,t.ticks,dict(c,changes=padded))
        early = dict(m,start48=c['start48'],frame=c['captionStart'])
        self.assertRaises(ValueError,t.ticks,dict(c,changes=early,anchorFrame=early['frame']))


if __name__=='__main__':
    unittest.main()
