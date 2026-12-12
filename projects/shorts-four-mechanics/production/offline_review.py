"""Create a portable review copy with inline MP4s and covers, without a server."""
from base64 import b64encode,b64decode
from pathlib import Path
import hashlib,json,re

def offline(root):
    root=Path(root)
    page=(root/'index.html').read_text('utf8')
    records=json.loads((root/'review.json').read_bytes())['items']
    assert len(records)==page.count('<video ')==4
    hashes=[]
    for item in records:
        episode=item['id']
        for name,attr,mime in [('captioned.mp4','src','video/mp4'),('cover.jpg','poster','image/jpeg')]:
            path=f'{episode}/{name}'
            data=(root/path).read_bytes()
            digest=item['files'][name]['sha256']
            assert hashlib.sha256(data).hexdigest()==digest
            match=f'{attr}="{path}"'
            assert page.count(match)==1
            page=page.replace(match,f'{attr}="data:{mime};base64,{b64encode(data).decode("ascii")}"')
            hashes.append((attr,mime,digest))
    page=page.replace('로컬 검수용','오프라인 검수용').replace('직접 만든 Unity 장면과 도해로 설명하는 네 편입니다.', '자막 영상과 표지를 이 파일에 담았습니다. 클린본과 추가 파일 링크는 원래 출력 폴더에서 열립니다.')
    dest=root/'PC-review.html'
    dest.write_bytes(page.encode())
    saved=dest.read_text('utf8')
    for attr,mime in [('src','video/mp4'),('poster','image/jpeg')]:
        digest=[hashlib.sha256(b64decode(m[1],validate=True)).hexdigest() for m in re.finditer(f'{attr}="data:{mime};base64,([^"]+)"',saved)]
        assert digest==[sha for a,m,sha in hashes if a==attr]
    print('Embedded 4 captioned videos and 4 posters, verified SHA-256',dest.stat().st_size)

if __name__=='__main__':
    offline('D:/YamyamProduction/shorts-four-mechanics/v1/output')
