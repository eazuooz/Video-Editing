"""Local #120 board invariants. In-memory fixtures, no player, worker or media operations."""
from copy import deepcopy
import csv
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import main, TestCase
from unittest.mock import Mock, patch

import board120 as b
import finish120
from test_clock120 import clock, fake_record, simulated


def body(n):
    return f'<article id="e{n}" data-stage="video">{(b.O/str(n)/"captioned.mp4").as_uri()}</article>'


def baseline():
    """Use archived #118 text and simulate registration of #119 in memory only."""
    prev = b.prior_board
    archive = b.Q/'118'/('edition-'+prev.prior_board.INPUTS[:20])/('board-'+b.sha(b.P/'delivery/118.json')[:20])
    pages = {name:(archive/name).read_bytes() for name in b.PAGES}
    receipt = dict(n=119,planSha=prev.PINS[119],title='TABS sample')
    with patch.object(prev,'card',return_value=body(119)):
        return prev.updated(119,pages,receipt,b.read(b.P/'plans/119.json'),archive)


def mapping(job):
    rows = []
    for k, (a,beyond) in enumerate(zip(b.CUE_EDGES,b.CUE_EDGES[1:])):
        lo = job['cues'][a-1]
        hi = job['cues'][beyond-2]
        rows.append(dict(ref=list(b.REFERENCE_EDGES[k:k+2]),cues=list(range(a,beyond)),
                         cutFrames=[lo['start'],hi['start']+hi['count']]))
    return dict(sourceLabel='B74',referenceMap=rows)


