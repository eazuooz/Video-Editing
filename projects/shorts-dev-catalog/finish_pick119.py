"""Local paired decode. Retain the existing pixel tests, now with the reviewed G3 lead-in."""
from pathlib import Path
import clock_pick119 as clock
import sound_pick119 as sound

PINS={'clock_pick119.py':'f7d060ae8fa9c756ca6e248901c09e552cac859229c0645264080642f45d57cc',
      'finish119.py':'b01d2ce94b085dbe6a0e419ba3ce5bbb69180b9e04525be643b974ff49e4208a',
      'sound_pick119.py':'550671cc63b13e3a2c0d20b9a32a9f235dba9b5eb808df3bc9e9ef6c3d667719'}
engine=clock.local('finish119.py',PINS)
engine.game=clock.game
engine.clock119=clock
engine.compose119=clock.view
engine.LAYOUT={119:clock.view}
engine.sound119=sound
engine.TOOLS=TOOLS={**engine.TOOLS,**PINS,**clock.SOURCES,**sound.TOOLS}
engine.SOURCE=Path(__file__)
_window,metadata=engine._window,engine.metadata
inspect,checked,run=engine.inspect,engine.checked,engine.run
