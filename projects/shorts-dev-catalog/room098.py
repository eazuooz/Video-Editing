"""Interior props and animated visitor used for the sound-path experiment."""
from series import P,R,read,sha
from cook092 import HOME,pieces

MODELS=[('002','EAThe80_Prop_Bookcase_01a.fbx'),
        ('002','EAThe80_ArmChair_01a.fbx'),
        ('002','EAThe80_Rug_Straight_Blue_01a.fbx'),
        ('002','EAThe80_Door_int_01a.fbx')]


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
    assert [len(m['xyz'])//3 for m in meshes]==[179,296,218,196]
    assert [len(m['mat']) for m in meshes]==[256,560,356,341]
    return dict(zip(('books','chair','rug','door'),meshes,strict=True))


def visitor():
    source=P/'trials/061-input.json'
    assert sha(source)=='18d85e0148be17892758e6537f3c2b5ac06c736583efa6403059d31f9e09d903'
    rig=read(source)
    pins=rig['assets'].copy()
    meta=rig['meta'].copy()
    idle=next(k for k in pins if k.endswith('/Walk_A.fbx')).replace('/Walk_A.fbx','/Idle_A.fbx')
    pins[idle]='f25308ec16a9d854e6f5501b62ea7f6c786611fa321d8cf0ab6a687cb07e4067'
    meta[idle]='bce6f32bb54949c379afd65b8f99efbf14b7f6661ca1bda76a8ce99df3e1f9e7'
    assert list(pins)==list(meta)
    assert all(sha(R/p)==v and sha(R/(p+'.meta'))==meta[p] for p,v in pins.items())
    paths=[p.split('unity/VideoEditing/')[1] for p in pins]
    assert [p.split('/')[-1] for p in paths]==['Character_1_1_1.fbx','Walk_A.fbx','City Atlas Map.png','Idle_A.fbx']
    return paths,{**pins,**{k+'.meta':v for k,v in meta.items()}}
