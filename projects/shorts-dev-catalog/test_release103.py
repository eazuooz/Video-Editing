"""Offline tests using the real 103 source windows. No media creation or playback."""
import unittest
import lesson103
import release103 as release
from series import P, read, sha


class Gate(unittest.TestCase):
    def test_reviewed_inputs(self):
        study=release.sources()
        self.assertEqual(study['frames'],6327)
        self.assertEqual(study['timing'],sha(lesson103.TIMING))
        self.assertEqual(len(study['sourceReference']),14)

    def test_cuts(self):
        study=release.sources()
        shots=read(P/'plans/103.json')['gameShots']
        windows=release.contrast103.map_cuts(read(lesson103.TIMING),read(release.GAME))
        headings=[dict(cue=i,chapter=label,difference=2,overlap=.97)
                  for a,b,_,label in lesson103.CAPTIONS for i in range(a,b+1)]
        table=dict(chapterChecks=headings,sourceWindows=windows,referenceMap=lesson103.checked())
        pairs=release.correspondence(table,study,shots)
        self.assertEqual({r['sourceLabel']for r in pairs},{'B49'})
        first=windows[0].pop('first')
        with self.assertRaises(ValueError):release.correspondence(table,study,shots)
        windows[0]['first']=first
        headings[0]['overlap']=.74
        with self.assertRaises(AssertionError):release.correspondence(table,study,shots)
        headings[0]['overlap']=.97
        windows[0]['startMs']+=.001
        with self.assertRaises(ValueError):release.correspondence(table,study,shots)
        windows[0]['startMs']-=.001
        table['referenceMap'][1]['cues']=[99]
        with self.assertRaises(AssertionError):release.correspondence(table,study,shots)

    def test_replay(self):
        doc=dict(files={'captioned.mp4':'example'},validation='sample')
        r=dict(method=sha(release.packet.PROBE),source='source',sha='example',validation='sample',
               src=(release.packet.FOLDER/'captioned.mp4').as_uri(),mode='player',dimensions=[1080,1920],
               ended=True,rate=1,decoded=6327,dropped=0,drops=[],callbacks=6326,audioBytes=50,outputMuted=True,
               humanPlayback=False,elapsed=105.45,events=[['playing',0],['pause',105.45],['ended',105.45]])
        from unittest.mock import patch
        with patch.object(release,'sha',side_effect=lambda p:'source' if p.name=='player.html' else sha(p)):
            release.replay(r,doc)
            release.replay(dict(r,events=[['waiting',0]]+r['events']),doc)
            with self.assertRaises(AssertionError):
                release.replay(dict(r,events=[['playing',0],['waiting',40]]+r['events'][1:]),doc)
            for key,bad in [('ended',False),('drops',[[4,1]]),('mode','board'),('sha','other'),('callbacks',6325),
                            ('dimensions',[1920,1080]),('elapsed',90),('decoded',6326),('audioBytes',0)]:
                with self.subTest(key=key),self.assertRaises(AssertionError):
                    release.replay({**r,key:bad},doc)

    def test_repeat_window(self):
        cues=read(lesson103.TIMING)['cues']
        c=cues[28]
        origin=400*(c['start']+c['lead'])
        window=dict(start=origin//24000,samples=origin%24000+c['samples'])
        release.extra_coverage(cues,[window],{29})
        with self.assertRaises(AssertionError):release.extra_coverage(cues,[],{29})
        window['samples']-=1
        with self.assertRaises(AssertionError):release.extra_coverage(cues,[window],{29})

    def test_images(self):
        audit=dict(frames=6327,fps=60,width=1080,height=1920,nativeImages=1971,
                   motionFrames=5697,gameFrames=630,rawFlags=[],lowContrastCompared=[],
                   captionMismatch=[],worstPatch=[12,0],directLuma=[9,1],
                   projectedPixels={i:[0,1,0,0,.96]for i in range(51)},
                   checks=[[i,0] for i in range(165)])
        self.assertEqual(release.picture(audit),list(range(1,165,3)))
        for key,bad in [('rawFlags',[1]),('lowContrastCompared',[21]),('checks',[]),('motionFrames',5696),
                        ('worstPatch',[13,1]),('gameFrames',629),('projectedPixels',{})]:
            with self.subTest(key=key),self.assertRaises(AssertionError):
                release.picture({**audit,key:bad})
