"""Stage only two packs plus the current URP configuration in a fresh D work copy."""
import argparse,hashlib,json,shutil,re
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[4]/'unity/VideoEditing'
ROOT=Path('D:/YamyamProduction/sakurai-258')


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def stage(version):
    if not re.fullmatch(r'we03-v[0-9]+',version):raise ValueError(version)
    dest=ROOT/version/'work/VideoEditing'
    if dest.exists():raise FileExistsError(dest)
    assert SOURCE.is_dir() and dest.resolve().is_relative_to(ROOT.resolve())
    if shutil.disk_usage(ROOT).free<8*2**30:raise OSError('Check D space')
    data=json.loads((HERE/'edit-blueprint.json').read_text('utf8'))['nativeDecision']
    assets=data['assetEvidence']
    assert len(assets)==2
    folders=['Packages','ProjectSettings','Assets/Settings']
    files=['Assets/VideoScenes/design-specifics-teaching-v2/DsLessonStage.cs',
           'Assets/VideoScenes/design-25-30-unity-v2/asset-map.json']
    for asset in assets:
        path=SOURCE/asset['path']
        assert sha(path)==asset['sha256'] and asset['guid'] in Path(str(path)+'.meta').read_text('utf8')
        pack=Path(*Path(asset['path']).parts[:4])
        assert pack.name.startswith(('009-','032-'))
        folders.append(pack.as_posix())
    for folder in folders:
        path=SOURCE/folder
        for f in path.rglob('*'):
            if not f.is_file():continue
            assert f.suffix.lower() not in {'.cs','.exe','.dll','.bat','.ps1','.com'},f
            files.append(f.relative_to(SOURCE).as_posix())
    for name in files[:]:
        path=Path(name)
        for p in [path,*path.parents]:
            meta=Path(str(p)+'.meta')
            if (SOURCE/meta).is_file():files.append(meta.as_posix())
    files=sorted(set(files))
    dest.mkdir(parents=True)
    for name in files:
        src=SOURCE/name
        assert src.resolve().is_relative_to(SOURCE.resolve())
        target=dest/name
        target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(src,target)
    stage_path=dest/'Assets/VideoScenes/work-ethic/WE03'
    stage_path.mkdir(exist_ok=True,parents=True)
    shutil.copy2(HERE/'CornerPractice.cs',stage_path/'CornerPractice.cs')
    for x in assets:assert sha(dest/x['path'])==x['sha256']
    assert sha(HERE/'CornerPractice.cs')==sha(stage_path/'CornerPractice.cs')
    print(dest,len(files),'files, both prefab hashes match')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('version')
    stage(parser.parse_args().version)
