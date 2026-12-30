"""Metadata, font bounds and a mocked tile only. No production images or output."""
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import guide_gap117 as gap


class Ruler(unittest.TestCase):
    def test_read_only(self):
        original = Path.open
        def text_only(path,mode='r',*args,**kwargs):
            self.assertIn(mode,('r','rb'))
            self.assertIn(path.suffix,('.py','.json','.jsonl','.cs','.meta','.txt','.uproject'))
            return original(path,mode,*args,**kwargs)
        with patch.object(Path,'open',text_only),patch.object(gap,'reserve') as lease,patch.object(gap,'guard') as guard:
            info = gap.proposal()
            with self.assertRaises(ValueError):
                gap.pilot('stale')
        guard.assert_not_called()
        lease.assert_not_called()
        self.assertEqual(info['samplesPerLanguage'],13)
        self.assertFalse(info['visualApproval'] or info['actualWordTiming'])
        self.assertIs(gap.resolve,gap.old.resolve)
        self.assertIs(gap.labels,gap.old.labels)

    def test_all_gates(self):
        for i,_,spoken,first in gap.old.samples():
            x = 708 if i==49 and spoken or i==50 else 276 if i==51 and spoken or 52<=i<=54 else None
            for t in (0,1,30,59,60):
                row = gap.old.score.pose(i,t)
                move = gap.boxes(row,spoken,first=first)
                if x is None:
                    self.assertIsNone(move)
                else:
                    src,dst = move
                    self.assertEqual((dst[0]+dst[2])//2,x-120+20*6)
                    self.assertEqual(src[0]-dst[0],98)
                    self.assertLess(dst[2],src[0])
        with self.assertRaises(ValueError):
            gap.boxes(gap.old.score.pose(49,0),True,first=False)
        with self.assertRaises(ValueError):
            gap.boxes(gap.old.score.pose(50,0),True,cue=52)

    def test_word_bounds_and_marker(self):
        for i,x in ((50,708),(52,276)):
            row = gap.old.score.pose(i,30)
            src,dst = gap.boxes(row,True)
            for current,nxt in (('지금','다음'),('Now','Next')):
                end = gap.old.base._bbox(x-98,610,current,33)[2]
                self.assertLess(end,dst[0])
                for box,cx in ((src,x+98),(dst,x)):
                    a,b,u,v = gap.old.base._bbox(cx,610,nxt,33)
                    self.assertTrue(box[0]<a<u<box[2] and 579<box[1]<b<v<box[3]<646)
                    self.assertGreaterEqual((a-end)*375/1080,7.9)

    def test_move_only_revealed_label(self):
        for i,spoken in ((49,False),(49,True),(51,False),(51,True),(54,False),(55,True)):
            tile = Mock()
            row = gap.old.score.pose(i,0)
            first = True if i==49 else None
            with patch.object(gap.old,'panel',return_value=tile):
                self.assertIs(gap.panel(None,row,spoken,first=first,lang='en'),tile)
            change = gap.boxes(row,spoken,first=first)
            if change:
                src,dst = change
                tile.crop.assert_called_once_with(src)
                self.assertEqual([v.args for v in tile.paste.call_args_list],
                                 [(gap.INK,src),(tile.crop.return_value,dst)])
            else:
                tile.crop.assert_not_called()
                tile.paste.assert_not_called()


if __name__=='__main__':
    unittest.main()
