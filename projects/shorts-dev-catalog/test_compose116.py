"""Pinned JSON, font metrics, synthetic clocks and mock callbacks. No image I/O."""
from copy import deepcopy
from unittest.mock import Mock, patch
import unittest

import compose116 as e


def fixture(plan):
    cues = []
    start = 0
    for line, anchor in zip(plan['lines'], plan['anchors'], strict=True):
        i, name = line['id'], line['shot']
        if name.startswith('G'):
            slot = plan['gameShots'][name]
            pts = slot['cuts'][0]['pts'][:]
            offset = pts.index(slot['anchors'][0]['sourceFrame']*256)
            count = len(pts)
            item = dict(sourcePts=pts)
        else:
            focus = anchor['focusTick']
            a,b = anchor['modelRun'] or (focus,focus+1)
            ticks = [a,a,*range(a,b),b-1,b-1]
            offset = focus-a+2
            count = len(ticks)
            item = dict(clockFrames=ticks)
            if i == 35:
                item['valueFrame'] = start+offset+1
        cues.append(dict(line, **item, start=start, count=count, anchorFrame=start+offset,
                         captionStart=start+1, captionEnd=start+count-1,
                         start48=start*800+3, end48=(start+count-1)*800-1))
        start += count
    return dict(n=116, plan=e.PLAN, fps=60, frames=start, samples48=start*800-1, cues=cues,
                sourceAudio=False, localReviewOnly=True, paddingSamples=0, rate=48000,
                gate=dict(listened=True, acceptedRaw=True, holds=[]))


