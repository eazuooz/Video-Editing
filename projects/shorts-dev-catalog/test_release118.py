"""No production jobs or media access. Word JSON and geometry certificates only."""
from contextlib import nullcontext
from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import Mock, patch

import board118
import release118 as r
from readback130 import align
from clock130 import frame

def metadata_clock():
    """Recreate frame boundaries from the archived word JSON only. No selection or media I/O."""
    plan = r.read(r.binding.PLAN)
    clock = r.assembly.clock
    root = r.assembly.sound.ROOT
    notes = r.read(r.assembly.voice_cut118.LISTEN)
    scenes = r.read(root/'request.json')['scenes']
    items = r.read(root/'result.json')['items']
    cues,shots,offset = [],[],0
    for i,(s,item) in enumerate(zip(scenes,items,strict=True),1):
        raw = r.read(root/'asr/asr'/(item['id']+'.json'))
        words = raw['words']
        for k,old,replacement in notes['heard'].get(str(i),[]):
            words[k]['text'] = replacement
        for k,l,h in notes['pauses10ms'].get(str(i),[]):
            words[k]['timestamp'][1] = l/100
            words[k+1]['timestamp'][0] = h/100
        raw['text'] = ' '.join(w['text'].strip() for w in words)
        matches,ws = align(s,raw,item['asrSamples'])
        gaps = [dict(afterWord=j,gap48=2*(b[1]-a[2])) for j,(a,b) in enumerate(zip(ws,ws[1:]))
                if 2*(b[1]-a[2])>31200]
        row = dict(asrSha=r.sha_bytes(raw),expected=s['text'],recognized=raw['text'],
                   samples48=item['samples'],longGaps=gaps,cues=matches)
        group,tokens = clock.boundaries(s['cues'],item,row,r.encode(raw),offset)
        for c in group:
            clock.mark(c,tokens,offset)
        if s['shot'].startswith('G'):
            clock.attach_game(group,plan['gameShots'][s['shot']])
        else:
            for c in group:
                c['clockFrames'] = clock.ticks(c)
        end = offset+item['samples']
        shots.append(dict(id=item['id'],shot=s['shot'],start48=offset,end48=end,start=frame(offset),
                          count=frame(end)-frame(offset),cues=[c['id'] for c in group]))
        offset = end
        cues.extend(group)
    game = sum(c['count'] for c in cues if 'sourcePts' in c)
    return dict(n=118,plan=r.PLAN,fps=60,rate=48000,frames=frame(offset),samples48=offset,
                gameFrames=game,engineFrames=frame(offset)-game,cues=cues,shots=shots,sourceAudio=False,
                localReviewOnly=True,voice='test',gate=dict(n=118,plan=r.PLAN,reviewed=list(range(1,68)),
                listened=True,acceptedRaw=True,holds=[]))


