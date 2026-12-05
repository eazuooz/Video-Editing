"""Commit only this finite revision, preserving other working and staged edits."""
import importlib.util
from pathlib import PurePosixPath
import sys
from config import HERE, ROOT, load, save

sys.dont_write_bytecode=True
helper=ROOT/'projects/kind-to-beginners/publishing/botw-v4/scoped-publishing-commit.py'
module=importlib.util.spec_from_file_location('ds_teaching_scoped',helper)
scoped=importlib.util.module_from_spec(module);module.loader.exec_module(scoped)
CONTROL='shared/publishing/video-production-control.json'
WORKLIST='shared/publishing/video-worklist.json'
DOCUMENT='docs/VIDEO_WORKLIST.md'
KEY='designSpecifics18Selected20261111'
PREFIX=HERE.relative_to(ROOT).as_posix()+'/'

def validate(spec):
    assert spec['scope']=='ds-teaching-v2'
    assert spec['ownedPaths'] and len(spec['ownedPaths'])==len(set(spec['ownedPaths']))
    for name in spec['ownedPaths']:
        path=PurePosixPath(name)
        assert name.startswith(PREFIX) and '..' not in path.parts and 'local' not in path.parts
        assert path.suffix in ('.json','.py','.cjs','.md') or path.name=='.gitignore'
        assert (ROOT/name).is_file()
    return sorted(spec['ownedPaths'])+[CONTROL,WORKLIST,DOCUMENT]

def overlay(name,raw,spec):
    if name==DOCUMENT:
        had_bom=raw.startswith(b'\xef\xbb\xbf')
        lines=raw.decode('utf-8-sig').splitlines(keepends=True)
        changed=[]
        for i,line in enumerate(lines):
            cells=line.split('|')
            if len(cells)==7 and cells[1].strip() in spec['episodes']:
                cells[3]=' '+spec['markdownProduction']+' '
                cells[4]=' '+spec['markdownReview']+' '
                lines[i]='|'.join(cells);changed.append(cells[1].strip())
        assert sorted(changed)==sorted(spec['episodes']),changed
        return (b'\xef\xbb\xbf' if had_bom else b'')+''.join(lines).encode('utf-8')
    if name==CONTROL:
        for key,value in spec['controlChanges'].items(): raw=scoped.patch(raw,[KEY,key],value)
        return raw
    assert name==WORKLIST
    data=scoped.load(raw)
    for episode in spec['episodes']:
        matches=[i for i,row in enumerate(data['rows']) if row['id']==episode]
        assert len(matches)==1,(episode,len(matches))
        index=matches[0]
        for key,value in spec['rowChanges'].items(): raw=scoped.patch(raw,['rows',index,key],value)
    return raw

if __name__=='__main__':
    scoped.SHARED={CONTROL,WORKLIST,DOCUMENT}
    scoped.validate=validate;scoped.overlay=overlay
    scoped.main()
