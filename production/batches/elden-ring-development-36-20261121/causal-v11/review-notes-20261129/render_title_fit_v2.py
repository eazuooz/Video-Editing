"""Use the established renderer with this revision's explicit title contract."""
from pathlib import Path
import sys,argparse
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import render_reference as renderer
renderer.film.FORMAT=HERE/'format-contract-title-fit-v2.json'
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--edit',type=Path,required=True);p.add_argument('--capture',type=Path,required=True);p.add_argument('--execute',action='store_true');a=p.parse_args();renderer.run(a.edit,a.capture,a.execute)
