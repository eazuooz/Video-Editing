"""Forza board regression checks. Read only pinned text and mock all media and writes."""
import csv
import json
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

import board117 as b


def edition():
    return b.Edition(117, b.INPUTS[:20])


def baseline():
    doc = b.read(b.PREVIOUS)
    root = b.Q/'116'/('edition-'+doc['edition'])/('board-'+doc['receipt'][:20])
    return {name: (root/name).read_bytes() for name in b.PAGES}


def receipt():
    return dict(n=117, planSha=b.PINS[117], frames=7363, duration=7363/60,
                title='fixture, Forza', files={}, version='sample', reviews=[],
                visualReview='fixture', audioReview='fixture')


class ForzaBoard(TestCase):
    def setUp(self):
        self.ed = edition()

    def test_exact_baseline_and_edition(self):
        self.ed.sources()
        self.assertEqual(b.previous(117), b.read(b.PREVIOUS)['files'])
        for n,key in [(116,self.ed.key), (118,self.ed.key), (117,'1'*20), (117,'../')]:
            with self.assertRaises(ValueError):
                b.Edition(n,key)
        with patch.object(b,'reserve') as lease:
            with self.assertRaises(ValueError):
                b.main(['117',self.ed.key,'--install','not-a-hash'])
            lease.assert_not_called()

    def test_caption_timing_and_probe(self):
        q = self.ed.qa
        meta = b.read(q/'inputs.json')
        job, subs, en = (b.read(q/(name+'.json')) for name in ('timeline','subtitles','english'))
        for key,name in [('clock','timeline'),('subtitles','subtitles'),('english','english')]:
            self.assertEqual(b.sha(q/(name+'.json')),meta[key])
        corrections = en['corrections']
        frames = b.clock(117,job,subs,corrections)
        self.assertEqual((len(frames),frames[0],frames[-1]),(212,0,7362))
        probe = b.PROBE.read_text('utf8')
        self.assertIn("assert.equal(id,'117')",probe)
        self.assertIn(b.INPUTS,probe)
        self.assertIn(f"assert.equal(positions.size,{len(frames)})",probe)
        with self.assertRaises(ValueError):
            b.clock(117,job,subs,{})
        subs[60]['end'] += 1
        with self.assertRaises(ValueError):
            b.clock(117,job,subs,corrections)

    def test_preserve_other_rows_references_and_cards(self):
        old = baseline()
        status = json.loads(old['status.json'])
        plan = b.read(self.ed.plan)
        body = f'<article id="e117" data-stage="video">{(self.ed.folder/"captioned.mp4").as_uri()}</article>'
        with patch.object(b,'card',return_value=body):
            out = b.updated(117,old,receipt(),plan,self.ed.qa)
            with self.assertRaises(ValueError):
                b.updated(117,out,receipt(),plan,self.ed.qa)
            for name,bad in [('work.html',old['work.html']+b'<article id="e117"></article>'),
                             ('references.csv',old['references.csv'].replace(b'117,B70,',b'117,B69,'))]:
                with self.assertRaises(ValueError):
                    b.updated(117,{**old,name:bad},receipt(),plan,self.ed.qa)
        after = json.loads(out['status.json'])
        self.assertEqual((after['plans'],len(after['newReady']),len(after['remaining'])), (99,99,86))
        self.assertEqual(after['remaining'],status['remaining'][1:])
        self.assertEqual(after['newReady'],sorted(status['newReady']+[117]))
        self.assertEqual(after['rows']['117']['planSha'],b.PINS[117])
        self.assertIn(130,after['newReady'])
        for k in status.keys()-{'plans','remaining','newReady','rows'}:
            self.assertEqual(after[k],status[k])
        for k in status['rows'].keys()-{'117'}:
            self.assertEqual(after['rows'][k],status['rows'][k])
        pairs = zip(old['references.csv'].splitlines(),out['references.csv'].splitlines(),strict=True)
        line, = [r.decode('utf8') for l,r in pairs if l!=r]
        row, = csv.reader([line])
        self.assertEqual(row[:2],['117','B70'])
        self.assertEqual(row[5:8],[receipt()['title'],b.STATUS,'Unity'])
        self.assertEqual(row[-1],after['rows']['117']['local'])
        for page in ('work.html','review.html'):
            self.assertIn(body,out[page].decode())
            self.assertIn('새 검수본 99 / 185',out[page].decode())
            self.assertIn('남은 86편',out[page].decode())

    def test_card_uses_g3c_and_exact_reference_end(self):
        plan, q = b.read(self.ed.plan),self.ed.qa
        timeline = b.read(q/'timeline.json')
        row = dict(local='mock',title='sample')
        mapping = dict(ref=[0,43.266667],cutFrames=[0,7363],cues=list(range(1,72)))
        data = {q/'timeline.json':timeline,q/'pass-1.json':dict(sourceLabel='B70',referenceMap=[mapping])}
        def card():
            return b.card(117,receipt(),row,{},plan,q)
        with patch.object(b,'read',side_effect=data.__getitem__), patch.object(b.dashboard,'check'), \
             patch.object(b.dashboard,'details',return_value=''), patch.object(Path,'read_text',return_value=''):
            html = card()
            self.assertIn('G3 · 본편 120.333–122.717초 · 원본 389.900–392.283초',html)
            self.assertIn('B70',html)
            mapping['cutFrames'][1] -= 1
            with self.assertRaises(ValueError):
                card()
            mapping['cutFrames'][1] += 1
            timeline['cues'][69]['viewport'][0] = 420
            with self.assertRaises(ValueError):
                card()

    def test_player_links_and_failed_playback(self):
        html = b.page(117,'sample < text',b.FILES,7363).decode()
        self.assertIn('2분 2.72초',html)
        for name in b.FILES:
            self.assertIn((self.ed.folder/name).as_uri(),html)
        base = dict(mode='continuous',source='html',validation='decode',method=b.PROBE_SHA,sha='video',
                    src=(self.ed.folder/'captioned.mp4').as_uri(),dimensions=[1080,1920],ended=True,
                    rate=1,dropped=0,drops=[],audioBytes=1,videoBytes=2,duration=7363/60,outputMuted=True,
                    humanPlayback=False,events=[['playing',0],['pause',122.7],['ended',122.7]],
                    decoded=7363,callbacks=7362,elapsed=122.7,seen=[0,122.7])
        def check(doc):
            b.playback_check(117,7363,doc,doc['mode'],'html','decode','video',[3,7362])
        check(base)
        for k,v in [('callbacks',7361),('events',[['waiting',2]]),('dropped',1),('method','legacy')]:
            with self.assertRaises(ValueError):
                check(dict(base,**{k:v}))
        seek = dict(base,mode='board',events=[['shown',3],['shown',7362]],callbacks=2,
                    seen=[[3,.36],[7362,122.71]])
        check(seek)
        with self.assertRaises(ValueError):
            check(dict(seek,seen=[[3,.36],[7362,122.31]]))

    def test_unverified_stage_never_installs(self):
        with patch.object(b,'sha',return_value='1'*64), patch.object(self.ed,'sources'), \
             patch.object(b,'replace_board') as install, patch.object(b,'keep') as write:
            with self.assertRaisesRegex(ValueError,'Changed stage'):
                self.ed.board('install','2'*64)
            install.assert_not_called()
            write.assert_not_called()


if __name__ == '__main__':
    main()
