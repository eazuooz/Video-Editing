"""CPU-only test cases for the original text records and a synthetic four-take pickup."""
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import sound119
import sound_pick119 as s
from test_sound119 import fixture
from heard130 import encode


def sample():
    note = dict(s.read(s.P/s.FIRST),firstListen=s.EXTRA[s.FIRST])
    rows,checks,source = s._first(note)
    doc = s.read(s.ORIGINAL/'request.json')
    request = dict(doc,scenes=[a for a in doc['scenes'] if a['id'] in s.PICKS],
                   predecessor=note['voice'],startAfter=dict.fromkeys(s.PICKS,1),
                   study=note['firstListen'],driver=s.EXTRA['pickup119.py'])
    key = s.voice.digest(request)
    root = s.HOME/('pickup-'+key[:16])
    folder = root/'asr'
    old = s.read(s.ORIGINAL/'native/takes.json')
    book = {k:dict(old[k],seed=2,last=2,off=2 if k=='s02' else 0) for k in s.PICKS}
    files = {}
    def put(path,doc):
        files[path] = encode(doc)
        return s.digest(files[path])
    items,scenes = [],[]
    selected = ['s02','s04']
    chosen = dict(note['firstSourceSHA'])
    for k in s.PICKS:
        item = dict(rows[k],sha256=s.digest(k.encode()),asrSha=s.digest(('test'+k).encode()))
        sha = put(folder/'asr'/(k+'.json'),dict(scene=k,audio_sha256=item['asrSha'],text=k,words=[k]))
        if k in selected:
            chosen[k] = sha
        items.append(item)
        scenes.append(dict(scene=k,expected='',recognized=k,audio_sha256=item['asrSha'],
                           acousticChecks=dict(endingHeuristicPassed=k!='s02')))
    pin = put(root/'result.json',dict(source,items=items,fingerprint=key,needsReview=['s02'],
              inputSha=put(root/'request.json',request),takesSha=put(root/'native/takes.json',book),
              scriptSha=put(folder/'input.json',dict(scenes=[dict(id=k,lines=['']) for k in s.PICKS]))))
    cfg = dict(slug=s.P.name,paths=dict(script=(folder/'input.json').as_posix()),tts=dict(
        outputDir=folder.as_posix(),filenameStem='voice',tailRatioThreshold=.07,tailDecayMsThreshold=70))
    script = put(s.P/'voice-settings'/('119-pickup-'+pin[:20]+'.json'),cfg)
    first = s.read(s.ORIGINAL/'asr/job.json')
    job = put(folder/'job.json',dict(voice=pin,input=key,driver=s.EXTRA['pickup119.py'],
              script=script,runner=first['runner'],model=first['model'],ids=s.PICKS))
    report = put(folder/'voice.asr-review.json',dict(complete=True,sceneCount=4,scenes=scenes))
    tails = [k for k in rows if (k=='s02' if k in selected else not checks[k][1])]
    note.update(selected=selected,selectedSourceSHA=chosen,pickup=pin,pickupJob=job,pickupReport=report,
                fullRawListening=True,acceptedRaw=True,untouched=16,
                reviewedFlags=dict(channelReadback=['s02','s06'],tail=tails))
    listen = put(s.P/s.RECEIPT,note)
    cut = SimpleNamespace(__file__=s.P/'voice_cut119.py',PIN=listen,LISTEN=s.P/s.RECEIPT)
    return note,cut,files,root,(rows,checks,source)


