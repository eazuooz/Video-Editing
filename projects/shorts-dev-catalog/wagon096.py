"""Read the wheel, cargo, lamp and plank from the project FBXs in their original slot order."""
from series import R,sha
from cook092 import HOME,pieces

MODELS=[('003','EA03_Prop_Wehicule_Whell_02a.fbx'),
        ('003','EA03_Prop_Container_Crate_01a.fbx'),
        ('003','EA03_Prop_Container_Barrel_01a.fbx'),
        ('012','EA_Enviro_Lamp_01a.fbx'),
        ('012','EA_Prop_Wooden_Plank_01a.fbx')]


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
    # One instance of the highest-detail mesh, never all three LODs together.
    meshes=[max(pieces(p.read_bytes()), key=lambda d:len(d['mat'])) for p in files()]
    assert [len(m['xyz'])//3 for m in meshes]==[513,300,272,877,18]
    return dict(zip(('wheel','crate','drum','lamp','plank'),meshes,strict=True))
