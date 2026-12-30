"""Text and simulated records only. No decoder, capture, model, lease or media I/O."""
from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import sound119
import sound_pick120 as s
from test_clock120 import simulated, fake_record


def first_note():
    first = s.read(s.P/s.FIRST)
    audit = s.read(s.ORIGINAL/'asr/audit.json')
    return dict(n=120,plan=s.PLAN,firstListen=s.TOOLS[s.FIRST],allCueIds=s.CUES,
                voice=first['voice'],audit=first['audit'],job=first['job'],
                firstSourceSHA={r['id']:r['asrSha'] for r in audit['items']})


def pickups(note,initial):
    # Real original text evidence, synthetic pickup and final listening records.
    rows,checks,source = initial
    doc = s.read(s.ORIGINAL/'request.json')
    req = dict(doc,scenes=[r for r in doc['scenes'] if r['id'] in s.PICKS],predecessor=note['voice'],
               startAfter=dict.fromkeys(s.PICKS,1),study=note['firstListen'],driver=s.TOOLS['pickup120.py'])
    key = s.voice.digest(req)
    root = s.HOME/('pickup-'+key[:16])
    blind = root/'asr'
    files = {}
    def put(path,obj):
        files[path] = s.encode(obj)
        return s.digest(files[path])
    old = s.read(s.ORIGINAL/'native/takes.json')
    book = {k:dict(old[k],seed=2,last=2,off=0) for k in s.PICKS}
    ids,items,scenes = ['s03','s14'],[],[]
    selected = dict(note['firstSourceSHA'])
    for k in s.PICKS:
        item = dict(rows[k],sha256=s.digest(k.encode()),asrSha=s.digest(('fake'+k).encode()))
        raw = dict(scene=k,audio_sha256=item['asrSha'],text=k,words=[k])
        raw_pin = put(blind/'asr'/(k+'.json'),raw)
        if k in ids:
            selected[k] = raw_pin
        items.append(item)
        scenes.append(dict(scene=k,expected='',audio_sha256=item['asrSha'],recognized=k,
                           acousticChecks=dict(endingHeuristicPassed=True)))
    pin = put(root/'result.json',dict(source,items=items,needsReview=[],fingerprint=key,
              inputSha=put(root/'request.json',req),takesSha=put(root/'native/takes.json',book),
              scriptSha=put(blind/'input.json',dict(scenes=[dict(id=k,lines=['']) for k in s.PICKS]))))
    cfg = dict(slug=s.P.name,paths=dict(script=(blind/'input.json').as_posix()),
               tts=dict(outputDir=blind.as_posix(),filenameStem='voice',tailRatioThreshold=.07,
                        tailDecayMsThreshold=70))
    manifest = put(s.P/'voice-settings'/('120-pickup-'+pin[:20]+'.json'),cfg)
    prior = s.read(s.ORIGINAL/'asr/job.json')
    job = put(blind/'job.json',dict(voice=pin,input=key,driver=s.TOOLS['pickup120.py'],
              script=manifest,runner=prior['runner'],model=prior['model'],ids=s.PICKS))
    report = put(blind/'voice.asr-review.json',dict(complete=True,sceneCount=len(s.PICKS),scenes=scenes))
    tails = [k for k in rows if k not in ids and not checks[k][1]]
    study = s.read(s.P/s.FIRST)
    note.update(pickup=pin,pickupJob=job,pickupReport=report,selected=ids,selectedSourceSHA=selected,
                samples48=sum(r['samples'] for r in rows.values()),untouched=17,
                windows=study['windows'],comments=study['comments'],
                joins=s.read(s.ORIGINAL/'asr/audit.json')['joins'],acceptedRaw=True,
                localReviewOnly=True,fullRawListening=True,humanApproved=False,
                reviewedFlags=dict(channelReadback=['s04','s05'],tail=tails))
    selector = SimpleNamespace(__file__=s.P/'voice_cut120.py',LISTEN=s.P/s.RECEIPT,
                               PIN=put(s.P/s.RECEIPT,note))
    return files,root,selector