class Pickup(unittest.TestCase):
    def setUp(self):
        self.note,self.cut,self.files,self.root,self.first = sample()
        original = s.Path.read_bytes
        def data(path):
            if path in self.files:
                return self.files[path]
            if path.is_relative_to(self.root):
                raise AssertionError('Unexpected file '+str(path))
            return original(path)
        def listing(path,pattern):
            return [self.root if pattern=='pickup-*' else s.ORIGINAL]
        self.enterContext(patch.object(s.Path,'read_bytes',data))
        self.enterContext(patch.object(s.Path,'glob',listing))
        self.enterContext(patch.object(s,'sha',side_effect=lambda p:s.digest(data(p))))
        self.enterContext(patch.object(s.Path,'is_file',return_value=True))
        self.enterContext(patch.dict(sys.modules,voice_cut119=self.cut))
        self.alt = s._pickup(self.note,self.first[0],self.first[2])

    def test_both_books_and_gate(self):
        rows,chosen = s._combine(self.note,self.first,self.alt)
        gate = dict(voice=s.digest(encode(chosen)),listen=self.cut.PIN)
        self.assertEqual(s._takes(gate),(rows,self.note))
        self.assertEqual(rows['s02'],self.alt[0]['s02'])
        self.assertEqual(rows['s11'],self.first[0]['s11'])
        self.assertEqual(chosen['origins']['s06'],self.note['voice'])
        self.assertEqual(chosen['origins']['s04'],self.note['pickup'])
        for k in ('voice','listen'):
            with self.assertRaises(ValueError):
                s._takes(dict(gate,**{k:'0'*64}))
        self.cut.PIN='1'*64
        with self.assertRaises(ValueError):
            s._takes(gate)

    def test_changed_original_or_pickup(self):
        with self.assertRaises(ValueError):
            s._first(dict(self.note,firstSourceSHA=self.note['selectedSourceSHA']))
        for suffix in ('request.json','native/takes.json','asr/input.json','result.json',
                       'asr/job.json','asr/voice.asr-review.json'):
            p = self.root/suffix
            with self.subTest(path=suffix),patch.dict(self.files,{p:self.files[p]+b' '}),self.assertRaises(ValueError):
                s._pickup(self.note,self.first[0],self.first[2])
        p = self.root/'asr/asr/s04.json'
        with patch.dict(self.files,{p:self.files[p]+b' '}):
            alt = s._pickup(self.note,self.first[0],self.first[2])
            with self.assertRaises(ValueError):
                s._combine(self.note,self.first,alt)

    def test_no_implicit_selection_or_stale_flags(self):
        flags = self.note['reviewedFlags']
        for edit in [dict(selected=ids) for ids in ([],{},['s01'],['s02']*2,['s04','s02'],s.PICKS)]+[
                dict(untouched=14),dict(samples48=self.note['samples48']-2),
                dict(selectedSourceSHA=self.note['firstSourceSHA']),
                dict(reviewedFlags=dict(flags,tail=[])),dict(reviewedFlags=dict(flags,localDrop=['s10'])),
                dict(reviewedFlags=dict(flags,channelReadback=['s04','s06'])),
                dict(reviewedFlags=dict(flags,channelReadback=['s02']))]:
            with self.subTest(edit=edit),self.assertRaises(ValueError):
                s._combine(dict(self.note,**edit),self.first,self.alt)

    def test_complete_review_and_unchanged_engine(self):
        self.assertIsNot(s._engine,sound119)
        self.assertIsNot(sound119._takes,s._engine._takes)
        self.assertNotIn('pickup119.py',sound119.TOOLS)
        self.assertIs(s._engine.mix_filters,sound119.mix_filters)
        for k,v in [('fullRawListening',False),('acceptedRaw',False),('humanApproved',True),
                    ('joins',self.note['joins'][:-1]),('windows',self.note['windows'][:-1])]:
            data = encode(dict(self.note,**{k:v}))
            self.cut.PIN = s.digest(data)
            with patch.dict(self.files,{self.cut.LISTEN:data}),self.assertRaisesRegex(ValueError,'intact|windows'):
                s._takes(dict(listen=self.cut.PIN,voice='0'*64))


class Selection(unittest.TestCase):
    def test_checked_readback_and_exact_words(self):
        j,pcm,(kept,note) = fixture()
        edits = {k:encode(dict(shot=k)) for k in kept}
        evidence = [dict(id=k,shot=r['shot'],activeMedianDb=-15,secondMinusFirst=0,drops=[],
                         clip=0,tailOk=True,holds=[],longGaps=[],samples48=r['samples'],
                         firstActiveMs=0,lastActiveMs=r['samples']/48,blindAsrSha=k,asrSha=s.digest(edits[k]))
                    for k,r in kept.items()]
        joins = s.clock.compare(evidence)
        note.update(joins=joins,heard={},selectedSourceSHA={k:k for k in kept},firstSourceSHA={k:'old' for k in kept})
        chosen = dict(n=119,items=list(kept.values()),origins={k:'0'*64 for k in kept})
        report = dict(n=119,plan=s.PLAN,items=evidence,joins=joins,wordChanges={},
                      listen=j['gate']['listen'],mapped=s.CUES)
        rows = chosen,report,edits
        j['voice'] = j['gate']['voice'] = s.digest(encode(chosen))
        j['audit'] = j['gate']['audit'] = s.digest(encode(report))
        read,sha = s.read,s.sha
        with (patch.object(s._engine,'_takes',return_value=(kept,note)),
              patch.object(s,'read',side_effect=lambda path:note if path==s.P/s.RECEIPT else read(path)),
              patch.object(s,'sha',side_effect=lambda path:j['gate']['listen'] if path==s.P/s.RECEIPT else sha(path))):
            self.assertEqual(len(s.check_selection(j,rows,pcm)),18)
            with self.assertRaises(ValueError):
                s.check_selection(j,(chosen,report,dict(edits,s12=b'other')),pcm)
            with patch.dict(note,selectedSourceSHA=note['firstSourceSHA']),self.assertRaises(ValueError):
                s.check_selection(j,rows,pcm)
            report['items'][3]['secondMinusFirst']=-5.1
            j['audit']=j['gate']['audit']=s.digest(encode(report))
            with self.assertRaises(ValueError):
                s.check_selection(j,rows,pcm)


    def test_live_pins(self):
        s._policy()
        self.assertEqual(s.MUSIC,sound119.MUSIC)
        self.assertIs(s.check_credits,sound119.check_credits)


if __name__=='__main__':
    unittest.main()
