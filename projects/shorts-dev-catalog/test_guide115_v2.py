"""Read the pinned 115 pose and trace only. No image files are opened or generated."""
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont
import checks115
import guide115_v2 as guide
import score115 as score


P = Path(__file__).resolve().parent
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
K = 'sand115-fa3ffe0e0414cb7a'
CHECK = D/'review/115'/(K+'-check.json')
ROOT = D/'work'/K
SHA = 'd7e91cd0552de3e7678895270488f039bccd97b26d96d1cb70618b9351a1eedf'
REVIEW = '8ceea07e18e845e7bfe4bcc9f5223a84cb5f9823bdc1ffff2551e35ef57e27f8'


def read_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def jsonl(path):
    return [json.loads(s) for s in path.read_text('utf-8-sig').splitlines()]


@lru_cache(None)
def bounds(value,size):
    x,y,u,v = guide.font(size).getbbox(value)
    return u-x,v-y


class Guide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if read_hash(CHECK)!=SHA or read_hash(P/'trials/115-pilot-review-v1.json')!=REVIEW:
            raise ValueError('Expected the reviewed capture')
        cls.record = json.loads(CHECK.read_text('utf8'))
        cls.rows = jsonl(ROOT.with_suffix('.jsonl'))
        cls.trace = jsonl(ROOT/'trace.jsonl')
        with TTFont(str(guide.FONT),lazy=True) as face:
            cls.glyphs = set(face.getBestCmap())

    def pair(self,n):
        return self.trace[n*2:n*2+2]

    def board(self,n,j=0):
        return self.pair(n)[1]['boards'][j]

    def test_capture_pins(self):
        cfg = self.record['inputs']
        self.assertEqual(read_hash(ROOT.with_suffix('.jsonl')),cfg['score'])
        self.assertEqual(read_hash(ROOT/'trace.jsonl'),self.record['trace'])
        self.assertEqual(read_hash(P/'drafts/115-pilot.json'),cfg['plan'])
        self.assertEqual(read_hash(P/'hourglass115.py'),cfg['model'])
        self.assertEqual(read_hash(guide.FONT),cfg['font'])
        for f,digest in cfg['support'].items():
            self.assertEqual(read_hash(P/f),digest)
        self.assertEqual(self.record['flags'],[])

    def test_recorded_states_and_bounds(self):
        self.assertEqual(self.rows,list(score.pilot()))
        self.assertEqual(len(self.rows),169)
        self.assertEqual(len(self.trace),338)
        count = 0
        for i,row in enumerate(self.rows):
            pair = self.pair(i)
            info = checks115.match(row,i,pair)
            self.assertEqual(info,self.record['checks'][i]['boards'])
            self.assertEqual(row,self.record['checks'][i]['pose'])
            count += len(info)
            for lang in ('ko','en'):
                sides = guide.sides(row,lang)
                if row['view']==9:
                    filled = guide.registration_colour(row,pair)=='#125445'
                    self.assertEqual(filled,40 in self.board(i)['order'])
                    self.assertEqual(filled,sides[0][1]=='(4, 4)')
                if row['view'] in (7,8,11):
                    b = self.board(i)
                    self.assertEqual(sides[1][1],str(len(b['following'])) if b['done'] else '…')
        self.assertEqual(count,359)
        keys = [(r['id'],r['tick']) for r in self.rows]
        self.assertEqual([keys[n] for n in self.record['guideFrames']],list(guide.KEYS))
        self.assertEqual(len(set(guide.REVIEW_KEYS)),48)
        self.assertTrue(set(guide.REVIEW_KEYS)<=set(keys))
        for n in (7,8,68,69,86,87,113,114,115,116,117,118,155,156,158,159,161,162,164,165):
            self.assertIn(keys[n],guide.REVIEW_KEYS)

    def label(self,s,size,limit,height):
        self.assertTrue(s)
        self.assertFalse(set(map(ord,s))-self.glyphs,(s,set(map(ord,s))-self.glyphs))
        w,h = bounds(s,size)
        self.assertLessEqual(w,limit,(s,w))
        self.assertLessEqual(h,height,(s,h))

    def test_bilingual_fit_all_cues_and_ticks(self):
        checked = 0
        for i,v in score.VIEWS.items():
            for t in range(61):
                row = score.pose(i,t)
                for lang in ('ko','en'):
                    a,b = guide.captions(row,lang)
                    self.label(a,39,860,56)
                    self.label(b,38,860,56)
                    for s in guide.columns(row,lang):
                        self.label(s,38,395,56)
                    for j,(label,value) in enumerate(guide.sides(row,lang)):
                        width = 214 if j==0 and v in (4,5,6) else 285
                        if j==0 and v==9:
                            width = 230
                        self.label(label,45,width,70)
                        self.label(value,60,width,75)
                    checked += 1
        self.assertEqual(checked,37*61*2)

    def test_separate_drawer_and_board(self):
        for i,start in ((4,45),(12,24),(27,45),(33,45)):
            for tick in range(61):
                row = score.pose(i,tick)
                pending = 0<tick<start
                self.assertEqual(score.expected(row)['open'],tick>=start)
                for lang,token in (('ko','반영'),('en','Grid updates')):
                    self.assertEqual(token in guide.captions(row,lang)[1],pending)

    def test_directions_and_completed_moves(self):
        for n in (19,23,29,33,54,69,73,80,84,86,87,91):
            row,b = self.rows[n],self.board(n)
            for lang in ('ko','en'):
                a,c = guide.sides(row,lang)
                self.assertEqual(c[1],str(b['moves']))
                if row['view'] in (4,5,6):
                    self.assertEqual(a[1],'↑' if row['view']==5 else '↓')
                    # The nearest left tally starts at x=281 in the 1080 view.
                    self.assertGreater(281-160-bounds(a[0],45)[0]/2,12)
        self.assertIn('오른쪽 아래로 한 칸',guide.captions(self.rows[23])[1])
        self.assertIn('Moving down and right',guide.captions(self.rows[21],'en')[1])
        self.assertIn('이동 중',guide.captions(self.rows[68])[1])
        self.assertIn('이동 1번',guide.captions(self.rows[69])[1])
        self.assertEqual([self.board(i)['dot'] for i in (79,80,84,86,87,91)],
                         [False,True,True,True,False,True])
        self.assertIn('다음 차례',guide.captions(self.rows[87])[0])
        self.assertIn('fresh turn',guide.captions(self.rows[91],'en')[0])

    def test_register_once_and_only_once(self):
        for i in (30,31,32):
            for t in range(61):
                row = score.pose(i,t)
                on = i==32 or i==31 and t>=25
                self.assertEqual(guide.registered(score.expected(row)),on)
                for lang in ('ko','en'):
                    a,b = guide.sides(row,lang)
                    self.assertEqual(a[1]=='(4, 4)',on)
                    self.assertEqual(b[1],str(int(i==32 and t>=40)))
                    self.assertEqual(('비어' if lang=='ko' else 'empty') in guide.captions(row,lang)[1],not on)
        self.assertTrue(self.board(113)['ready'])
        self.assertFalse(guide.registered(self.board(113)))
        self.assertEqual(self.board(118)['order'],[40])
        self.assertEqual(self.board(124)['cell'],49)
        wrong = deepcopy(self.pair(118))
        wrong[1]['boards'][0]['order'] = []
        with self.assertRaises(ValueError):
            guide.registration_colour(self.rows[118],wrong)

    def test_side_by_side_turn(self):
        for n in (136,139):
            self.assertEqual(guide.columns(self.rows[n]),('전체  99칸','문 주변  9칸'))
            self.assertEqual(guide.columns(self.rows[n],'en'),('All  99 cells','Near gate  9 cells'))
        for n in range(125,146):
            a,b = self.board(n),self.board(n,1)
            self.assertAlmostEqual(a['grain'][1],b['grain'][1],places=2)
        self.assertEqual([self.board(145,j)['visits'] for j in (0,1)],[99,9])
        self.assertEqual([self.board(145,j)['moves'] for j in (0,1)],[1,1])

    def test_neighborhood_avoids_the_grain(self):
        for i in (38,39):
            for t in range(61):
                row = score.pose(i,t)
                b = score.expected(row)
                b.update(score.anchors(row,b,1))
                x,y = b['grain']
                lines = list(guide.neighborhood_lines(b,i-37))
                self.assertGreaterEqual(len(lines),4*(i-37))
                for (l,u,r,d),colour in lines:
                    dx,dy = max(l-x,0,x-r),max(u-y-540,0,y+540-d)
                    self.assertGreater(dx*dx+dy*dy,(.45*b['scale']+3)**2)
                    self.assertIn(colour,(guide.GOLD,guide.MINT))

    def test_pending_is_not_final_zero(self):
        for i in (40,41):
            for tick in range(61):
                row = score.pose(i,tick)
                b = score.expected(row)
                want = str(len(b['following'])) if b['done'] else '…'
                for lang in ('ko','en'):
                    s = guide.captions(row,lang)[1]
                    self.assertEqual(guide.sides(row,lang)[1][1],want)
                    self.assertTrue(s.endswith(want+('칸' if lang=='ko' and b['done'] else '')),s)
        for n in (155,156,158,159,161,162,164):
            self.assertEqual(guide.next_value(self.board(n)),'…')
        for n in (157,160,163):
            self.assertEqual(guide.next_value(self.board(n)),'12')
        for n in range(165,169):
            self.assertEqual(guide.next_value(self.board(n)),'0')


if __name__=='__main__':
    unittest.main()