class Books(unittest.TestCase):
    def setUp(self):
        self.note = first_note()
        self.first = s._first(self.note)
        self.files,self.root,self.cut = pickups(self.note,self.first)
        saved = Path.read_bytes
        def data(path):
            if path in self.files:
                return self.files[path]
            if path.is_relative_to(self.root) or path.suffix not in ('.json','.py'):
                raise AssertionError('Unexpected file '+str(path))
            return saved(path)
        self.enterContext(patch.object(Path,'read_bytes',data))
        self.enterContext(patch.object(Path,'glob',lambda p,pat:[self.root if pat=='pickup-*' else s.ORIGINAL]))
        self.enterContext(patch.object(Path,'is_file',return_value=True))
        self.enterContext(patch.object(s,'sha',side_effect=lambda p:s.digest(data(p))))
        self.enterContext(patch.dict(sys.modules,voice_cut120=self.cut))
        self.alt = s._pickup(self.note,self.first[0],self.first[2])

    def test_real_base_six_candidates_and_subset(self):
        rows,choice = s._combine(self.note,self.first,self.alt)
        self.assertEqual(len(rows),19)
        self.assertEqual(len(self.alt[0]),6)
        self.assertEqual(choice['origins']['s14'],self.note['pickup'])
        self.assertEqual(choice['origins']['s16'],self.note['voice'])
        gate = dict(listen=self.cut.PIN,voice=s.digest(s.encode(choice)))
        self.assertEqual(s._takes(gate),(rows,self.note))
        for field in ('listen','voice'):
            self.assertRaises(ValueError,s._takes,dict(gate,**{field:'0'*64}))

    def test_source_changes_cannot_be_reused(self):
        self.assertRaises(ValueError,s._first,dict(self.note,firstSourceSHA=self.note['selectedSourceSHA']))
        for suffix in ('request.json','native/takes.json','asr/input.json','result.json',
                       'asr/job.json','asr/voice.asr-review.json'):
            path = self.root/suffix
            with self.subTest(file=suffix),patch.dict(self.files,{path:self.files[path]+b' '}):
                self.assertRaises(ValueError,s._pickup,self.note,self.first[0],self.first[2])
        path = self.root/'asr/asr/s03.json'
        with patch.dict(self.files,{path:self.files[path]+b' '}):
            changed = s._pickup(self.note,self.first[0],self.first[2])
            self.assertRaises(ValueError,s._combine,self.note,self.first,changed)

    def test_wrong_flags_and_missing_listening(self):
        flags = self.note['reviewedFlags']
        for edit in [dict(selected=ids) for ids in ([],['s02'],['s03']*2,['s14','s03'],s.PICKS)]+[
                dict(samples48=self.note['samples48']+1),dict(untouched=18),
                dict(reviewedFlags=dict(flags,localDrop=['s14'])),dict(reviewedFlags=dict(flags,tail=[])),
                dict(reviewedFlags=dict(flags,channelReadback=['s03','s04','s05']))]:
            self.assertRaises(ValueError,s._combine,dict(self.note,**edit),self.first,self.alt)
        for edit in (dict(acceptedRaw=False),dict(fullRawListening=False),dict(humanApproved=True),
                     dict(joins=self.note['joins'][:-1]),dict(windows=self.note['windows'][:-1])):
            raw = s.encode(dict(self.note,**edit))
            self.cut.PIN = s.digest(raw)
            with patch.dict(self.files,{self.cut.LISTEN:raw}):
                self.assertRaisesRegex(ValueError,'intact|windows',s._takes,dict(listen=self.cut.PIN))


class Selection(unittest.TestCase):
    def test_timeline_and_audited_words(self):
        selection = simulated(s.clock.takes_plan())
        chosen,report,edits,_,gate = selection
        for row in report['items']:
            row['blindAsrSha'] = s.digest(row['id'].encode())
        report['wordChanges'] = {}
        gate['audit'] = s.digest(s.encode(report))
        with fake_record(selection):
            job,rows,pcm = s.clock.build(selection)
            kept = {item['id']:item for item in chosen['items']}
            note = dict(samples48=job['samples48'],pcmSha=job['pcmSha'],comments=['mock']*19,
                        joins=report['joins'],heard={},reviewedFlags={'channelReadback':['s03']},
                        selectedSourceSHA={r['id']:r['blindAsrSha'] for r in report['items']})
            with patch.object(s,'_takes',return_value=(kept,note)),patch.object(s,'_proof',return_value=note):
                items = s.check_selection(job,rows,pcm)
                self.assertEqual(len(items),19)
                self.assertEqual(items[-1]['end48'],len(pcm)//2)
                self.assertRaises(ValueError,s.check_selection,job,(chosen,report,dict(edits,s02=b'?')),pcm)
                self.assertRaises(ValueError,s.check_voice,job,pcm[:-2])
                for change in [dict(sourceAudio=True),dict(paddingSamples=800),dict(frames=job['frames']-1)]:
                    self.assertRaises(ValueError,s.check_voice,dict(job,**change),pcm)
                shifted = deepcopy(job)
                shifted['shots'][3]['start48'] += 2
                self.assertRaises(ValueError,s.check_voice,shifted,pcm)
                shifted = deepcopy(job)
                shifted['cues'][53]['events'][1]['start48'] += 2
                self.assertRaisesRegex(ValueError,'event timing',s.check_selection,shifted,rows,pcm)
                with patch.dict(note,selectedSourceSHA=dict(note['selectedSourceSHA'],s01='changed')):
                    self.assertRaises(ValueError,s.check_selection,job,rows,pcm)
                report['items'][3]['secondMinusFirst'] = -5.1
                job['audit'] = gate['audit'] = s.digest(s.encode(report))
                self.assertRaises(ValueError,s.check_selection,job,rows,pcm)

    def test_policy_isolated_contract_and_credit(self):
        s._policy()
        self.assertIsNot(s._engine,sound119)
        self.assertNotEqual(s.PLAN,sound119.PLAN)
        self.assertIs(s._engine._edition,s._edition)
        self.assertIsNot(s._engine._owner,sound119._owner)
        self.assertIs(s.mix.__globals__['_policy'],s._policy)
        self.assertIs(s.verify.__globals__['_edition'],s._edition)
        self.assertIs(s._engine.mix_filters,s.prior.mix_filters)
        self.assertIs(s.check_credits,s.prior.check_credits)
        self.assertEqual(s.M.name,'Nimbus-Eveningland.mp3')
        self.assertIn('clock120.py',s.TOOLS)
        self.assertNotIn('clock120.py',sound119.TOOLS)

    def test_owner_rechecks_the_120_worker(self):
        lease = dict(phase='mix-120',pid=s.os.getpid())
        g = SimpleNamespace(LEASE='lease',ours=lambda r:True,alive=lambda r:True)
        with (patch.object(s,'guard',return_value=g),patch.object(s,'read',return_value=lease) as reader,
              patch.object(Path,'glob',return_value=[]),patch.object(Path,'exists',return_value=False)):
            owned = s._owner()
            owned()
            reader.return_value = dict(lease,phase='mix-119')
            self.assertRaises(ValueError,owned)
            self.assertRaises(ValueError,s._owner())
            reader.return_value = lease
            with patch.object(Path,'glob',return_value=[s.W/'other-worker.json']):
                self.assertRaises(ValueError,owned)


if __name__=='__main__':
    unittest.main()
