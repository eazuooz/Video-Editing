"""Mesh inputs for the physical ticket display. Keep all source imports read-only."""
from cook092 import HOME, pieces
from room098 import visitor
from series import R, sha

MODELS=(
    ('007','Fish_1_A.fbx','fish',272,524),
    ('003','EA_Items_House_bowl_clay.fbx','bowl',112,208),
    ('003','EA03_Items_House_Book_01a.fbx','book',96,168),
    ('026','SM_Gem_A.fbx','gem',19,34),
    ('024','Stone_1.fbx','stone',26,48),
    ('003','EA03_Prop_Pier_01b.fbx','pier',453,738),
)


def files():
    for code,name,*_ in MODELS:
        root,=(p for p in HOME.glob(code+'-*') if p.is_dir())
        path,=root.rglob(name)
        assert path.resolve().is_relative_to(HOME.resolve())
        yield path


def signature():
    return {f.relative_to(R).as_posix():sha(f) for p in files()
            for f in (p,p.with_suffix('.fbx.meta'))}


def kit():
    assets={}
    for row,file in zip(MODELS,files(),strict=True):
        _,_,name,count,triangles=row
        mesh=max(pieces(file.read_bytes()),key=lambda m:len(m['mat']))
        assert len(mesh['xyz'])==count*3
        assert len(mesh['mat'])==triangles and len(mesh['tri'])==3*triangles
        assert 0<=min(mesh['tri'])<=max(mesh['tri'])<count
        assets[name]=mesh
    return assets
