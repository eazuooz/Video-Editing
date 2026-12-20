"""Memory-only rawcheck106 fixture, no recordings, documents or gate produced."""
from copy import deepcopy
from contextlib import ExitStack
import json
import unittest
from unittest.mock import patch

import rawcheck106 as rc
from rawcheck106 import flight106 as flight
from series import P, A, W, read, sha


def fixture():
    """Use reviewed packet times and synthetic buffer lengths, stub out all future files."""
    source=rc.checked(rc.SOURCE,rc.SOURCE_SHA)
    profile=rc.checked(A/'103/profile.json',rc.PROFILE)
    study,log=flight._evidence()
    plan=read(P/'drafts/106-pilot.json')
    plan.update(status='locked',contactStudy=flight.STUDY_SHA,gameShots={})
    for name in flight.GAMES:
        s=log['shots'][name]
        n=study['frameReview']['shots'][name]
        cut=dict(window=name,pts=s['pts'],viewport=n['crop'],anchors=n['anchors'])
        plan['gameShots'][name]=dict(clip=study['clip'],sha256=study['source'],start=s['start'],
            end=s['end'],frames=flight.TOTALS[name],cuts=[cut],observation=n['observation'],
            limits=n['scope'],localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    start=dict(n=106,source=rc.SOURCE_SHA,plan=source['plan'],engine=profile['engine'],
               driver=source['programs']['voice106.py'])
    voice=dict(n=106,planSha=source['plan'],profile=profile,items=[],samples=62*24000,
               listened=False,asrChecked=False,approved=False)
    gate=dict(n=106,reviewed=list(range(1,63)),holds=[],listened=True,acceptedRaw=True,
              humanApproved=False,mixedListening=False,notes=['test only'],rate=24000,
              plan=source['plan'],samples=voice['samples'],voice='a'*64,audit='b'*64,
              monitor='c'*64,rawMonitor='d'*64,timing='e'*64,flags={'4':['words']},
              extraListens=[],additionalChecks=[],mixRecheck=[4],retakes=[],revisions=[],reused=0)
    prefix=gate['voice'][:20]
    blind=rc.ROOT/('blind-'+prefix)
    folder=rc.ROOT/('monitor-'+prefix)
    manifest=dict(slug=P.name,paths=dict(script=(blind/'input.json').as_posix()),
        tts=dict(outputDir=blind.as_posix(),filenameStem='voice',tailRatioThreshold=.07,tailDecayMsThreshold=70))
    audit=dict(plan=gate['plan'],voice=gate['voice'],runner=rc.RUNNER,model=rc.speech_review.model.name,
               settings='f'*64,files={'input.json':'input','voice.asr-review.json':'review'},
               items=[],needsListening=[4],listening=False,accepted=False)
    monitor=dict(plan=gate['plan'],voice=gate['voice'],monitor=gate['rawMonitor'],rate=24000,
                 betweenTakes=6000,processed=False,heard=False,segments=[])
    script=dict(scenes=[])
    report=dict(complete=True,sceneCount=62,scenes=[])
    docs={rc.GATE:gate,rc.PLAN:plan,rc.AUDIO/'profile.json':profile,
          rc.ROOT/('voice-'+gate['plan']+'.json'):voice,blind/'audit.json':audit,
          P/'voice-settings'/('106-'+prefix+'.json'):manifest,blind/'input.json':script,
          blind/'voice.asr-review.json':report,folder/'inputs.json':monitor}
    buffers={}
    acoustic=dict(overlapsOrInvalid=[],activeMedianDb=-18.,secondMinusFirst=0.,peakDb=-6.,
                  clip=0,firstActiveMs=20,lastActiveMs=980)
    parts=[]
    words=[]
    for line in plan['lines']:
        i=line['id']
        tag=f'c{i:03}'
        h=f'{i:064x}'
        ref=rc.digest(line['ko'].encode())
        filename=f'106-{i:03}-{ref[:18]}.wav'
        part=bytes((i,0))*24000
        buffers[rc.AUDIO/filename]=(h,24000,part)
        parts.append(part)
        voice['items'].append(dict(id=i,shot=line['shot'],sha256=h,samples=24000,sampleRate=24000,
                                   file=filename,textSha=ref))
        said='테스트' if i==4 else line['ko']
        raw=dict(scene=tag,text=said,audio_sha256=h,words=[dict(text=said,timestamp=[.02,.95])])
        words.append(raw)
        key='asr/'+tag+'.json'
        docs[blind/key]=raw
        audit['files'][key]=tag
        audit['items'].append(dict(id=i,sha256=h,expected=line['ko'],recognized=said,seconds=1.,
            tailOk=True,relativeDb=0.,check=['words'] if i==4 else [],normalizedMatch=i!=4,**acoustic))
        script['scenes'].append(dict(id=tag,lines=['']))
        report['scenes'].append(dict(scene=tag,expected='',recognized=said,audio_sha256=h,
            acousticChecks=dict(duration=1.,sampleRate=24000,endingHeuristicPassed=True)))
        begin=30000*(i-1)
        monitor['segments'].append(dict(id=i,start=begin,end=begin+24000))
    data=bytes(12000).join(parts)
    buffers[folder/'line-monitor.wav']=(gate['rawMonitor'],len(data)//2,data)
    gate['listen']=list(range(0,78,10))
    monitor['starts']=list(map(float,gate['listen']))
    gate['listeningCopies']=dict(record=gate['monitor'],samples=len(data)//2,
        slices=[rc.digest(data[s:s+480000]) for s in range(0,len(data),480000)])
    job,poses=rc.cue106.build(plan,voice,audit,words,log)
    h=rc.digest(''.join(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n' for row in poses).encode())
    job.update(plan=gate['plan'],voice=gate['voice'],audit=gate['audit'],scoreSha=h,
        score='score-'+h[:20]+'.jsonl',fullFrameLog=flight.LOG_SHA,implementation=sha(P/'cue106.py'),
        guide=sha(P/'guide106.py'),flight=sha(P/'flight106.py'),clock=sha(P/'cue100.py'),
        pilotRunner=sha(P/'pilot106.py'),motion=sha(P/'score106.py'),study=flight.STUDY_SHA)
    key=rc.digest(json.dumps(job,sort_keys=True).encode())[:12]
    gate.update(timingPath='timing-'+prefix+'-'+key+'.json',scoreSha=h,**{k:job[k] for k in rc.FRAMES})
    timing=rc.ROOT/gate['timingPath']
    docs[timing]=job
    pins={timing:gate['timing'],rc.GATE:'0'*64,W/job['score']:h}
    return docs,buffers,pins,start,acoustic,gate,job,monitor,data,parts,audit,words


class RawChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example=fixture()

    def setUp(self):
        (docs,buffers,self.pins,self.start,ac,self.g,self.j,self.m,self.data,
         self.parts,self.audit,self.words)=deepcopy(self.example)
        checked=rc.checked

        def wav(path,pin,count):
            actual,samples,block=buffers[path]
            self.assertEqual((pin,count),(actual,samples))
            return block

        stack=ExitStack()
        self.addCleanup(stack.close)
        for item in (patch.object(rc,'checked',lambda p,h:docs[p] if p in docs else checked(p,h)),
                     patch.object(rc,'sha',lambda p:self.pins[p] if p in self.pins else sha(p)),
                     patch.object(rc,'read',lambda p:{rc.ROOT/'voice-start-1.json':self.start}[p]),
                     patch.object(rc,'pcm',wav),patch.object(rc.speech_review,'flags',lambda p,t:ac),
                     patch.object(rc.cue106,'make',side_effect=AssertionError('must not persist')),
                     patch.object(rc.cue106,'store',side_effect=AssertionError('must not write')),
                     patch.object(rc.speech_review,'analyze',side_effect=AssertionError('must not run ASR'))):
            stack.enter_context(item)

    def test_existing_contract_and_pins(self):
        self.assertEqual(set(self.g),set(read(P/'trials/103-voice-gate.json')))
        got=rc.verify(self.g,self.j)
        self.assertEqual(json.loads(json.dumps(got)),got)
        self.assertEqual(set(got),{'driver','source','voiceGate','monitor','rawMonitor','voice','audit','timing'})
        self.assertTrue(all(len(h)==64 for h in got.values()))
        self.assertEqual(got['voiceGate'],self.pins[rc.GATE])
        self.assertEqual(got['timing'],self.g['timing'])
        self.assertEqual(self.j['uniqueGameFrames'],762)

    def test_review_state_and_review_order(self):
        for k,v in [('humanApproved',True),('humanListening',True),('mixedListening',True),
                    ('reviewed',list(range(2,63))),('listened',False),('holds',[4]),
                    ('acceptedRaw',1),('notes',[]),('publicUseConfirmed',True),('retakes',[4]),
                    ('humanReviewed',True),('reused',False)]:
            with self.subTest(k=k),patch.dict(self.g,{k:v}),self.assertRaises(ValueError):
                rc.verify(self.g,self.j)
        with self.assertRaises(ValueError):
            rc.verify(dict(self.g,notes=['changed in memory']),self.j)

    def test_lineage(self):
        self.start['plan']='other'
        with self.assertRaisesRegex(ValueError,'launch'):
            rc.verify(self.g,self.j)

    def test_blind_content_and_flags(self):
        for doc,k,v in [(self.words[3],'audio_sha256',self.words[4]['audio_sha256']),
                        (self.audit['items'][3],'recognized','other'),(self.audit['items'][3],'peakDb',1.),
                        (self.audit,'needsListening',[]),(self.g,'flags',{}),(self.audit,'files',{}),
                        (self.audit,'accepted',True)]:
            with self.subTest(k=k),patch.dict(doc,{k:v}),self.assertRaises(ValueError):
                rc.verify(self.g,self.j)

    def listen(self):
        rc.listening(self.g,self.m,self.data,self.parts)

    def test_whole_monitor_including_tail(self):
        self.assertEqual(len(self.g['listeningCopies']['slices']),8)
        for doc,k,v in [(self.m,'starts',self.m['starts'][:-1]),(self.g,'mixRecheck',[]),
                        (self.g['listeningCopies'],'slices',self.g['listeningCopies']['slices'][:-1]),
                        (self.m['segments'][2],'start',60001),(self.m['segments'][0],'id',True),
                        (self.m,'betweenTakes',7200)]:
            with self.subTest(k=k),patch.dict(doc,{k:v}),self.assertRaises(ValueError):
                self.listen()
        self.parts.reverse()
        with self.assertRaises(ValueError):
            self.listen()

    def test_additional_listens_bind_order_and_last_gap(self):
        block=self.parts[2]+bytes(14400)+self.parts[4]
        extra=dict(ids=[3,5],pcm=rc.digest(block+bytes(14400)))
        self.g.update(extraListens=[extra],additionalChecks=[3,5],mixRecheck=[3,4,5])
        self.listen()
        for doc,k,v in [(extra,'pcm',rc.digest(block)),(extra,'ids',[5,3]),(extra,'ids',[3,63]),
                        (self.g,'additionalChecks',[3]),(self.g,'mixRecheck',[3,4])]:
            with self.subTest(k=k),patch.dict(doc,{k:v}),self.assertRaises(ValueError):
                self.listen()

    def test_rebuild_rejects_altered_clock(self):
        self.j['cues'][0]['sourcePts'][1]+=1
        with self.assertRaisesRegex(ValueError,'timing'):
            rc.verify(self.g,self.j)

    def test_wrong_native_count(self):
        self.g['nativeImages']-=1
        with self.assertRaisesRegex(ValueError,'timing'):
            rc.verify(self.g,self.j)

    def test_missing_frame_total(self):
        del self.g['uniqueGameFrames']
        with self.assertRaisesRegex(ValueError,'timing'):
            rc.verify(self.g,self.j)

    def test_wrong_score_file(self):
        self.pins[W/self.j['score']]='0'*64
        with self.assertRaisesRegex(ValueError,'timing'):
            rc.verify(self.g,self.j)


if __name__=='__main__':
    unittest.main()
