"""Regression cases for a translated pickup, combined references and 30 Hz footage."""
from series import O, P, Q, read, sha
from html import unescape
from itertools import groupby
import re
import unittest

class Mirror(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=read(P/'plans/030.json')
        cls.files=read(P/'delivery/030.json')
        cls.pass1=read(Q/'030/pass-1.json')
        cls.cards=[]
        for name in ('work','review'):
            page=(O/(name+'.html')).read_text('utf8')
            card,=re.findall('<article id="e030".*?</article>',page,re.S)
            cls.cards.append(unescape(card))

    def test_caption_matches_the_actual_subject(self):
        en=O/'030/en.srt'
        self.assertEqual(sha(en),self.files['files']['en.srt'])
        intro=en.read_text('utf8').splitlines()[2]
        self.assertEqual(intro,'We see her from behind.')
        for card in self.cards:
            self.assertIn(intro,card)
            self.assertNotIn('back of his head',card)

    def test_two_independent_reference_clocks(self):
        for ref,expected in [('A22',11),('B59',12)]:
            times=[row['ref'] for row in self.pass1['comparison'] if row['sourceLabel']==ref]
            self.assertEqual(len(times),expected)
            self.assertEqual(times[0][0],0)
            self.assertTrue(all(a[1]==b[0]for a,b in zip(times,times[1:])))
            for card in self.cards:
                self.assertEqual(card.count(ref+' · 참고'),expected)

    def test_uneven_pts_and_six_windows(self):
        timeline=read(Q/'030'/read(P/'trials/030-assembly-source.json')['timing']['path'])
        actual={c['start']+i:t for c in timeline['cues'] for i,t in enumerate(c.get('sourcePts',[]))}
        self.assertEqual(len(actual),self.files['gameFrames'])
        spans=self.pass1['gameWindows']
        self.assertEqual([s['window'] for s in spans],['right','reach','check','lit','lift','eyes'])
        shown=[]
        for span in spans:
            cut,=[part for g in self.plan['gameShots'].values()for part in g['cuts']if part['window']==span['window']]
            indices=range(span['first'],span['last']+1)
            shown.extend(indices)
            pts=[actual[t] for t in indices]
            self.assertEqual((pts[0],pts[-1]),(span['firstPts'],span['lastPts']))
            unique=[t for t,_ in groupby(pts)]
            start=cut['pts'].index(pts[0])
            self.assertEqual(unique,cut['pts'][start:start+len(unique)])
            for n,t in enumerate(pts):
                self.assertTrue(0<=1000*n-60*(t-pts[0])<34*60)
        self.assertEqual(shown,sorted(actual))
        for card in self.cards:
            self.assertEqual(card.count('초 · 원본 '),6)

if __name__=='__main__':unittest.main()
