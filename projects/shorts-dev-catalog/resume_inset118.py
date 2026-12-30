"""Finish the interrupted D8/D9 guide inspection with byte-identical earlier sheets."""
from pathlib import Path
import sys

import guide_inset118_v2 as view
from guide_inset118_v2 import digest, require
from series import D, W, read, sha, guard, reserve

KEY = '8ba015843dc003334545a314a9ab6527bead773ef9e4c2573f8228016256eb7c'
FIRST = '6a72cf4400a735fb463411c925fa91e2f7b0db435353634f0a352a185c3b1179'
binding = view.base.binding
ROOT = binding.Q/('inset118-'+KEY[:16])
ORDER = ('00095','00','01','00108','02','03','00125','04')
NAMES = [f'{lang}-{item}.png' for lang in ('ko','en') for item in ORDER]


def inspect():
    info = view.proposal()
    require(__debug__ and digest(info)==KEY and binding.local(ROOT,D).is_dir()
            and not ROOT.is_symlink(), 'Changed guide or location')
    files = {f.name:sha(binding.local(f,D)) for f in ROOT.iterdir()
             if f.is_file() and not f.is_symlink()}
    require(len(list(ROOT.iterdir()))==len(files) and 13<=len(files)<=16
            and set(files)==set(NAMES[:len(files)]) and digest({k:files[k] for k in NAMES[:13]})==FIRST,
            'Preserve prior proof and all original sheets')
    return info,dict(inputs=KEY,source=sha(Path(__file__)),sheets=files)


def resume(key):
    info,doc = inspect()
    require(key==digest(doc),'Recheck partial inspection')
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason(),'Busy')
    with reserve('118-inset-pilot'):
        worker = read(W/'worker.json')
        def pulse():
            binding.studies.ready(g,worker)
            binding.studies.scope(118)
        pulse()
        require(inspect()==(info,doc),'Changed input')
        pulse()
        # The original writer opens missing files exclusively and verifies every existing byte.
        path,pin = view._driver._pilot(ROOT,info,pulse)
        require(all(sha(ROOT/k)==v for k,v in doc['sheets'].items()) and
                read(path)['inputs']==info and set(read(path)['sheets'])==set(NAMES),'Guide drift')
        return path,pin


if __name__=='__main__':
    if len(sys.argv)==1:
        _,doc = inspect()
        print('Kept',len(doc['sheets']),'key',digest(doc))
    elif len(sys.argv)==3 and sys.argv[1]=='--resume':
        print(*resume(sys.argv[2]))
    else:
        raise SystemExit('Preview before --resume KEY')
