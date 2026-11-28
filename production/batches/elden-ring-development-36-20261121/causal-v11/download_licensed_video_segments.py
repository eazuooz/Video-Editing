"""Network-only bounded original-video acquisition; no decoder, model or render."""
import argparse,hashlib,json
from pathlib import Path
import requests

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(metadata,fmt,start,end,out):
    d=json.loads(metadata.read_text('utf8'));assert 'Creative Commons Attribution' in d.get('license','')
    f=next(f for f in d['formats'] if f['format_id']==fmt)
    assert f['protocol']=='m3u8_native' and f['height']>=1080 and 0<=start<end<=d['duration'] and end-start<=180
    proof=out/'download-proof.json'
    if proof.exists():
        p=json.loads(proof.read_text('utf8'));assert p['requested']==[start,end] and p['sha256']==sha(out/'joined.ts');print('Preserved',out);return
    resp=requests.get(f['url'],timeout=30);resp.raise_for_status();lines=resp.text.splitlines()
    assert not any(x.startswith(('#EXT-X-KEY:','#EXT-X-MAP:','#EXT-X-BYTERANGE:')) for x in lines)
    rows=[];at=0;duration=None
    for s in lines:
        if s.startswith('#EXTINF:'):duration=float(s[8:].rstrip(','))
        elif s and not s.startswith('#'):
            assert duration is not None
            if at<end and at+duration>start:rows.append(dict(url=s,start=at,end=at+duration))
            at+=duration;duration=None
    assert rows and at>=end;out.mkdir(parents=True,exist_ok=True)
    with (out/'joined.ts').open('wb') as target:
        for i,row in enumerate(rows):
            p=out/f'{i:03}.ts'
            if not p.exists():
                resp=requests.get(row['url'],timeout=45);resp.raise_for_status();assert resp.content[0]==0x47;p.write_bytes(resp.content)
            target.write(p.read_bytes())
    result=dict(source=d['webpage_url'],creator=d['uploader'],license=d['license'],metadataSha256=sha(metadata),requested=[start,end],retained=[rows[0]['start'],rows[-1]['end']],formatId=fmt,sha256=sha(out/'joined.ts'),observed=False)
    proof.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(result,ensure_ascii=False),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--metadata',type=Path,required=True);p.add_argument('--format',required=True);p.add_argument('--start',type=float,required=True);p.add_argument('--end',type=float,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    run(a.metadata,a.format,a.start,a.end,a.output)
