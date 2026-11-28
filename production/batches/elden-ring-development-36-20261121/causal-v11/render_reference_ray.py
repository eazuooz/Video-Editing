"""Use the revised ray-visibility question in the preserved Shorts compositor."""
import argparse
from copy import deepcopy
from pathlib import Path
import render_reference as renderer
from prepare_reference_edit import read,sha

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--edit',type=Path,required=True);p.add_argument('--capture',type=Path,required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    plan=read(a.edit);assert plan['episode']=='33'
    assert dict((r['path'],r['sha256']) for r in plan['inputs'])[str(Path(__file__))]==sha(Path(__file__))
    old=renderer.film.compositor
    def compositor(contract,number):
        assert number=='33';contract=deepcopy(contract)
        contract['titles'][number]['titleLines']=plan['openingTitleLines']
        painter=old(contract,number)
        assert all(painter.title.getlength(line)<=940 for line in plan['openingTitleLines'])
        return painter
    renderer.film.compositor=compositor
    renderer.run(a.edit,a.capture,a.execute)
