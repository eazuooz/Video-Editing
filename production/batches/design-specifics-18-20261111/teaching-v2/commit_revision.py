"""Commit only this finite revision, preserving other working and staged edits."""
import importlib.util
from pathlib import PurePosixPath
import re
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
UNITY_PREFIX='unity/VideoEditing/Assets/VideoScenes/design-specifics-teaching-v2/'
UNITY_YAML_SUFFIXES=('.meta','.unity','.mat')

def validate_native_yaml(name):
    # Unity writes empty YAML values with one trailing space. Preserve native
    # scene bytes: their SHA is also the saved-scene capture evidence.
    for line in (ROOT/name).read_text(encoding='utf-8-sig').splitlines():
        if line.rstrip(' \t')!=line:
            assert re.fullmatch(r'\s*[\w]+:[ \t]+',line), (name,'Unexpected YAML trailing whitespace')

original_git=scoped.git
object_cache={}
def scoped_git(*args,**kwargs):
    if args[:5]==('-c','core.whitespace=trailing-space,space-before-tab,cr-at-eol','diff','--cached','--check'):
        patterns=[f':(glob){UNITY_PREFIX}**/*{suffix}' for suffix in UNITY_YAML_SUFFIXES]
        patterns.append(UNITY_PREFIX.rstrip('/')+'.meta')
        exclusions=[p.replace(':(glob)',':(exclude,glob)') if p.startswith(':(glob)') else ':(exclude)'+p for p in patterns]
        original_git(*args,'--','.',*exclusions,**kwargs)
        relaxed=('-c','core.whitespace=space-before-tab,cr-at-eol,-blank-at-eol',*args[2:])
        return original_git(*relaxed,'--',*patterns,**kwargs)
    # The shared helper writes the same owned blob to two isolated indexes.
    # Object IDs depend on these exact arguments and bytes, not the index.
    if args and args[0] in ('hash-object','cat-file'):
        key=(args,kwargs.get('data'))
        if key not in object_cache: object_cache[key]=original_git(*args,**kwargs)
        return object_cache[key]
    return original_git(*args,**kwargs)

def validate(spec):
    assert spec['scope']=='ds-teaching-v2'
    assert spec['ownedPaths'] and len(spec['ownedPaths'])==len(set(spec['ownedPaths']))
    for name in spec['ownedPaths']:
        path=PurePosixPath(name)
        assert '..' not in path.parts and 'local' not in path.parts
        if name.startswith(PREFIX):
            assert path.suffix in ('.json','.py','.cjs','.md') or path.name=='.gitignore'
        else:
            assert name.startswith(UNITY_PREFIX) or name==UNITY_PREFIX.rstrip('/')+'.meta'
            assert path.suffix in ('.cs','.meta','.unity','.mat'), 'No media/vendor additions in the scoped scene commit.'
            if path.suffix in UNITY_YAML_SUFFIXES: validate_native_yaml(name)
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
    scoped.git=scoped_git
    scoped.main()
