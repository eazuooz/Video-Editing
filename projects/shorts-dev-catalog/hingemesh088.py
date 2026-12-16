"""Use the project's own interior door vertices and selected fully skinned rig."""
from pathlib import Path
from math import dist
import numpy as np
from decisions import P, R, read, sha
from mane077 import fbx_channel
from swing088 import HEIGHT, SCALE, knob


def geometry():
    assert sha(P/'mane077.py')=='f51eed996f3e9dbd1a1e617917db5d90908574b789627e4fd0620f7363cfb78a'
    library=R/'unity/VideoEditing/Assets/ThirdParty/YamyamAssetLibrary'
    file,=library.glob('002-*/EmaceArt/*/Models/EAThe80_Door_int_01a.fbx')
    meta=Path(str(file)+'.meta')
    assert sha(file)=='a611feda220f24160bda785bf199905f47ca008e9f60d392ae371dec681d1993'
    assert sha(meta)=='a874ba7cde4bff81af7fe68774fdd228acda3907585ebc9fc19002fc55f96747'
    raw=file.read_bytes()
    vertices=fbx_channel(raw,'Vertices','d').reshape(-1,3)
    assert vertices.shape==(196,3)
    xyz=vertices*[-SCALE,SCALE,SCALE]+[0,HEIGHT/2,0]
    for side in (-1,1):
        cluster=xyz[-side*vertices[:,2]>.145]
        assert len(cluster)==30
        centre=(cluster.max(0)+cluster.min(0))/2
        assert dist(centre,knob(0,side))<2e-6
    indices=fbx_channel(raw,'PolygonVertexIndex','i')
    face=[];faces=[];colors=[]
    for i in indices:
        face.append(int(i if i>=0 else ~i))
        if i>=0:continue
        pts=vertices[face,:]
        # Mark hardware separately. Face outlines of the inset panels remain intact.
        brass=np.max(abs(pts[:,2]))>.145
        paint=0xffbd31 if brass else (0x98392a if np.max(abs(pts[:,2]))>.086 else 0xdd5035)
        faces.extend([len(face),*face])
        colors.append(paint)
        face=[]
    assert not face and len(colors)==200 and len(faces)==941
    return dict(file=file.relative_to(R).as_posix(),sha256=sha(file),meta=sha(meta),
                vertices=xyz.ravel().tolist(),colors=colors,faces=faces)


def rig():
    assets=P/'trials/065-rig-input.json'
    options=P/'trials/065-rig-selection.json'
    assert sha(assets)=='99d5a8e8c7e8ced00de3dbc256ebc1a4f0a1764ae523e9b9ed4b17f493a96213'
    assert sha(options)=='b075841c8f430b6046796dc4c1a3ce249fe7ef332a8d2c1b1a309c20385fa21f'
    cfg=read(assets)
    out={}
    for name,pin in cfg['assets'].items():
        if Path(name).suffix not in ('.fbx','.png'):continue
        assert sha(R/name)==pin
        assert sha(R/(name+'.meta'))==cfg['meta'][name]
        out[name]=dict(sha256=pin,meta=cfg['meta'][name])
    assert len(out)==2
    return dict(files=out,parts=read(options)['selected'],choice=sha(options),source=sha(assets))
