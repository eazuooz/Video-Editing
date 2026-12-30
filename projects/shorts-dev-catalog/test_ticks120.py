"""Text-only clock tests. Read the actual native pilot index, never its images."""
from copy import deepcopy
import unittest

import prep120 as prep
import score120 as score
import ticks120 as t


def fixture(i,parts=None):
    offset = 114*800+14
    line = deepcopy(t.LINES[i])
    words = [('앞',0,1400)]+[(t.game.clean(w),2400+j*4800,6900+j*4800)
                          for j,w in enumerate(parts or line['ko'].split())]
    a,b = offset+2*words[1][1],offset+2*words[-1][2]
    c = dict(line,firstWord=1,afterWord=len(words),start48=a,end48=b,
             captionStart=t.frame(a),captionEnd=t.frame(b),start=t.frame(offset),
             count=t.frame(b)-t.frame(offset)+3)
    t.mark(c,words,offset)
    if i in t.PHRASES:
        c['clockFrames'] = t.ticks(c)
    return c


def objects(key,kind):
    return [p for p in score.scene(*key[:2],0)['items'] if p['kind']==kind]


class Tokens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for name,pin in t.SOURCES.items():
            prep.read(prep.P/name,pin)
        cls.plan = prep.load(prep.P/'plans/120.json',t.PLAN)
        trial = prep.load(prep.P/'trials/120.json',t.SOURCES['trials/120.json'])
        cls.pilot = prep.load(prep.Q/'pilot.json',trial['pilotSha'])
        cls.samples = prep.load(prep.Q/cls.pilot['rawPilot']['path'],cls.pilot['rawPilot']['sha256'])
        cls.cues = {i:fixture(i) for i in range(1,69)}

    def test_all_word_events(self):
        self.assertEqual(list(t.LINES.values()),self.plan['lines'])
        self.assertEqual(len(t.PHRASES),63)
        self.assertEqual(set(t.GAME_PHRASES),{1,2,3,26,27})
        for i,c in self.cues.items():
            self.assertEqual(c['anchorFrame'],t.frame(c['changes']['start48']))
            self.assertEqual(c['changes']['phrase'],c['spokenKo'])
            if i in t.GAME_PHRASES:
                self.assertRaises(ValueError,t.ticks,c)
                self.assertNotIn('events',c)
                continue
            ticks = c['clockFrames']
            self.assertEqual((len(ticks),ticks[0],ticks[-1]),(c['count'],0,29 if i==39 else 60))
            self.assertEqual(ticks,sorted(ticks))
            for event in c['events']:
                f = event['frame']
                self.assertEqual(ticks[f-c['start']],event['tick'])
                for lang in ('ko','en'):
                    self.assertEqual(t.resolve(c,f,lang)[:2],(i,event['tick']))
        self.assertEqual(sum(len(c.get('events',[])) for c in self.cues.values()),68)

    def test_locked_positions_and_required_supplemental_states(self):
        self.assertEqual(self.pilot['planSha'],t.PLAN)
        self.assertEqual(len(self.samples['checks']),232)
        allowed = [key for shot in self.pilot['experiments'].values() for key in shot['keys']]
        self.assertEqual(allowed,[[i,u,j] for j,(i,u) in enumerate(score.pilot()) if i!=39 or u<30])
        def key(i,u):
            return prep.pose_key([score.scene(i,u,p) for p in (0,1)])
        pilot = {}
        for i,u,j in allowed:
            row = self.samples['checks'][j]
            self.assertEqual((row['frame'],row['id'],row['tick'],len(row['panels'])),(j,i,u,2))
            pilot.setdefault(key(i,u),j)
        absent = {(i,u) for i in t.PHRASES for _,u in t.guide.marks(i) if key(i,u) not in pilot}
        self.assertEqual(absent,{(10,20),(17,2),(34,32)})
        for i,u,j in [(8,24,11),(37,18,121),(38,18,124),(54,12,180),
                      (54,24,181),(58,18,195),(59,24,198),(60,24,202)]:
            self.assertEqual(key(i,u),key(*list(score.pilot())[j]))

    def test_shuffles_open_faces_and_carry_question(self):
        for i in (8,34,42,47):
            c = self.cues[i]
            dim = lambda k:any(p['tint']==score.DIM for p in objects(k,'token'))
            self.assertFalse(dim(t.resolve(c,c['captionEnd']-1)))
            down = next(f for f in range(c['captionStart'],c['captionEnd']) if dim((i,c['clockFrames'][f-c['start']])))
            self.assertIn('Shuffling',t.resolve(c,down,'en')[2][0])
        c = self.cues[40]
        self.assertEqual(t.resolve(c,c['anchorFrame']-1)[:2],(39,29))
        self.assertEqual(t.resolve(c,c['anchorFrame'])[:2],(40,0))
        self.assertEqual(len(objects((39,29),'token')),8)
        self.assertNotEqual(objects((40,0),'token')[8]['n'],1)

    def test_replacement_drought_and_last_bar(self):
        for i,at,answer in ((12,0,'1/7'),(20,0,'31'),(24,0,'70.43%'),(25,0,'970'),
                           (46,0,'12'),(64,0,'1%'),(65,0,'1/7'),(68,0,'12'),(68,1,'13')):
            c = self.cues[i]
            f = c['events'][at]['frame']
            self.assertNotIn(answer,' '.join(t.resolve(c,f-1)[2]))
            self.assertIn(answer,' '.join(t.resolve(c,f)[2]))
        c = self.cues[68]
        self.assertIn('draw 13',t.resolve(c,c['start']+c['count']-1,'en')[2][1])

    def test_target_before_reset_and_conditional_areas(self):
        c = self.cues[54]
        hit,reset = [m['frame'] for m in c['events']]
        for f,k,squares,stars in [(hit-1,11,28,0),(hit,12,28,1),(reset-1,23,28,1),(reset,24,10,1)]:
            row = t.resolve(c,f)
            self.assertEqual((row[:2],len(objects(row,'cell')),len(objects(row,'success'))),
                             ((54,k),squares,stars))
        for i,before,after,kind in [(58,0,2,'success'),(60,0,1,'area'),(63,1,2,'area')]:
            c = self.cues[i]
            for d,n in ((-1,before),(0,after)):
                self.assertEqual(len(objects(t.resolve(c,c['anchorFrame']+d),kind)),n)
        c = self.cues[63]
        self.assertEqual(t.resolve(c,c['anchorFrame']-1)[:2],(62,60))

    def test_no_guessed_split_relabel_or_early_reveal(self):
        self.assertEqual(fixture(8,['다시넣고','잘','섞으면'])['changes']['words'],['다시넣고'])
        self.assertEqual(fixture(26,['그럼','일곱조각을','한','묶음으로'])['changes']['words'],['일곱조각을'])
        self.assertRaises(ValueError,fixture,54,['이번엔','떴죠다음은다시십','퍼센트예요'])
        self.assertRaises(ValueError,fixture,54,['이번엔','떴죠','다음은','다시','퍼센트예요'])
        self.assertRaises(ValueError,t.ticks,dict(self.cues[39],endTick=30))
        c = deepcopy(self.cues[54])
        self.assertRaises(ValueError,t.resolve,c,c['start']-1)
        self.assertRaises(ValueError,t.ticks,dict(c,events=c['events'][:1]))
        self.assertRaises(ValueError,t.ticks,dict(c,anchorFrame=c['anchorFrame']+1))
        for change in (dict(tick=23),dict(phrase='십'),dict(frame=c['anchorFrame'])):
            altered = deepcopy(c)
            altered['events'][1].update(change)
            self.assertRaises(ValueError,t.ticks,altered)


if __name__=='__main__':
    unittest.main()