class Board120(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = clock.takes_plan()
        s = simulated(cls.plan)
        with fake_record(s):
            cls.job = clock.build(s)[0]
        cls.subs = [dict(id=c['id'],ko=c['ko'],en=c['en'],start=c['captionStart'],end=c['captionEnd'])
                    for c in cls.job['cues']]
        with patch.object(b,'_issued',return_value=('1'*64,'2'*64)):
            cls.ed = b.Edition(120,'1'*20)
        cls.report = dict(n=120,planSha=b.PINS[120],frames=cls.job['frames'],duration=cls.job['frames']/60,
                          title='테트리스 이펙트, 예시',files={},version='sample',reviews=[],
                          visualReview='fixture',audioReview='fixture')

    def test_frozen_inputs_and_browser_contract(self):
        self.assertEqual(b.PINS,{120:clock.PLAN})
        self.assertEqual(b.sha(b.P.parent/'shorts-dev-claude/records/120.json'),b.SIBLINGS[120])
        self.assertEqual(b.PINNED,{p:b.sha(p) for p in b.PINNED})
        self.assertEqual(b.sha(self.ed.plan),clock.PLAN)
        source = b.PROBE.read_text('utf8')
        for token in (clock.PLAN,'assembly120.py','proof.cover.sourceFrame,9581','proof.cover.pts,159684',
                      'job.shots.length,19','spans.length,68',"'G1a'","'G2b'",'117,118,119,130',
                      'lease.pid,process.ppid','--mute-audio','route.abort()', 'english.corrections'):
            self.assertIn(token,source)
        for n,key in ((119,'1'*20),(120,'a'*20),(120,'b'*19)):
            with patch.object(b,'_issued',return_value=('1'*64,'2'*64)),self.assertRaises(ValueError):
                b.Edition(n,key)

    def test_issued_requires_one_real_edition_and_current_metadata(self):
        mod = SimpleNamespace(__file__=str(b.P/'assembly120.py'),issued=Mock(return_value=('1'*64,'2'*64)))
        doc = dict(n=120,plan=clock.PLAN,programs={'assembly120.py':'3'*64},localReviewOnly=True,
                   humanApproved=False,clock='2'*64)
        digests = {self.ed.qa/'inputs.json':'1'*64,self.ed.qa/'timeline.json':'2'*64,
                   b.P/'assembly120.py':'3'*64}
        with patch.dict(sys.modules,assembly120=mod), patch.object(Path,'is_file',return_value=True), \
                patch.object(Path,'is_symlink',return_value=False),patch.object(b,'read',return_value=doc), \
                patch.object(b,'sha',side_effect=digests.__getitem__):
            self.assertEqual(b._issued(),('1'*64,'2'*64))
            for key,v in [('n',119),('clock','4'*64),('humanApproved',True),('localReviewOnly',False),
                          ('programs',{'assembly120.py':'9'*64})]:
                with patch.dict(doc,{key:v}),self.assertRaises(ValueError):
                    b._issued()
            mod.issued.return_value = ('1'*20,'2'*64)
            self.assertRaises(ValueError,b._issued)

    def test_current_assembly_contract_without_issuing(self):
        import assembly120
        names = ('encode120.py','finish120.py','mixed_pick120.py','clock120.py',
                 'game120.py','sound_pick120.py','compose120.py','trials/120-copy-v1.json')
        for name in names:
            self.assertEqual(assembly120.PINS[name],b.PINNED[b.P/name])
        self.assertTrue({'assembly120.py','voice_cut120.py','trials/120-selected-listen-v1.json'}
                        <= set(assembly120.PROGRAMS))
        self.assertTrue(callable(assembly120.issued))
        targets = assembly120.writer._timing(self.job)
        for c in self.job['cues']:
            self.assertIn(c['anchorFrame'],targets)
            for m in c.get('events',[]):
                self.assertIn(m['frame'],targets)

    def test_whole_word_targets_and_english_corrections(self):
        job = deepcopy(self.job)
        subs = deepcopy(self.subs)
        targets = b.clock(120,job,subs,{})
        self.assertEqual(targets[-1],job['frames']-1)
        expected = {k for c in subs for k in (c['start'],(c['start']+c['end'])//2,c['end']-1)
                    if k<=job['frames']-45}
        self.assertEqual(targets[:-1],sorted(expected))
        self.assertGreater(len(targets),190)
        self.assertTrue(any(a['end']<c['start'] for a,c in zip(subs,subs[1:])))
        subs[53]['en'] = 'fixture'
        self.assertRaises(ValueError,b.clock,120,job,subs,{})
        fix = {'54':'fixture'}
        self.assertEqual(b.clock(120,job,subs,fix),targets)
        for field,v in [('shots',job['shots'][:-1]),('sourceAudio',True),('paddingSamples',1)]:
            with patch.dict(job,{field:v}),self.assertRaises(ValueError):
                b.clock(120,job,subs,fix)
        with patch.dict(job['gate'],holds=['listen']),self.assertRaises(ValueError):
            b.clock(120,job,subs,fix)
        subs[53]['start']+=1
        self.assertRaises(ValueError,b.clock,120,job,subs,fix)

    def test_preserve_archive_and_all_other_rows(self):
        old = baseline()
        status = json.loads(old['status.json'])
        with patch.object(b,'card',return_value=body(120)):
            def update(pages):
                return b.updated(120,pages,self.report,self.plan,self.ed.qa)
            out = update(old)
            self.assertRaises(ValueError,update,out)
            for name,bad in [('work.html',old['work.html']+b'<article id="e120"></article>'),
                             ('references.csv',old['references.csv'].replace(b'120,B74,',b'120,B73,'))]:
                self.assertRaises(ValueError,update,{**old,name:bad})
            stale = deepcopy(status)
            stale['rows']['119']['planSha']='0'*64
            self.assertRaises(ValueError,update,{**old,'status.json':b.encode(stale)})
        after = json.loads(out['status.json'])
        self.assertEqual((after['plans'],len(after['newReady']),len(after['remaining'])),(102,102,83))
        self.assertEqual(after['remaining'],status['remaining'][1:])
        self.assertEqual(after['newReady'],sorted(status['newReady']+[120]))
        self.assertEqual(after['rows']['120']['planSha'],b.PINS[120])
        self.assertTrue({117,118,119,130}<=set(after['newReady']))
        self.assertEqual(after['excludedClaude'],[101,102,104,105,107,108,109])
        for k in status.keys()-{'plans','remaining','newReady','rows'}:
            self.assertEqual(after[k],status[k])
        for k in status['rows'].keys()-{'120'}:
            self.assertEqual(after['rows'][k],status['rows'][k])
        pairs = zip(old['references.csv'].splitlines(),out['references.csv'].splitlines(),strict=True)
        line, = [r.decode('utf8') for l,r in pairs if l!=r]
        row, = csv.reader([line])
        self.assertEqual(row[:2],['120','B74'])
        self.assertEqual(row[5:8],[self.report['title'],b.STATUS,'Unity'])
        self.assertEqual(row[-1],after['rows']['120']['local'])
        for page in ('work.html','review.html'):
            self.assertIn(body(120),out[page].decode())
            self.assertIn('새 검수본 102 / 185',out[page].decode())
            self.assertIn('남은 83편',out[page].decode())

    def test_reference_cuts_game_duration_and_independent_cover(self):
        q,job = self.ed.qa,deepcopy(self.job)
        copy,poster,edits = finish120.metadata(job,b.sha(self.ed.copy))
        self.assertEqual(copy['ko']['title'],self.plan['title'])
        study = mapping(job)
        proof = dict(cover=poster,edits=edits)
        data = {b.LEAD:b.read(b.LEAD),q/'timeline.json':job,q/'pass-1.json':study,q/'decoded.json':proof}
        checks = [dict(inputsFound=True) for shot in self.plan['experiments']]
        def card():
            return b.card(120,self.report,dict(local='mock',title='sample'),
                          dict(Unity=dict(version='test')),self.plan,q)
        with patch.object(b,'read',side_effect=data.__getitem__),patch.object(b.dashboard,'check',return_value=checks), \
                patch.object(Path,'read_text',return_value=''):
            html = card()
            for edit in edits:
                self.assertIn(f"원본 {edit['firstPts']/1000:.3f}–{edit['endPts']/1000:.3f}초",html)
            self.assertIn('B74',html)
            self.assertIn('한영 대본 · 68개 대사',html)
            self.assertIn('159.684초',html)
            self.assertIn('대사 66–68',html)
            for edge in ('ref','cutFrames','cues'):
                case = study['referenceMap'][2]
                with patch.dict(case,{edge:[case[edge][0]+1,*case[edge][1:]]}):
                    self.assertRaises(ValueError,card)
            with patch.dict(poster,sourceFrame=9582):
                self.assertRaises(ValueError,card)
            for key,v in [('window','G2a'),('scale','1/60000'),('viewport',[419,0,1080,1080])]:
                with patch.dict(edits[1],{key:v}):
                    self.assertRaises(ValueError,card)

    def test_player_links_and_failed_playback(self):
        html = b.page(120,'sample < text',b.FILES,7515).decode()
        self.assertIn('2분 5.25초',html)
        for name in b.FILES:
            self.assertIn((self.ed.folder/name).as_uri(),html)
        base = dict(mode='continuous',source='html',validation='decode',method=b.PROBE_SHA,sha='video',
                    src=(self.ed.folder/'captioned.mp4').as_uri(),dimensions=[1080,1920],ended=True,
                    rate=1,dropped=0,drops=[],audioBytes=1,videoBytes=2,duration=7515/60,outputMuted=True,
                    humanPlayback=False,events=[['playing',0],['pause',125.24],['ended',125.24]],
                    decoded=7515,callbacks=7514,elapsed=125.24,seen=[0,125.24])
        def check(doc):
            b.playback_check(120,7515,doc,doc['mode'],'html','decode','video',[3,7514])
        check(base)
        for k,v in [('callbacks',7513),('events',[['waiting',2]]),('dropped',1),('method','legacy')]:
            with self.assertRaises(ValueError):
                check(dict(base,**{k:v}))
        seek = dict(base,mode='board',events=[['shown',3],['shown',7514]],callbacks=2,
                    seen=[[3,.36],[7514,125.24]])
        check(seek)
        with self.assertRaises(ValueError):
            check(dict(seek,seen=[[3,.36],[7514,124.31]]))

    def test_unverified_stage_never_installs(self):
        with patch.object(b,'sha',return_value='1'*64), patch.object(self.ed,'sources'), \
             patch.object(b,'replace_board') as install, patch.object(b,'keep') as write:
            with self.assertRaisesRegex(ValueError,'Changed stage'):
                self.ed.board('install','2'*64)
            install.assert_not_called()
            write.assert_not_called()


if __name__ == '__main__':
    main()