class Release118(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ed = r._edition(118,board118.INPUTS[:20])
        cls.plan = r.read(cls.ed.plan)
        cls.job = metadata_clock()
        poster,edits = r.finish._window(cls.job,cls.plan,r.COVER)
        cls.proof = dict(cover=poster,edits=edits,coverage=dict(game=520,unity=6995,sourceAudio=False),
                         files={f:'a'*64 for f in r.FILES},images={f'decoded-{k}-{i:04}.jpg':'b'*64
                         for i in (0,7514) for k in ('phone','full')})
        with patch.object(r.assembly.view.Native,'read',side_effect=AssertionError('PNG read')):
            cls.desk = r._desk(cls.plan,cls.job,cls.proof)

    def test_edition_and_references(self):
        for n,key in [(117,self.ed.key),(118,'f'*20)]:
            self.assertRaises(ValueError,r._edition,n,key)
        pins = r._source_study(self.plan)
        self.assertEqual(pins['plans/118.json'],r.PLAN)
        self.assertEqual(pins['gameSource'],self.plan['gameShots']['G3']['sha256'])
        self.assertEqual(len(pins['referenceSheet']),64)
        self.assertRaises(ValueError,r._source_study,dict(self.plan,code='B72'))
        with patch.dict(r.SOURCE_PINS,{'assembly118.py':'0'*64}):
            self.assertRaises(ValueError,r._source_study,self.plan)

    def test_desk_and_clock(self):
        self.assertEqual(self.job['samples48'],6011520)
        self.assertEqual(self.desk['nativeImages'],824)
        self.assertEqual(self.desk['imageManifest'],'f3d3cdc788cafd51ebae3b151b5fbbe2d9e17692b57f99275200a6a3c18eb8ab')
        self.assertEqual(len(self.desk['assetHashes']),4)
        self.assertEqual([self.desk['steps'][i-1]['cutFrames'] for i in (8,9,12)],
                         [[3244,3599],[3599,4214],[5174,5586]])
        self.assertEqual([s['shot'] for s in self.desk['steps']],[f'D{i}' for i in range(1,16)])
        self.assertEqual(self.proof['cover']['sourceFrame'],12984)
        self.assertIsNone(self.proof['cover']['frame'])
        for w in self.proof['edits']:
            a,b,lo,hi,x = board118.CROPS[w['shot']]
            self.assertEqual((w['firstPts'],w['endPts'],w['viewport'][0]),(lo,hi,x))
            self.assertEqual((b-a)*1001,hi-lo)

    def test_wrong_game_window_or_unrelated_desk_key(self):
        altered = deepcopy(self.proof)
        altered['edits'][1]['firstPts'] += 1001
        self.assertRaises(ValueError,r._desk,self.plan,self.job,altered)
        other = deepcopy(self.job)
        # This tick replacement cannot be approved from the unchanged asset hashes.
        other['cues'][30]['clockFrames'][3] = 57
        with self.assertRaisesRegex(ValueError,'sweep at 31'):
            r._desk(self.plan,other,self.proof)

    def test_wrong_tick_inside_monotonic_motion(self):
        other = deepcopy(self.job)
        frames = other['cues'][30]['clockFrames']
        frames[frames.index(8)] = 7
        self.assertEqual(r.assembly.view._validate(other),self.plan)
        with self.assertRaisesRegex(ValueError,'Wrong ordered desk movement'):
            r._desk(self.plan,other,self.proof)

    def test_cut_and_source_mapping(self):
        first = dict(referenceDuration=35.166667,
                     referenceMap=[dict(ref=[0,15.56],cues=[1,30],sourceMeaning='paper',revision='point'),
                                   dict(ref=[15.56,35.166667],cues=[31,67],sourceMeaning='curve',revision='desk')])
        rows = r._mapping(self.plan,self.job,first)
        self.assertEqual([w['cutFrames'] for w in rows],[[0,3244],[3244,7515]])
        first['referenceMap'][-1]['ref'][1] = 35.201458
        self.assertRaises(ValueError,r._mapping,self.plan,self.job,first)
        first['referenceMap'][-1]['ref'][1] = 35.166667
        first['referenceMap'][-1]['cues'] = [31,66]
        self.assertRaises(ValueError,r._mapping,self.plan,self.job,first)

    def test_audio_rows_and_join_clock(self):
        rows = r.mixed.spans(self.job)
        joins = [dict(before=a['take'],after=b['take'],sample48=2*b['startSample'],
                      cue=b['cues'][0],flag=False,db=1) for a,b in zip(rows,rows[1:])]
        audit = dict(records=[dict(item,voiceOverResidual=2,holds=[]) for item in rows],
                     levels=dict(joins=joins,review=[]),listenAgain=[])
        log = dict(observations=[row['take'] for row in rows])
        r._audio_rows(self.job,audit,log)
        self.assertRaises(ValueError,r._audio_rows,self.job,audit,dict(observations=log['observations'][:-1]))
        audit['records'][2]['holds'].append('tail')
        self.assertRaises(ValueError,r._audio_rows,self.job,audit,log)
        audit['listenAgain'] = rows[2]['cues']
        r._audio_rows(self.job,audit,log)
        joins[-1]['sample48'] += 2
        self.assertRaises(ValueError,r._audio_rows,self.job,audit,log)
        joins[-1]['sample48'] -= 2
        joins[0]['db'] = -3
        self.assertRaises(ValueError,r._audio_rows,self.job,audit,log)

    def test_listening_tails(self):
        pcm = bytes(range(24))
        def segment(a,b):
            return dict(start=a,end=b,sha256=sha256(pcm[2*a:2*b]).hexdigest())
        r._windows(pcm,[segment(0,7),segment(5,12)])
        self.assertRaises(ValueError,r._windows,pcm,[segment(0,5),segment(6,12)])
        self.assertRaises(ValueError,r._windows,pcm,[segment(0,11)])

    def documents(self,**change):
        evidence = {k:'c'*64 for chunk in r.DEPENDENCIES for k in chunk}
        policy = r.read(r.dashboard.R/'shared/publishing/video-production-control.json')['endToEndReviewPolicy']
        viewer = dict(viewerQuestion='dots?',answer='sampled',limitations='isolated samples',
                      tests=[dict(expect='ink',seen='path')],observedFrames=[0,7514],
                      continuousReferencePlayback=False,checks={k:'policy fixture' for k in policy['checks']})
        viewer.update(change)
        passed = [dict(observations='check',actions='fix',recheck='compare') for _ in range(3)]
        passed[0].update(referenceDuration=35.166667,referenceMap=[
            dict(ref=[0,35.166667],cues=[1,67],sourceMeaning='line',revision='test')])
        playback = dict(decoded=7515,callbacks=7515,dropped=0,rate=1,outputMuted=True,sha256='c'*64)
        q = self.ed.qa
        metadata = {self.ed.plan:self.plan, self.ed.copy:dict(ko=dict(title='test')),
                    q/'levels.json':dict(final={}),q/'english.json':dict(corrections={})}
        with patch.object(r,'read',side_effect=metadata.__getitem__),patch.object(r,'_desk',return_value=self.desk):
            return r._documents(self.ed,self.proof,self.job,playback,evidence,viewer,passed,
                                'fixture','verified samples','inspected cards')

    def test_three_local_reviews(self):
        docs = self.documents()
        q = self.ed.qa
        self.assertEqual(len(docs),5)
        self.assertEqual(docs[q/'pass-1.json']['sourceLabel'],'B71')
        self.assertEqual(docs[q/'pass-2.json']['desk'],self.desk)
        receipt = docs[self.ed.receipt]
        self.assertFalse(any(receipt[k] for k in ('humanApproved','publicUseConfirmed','uploaded','releaseApproved')))
        for i,stage in enumerate(r.STAGES,1):
            report = docs[q/f'pass-{i}.json']
            self.assertEqual(report['checkId'],stage)
            self.assertEqual(r.sha_bytes(report),receipt['reviews'][i-1]['evidenceSha'])
        self.assertRaises(ValueError,self.documents,observedFrames=[0,63])
        self.assertRaises(ValueError,self.documents,continuousReferencePlayback=True)
        self.assertRaises(ValueError,self.documents,humanApproved=True)

    def test_guard_does_not_start_recognition(self):
        a = r.assembly.Assembly()
        a.owned = Mock()
        a.inputs = Mock()
        q = self.ed.qa
        sealed = dict(edition=self.ed.key)
        with patch.object(r,'inspect',return_value=sealed),patch.object(r.mixed,'paths',
                return_value=(q,None,None,q/'mix-readback',None)),patch.object(r.Path,'is_file',return_value=True), \
                patch.object(r.mixed,'run',return_value={'audit':'different'}) as run, \
                patch.object(r,'check_audio',return_value={'audit':'original'}),patch.object(r,'_copy') as copy, \
                patch.object(r.assembly.shared.Assembly,'resource',return_value=nullcontext()) as reserve:
            self.assertRaises(ValueError,r.package,a,'decoded','listen')
            reserve.assert_called_once_with(a,'package-118')
            a.owned.assert_called_once_with('package-118')
            run.assert_called_once_with(a,'decoded',start=False)
            copy.assert_not_called()


if __name__=='__main__':
    unittest.main()