class Composer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = e._json(e.P/'plans/116.json', e.PLAN)
        cls.job = fixture(cls.plan)
        cls.routes = e.resolve()

    def test_routes_and_measured_poses_include_both_pilots(self):
        clocks = {e.labels.SHOTS[i]:row for i,row in self.routes.items()}
        self.assertEqual(len(clocks),13)
        self.assertEqual(sum(map(len,clocks.values())),1515)
        self.assertEqual(len({s.path for row in clocks.values() for s in row}),1183)
        self.assertEqual(len({s.path.parent for row in clocks.values() for s in row}),3)
        for cue, run in e.labels.RUNS.items():
            for tick in range(*run) if run else (e.labels.ANCHORS[cue][1],):
                sample = self.routes[cue][tick]
                row = e.labels.requested(sample.pose, cue, tick)
                self.assertEqual(sample.frame,sample.trace['frame'])
                e.labels.guide.match(row,sample.trace['panels'])
        self.assertIs(clocks['D13'][59],clocks['D13'][61])
        self.assertIs(clocks['D4'][60],clocks['D5'][30])
        self.assertIs(clocks['D8'][60],clocks['D9'][0])
        self.assertEqual(self.routes[34][0].frame,160)

    def test_headers_and_korean_number_groups(self):
        titles,width,rows = e.layout(self.plan)
        self.assertLessEqual(max(*titles,width),884)
        self.assertEqual(rows[38],['먼 두 구역만','네 마디를 하나로 줄여요.'])
        self.assertEqual(rows[50][0],'이번엔 오른쪽이 먼저')
        self.assertTrue(set(e.REACTIONS.values()) <= {'puzzled','relief','realize'})
        self.assertEqual(len(rows),51)

    def test_wrong_pin_or_png_never_decodes(self):
        with patch.object(e.audit,'file',return_value=b'changed'), patch.object(e.audit.verify,'decode') as dec:
            self.assertRaisesRegex(ValueError,'Changed evidence',e.resolve)
            self.assertRaisesRegex(ValueError,'Changed native image',self.routes[2][0].read)
            dec.assert_not_called()

    def test_reject_unreviewed_words_clocks_and_incorrect_turn(self):
        self.assertEqual(e._validate(self.job),self.plan)
        for k,val in [('localReviewOnly',False),('sourceAudio',True),('paddingSamples',1),('fps',30),
                      ('samples48',self.job['samples48']+2),('plan','0'*64),
                      ('gate',dict(self.job['gate'],holds=['noise'])),
                      ('gate',dict(self.job['gate'],listened=False))]:
            with self.subTest(field=k), self.assertRaises(ValueError):
                e._validate(dict(self.job, **{k:val}))
        for i, change in [(1,dict(sourceAudio=True)),(2,dict(ko='bad')),(8,dict(en='bad')),
                          (10,dict(start=0)),(12,dict(start48=0)),(20,dict(sourcePts=[])),
                          (25,dict(viewport=[490,0,1080,1080])),(25,dict(clockFrames=[])),
                          (34,dict(valueFrame=1)),(35,dict(valueFrame=None)),(35,dict(valueFrame=True)),
                          (42,dict(captionEnd=2)),(48,dict(anchorFrame=True))]:
            job = deepcopy(self.job)
            job['cues'][i-1].update(change)
            with self.subTest(cue=i,field=change), self.assertRaises(ValueError):
                e._validate(job)
        for i, j, bad in [(9,-1,121),(12,2,True),(16,2,243),(41,-1,25),(49,0,59),(50,-1,119)]:
            job = deepcopy(self.job)
            job['cues'][i-1]['clockFrames'][j] = bad
            with self.subTest(cue=i), self.assertRaises(ValueError):
                e._validate(job)
        for i in (1,25,51):
            job = deepcopy(self.job)
            c = job['cues'][i-1]
            c['sourcePts'][4] += 256
            self.assertRaisesRegex(ValueError,'continuous',e._validate,job)
            c['sourcePts'][4] -= 256
            c['anchorFrame'] = c['captionStart']
            self.assertRaisesRegex(ValueError,'observed',e._validate,job)

    def test_local_cache_relabels_reused_frames_and_measured_value(self):
        tile = Mock(mode='RGB',size=(984,984))
        with patch.object(e,'resolve',return_value=self.routes), patch.object(e.Native,'read') as read, \
             patch.object(e.labels,'panel',return_value=tile) as paint:
            editor = e.Composer(self.job,game=Mock())
            a,b = self.job['cues'][47],self.job['cues'][49]
            editor._panel(a,a['start']+a['count']-1)
            editor._panel(b,b['start'])
            editor._panel(b,b['start'])
            self.assertEqual(read.call_count,1)
            self.assertEqual([(c.kwargs['cue'],c.kwargs['tick']) for c in paint.call_args_list],[(48,59),(50,61)])
            c = self.job['cues'][34]
            for n in (c['anchorFrame']-1,c['anchorFrame'],c['valueFrame']):
                editor._panel(c,n)
            self.assertEqual([(q.kwargs['reached'],q.kwargs['value_reached'])
                              for q in paint.call_args_list[-3:]],[(False,False),(True,False),(True,True)])
            self.assertEqual(read.call_count,2)
            e.Composer(self.job,game=Mock())._panel(c,c['valueFrame'])
            self.assertEqual(read.call_count,3)

    def test_exact_game_callback_and_paired_template(self):
        game = Mock(return_value=Mock(mode='RGB',size=(1080,1080)))
        with patch.object(e,'resolve',return_value=self.routes), patch.object(e.cut,'label') as label, \
             patch.object(e.cut,'captioned') as captioned:
            editor = e.Composer(self.job,game=game)
            for i in (1,25,51):
                c = self.job['cues'][i-1]
                pair = editor.pair(c['start'])
                game.assert_called_with(c['shot'],c['sourcePts'][0])
                pair.paste.assert_any_call('black',e.TILE)
                pair.paste.assert_any_call(game.return_value.resize.return_value,e.PANEL)
                pair.reset_mock()
                editor.frame(c['captionStart'],captioned=False)
                self.assertEqual(pair.paste.call_count,1)
                pair.crop.assert_called_with(e.CLEAN)
                editor.frame(c['captionEnd']-1)
                captioned.assert_called_with(pair)
            editor.pair(120)
            self.assertEqual(label.call_args.args[:2],(e.TITLE,e.PREVIEW))
            for n in (-1,1.1,True,self.job['frames']):
                self.assertRaisesRegex(ValueError,'Frame out',editor.pair,n)
            self.assertRaisesRegex(ValueError,'captioned',editor.frame,0,captioned=1)
            game.return_value.mode='RGBA'
            self.assertRaisesRegex(ValueError,'viewport',editor.pair,0)


if __name__ == '__main__':
    unittest.main()
