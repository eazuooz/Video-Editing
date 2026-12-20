"""Check G2/G3 identity, subtitle timing, and retained work without rendering."""
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from series import Q, D, P, read, sha
import edit100_v3 as cut
import package100 as pack


class Revision(unittest.TestCase):
    def setUp(self):
        self.rows=read(cut.prior/'subtitles.json')
        self.gate=read(P/'trials/100-voice-gate.json')
        self.clock=read(Q/'100'/self.gate['timingPath'])
        self.game=read(Q/'100/rush100-c770ba2407a006b3.json')

    def test_titles_and_intervals(self):
        with tempfile.TemporaryDirectory(dir=D/'temp') as folder:
            with patch.multiple(cut,create=True,cues=self.clock['cues'],timeline=self.clock,
                       plan=read(P/'plans/100.json'),h=self.gate['plan'],dest=Path(folder),qa=Path(folder)):
                self.assertEqual(cut.captions(),self.rows)
                self.assertEqual(sha(Path(folder)/'subtitles.json'),sha(cut.prior/'subtitles.json'))
                checked=pack.english().read_text('utf8').strip().split('\n\n')
                self.assertEqual(len(checked),70)
                for segment,block in zip(self.rows,checked,strict=True):
                    i,span,line=block.splitlines()
                    a,b=span.split(' --> ')
                    def ms(t):
                        h,m,sec=t.split(':')
                        return int(h)*3600000+int(m)*60000+round(1000*float(sec.replace(',','.')))
                    self.assertEqual(int(i),segment['id'])
                    self.assertEqual((a,b),(cut.stamp(segment['start']),cut.stamp(segment['end'])))
                    self.assertLessEqual(len(line)*1000,(ms(b)-ms(a))*18)
                    self.assertLessEqual(len(line),42)
                    self.assertEqual(line,pack.SHORT.get(int(i),segment['en']))

    def test_exact_regions_and_pairing(self):
        patches={n:'d'+str(n//2) for n in cut.patch_frames}
        with patch.object(cut.recrop,'sha',side_effect=lambda p:'d'+str(int(p.stem)//2)):
            index=cut.apply_patch_files(self.game,Path('test'),patches)
        original=read(Q/'100/rush100-c770ba2407a006b3.json')
        self.assertEqual(len(index),1632)
        for row in original['frames']:
            n=row['frame']
            if row['shot'] in ('G2','G3'):
                self.assertEqual(index[n]['sourcePts'],row['sourcePts'])
                self.assertEqual(index[n]['sha256'],patches[n])
                self.assertEqual(index[n]['detailBox'],index[n^1]['detailBox'])
            else:self.assertEqual(index[n],row)
        with self.assertRaises(AssertionError):cut.apply_patch_files(self.game,Path('test'),{})
        patches[1018]=patches[1020]
        with self.assertRaises(AssertionError):cut.apply_patch_files(self.game,Path('test'),patches)
