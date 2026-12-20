"""All timelines below are test fixtures in memory. No media or receipts are written."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

import flight110 as f


def fixture():
    pts = f.packets()
    offsets = dict.fromkeys(f.GAMES, 0)
    poses = f.poses()
    index = {(r['id'],r['tick']):j for j,r in enumerate(poses)}
    counts = {1:92, 2:112, 30:116, 31:130, 32:114}
    cursor = 0
    cues = []
    for i in range(1,60):
        shot = f.LINES[i]
        n = counts.get(i, 73)
        cue = dict(id=i, shot=shot, start=cursor, count=n, samples=n*f.SAMPLES-1,
                   lead=0, silence=1, file=str(i), sha256=str(i))
        if shot in pts:
            off = offsets[shot]
            cue.update(sourcePts=pts[shot][off:off+n], sourceOffset=off, scale='1/15360',
                       sourceAudio=False)
            offsets[shot] += n
        else:
            changes = range(6,66) if i in f.MOVING else ()
            ticks = f.clock_frames(i,n,changes)
            cue.update(clockFrames=ticks, views=[[shot,j,index[i,t]] for j,t in enumerate(ticks)])
        cursor += n
        cues.append(cue)
    return dict(cues=cues, shortages=[], frames=cursor, engineFrames=cursor-564, nativeImages=len(index),
                gameFrames=564, uniqueGameFrames=564, fullFrameLog=f.LOG_SHA, scoreSha=f.NATIVE_SHA,
                plan='plan', voice='voice', audit='audit')


class Candidates(unittest.TestCase):
    def test_metadata_only(self):
        with patch.object(f.attic, 'prepare', side_effect=AssertionError), \
             patch.object(f.attic, 'capture', side_effect=AssertionError):
            report = f.report()
        self.assertTrue(report['candidateOnly'])
        self.assertFalse(report['sourceAudio'])
        self.assertEqual(report['gameFrames'], {'G1':204,'G2':360})
        self.assertEqual(len(report['movingLines']),17)
        self.assertEqual(len(report['holdLines']),37)
        self.assertEqual(report['nativePoses'],1074)

    def test_original_clock_and_anchors(self):
        cuts = f.packets()
        self.assertEqual(cuts['G1'], list(range(309504,361728,256)))
        self.assertEqual(cuts['G2'], list(range(674304,766464,256)))
        self.assertEqual((cuts['G1'][90],cuts['G1'][165]),(332544,351744))
        self.assertEqual((cuts['G2'][52],cuts['G2'][315]),(687616,754944))
        cuts['G2'].clear()
        self.assertEqual(len(f.packets()['G2']),360)

    def test_source_binding(self):
        notes, log = f._records()
        name = 'G1'
        shot = log['shots'][name]
        part = dict(window=name, viewport=shot['viewport'], pts=shot['pts'],
                    anchors=notes[name]['anchors'])
        take = dict(clip=log['clip'],sha256=log['source'],cuts=[part],start=shot['start'],
                    end=shot['end'],frames=204,sourceAudio=False,localScopeChecked=True,confirmed=True)
        self.assertEqual(f.timeline_clips(name,take,log), f.packets()[name])
        for change in (dict(confirmed=False), dict(cuts=[part,part]), dict(sourceAudio=True),
                       dict(cuts=[dict(part, viewport=[0,0,1080,1080])]),
                       dict(cuts=[dict(part, anchors=[])]),dict(sha256='other')):
            with self.assertRaises(ValueError):
                f.timeline_clips(name,dict(take,**change),log)
        log['shots'][name]['pts'][0] = float(shot['pts'][0])
        with self.assertRaises(ValueError):
            f.timeline_clips(name,take,log)

    def test_attic_pose_identity(self):
        index = {(r['id'],r['tick']):r for r in f.poses()}
        self.assertEqual(len(index),1074)
        pilot = list(f.attic.pilot())
        self.assertEqual(len(pilot),108)
        for r in pilot:
            self.assertEqual(r,index[r['id'],r['tick']])
        self.assertEqual(index[37,60]['yaw'],22.)
        self.assertEqual(index[38,30]['yaw'],22.)
        self.assertEqual(index[43,30]['yaw'],0.)
        self.assertEqual(index[52,29]['rows'],8)
        self.assertEqual(index[52,30]['rows'],64)
        self.assertEqual(index[56,60]['board'],0.)

    def test_optical_events(self):
        self.assertEqual(f.events(), dict(
            insertBits=[[0,504],[5,496],[15,480],[25,448],[35,384],[45,256],[55,0]],
            removeBits=[[0,0],[6,256],[16,384],[26,448],[36,480],[46,496],[56,504]],
            windowVisible=[[0,True],[57,False]], rows=[[0,8],[30,64]]))

    def test_only_explicit_boundaries(self):
        self.assertEqual(f.clock_frames(33,10),[30]*10)
        self.assertEqual(f.clock_frames(52,67,[*range(1,30),*range(35,66)]),
                         [*range(30), *([29]*5), *range(30,61), 60])
        for i,n,edges in ((1,10,()),(10,2,[1]),(37,100,()),(6,60,range(1,61)),
                          (37,100,[1,*range(1,60)]),(25,64,[True,*range(2,61)])):
            with self.assertRaises(ValueError):
                f.clock_frames(i,n,edges)


class Guards(unittest.TestCase):
    def test_replays_gaps_and_motion(self):
        job = fixture()
        f.check_clock(job)
        for i,change in ((1,dict(crossfade=1)), (2,dict(sourceOffset=0)), (30,dict(sourceAudio=True)),
                         (31,dict(lead=1)),(32,dict(start=1)),(3,dict(sourcePts=[])),
                         (4,dict(clockFrames=[0]*73)), (35,dict(shot='D6'))):
            altered = deepcopy(job)
            altered['cues'][i-1].update(change)
            with self.assertRaises(ValueError):
                f.check_clock(altered)
        for i,key in ((1,'sourcePts'), (31,'sourcePts'), (37,'clockFrames'), (52,'views')):
            altered = deepcopy(job)
            values = altered['cues'][i-1][key]
            values[34] = values[33]
            with self.assertRaises(ValueError):
                f.check_clock(altered)

    def test_incomplete_listening_is_not_review(self):
        job = fixture()
        items, segments, end = [], [], 0
        for c in job['cues']:
            i = c['id']
            start = end + (6000 if i>1 else 0)
            end = start + c['samples']
            segments.append(dict(id=i,start=start,end=end))
            items.append(dict(c,sampleRate=f.RATE))
        starts = list(range(0,(end+f.RATE-1)//f.RATE,10))
        voice = dict(n=110, items=items, samples=sum(x['samples'] for x in items), planSha='plan')
        monitor = dict(plan='plan',voice='voice',rate=f.RATE,processed=False,monitor='monitor',
                       starts=starts,segments=segments,betweenTakes=6000)
        gate = dict(n=110, reviewed=list(range(1,60)), holds=[], rate=f.RATE, samples=voice['samples'],
                    listened=True, acceptedRaw=True, rawMonitor='monitor', listen=starts,
                    **{k:job[k] for k in ('plan','voice','audit','scoreSha')})
        f._listening(gate,job,monitor,voice)
        for change in (dict(listened=False), dict(acceptedRaw=False),dict(holds=[5]),
                       dict(reviewed=list(range(1,59))),dict(voice='old'),dict(scoreSha='old'),
                       dict(rawMonitor='old'),dict(listen=starts[1:])):
            with self.assertRaises(ValueError):
                f._listening(dict(gate,**change),job,monitor,voice)
        with self.assertRaises(ValueError):
            f._listening(dict(gate,listen=starts[:-1]),job,dict(monitor,starts=starts[:-1]),voice)
        segments[-1]['end'] -= 1
        with self.assertRaises(ValueError):
            f._listening(gate,job,monitor,voice)

    def test_never_substitute_a_draft_for_missing_review(self):
        with patch.object(f,'read',side_effect=FileNotFoundError), \
             patch.object(f,'_pinned',side_effect=AssertionError), \
             patch.object(Path,'write_bytes',side_effect=AssertionError):
            with self.assertRaises(FileNotFoundError):
                f.reviewed()

    def test_receipt_chain_in_memory_only(self):
        # Synthetic JSON lives only in this dict. Altering the very last word
        # must invalidate an otherwise complete review.
        files = {}

        def put(path, value):
            files[path] = f.json.dumps(value, sort_keys=True).encode()
            return f.sha256(files[path]).hexdigest()

        job = fixture()
        notes, log = f._records()
        files[f.LOG] = f.LOG.read_bytes()
        files[f.STUDY] = f.STUDY.read_bytes()
        games = {}
        for name, shot in log['shots'].items():
            part = dict(window=name, viewport=shot['viewport'], pts=shot['pts'],
                        anchors=notes[name]['anchors'])
            games[name] = dict(clip=log['clip'],sha256=log['source'],cuts=[part],start=shot['start'],
                               end=shot['end'],frames=len(shot['pts']),sourceAudio=False,
                               confirmed=True,localScopeChecked=True)
        lines = [dict(id=i,shot=f.LINES[i],ko='fixture') for i in range(1,60)]
        plan = dict(n=110,clip=log['clip'],status='locked',gameShots=games,lines=lines)
        h = job['plan'] = put(f.P/'plans/110.json',plan)
        items, segments, end = [], [], 0
        for c in job['cues']:
            c['edges'] = dict(start=0,end=0,release=60)
            i = c['id']
            start = end + (6000 if i>1 else 0)
            end = start + c['samples']
            segments.append(dict(id=i,start=start,end=end))
            items.append(dict(c,sampleRate=f.RATE,textSha=f.sha256(b'fixture').hexdigest()))
        samples = sum(i['samples'] for i in items)
        voice = dict(n=110,items=items,samples=samples,planSha=h)
        pin = job['voice'] = put(f.ROOT/('voice-'+h+'.json'),voice)
        suffix = pin[:20]
        starts = list(range(0,(end+f.RATE-1)//f.RATE,10))
        monitor = dict(plan=h,voice=pin,rate=f.RATE,processed=False,monitor='a'*64,
                       starts=starts,segments=segments,betweenTakes=6000)
        mon = put(f.ROOT/('monitor-'+suffix)/'inputs.json',monitor)
        blind = f.ROOT/('blind-'+suffix)
        audit = dict(plan=h,voice=pin,files={},items=[])
        for item in items:
            name = f"c{item['id']:03}"
            key = 'asr/'+name+'.json'
            audit['files'][key] = put(blind/key,dict(scene=name,audio_sha256=item['sha256'],
                                                     words=[dict(text='fixture',timestamp=[0,1])]))
            audit['items'].append(dict(id=item['id'],expected='fixture',sha256=item['sha256']))
        job.update(audit=put(blind/'audit.json',audit), flight=f.sha(Path(f.__file__)),
                   score='score-'+f.NATIVE_SHA[:20]+'.jsonl')
        key = f.sha256(f.json.dumps(job, sort_keys=True).encode()).hexdigest()[:12]
        filename = 'timing-'+suffix+'-'+key+'.json'
        put(f.GATE,dict(n=110, reviewed=list(range(1,60)), holds=[], rate=f.RATE, samples=samples,
                        listened=True,acceptedRaw=True,monitor=mon,rawMonitor='a'*64,listen=starts,
                        timingPath=filename,timing=put(f.ROOT/filename,job),
                        **{k:job[k] for k in ('plan','voice','audit','scoreSha')}))
        with patch.object(Path,'read_bytes',lambda path: files[path]), patch.object(f,'sha',return_value=job['flight']):
            self.assertEqual(f.reviewed(),job)
            files[blind/'asr/c059.json'] += b' '
            with self.assertRaisesRegex(ValueError,'Changed record'):
                f.reviewed()


if __name__ == '__main__':
    unittest.main()
