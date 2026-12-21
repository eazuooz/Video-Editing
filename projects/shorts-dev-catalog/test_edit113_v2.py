import unittest
import edit113_v2 as e
from series import read


class ReadingOrder(unittest.TestCase):
    def test_edits(self):
        segs=read(e.OLD/'subtitles.json')
        cues=read(next(e.ROOT.glob('timing-df7856bf*.json')))['cues']
        changed=set()
        for c,s in zip(cues,segs,strict=True):
            a=e.original.label(c,s)
            b=e.label(c,s)
            if a.tobytes()!=b.tobytes():
                changed.add(s['id'])
            self.assertEqual(a.crop((0,396,1080,1920)).tobytes(),b.crop((0,396,1080,1920)).tobytes())
        self.assertEqual(changed,{4,6,28,48,52,53})
        self.assertEqual(e.cut.subtitle_lines(segs[47]['ko'],e.BREAKS[48])[0],
                         ['물방울을 꺼도','물 높이는 양쪽이 같죠.'])
        self.assertTrue(e.DETAILS[52].endswith('?'))
        self.assertEqual(e.original.samples(cues),e.samples(cues))

    def test_previous_mix(self):
        data=read(e.OLD/'levels.json')
        self.assertEqual(data['frames'],5906*800)
        self.assertEqual(e.sha(e.OLD/'levels.json'),e.LEVELS)
        for name,key in [('mix.wav','mix'),('voice.wav','voice'),('master.m4a','aac')]:
            self.assertEqual(e.sha(e.A/'113'/e.EARLIER/name),data[key])
