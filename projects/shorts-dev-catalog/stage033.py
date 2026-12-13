"""Unity staging rows for episode 033. Mesh coordinates are in cells, normals face air."""
from mesh033 import make
from voxel033 import test
from math import sqrt


def surface_rows(model):
    for name,faces in model.items():
        if name in ('curve','blocks'):
            continue
        for q in faces:
            xyz=[v for corner in q['quad'] for v in corner]
            yield dict(scene=name,cell=q['cell'],axis=q['normal'],xyz=xyz,highlight=q['changed'])
    for i,xy in enumerate(model['curve']['ring']):
        yield dict(scene="curve",cell=[i,0,0],xyz=xy)


def verify_rows(model,rows):
    assert len(rows)==sum(len(v) for k,v in model.items() if k!='blocks' and k!='curve')+12
    for row in rows:
        if row['scene']=='curve':
            continue
        p=row['xyz']
        assert len(p)==12
        for axis,normal in enumerate(row['axis']):
            assert sum(p[axis::3])==4*row['cell'][axis]+2+2*normal
    # A view from the missing corner shows all three newly exposed faces.
    # Repeat from behind as a negative control. The count is an area in the
    # orthographic projection before testing the depth buffer.
    def view(sign):
        return [sum(sign*x/sqrt(3) for x in q['axis'])
                for q in rows if q['scene']=='seven' and q['highlight']]
    assert len(view(1))==3 and min(view(1))>.57 and max(view(-1))<0
    assert [row['cell'] for row in rows if row['scene']=='rightGone' and row['highlight']]==[[15,2,2]]
    return dict(near=view(1),opposite=view(-1),curveVertices=12,quads=len(rows)-12)


def prep():
    import json, hashlib
    from pathlib import Path
    from series import P,Q,W,R,read,sha,store
    t=P/'trials/033-input.json'
    a=read(t)
    assert a['plan']==sha(P/'drafts/033-preflight.json')
    assert all(sha(R/f)==pin for f,pin in a['assets'].items())
    m=Q/'033/model-164bd448bb9a30ca.json'
    assert sha(m)=='3eed62f1169b9d30373490a342cf5b431f0cffcb260fa84c6323c13dbef1437f'
    assert read(m)['driver']==sha(P/'mesh033.py') and read(m)['basis']==sha(P/'voxel033.py')
    assert read(m)['geometry']==make() and read(P/'trials/033-voxel.json')['measurements']==test()
    rows=list(surface_rows(make()))
    checks=verify_rows(make(),rows)
    raw=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    digest=hashlib.sha256(raw).hexdigest()
    dst=W/('mesh033-'+digest[:16]+'.jsonl')
    if not dst.exists():dst.write_bytes(raw)
    assert sha(dst)==digest
    record=dict(n=33,model=sha(m),driver=sha(Path(__file__)),file=dst.name,sha256=digest,tests=checks,
                input=sha(t),source=sha(P/'mesh033.py'),capture=False,realGame=False)
    path=P/'trials/033-geometry.json'
    if not path.exists():store(path,record)
    assert read(path)==record
    print(dst.name,checks,sha(path))

if __name__=='__main__':
    prep()
