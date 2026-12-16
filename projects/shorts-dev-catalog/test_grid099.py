import unittest
from unittest.mock import patch
import grid099 as grid
from PIL import Image, ImageDraw


class Labels(unittest.TestCase):
    def test_every_caption(self):
        font = grid.face(50)
        missing = bytes(font.getmask(chr(888)))
        letters = set()
        original = grid.say

        def record(draw, x, y, label, *args, **kw):
            letters.update(label)
            original(draw, x, y, label, *args, **kw)

        with patch.object(grid, 'say', record):
            for i, end in grid.TICKS.items():
                scene = grid.pose(i, end)
                panel = Image.new('RGB', (902,902), grid.ink)
                d = ImageDraw.Draw(panel)
                grid.say(d,451,29,grid.titles[i],grid.white,38,837)
                grid.say(d,451,479,grid.notes[i],grid.mint,37,837)
                def locate(v):
                    x, y = grid.project(scene['below'],v,1)
                    return 61+x*grid.small, 509+(y-540)*grid.small
                grid.diagram(panel,d,scene,None,locate)
        self.assertIn('－', letters)
        self.assertEqual({c for c in letters if bytes(font.getmask(c)) == missing},set())


if __name__ == '__main__':
    unittest.main()
