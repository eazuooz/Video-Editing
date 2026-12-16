"""Read the five kitchen props from the project FBXs in their original slot order."""
from series import R,sha
from cook092 import HOME,pieces

MODELS=[('007',name+'.fbx') for name in ('StationTable_1_A','CuttingBoard_1_A','Dish_1_Plate','BreadSlice_A','Stool_1_A')]


def files():
    for code,name in MODELS:
        root,=(p for p in HOME.glob(code+'-*')if p.is_dir())
        path,=root.rglob(name)
        assert path.resolve().is_relative_to(HOME.resolve())
        yield path


def signature():
    return {f.relative_to(R).as_posix():sha(f) for p in files()
            for f in (p,p.with_suffix('.fbx.meta'))}


def kit():
    meshes=[x for path in files()for x in pieces(path.read_bytes())]
    assert [len(m['xyz'])//3 for m in meshes]==[144,108,169,170,256]
    return dict(zip(('counter','board','plate','bread','stool'),meshes,strict=True))
