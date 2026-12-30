"""118 PC viewer. Text-only evidence and in-memory fixtures, no board or media jobs."""
from copy import deepcopy
import csv
import json
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

import assembly118 as a
import board118 as b
import test_board117 as earlier


def edition():
    return b.Edition(118,b.INPUTS[:20])


def baseline():
    # Simulate the unique next predecessor on archived #116 pages in memory.
    old = earlier.baseline()
    n = 117
    body = f'<article id="e117" data-stage="video">{(b.O/"117/captioned.mp4").as_uri()}</article>'
    with patch.object(b.prior_board,'card',return_value=body):
        return b.prior_board.updated(n,old,earlier.receipt(),b.read(b.P/'plans/117.json'),earlier.edition().qa)


def receipt():
    return dict(n=118,planSha=b.PINS[118],frames=7515,duration=7515/60,
                title='fixture, skribbl.io',files={},version='sample',reviews=[],
                visualReview='fixture',audioReview='fixture')


def word_clock():
    """Only recover approved text anchors for an independent seek count.

    Never generate or accept a speech proof here. The real player still requires
    the complete selected edition, exact decoded receipt and nine local files.
    """
    root = a.A/'118/vox-7807a0e612bdb004'
    plan = b.read(edition().plan)
    note = b.read(a.voice_cut118.LISTEN)
    req,voice = (b.read(root/k) for k in ('request.json','result.json'))
    offset = 0
    cues = []
    for j,(scene,item) in enumerate(zip(req['scenes'],voice['items'],strict=True),1):
        k = scene['id']
        path = root/'asr/asr'/(k+'.json')
        b.require(b.sha(path)==note['firstSourceSHA'][k],'Unexpected transcript')
        raw = b.read(path)
        for i,old,new in note['heard'].get(str(j),[]):
            raw['words'][i]['text'] = new
        for i,l,r in note['pauses10ms'].get(str(j),[]):
            raw['words'][i]['timestamp'][1] = l/100
            raw['words'][i+1]['timestamp'][0] = r/100
        raw['text'] = ' '.join(w['text'].strip() for w in raw['words'])
        mapped,words = a.voice_cut118.blind.align(scene,raw,item['asrSamples'])
        group = []
        for line,row in zip(scene['cues'],mapped,strict=True):
            left,right = offset+row['start48'],offset+row['end48']
            c = dict(line,start48=left,end48=right,firstWord=row['firstWord'],afterWord=row['afterWord'],
                     captionStart=a.clock.frame(left),captionEnd=a.clock.frame(right))
            a.clock.mark(c,words,offset)
            group.append(c)
        finish = offset+item['samples']
        for idx,c in enumerate(group):
            start = c['captionStart'] if idx else a.clock.frame(offset)
            stop = group[idx+1]['captionStart'] if idx+1<len(group) else a.clock.frame(finish)
            c.update(start=start,count=stop-start)
        if scene['shot'] in plan['gameShots']:
            a.clock.attach_game(group,plan['gameShots'][scene['shot']])
        cues.extend(group)
        offset = finish
    job = dict(n=118,plan=a.game.PLAN,frames=a.clock.frame(offset),samples48=offset,
               cues=cues,localReviewOnly=True,sourceAudio=False,fps=60)
    return job,*a.captions(job)


