"""Mocked revisions only. No media, output folder, browser or worker."""
from contextlib import nullcontext
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import Mock, patch

import revised_release as r


def window(data,a,b):
    return dict(start=a,end=b,sha256=sha256(data[2*a:2*b]).hexdigest())


def lesson(n):
    duration = 28.033333 if n == 115 else 35.2
    plan = dict(reference={('videoSeconds' if n == 115 else 'videoSec'):duration})
    count = r.board.SCOPE[n][2]
    cues = [dict(id=i+1,start=i*60,count=60) for i in range(count)]
    cues[1]['clockFrames'] = [3]*60
    job = dict(n=n,voice='voice',frames=count*60,cues=cues,engineFrames=60,gameFrames=60*(count-1))
    passes = [dict(observations='observation',actions='action',recheck='test') for _ in range(3)]
    passes[0].update(referenceDuration=duration,referenceMap=[
        dict(ref=[0,10],cues=[1,3],sourceMeaning='question',revision='opening'),
        dict(ref=[10,duration],cues=[4,count],sourceMeaning='answer',revision='demo')])
    return plan,job,passes


class Release(TestCase):
    def test_listening_windows_need_union_and_exact_pcm(self):
        pcm = bytes(range(40))
        windows = [window(pcm,a,b) for a,b in [(0,8),(7,15),(5,7),(14,20)]]
        r._windows(pcm,windows)
        for wrong in (windows[:-1], windows[1:], [windows[0],windows[-1]],
                      [dict(windows[0],sha256='bad'),*windows[1:]]):
            with self.assertRaises(ValueError):
                r._windows(pcm,wrong)

    def test_verified_mixed_listening_joins_and_take_count(self):
        n = 115
        ed = r.board.Edition(n,'e'*20)
        q = ed.qa
        path = q/'mix-readback'
        pcm = bytes(range(32))
        dig = sha256(pcm).hexdigest()
        log = dict(n=n,audit='audit',decoded='decode',holds=[],pcm=dig,method='heard',
                   levels='measured',limitations='sample',humanListening=False,realtimePlayback=False,
                   humanApproved=False,publicUseConfirmed=False,observations=['note']*15,windows=[window(pcm,0,16)])
        mon = dict(decoded='decode',file='video',source='driver',samples48=32,pcm='wav',pcmBytes=dig)
        ids = [f's{i:02}' for i in range(1,16)]
        joins = [dict(before=a,after=b,flag=False,db=-2.9) for a,b in zip(ids,ids[1:])]
        proof = dict(n=n,plan=r.PINS[n],files={'captioned.mp4':'video'},audio=dict(mono24=dig),
                     inputs='e'*64,samples48=32)
        audit = dict(n=n,plan=r.PINS[n],files={'job.json':'job'},samples48=32,decoded='decode',
                     monitor=mon,records=[dict(take=i) for i in ids],levels=dict(joins=joins),
                     automatic=True,humanApproved=False,localReviewOnly=True)
        meta = dict(proof,monitor=mon,decoded='decode')
        listen = r.P/'trials/115-final-listen-v1.json'
        data = {listen:log,q/'decoded.json':proof,path/'job.json':meta,path/'audit.json':audit,
                q/'listening-source.json':mon}
        hashes = {listen:'listen',q/'decoded.json':'decode',path/'job.json':'job',path/'audit.json':'audit',
                  q/'inputs.json':'e'*64,Path(r.mixed.__file__):'driver',q/'listen-24k.wav':'wav'}
        with patch.object(r,'canonical',side_effect=lambda p:p), patch.object(r,'read',side_effect=data.__getitem__), \
                patch.object(r,'sha',side_effect=hashes.__getitem__),patch.object(r.wave,'open') as wav:
            w = wav.return_value.__enter__.return_value
            w.getparams.return_value = (1,2,24000,16,'NONE')
            w.getnframes.return_value = 16
            w.readframes.return_value = pcm
            self.assertEqual(r.check_audio(ed,'decode','listen'),audit)
            for doc,change in ((log,dict(holds=['word'])),(log,dict(observations=['missing']*14)),
                               (joins[1],dict(flag=True)),(joins[2],dict(db=3)),
                               (mon,dict(pcmBytes='different')),(meta,dict(files={}))):
                with patch.dict(doc,change),self.assertRaises(ValueError):
                    r.check_audio(ed,'decode','listen')

    def test_reference_and_final_cue_partitions(self):
        for n in (115,116):
            plan,job,passes = lesson(n)
            mapping = r._mapping(plan,job,passes[0])
            self.assertEqual(mapping[0]['cutFrames'],[0,180])
            self.assertEqual(mapping[0]['cues'],[1,2,3])
            self.assertEqual(mapping[-1]['cutFrames'],[180,job['frames']])
            for change in (dict(ref=[11,28]),dict(cues=[5,20]),dict(cutFrames=[179,220]),
                           dict(cues=[4,20]),dict(sourceMeaning='')):
                item = deepcopy(passes[0])
                item['referenceMap'][1].update(change)
                with self.assertRaises(ValueError):
                    r._mapping(plan,job,item)

    def test_review_hashes_and_edition_paths(self):
        viewer = dict(viewerQuestion='why?',answer='because',limitations='sample only',
                      continuousReferencePlayback=False,tests=[dict(expect='a',seen='b')],checks={})
        playback = dict(sha256='browser',decoded=9,rate=1,dropped=0,outputMuted=True,callbacks=9)
        for n in (115,116):
            ed = r.board.Edition(n,'a'*20)
            plan,job,passes = lesson(n)
            proof = dict(files={'captioned.mp4':'cap'},edits=[],
                         coverage=dict(game=job['gameFrames'],unity=job['engineFrames'],sourceAudio=False))
            docs = {ed.plan:plan,ed.copy:{'ko':{'title':'title'}},ed.qa/'levels.json':{'final':{}},
                    ed.qa/'english.json':dict(corrections={'3':'new'})}
            fake = SimpleNamespace(path='image')
            with patch.object(r,'read',side_effect=docs.__getitem__), \
                 patch.object(r.finish.LAYOUT[n],'resolve',return_value={2:{3:fake}}), \
                 patch.object(r.board.dashboard,'check_review_evidence') as verify:
                evidence = dict.fromkeys((f'plans/{n}.json',f'trials/{n}-revision-source-study-v1.json',
                    f'trials/{n}-native-sheet-review-v1.json', f'trials/{n}-preview-review-v1.json',
                    f'trials/{n}-selected-listen-v1.json',f'trials/{n}-final-listen-v1.json',
                    'preview/proof.json','timeline.json','english.json','decoded.json','levels.json',
                    'mix-readback/audit.json','package.json','player-playback.json'),'sha')
                inputs = (ed,proof,job,playback,evidence,viewer,passes,'v1','heard','seen')
                result = r._documents(*inputs)
                self.assertEqual(len(result),5)
                receipt = result[ed.receipt]
                self.assertEqual(receipt['unityImages'],1)
                self.assertEqual(receipt['browserPlayback']['proof'],'browser')
                self.assertEqual(receipt['englishCorrections'],{'3':'new'})
                self.assertFalse(receipt['uploaded'] or receipt['humanListening'] or receipt['humanApproved'])
                for i,item in enumerate(receipt['reviews'],1):
                    report = result[ed.qa/f'pass-{i}.json']
                    self.assertEqual(report['checkId'],r.STAGES[i-1])
                    self.assertEqual(item['evidenceSha'],r.sha_bytes(report))
                    self.assertIn(r.sha_bytes(result[ed.viewer]),item['sources'])
                verify.assert_called_once()
                with patch.dict(viewer,dict(humanApproved=True)), self.assertRaises(ValueError):
                    r._documents(*inputs)

    def test_no_package_if_ownership_lost_or_existing_audit_changed(self):
        sealed = dict(n=115,edition='a'*20,files={})
        a = Mock()
        a.resource.return_value = nullcontext()
        q = r.Q/'115'/('edition-'+'a'*20)
        with patch.object(r,'inspect',return_value=sealed), \
             patch.object(r.mixed,'paths',return_value=(q,Path('unused'),None,q/'mix-readback',None)), \
             patch.object(r.mixed,'run',return_value={'job':'other'}) as run, \
             patch.object(r,'check_audio',return_value={'job':'verified'}),patch.object(Path,'is_file',return_value=True), \
             patch.object(r,'_copy') as copy, patch.object(Path,'rename') as rename:
            with self.assertRaisesRegex(ValueError,'Mixed audit changed'):
                r.package(a,'decode','listen')
            run.assert_called_once_with(a,'decode',start=False)
            a.owned.side_effect = ValueError('lost')
            with self.assertRaisesRegex(ValueError,'lost'):
                r.package(a,'decode','listen')
            copy.assert_not_called()
            rename.assert_not_called()

    def test_no_release_if_receipt_preflight_changes(self):
        ed = r.board.Edition(115,'a'*20)
        docs = {ed.receipt:dict(n=115)}
        with patch.object(r,'review',return_value=docs),patch.object(r.board,'hashes',return_value={}), \
                patch.object(r.board,'previous',return_value={'different':True}),patch.object(Path,'open') as out:
            for pin in ('unexpected',r.sha_bytes(docs[ed.receipt])):
                with self.assertRaisesRegex(ValueError,'predecessor'):
                    r.record(115,ed.key,'listen',{},[],receipt_sha=pin,version='v1',
                             audio_review='heard',visual_review='seen')
            out.assert_not_called()

    def test_package_installs_only_nine_outputs_after_fresh_comparison(self):
        ed = r.board.Edition(116,'f'*20)
        staging = r.W/f'package116-{ed.key}'
        files = dict.fromkeys(r.board.FILES,'sha')
        sealed = dict(n=116,edition=ed.key,files=files)
        a = Mock()
        a.resource.return_value = nullcontext()
        paths = (ed.qa,Path('unused'),None,ed.qa/'mix-readback',None)
        with patch.object(r,'canonical',side_effect=lambda p:p),patch.object(r,'inspect',return_value=sealed), \
             patch.object(r.mixed,'paths',return_value=paths),patch.object(r.mixed,'run',return_value={'n':116}), \
             patch.object(r,'check_audio',return_value={'n':116}),patch.object(r,'_copy') as cp, \
             patch.object(Path,'iterdir',return_value=[staging/f for f in files]), \
             patch.object(Path,'exists',return_value=False),patch.object(Path,'is_symlink',return_value=False), \
             patch.object(Path,'is_file',return_value=True),patch.object(Path,'rename',autospec=True) as rename, \
             patch.object(r.board.Edition,'sources'),patch.object(r.board,'keep') as save, \
             patch.object(r,'sha',return_value='sha'):
            self.assertEqual(r.package(a,'decoded','listen'),sealed)
            a.resource.assert_called_once_with('package-116')
            cp.assert_called_once_with(paths[1],staging,files)
            save.assert_called_once_with(ed.qa/'package.json',r.board.encode(sealed))
            rename.assert_called_once_with(staging,ed.folder)
            self.assertNotIn('player.html',files)

    def test_existing_staging_content_is_preserved(self):
        files = dict.fromkeys(r.board.FILES,'sha')
        stage = Path('unused')
        with patch.object(r,'canonical',side_effect=lambda p:p),patch.object(Path,'mkdir'), \
             patch.object(Path,'iterdir',return_value=[stage/'unknown']),patch.object(Path,'open') as out:
            with self.assertRaisesRegex(ValueError,'Foreign'):
                r._copy(Path('new'),stage,files)
            out.assert_not_called()


if __name__ == '__main__':
    main()
