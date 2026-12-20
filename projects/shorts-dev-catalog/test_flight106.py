"""106. Check the real, pinned packet evidence and synthetic word times. No media."""
from copy import deepcopy
from fractions import Fraction
import unittest
from unittest.mock import patch

import flight106 as flight
from series import read


def cues():
    clips = flight.packets()
    out = []
    start = 0
    for name,counts in [('G1',(80,100)),('G2',(150,)),('G3',(101,127,204))]:
        if name!='G1':
            out.append(dict(shot='D1',start=start,count=120))
            start += 120
        off = 0
        for i,n in zip(flight.INSERTS[name],counts,strict=True):
            out.append(dict(id=i,shot=name,start=start,count=n,sourceOffset=off,
                            sourcePts=clips[name][off:off+n],scale='1/1000'))
            start += n
            off += n
    return out


class Clock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.log = read(flight.LOG)
        cls.study = read(flight.STUDY)

    def test_each_exposure_uses_its_actual_half_open_interval(self):
        clips = flight.packets()
        self.assertEqual(list(clips),['G1','G2','G3'])
        self.assertEqual([len(v) for v in clips.values()],[180,150,432])
        self.assertEqual(len({t for group in clips.values() for t in group}),762)
        self.assertEqual([v[0] for v in clips.values()],[65816,51885,41892])
        for name,pts in clips.items():
            shot = self.log['shots'][name]
            self.assertEqual(pts,shot['pts'])
            self.assertEqual(flight.indices(name,shot),list(range(len(pts))))
            for i,(a,b) in enumerate(zip(pts,pts[1:]+[shot['after'][0]],strict=True)):
                sample = Fraction(pts[0],1000)+Fraction(2*i+1,120)
                self.assertLessEqual(Fraction(a,1000),sample)
                self.assertLess(sample,Fraction(b,1000))
            self.assertGreater(Fraction(pts[0],1000)+Fraction(2*len(pts)+1,120),
                               Fraction(shot['stopPts'],1000))
            for anchor in self.study['frameReview']['shots'][name]['anchors']:
                self.assertEqual(pts[anchor['index']],anchor['pts'])

    def test_rounded_per_cut_not_accumulated_or_based_on_nominal_fps(self):
        stats = flight.report()
        self.assertEqual([s['ticks'] for s in stats.values()],[3003,2503,7207])
        self.assertEqual([s['endMilliFrames'] for s in stats.values()],[180,180,420])
        self.assertEqual([s['maxAbsMilliFrames'] for s in stats.values()],[200,180,440])
        self.assertEqual(Fraction(432*1001,60000)*60-432,Fraction(432,1000))
        # Rounding the concatenation instead would add an unobserved 763rd frame.
        self.assertEqual(round(Fraction(sum(s['ticks'] for s in stats.values())*60,1000)),763)
        self.assertEqual(sum(s['frames'] for s in stats.values()),762)

    def test_equal_source_crops_are_not_replays(self):
        g1 = self.log['shots']['G1']
        self.assertEqual(flight.packets()['G1'][79:81],[67134,67151])
        self.assertEqual(g1['pixels'][79],g1['pixels'][80])
        self.assertNotEqual(g1['fullFrameHashes'][79],g1['fullFrameHashes'][80])
        self.assertEqual(len({h for s in self.log['shots'].values() for h in s['pixels']}),761)
        self.assertEqual(len({h for s in self.log['shots'].values() for h in s['fullFrameHashes']}),762)
        changed = deepcopy(g1)
        changed['pts'][1] -= 1  # Still 16/17 ms on either side, but not the reviewed PTS.
        for field,value in [('pts',changed['pts']),('pts',list(map(float,g1['pts']))),
                            ('pixels',g1['pixels'][1:]),('viewport',[0,0,840,840]),
                            ('adjacentEqualCrops',[]),('stopPts',68818)]:
            with self.subTest(field=field),self.assertRaises(ValueError):
                flight.indices('G1',dict(g1,**{field:value}))

    def test_observed_take_contract_and_no_audio_or_blending(self):
        for name,shot in self.log['shots'].items():
            notes = self.study['frameReview']['shots'][name]
            part = dict(window=name,pts=shot['pts'],viewport=shot['viewport'],anchors=notes['anchors'])
            take = dict(clip=self.study['clip'],sha256=self.log['source'],start=shot['start'],
                        end=shot['end'],cuts=[part],frames=len(shot['pts']),observation=notes['observation'],
                        limits=notes['scope'],confirmed=True,publicApproval=False,sourceAudio=False,
                        localScopeChecked=True)
            self.assertEqual(flight.timeline_clips(name,take,self.log),shot['pts'])
            for change in [dict(frames=len(shot['pts'])+1),dict(sourceAudio=True),dict(crossfade=1),
                           dict(cuts=[part,part]),dict(sha256='other'),dict(confirmed=False),
                           dict(cuts=[dict(part,anchors=[])]),dict(start=0)]:
                with self.assertRaises(ValueError):
                    flight.timeline_clips(name,dict(take,**change),self.log)
            with self.assertRaises(ValueError):
                flight.timeline_clips(name,take,dict(self.log,scale=60000))

    def test_complete_g1_g2_g3_across_variable_dialogue_splits(self):
        lines = cues()
        flight.validate(lines)
        self.assertEqual(lines[0]['sourcePts'][-1],67134)
        self.assertEqual(lines[1]['sourcePts'][0],67151)
        for bad in [lines[:-1],lines[::-1],lines[3:4]+lines[:3]+lines[4:],
                    [lines[0],lines[2],*lines[1:]],lines+[lines[0]]]:
            with self.assertRaises(ValueError):
                flight.validate(bad)
        for k,v in [('sourcePts',[67134]+lines[1]['sourcePts'][1:]),('scale','1/60'),
                    ('sourceOffset',79),('start',79),('sourceAudio',True),('crossfade',4),
                    ('count',99),('count',0),('id',1)]:
            with self.subTest(field=k),patch.dict(lines[1],{k:v}),self.assertRaises(ValueError):
                flight.validate(lines)

    def test_both_pins_checked_for_every_new_map(self):
        for name in ('LOG_SHA','STUDY_SHA'):
            with patch.object(flight,name,'changed'),self.assertRaises(ValueError):
                flight.packets()


class Words(unittest.TestCase):
    def test_short_words_share_frames_without_losing_either(self):
        raw = dict(words=[dict(text='한',timestamp=[.001,.003]),dict(text='…'),
                          dict(text='두',timestamp=[.004,.008]),
                          dict(text='끝',timestamp=[1,1.0001])])
        edges,words = flight.word_edges(raw,24001,lead=4)
        self.assertEqual(words,[(0,'한',4,5),(2,'두',4,5),(3,'끝',64,65)])
        self.assertEqual(edges,dict(start=4,end=64,release=65))
        bounded = dict(words=[dict(text='끝',timestamp=[3.9,4.15])])
        self.assertEqual(flight.word_edges(bounded,110000)[0]['release'],249)

    def test_invalid_timing_does_not_drop_words_or_add_frames(self):
        for a,b in [(-.1,.03),(.1,.1),(.3,.1),(.3,1.0002),(1,1.00001),
                    (None,.3),(.1,float('nan')),(True,.9)]:
            with self.assertRaises(ValueError):
                flight.word_edges(dict(words=[dict(text='끝',timestamp=[a,b])]),24000)
        word = dict(text='말',timestamp=[.1,.2])
        for raw in [[],[dict(text='?')],[word,word]]:
            with self.assertRaises(ValueError):
                flight.word_edges(dict(words=raw),24000)


if __name__=='__main__':
    unittest.main()
