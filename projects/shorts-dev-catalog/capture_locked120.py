"""120 only. Recognize the locked lesson without changing the signed native score."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import stat
import sys

import bind120 as binding
from scene_windows import require
from series import D, P, Q, W, read, sha


KEY = '517564e5f9f8e124'
PILOT = 'token120-8ed76d75caea7771'
ROOT = Q/'120'
LINK = ROOT/'token120-lesson-v3.json'
LINK_SHA = '0f9ced8e2ad2420d54bf0f2ddc491b941888a7b769691d0a6ef097b41d27ae86'
LOCK = ('19ae60f31881d6da788fa97224800f95ac8befd1fd8ff955ea137558ea8cd423',
        '707cf44b01669440b322a21a317daefcceca7e76b3486ffdb445b88fe0d7d1ee',
        'd46fc7b646abfbe27e0a4376288c2e6ccca521657ce0570afc08c12c3b446be2')
SOURCE = P/'capture_studies.py'
PINS = {
    SOURCE:'a803e23577aebc5beefb93398369445af64b6165cdae5c3ba75c602bc281b13d',
    P/'bind120.py':'5a5d29f40e895e9f54ba046f7cda89b45519ac6898f8fd895a59342a0c06708e',
}


def sources():
    require(__debug__ and Path(__file__).resolve()==P/'capture_locked120.py'
            and Path(binding.__file__).resolve()==P/'bind120.py'
            and all(p.resolve()==p and sha(p)==pin for p,pin in PINS.items()),
            'Review capture or binding source')


def exact(path,directory=False):
    binding.local(path,D)
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    require(kind(info.st_mode) and not info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
            and (directory or info.st_nlink==1),'Inspect redirected or shared entry '+path.name)


def bank(root,expected):
    exact(root,True)
    # Case-sensitive exact names even on Windows. Reject stale attempts, aliases
    # of the lesson and files that merely start with the original pilot key.
    seen = set()
    for path in root.iterdir():
        if not path.name.casefold().startswith('token120-'):
            continue
        require(path.name in expected,'Inspect existing launch '+path.name)
        exact(path,root==W and path.name==PILOT)
        seen.add(path.name)
    require(seen==expected,'Incomplete token pilot inventory')


def fresh(n):
    require(type(n) is int and n==120,'Only the locked 120 study')
    sources()
    exact(LINK)
    require(str(binding.LINK)==str(LINK) and sha(LINK)==LINK_SHA,'Review the 120 lock receipt')
    record = binding.inspect_locked()
    require(record['n']==120 and (record['planSha'],record['pilotSha'],record['trial'])==LOCK
            and record['story']==binding.tokens.DRAFT and sha(LINK)==LINK_SHA,'Changed 120 binding')
    trial = ROOT/(PILOT+'-check.json')
    require(sha(trial)==_driver.PROOF[120],'Changed pilot proof')
    pilot = read(trial)
    folder = W/PILOT
    # Image hashes are rechecked by the original capture loop inside its lease.
    require(set(pilot['frames'])=={f'{i:05}.png' for i in range(232)}
            and set(p.name for p in folder.glob('*.png'))==set(pilot['frames'])
            and (folder/'done.txt').read_text('utf-8-sig').strip()=='6000.6.0f1 232',
            'Recheck original token frames')
    # SingleWorker keeps its one-byte mutex file after removing the worker JSON.
    guard = W/'token120-worker.guard'
    bank(W,{PILOT,PILOT+'.log',PILOT+'.jsonl',PILOT+'.txt',guard.name})
    require(guard.read_bytes()==b'0','Unexpected pilot guard')
    bank(ROOT,{LINK.name,trial.name,PILOT+'-attempt.json',*pilot['sheets']})


def private_driver():
    sources()
    spec = spec_from_file_location('_locked_native120',SOURCE)
    driver = module_from_spec(spec)
    spec.loader.exec_module(driver)
    require(driver.PILOT[120]==PILOT and Path(driver.__file__)==SOURCE,'Changed pilot bank')
    driver.fresh = fresh
    return driver


_driver = private_driver()


def inspect():
    key,spec,_,frames = _driver.prepare(120)
    require(key==KEY and spec['count']==746 and spec['missingOffset']==0
            and spec['entry']==['TOKEN120_KEY','Yamyam120.TokenLab120.Run',746,2]
            and len(frames)==232,'Review 120 score or entry point')
    fresh(120)
    return key,spec


def capture(n,key):
    require(type(n) is int and n==120 and key==KEY,'Check locked study and key')
    _driver.capture(n,key)


if __name__=='__main__':
    if len(sys.argv)==1:
        key,spec = inspect()
        print(120,key,'pilot 232, new',spec['count'],'two-panel states',spec['settings']['.jsonl'])
    elif len(sys.argv)==4 and sys.argv[1:3]==['--capture','120']:
        capture(120,sys.argv[3])
    else:
        raise SystemExit('Inspect, then --capture 120 KEY once')
