"""Read only the signed local lesson cuts and individual audio stems."""
import hashlib, json, shutil, sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
BATCH = SCRIPTS.parents[1]
ROOT = BATCH.parents[2]
DATA = Path('D:/YamyamProduction/sakurai-audit-20261230')
OUT = DATA.with_name('sakurai-revision49')
WORK = OUT/'narration-work'
sys.path.insert(0,str(BATCH))
CODES='B12 B14 B18 B20 B26 E15 J09 M26'.split()

def load(file):
    return json.loads(file.read_text(encoding='utf-8-sig'))

def save(file,value):
    file.write_text(json.dumps(value,indent=1,ensure_ascii=False)+'\n',encoding='utf8')

def digest(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

ROSTER = {r['code']:r for r in load(DATA/'core.json') if r['code'] in CODES}
assert set(ROSTER)==set(CODES)

def prepare(k):
    row=ROSTER[k]
    src=Path(row['file']).parents[2]
    ref=WORK/k/'source'
    ref.mkdir(exist_ok=True,parents=True)
    for name in ('clock/clock.json','audio/mix.json'):
        shutil.copyfile(src/name,ref/Path(name).name)
    clock=load(ref/'clock.json')
    mix=load(ref/'mix.json')
    for suffix in ['captioned.mp4','clean.mp4']:
        path=Path(row['file'].replace('captioned.mp4',suffix))
        target=ref/suffix
        if not target.exists() or (target.stat().st_size!=path.stat().st_size):
            shutil.copyfile(path,target)
        assert digest(target)==row['hashes'][path.name]
    if k!='M26':
        source = 'clock/narration.wav' if clock.get('channelVoice') else 'audio/narration-balanced.wav'
        for name,to in [(source,'voice.wav'),('audio/game.wav','game.wav')]:
            shutil.copyfile(src/name,ref/to)
        assert digest(ref/'voice.wav')==mix['levels']['outputSha256']
        (ref/'ambient-list.txt').write_text("file 'game.wav'\n",encoding='utf8')
    print(k,ref,'ready',flush=True)

if __name__=='__main__':
    for code in (sys.argv[1:] or CODES): prepare(code)
