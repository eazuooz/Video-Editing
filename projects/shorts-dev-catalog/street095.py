"""Read the car and streetscape from the project FBXs in their original slot order."""
from series import R,sha
from cook092 import HOME,pieces

MODELS=[('009','Car_1_MC_A.fbx'), ('001','Building_1_1_A.fbx'),
        ('001','Lamp_Court_1_A.fbx')]
# Offsets, local wheel coordinates and extents in metres, from the unscaled FBX.
AXLES=((-0.823451,0.016605,-0.933227),(0.823451,0.016605,-0.933228),
       (-0.82345,0.016605,1.345047),(0.823452,0.016605,1.345047))
RADIUS=.29527
HUB=RADIUS-.016605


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
    assert [len(m['xyz'])//3 for m in meshes]==[180,180,180,180,2704,1249,85]
    return dict(zip(('rr','rl','fr','fl','body','block','lamp'),meshes,strict=True))
