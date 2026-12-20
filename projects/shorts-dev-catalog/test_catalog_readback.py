"""Use generated speech clocks and the immutable first delivery as independent fixtures."""
from pathlib import Path
import tempfile
import unittest
import numpy as np

import catalog_readback as audio
import readback106
from series import D, Q, read, sha


def clock(n):
    cues,takes=[],[]
    for j in range(n):
        cues.append(dict(id=j+1,start=40*j,lead=2,count=40,samples=14000,silence=2000,file=f'{j}.wav'))
        takes.append(dict(id=j+1,start=16000*j+800,end=16000*j+14800,correlation=.92))
    return cues,takes


class Readback(unittest.TestCase):
    def test_all_pauses_once(self):
        for n in (1,55,62,73):
            cues,takes=clock(n)
            spans=audio.spans(cues,40*n,takes)
            self.assertEqual(spans[0],(0,800,16000))
            self.assertEqual(spans[-1][2],16000*n)
            self.assertEqual(sum(b-a for a,_,b in spans),16000*n)

    def test_displaced(self):
        cues,takes=clock(3)
        for change in [dict(samples=13999),dict(start=39),dict(lead=3),dict(id=True),
                       dict(file='../00.wav'),dict(lead=-1)]:
            with self.assertRaises(ValueError):
                audio.spans([cues[0],dict(cues[1],**change),cues[2]],120,takes)
        for change in [dict(end=30801),dict(correlation=float('nan')),dict(correlation=.4),dict(id=3)]:
            with self.assertRaises(ValueError):
                audio.spans(cues,120,[takes[0],dict(takes[1],**change),takes[2]])
        with self.assertRaises(ValueError):
            audio.spans(cues,120,takes[:2])

    def test_blind_and_join(self):
        cues,_=clock(62)
        script,config=audio.mix.blind(Q/'106',range(1,63))
        self.assertEqual(script['scenes'],[dict(id=f'm{i:03}',lines=['']) for i in range(1,63)])
        self.assertEqual(config['tts']['filenameStem'],'mix')
        records=[dict(scene=f'm{i+1:03}',activeDb=-20 if i!=55 else -17,frames=[40*i,40*(i+1)]) for i in range(62)]
        rows=audio.joins(cues,records)
        self.assertEqual(len(rows),61)
        self.assertEqual([(r['cue'],r['db']) for r in rows if r['flag']],[(56,3),(57,-3)])
        records[-1]['scene']='m042'
        with self.assertRaises(ValueError):
            audio.joins(cues,records)

    def test_copy(self):
        with tempfile.TemporaryDirectory(dir=D/'temp') as d:
            path=Path(d)/'chunk.wav'
            data=np.arange(1200,dtype='<i2').tobytes()
            sig=audio.slice_pcm(path,data,3,True)
            self.assertEqual(audio.slice_pcm(path,data,3,False),sig)
            with self.assertRaises(FileExistsError):
                audio.slice_pcm(path,data,3,True)
            with self.assertRaises(ValueError):
                audio.slice_pcm(path,data[::-1],3,False)

    def test_original_mix_records(self):
        folder=Q/'100/edition-4438cd7c5b62a7345b84'
        audit=read(folder/'mix-readback/audit.json')
        wav=folder/'listen-24k.wav'
        self.assertEqual(sha(wav),audit['copy'])
        data=audio.pcm(wav,audit['frames'])
        rows=audit['records']
        self.assertEqual(len(data),9640*800)
        offset=0
        for i,r in enumerate(rows,1):
            a,b=r['frames']
            self.assertEqual(offset,a)
            chunk=folder/f'mix-readback/chunks/m{i:03}-scene.wav'
            self.assertEqual(audio.slice_pcm(chunk,data[a*800:b*800],b-a,False),r['audio'])
            offset=b
        self.assertEqual(offset,9640)

    def test_receipt(self):
        check=readback106
        check.sources()
        proof=dict(n=106,encoded='enc',assembly='source',sources=check.verify.PINS,
                   verifier=check.SOURCES['verify106.py'],localReviewOnly=True,humanApproved=False,
                   publicUseConfirmed=False,registered=False,decodedListening=False,fullPlayback=False,
                   images=list(range(124)),checks=[1]*62,audio={'takes':[1]*62})
        check.identity(proof,'enc','source')
        for update in [dict(n=100),dict(encoded='old'),dict(assembly='old'),dict(registered=True),
                       dict(publicUseConfirmed=True),dict(images=[]),dict(audio={'takes':[1]*61})]:
            with self.assertRaises(ValueError):
                check.identity(dict(proof,**update),'enc','source')


if __name__=='__main__':
    unittest.main()
