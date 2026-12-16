"""Read the three stage props from the project FBXs in their original slot order."""
from series import R,sha
from cook092 import HOME,pieces

MODELS=[('061','LaudSpeaker_1_A.fbx'),('061','FloorLight_1_AA.fbx'),('061','Lamp_1_A.fbx')]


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
    assert [len(m['xyz'])//3 for m in meshes]==[321,80,134,162]
    return dict(zip(('speaker','stand','floor','lamp'),meshes,strict=True))
