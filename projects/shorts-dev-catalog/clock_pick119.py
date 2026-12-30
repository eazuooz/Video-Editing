"""TABS measured timeline. Use the original timing solver with a local frame study."""
from importlib.util import module_from_spec, spec_from_file_location
from clock130 import require, frame
import game_pick119 as game
from series import P,sha

PINS={'game_pick119.py':'5dc7e4ce4072de9325a41f972b34edeba4c0f0fbe7cb7e81e227183dffce3629',
      'clock119.py':'55137d26a763e56176d2bcc075264d323e37258ecae6a1ce4b0f84a8b2351a41',
      'compose119.py':'0f1624cc653b3f4d15c3884c1db095b48b48c29e229050f7106b6a916b43f26c'}


def local(name,pins):
    path=game.binding.local(P/name,P)
    require(__debug__ and sha(path)==pins[name],'Changed solver '+name)
    spec=spec_from_file_location('_tabs_cut_'+path.stem,path)
    read=module_from_spec(spec)
    spec.loader.exec_module(read)
    return read


engine=local('clock119.py',PINS)
engine.game=game
engine.attach_game=game.attach_game
engine.SOURCES=SOURCES={**engine.SOURCES,**PINS,**game.SOURCES}
PLAN,build,takes_plan=engine.PLAN,engine.build,engine.takes_plan
view=local('compose119.py',PINS)
view.game=game