class DeskBoard(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job,cls.subs,cls.english = word_clock()

    def setUp(self):
        self.ed = edition()

    def test_exact_sources(self):
        self.assertTrue(all(b.sha(k)==v for k,v in b.PINNED.items()))
        self.assertEqual(b.sha(self.ed.plan),b.PINS[118])
        self.assertEqual(b.CLOCK,a.CLOCK)
        self.assertEqual(b.sha(b.P.parent/'shorts-dev-claude/records/118.json'),b.SIBLINGS[118])
        for n,key in [(117,self.ed.key),(119,self.ed.key),(118,'1'*20),(118,'../')]:
            self.assertRaises(ValueError,b.Edition,n,key)
        if (self.ed.qa/'inputs.json').exists():
            self.ed.sources()
        with patch.object(b,'reserve') as lease, patch.object(self.ed.__class__,'sources'):
            self.assertRaises(ValueError,b.main,['118',self.ed.key,'--install','not-a-hash'])
            lease.assert_not_called()

    def test_caption_timing_and_probe(self):
        corr = self.english['corrections']
        frames = b.clock(118,self.job,self.subs,corr)
        self.assertEqual((len(frames),frames[0],frames[-1]),(201,0,7514))
        probe = b.PROBE.read_text('utf8')
        self.assertIn("assert.equal(id,'118')",probe)
        self.assertIn(b.INPUTS,probe)
        self.assertIn(b.CLOCK,probe)
        self.assertIn(f"assert.equal(positions.size,{len(frames)})",probe)
        self.assertIn("assert.equal(spans.length,67)",probe)
        self.assertRaises(ValueError,b.clock,118,self.job,self.subs,{})
        changed = deepcopy(self.subs)
        changed[60]['end'] += 1
        self.assertRaises(ValueError,b.clock,118,self.job,changed,corr)
        if (self.ed.qa/'english.json').is_file():
            self.assertEqual(self.subs,b.read(self.ed.qa/'subtitles.json'))
            self.assertEqual(self.english,b.read(self.ed.qa/'english.json'))
            self.assertEqual(b.sha(self.ed.qa/'timeline.json'),b.CLOCK)

    def test_predecessor_proofs_and_missing_or_stale_history(self):
        prev = earlier.edition()
        qa = prev.qa
        folder = qa/('board-'+'a'*20)
        before = {'review.html':'1'*64}
        pages = {'review.html':'2'*64}
        trial = b.P/'trials'/('117-board-'+'2'*16+'.json')
        base = dict(n=117,edition=prev.key,receipt='a'*64,plan=b.prior_board.PINS[117],
                    source=b.prior_board.PROBE_SHA,viewer='b'*64,files=pages,
                    humanApproved=False,localReviewOnly=True,uploaded=False)
        stage = dict(base,driver=b.PINNED[b.P/'board117.py'],previous=before,validation='b'*64,
                     checkedTargets=212,player='player')
        doc = dict(base,replays=dict(board='board',continuous='continuous'),stage='b'*64,
                   checkedSeekTargets=212,captioned='movie')
        files = {'captioned.mp4':'movie'}
        docs = {folder/'stage.json':stage,folder/'installed.json':doc,
                prev.receipt:dict(files=files),qa/'decoded.json':dict(files=files,inputs=b.prior_board.INPUTS)}
        pins = {prev.receipt:'a'*64,b.P/'board117.py':b.PINNED[b.P/'board117.py']}
        original = b.read
        def read(p):
            return docs[p] if p in docs else original(p)
        found = [trial]
        with patch.object(b,'sha',side_effect=lambda p:pins.get(p,'b'*64)), \
                patch.object(b,'hashes',side_effect=lambda p:pages if p==folder else before), \
                patch.object(b,'read',side_effect=read),patch.object(Path,'glob',return_value=found), \
                patch.object(b.prior_board,'previous',return_value=before), \
                patch.object(b.prior_board.Edition,'sources'), \
                patch.object(b.prior_board.Edition,'replay',side_effect=lambda mode,*args:mode):
            self.assertEqual(b.previous(118),pages)
            found.clear()
            self.assertRaises(ValueError,b.previous,118)
            found.append(trial)
            pins[trial] = 'z'*64
            self.assertRaises(ValueError,b.previous,118)
            del pins[trial]
            stage['player'] = 'stale'
            self.assertRaises(ValueError,b.previous,118)
            stage['player'] = 'player'
            doc['replays']['continuous'] = 'stale'
            self.assertRaises(ValueError,b.previous,118)

    def test_preserve_other_rows_references_and_cards(self):
        old = baseline()
        status = json.loads(old['status.json'])
        plan = b.read(self.ed.plan)
        body = f'<article id="e118" data-stage="video">{(self.ed.folder/"captioned.mp4").as_uri()}</article>'
        with patch.object(b,'card',return_value=body):
            out = b.updated(118,old,receipt(),plan,self.ed.qa)
            with self.assertRaises(ValueError):
                b.updated(118,out,receipt(),plan,self.ed.qa)
            for name,bad in [('work.html',old['work.html']+b'<article id="e118"></article>'),
                             ('references.csv',old['references.csv'].replace(b'118,B71,',b'118,B70,'))]:
                with self.assertRaises(ValueError):
                    b.updated(118,{**old,name:bad},receipt(),plan,self.ed.qa)
        after = json.loads(out['status.json'])
        self.assertEqual((after['plans'],len(after['newReady']),len(after['remaining'])), (100,100,85))
        self.assertEqual(after['remaining'],status['remaining'][1:])
        self.assertEqual(after['newReady'],sorted(status['newReady']+[118]))
        self.assertEqual(after['rows']['118']['planSha'],b.PINS[118])
        self.assertTrue({117,130}<=set(after['newReady']))
        self.assertEqual(after['excludedClaude'],[101,102,104,105,107,108,109])
        for k in status.keys()-{'plans','remaining','newReady','rows'}:
            self.assertEqual(after[k],status[k])
        for k in status['rows'].keys()-{'118'}:
            self.assertEqual(after['rows'][k],status['rows'][k])
        pairs = zip(old['references.csv'].splitlines(),out['references.csv'].splitlines(),strict=True)
        line, = [r.decode('utf8') for l,r in pairs if l!=r]
        row, = csv.reader([line])
        self.assertEqual(row[:2],['118','B71'])
        self.assertEqual(row[5:8],[receipt()['title'],b.STATUS,'Unity'])
        self.assertEqual(row[-1],after['rows']['118']['local'])
        for page in ('work.html','review.html'):
            self.assertIn(body,out[page].decode())
            self.assertIn('새 검수본 100 / 185',out[page].decode())
            self.assertIn('남은 85편',out[page].decode())

    def test_reference_game_and_desk_details(self):
        plan, q = b.read(self.ed.plan),self.ed.qa
        timeline = deepcopy(self.job)
        row = dict(local='mock',title='sample')
        mapping = dict(ref=[0,35.166667],cutFrames=[0,7515],cues=list(range(1,68)))
        data = {q/'timeline.json':timeline,q/'pass-1.json':dict(sourceLabel='B71',referenceMap=[mapping])}
        checks = [dict(inputsFound=True) for shot in plan['experiments']]
        def card():
            return b.card(118,receipt(),row,dict(Unity=dict(version='test')),plan,q)
        with patch.object(b,'read',side_effect=data.__getitem__), \
                patch.object(b.dashboard,'check',return_value=checks),patch.object(Path,'read_text',return_value=''):
            html = card()
            self.assertIn('G3 · 본편 122.200–125.250초 · 원본 206.907–209.960초',html)
            self.assertIn('B71',html)
            self.assertIn('한영 대본 · 67개 대사',html)
            self.assertIn('216.616초',html)
            self.assertNotIn('docs',plan)
            mapping['cutFrames'][1] -= 1
            self.assertRaises(ValueError,card)
            mapping['cutFrames'][1] += 1
            cue = timeline['cues'][28]
            for k,w in [('viewport',[500,232,778,778]),('window','G2'),('sourceAudio',True)]:
                with patch.dict(cue,{k:w}):
                    self.assertRaises(ValueError,card)
            cue['sourcePts'][0] += 1
            self.assertRaises(ValueError,card)

    def test_player_links_and_failed_playback(self):
        html = b.page(118,'sample < text',b.FILES,7515).decode()
        self.assertIn('2분 5.25초',html)
        for name in b.FILES:
            self.assertIn((self.ed.folder/name).as_uri(),html)
        base = dict(mode='continuous',source='html',validation='decode',method=b.PROBE_SHA,sha='video',
                    src=(self.ed.folder/'captioned.mp4').as_uri(),dimensions=[1080,1920],ended=True,
                    rate=1,dropped=0,drops=[],audioBytes=1,videoBytes=2,duration=7515/60,outputMuted=True,
                    humanPlayback=False,events=[['playing',0],['pause',125.24],['ended',125.24]],
                    decoded=7515,callbacks=7514,elapsed=125.24,seen=[0,125.24])
        def check(doc):
            b.playback_check(118,7515,doc,doc['mode'],'html','decode','video',[3,7514])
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
