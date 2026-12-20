"""Assemble a fresh WE06 work copy with the Fish_1 prefab and only its dependencies."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[4] / 'unity/VideoEditing'
ROOT = Path('D:/YamyamProduction/sakurai-258')
PACK = Path('Assets/ThirdParty/YamyamAssetLibrary/004-viking-world-stylized-environment/Viking World')
STAGE = Path('Assets/VideoScenes/work-ethic/WE06/RiverChoice.cs')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def meta(path):
    return Path(str(path) + '.meta')


def guid(path):
    text = (SOURCE / meta(path)).read_text('utf8')
    match = re.search(r'^guid: ([0-9a-f]{32})$', text, re.MULTILINE)
    if not match:
        raise ValueError(f'No GUID in {meta(path)}')
    return match[1]


def fish_files():
    assets = json.loads((HERE / 'edit-blueprint.json').read_text('utf8'))['nativeDecision']['assetEvidence']
    prefab = PACK / 'Prefabs/Other/Fish_1.prefab'
    mesh = PACK / '3d Models/Props/Fish_1.fbx'
    mat = PACK / 'Materials/Other/Props_3.mat'
    textures = [PACK / f'Textures/Other/Props_3_{suffix}.png'
                for suffix in ('Normal', 'MetallicSmoothness', 'AlbedoTransparency')]
    if len(assets) != 1 or Path(assets[0]['path']) != prefab:
        raise ValueError('Check the WE06 asset list in edit-blueprint.json')
    if sha(SOURCE / prefab) != assets[0]['sha256'] or guid(prefab) != assets[0]['guid']:
        raise ValueError('The Fish_1 prefab changed')
    if guid(prefab) not in (HERE / STAGE.name).read_text('utf8'):
        raise ValueError('Update FishGuid in RiverChoice.cs')
    # External materials in this pack are referenced by the model importer.
    for parent, children in [(prefab, [mesh]), (meta(mesh), [mat]), (mat, textures)]:
        text = (SOURCE / parent).read_text('utf8')
        for child in children:
            if guid(child) not in text:
                raise ValueError(f'Check asset reference from {parent} to {child}')
    return [prefab, mesh, mat, *textures]


def stage(version, *, check_only=False):
    if not re.fullmatch(r'we06-v[0-9]+', version):
        raise ValueError(version)
    dest = ROOT / version / 'work/VideoEditing'
    if dest.exists() and not check_only:
        raise FileExistsError(dest)
    if dest.resolve().drive.upper() != 'D:' or not dest.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError(dest)
    files = set(fish_files())
    files.add(Path('Assets/VideoScenes/design-specifics-teaching-v2/DsLessonStage.cs'))
    files.add(Path('Assets/VideoScenes/design-25-30-unity-v2/asset-map.json'))
    for folder in ('Packages', 'ProjectSettings', 'Assets/Settings'):
        base = SOURCE / folder
        if not base.is_dir():
            raise FileNotFoundError(base)
        for path in base.rglob('*'):
            if not path.is_file():
                continue
            if path.suffix.lower() in {'.cs', '.dll', '.exe', '.bat', '.ps1', '.com', '.cmd'}:
                raise ValueError(path)
            files.add(path.relative_to(SOURCE))
    for file in list(files):
        for item in [file, *file.parents]:
            if item.parts and (SOURCE / meta(item)).is_file():
                files.add(meta(item))
    sources = {path: SOURCE / path for path in sorted(files)}
    sources[STAGE] = HERE / STAGE.name
    for target, src in sources.items():
        base = HERE if target == STAGE else SOURCE
        if not src.is_file() or not src.resolve().is_relative_to(base.resolve()):
            raise ValueError(src)
    if check_only:
        if dest.exists():
            for target, source in sources.items():
                staged = dest / target
                if not staged.resolve().is_relative_to(dest.resolve()) or sha(staged) != sha(source):
                    raise ValueError(f'Work copy differs: {target}')
            print(f'{len(sources)} source files match the staged copy. Target: {dest}')
        else:
            print(f'{len(sources)} source files verified. No project created. Target: {dest}')
        return
    if shutil.disk_usage(ROOT).free < 8 * 2**30:
        raise OSError('Check available space on D')
    dest.mkdir(parents=True)
    for target, src in sources.items():
        copy = dest / target
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, copy)
        if sha(copy) != sha(src):
            raise IOError(copy)
    print(f'{len(sources)} files copied and verified in {dest}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('version')
    parser.add_argument('--check', action='store_true', help='Check inputs without creating a work copy.')
    options = parser.parse_args()
    stage(options.version, check_only=options.check)
