"""Remux revised English or repaired sound without re-encoding a single picture."""
from pathlib import Path
import json
import re
import shutil
import subprocess as sp
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mp4_tracks import optional_subtitles
from english import EDITS, NOTES
from remix import AUDIT, BATCH, OUTPUT, WORK, load, save, sha
sys.path.insert(0, str(BATCH/'audit-20261230'))
from inspect_three import srt, subtitles

REPORT = {row['id']:row for row in load(AUDIT/'summary.json')['rows'] if row['rank'] == 3}
FILES = {r['code']:r for k in ('core','archive1','archive2') for r in load(AUDIT/(k+'.json'))
         if r['code'] in REPORT}
SOUND = [c for c in REPORT if c not in EDITS]
assert len(REPORT) == len(FILES) == 21 and len(SOUND) == 6


def revise(row, out):
    code = row['code']
    original = Path(row['en'])
    shutil.copyfile(row['ko'], out['ko'])
    if code in EDITS:
        entries = re.split(r'\n\s*\n', original.read_text(encoding='utf-8-sig').strip())
        for number, text in EDITS[code].items():
            n, interval, *_ = entries[number-1].splitlines()
            assert int(n) == number
            entries[number-1] = f'{n}\n{interval}\n{text}'
        Path(out['en']).write_text('\n\n'.join(entries)+'\n', encoding='utf8')
    else:
        shutil.copyfile(original, out['en'])
    original_en, old_hash = srt(row, 'en')
    en, eh = srt(out, 'en')
    ko, kh = srt(out, 'ko')
    before = load(AUDIT/'analysis'/f'{code}.json')
    assert before['captions']['hashes'] == dict(ko=kh, en=old_hash)
    edits = {}
    for old,new in zip(original_en,en,strict=True):
        assert old[:2]==new[:2] and old[3]==new[3]
        if old[2] != new[2]:
            edits[new[3]]=new[2]
            assert max(map(len,new[2].splitlines())) <= 48
            assert len(re.sub(r'\s','',new[2])) / (new[1]-new[0]) <= 22
    assert edits == EDITS.get(code,{})
    checks = subtitles(out,ko,en,dict(ko=kh,en=eh),REPORT[code]['metrics']['duration'])
    assert not checks['issues'] and not [x for x in checks['hurry'] if x[1]=='en' and x[3]>30]
    return checks


def export(code):
    row, orig = FILES[code], REPORT[code]
    folder = OUTPUT / code
    folder.mkdir(exist_ok=True)
    out = {key:str(folder/(code+'.'+key+'.srt')) for key in ('ko','en')}
    assert sha(Path(row['file'])) == orig['sha']
    checks = revise(row,out)
    inputs = ['-i', row['file'], '-i', out['en']]
    src_audio = '0:a:0'
    if code in SOUND:
        mix = WORK / (code+'.m4a')
        assert sha(mix) == load(WORK / (code+'.mix.json'))['final']
        inputs += ['-i', str(mix)]
        src_audio = '2:a:0'
    destination = folder / (code+'.captioned.mp4')
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-xerror','-y',
            *inputs,'-map','0:v:0','-map',src_audio,'-map','1:s:0',
            '-c:v','copy','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=eng',
            '-metadata:s:s:0','handler_name=English','-disposition:s:0','0',
            '-movflags','+faststart',str(destination)],check=True)
    optional_subtitles(destination)
    changes=[]
    for i,issue in enumerate(orig['issues']):
        if code in SOUND:
            assert issue['kind']=='반주'
            stamp = '첫' if issue['sec'] < 500 else '두 번째'
            change = f'{stamp} 반복 전, 기존 반주의 박자를 맞춰 3초 동안 겹쳤어요. 설명 사이의 1.15초 공백을 없앴어요.'
        else:
            assert issue['kind']=='영문'
            change='영문 자막 · '+NOTES[code][i]
        changes.append(dict(at=issue['sec'],change=change))
    save(folder/'changes.json', changes)
    save(WORK/f'{code}.export.json',dict(source=orig['sha'],final=sha(destination),
                                        ko=checks['ko'],en=checks['en'],subs=checks['hashes']))
    print(code, checks['en'], len(changes), 'ready',flush=True)


if __name__=='__main__':
    for requested in sys.argv[1:] or [*EDITS, *SOUND]:
        export(requested)
