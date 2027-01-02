"""Index the supplied X article by paragraph. Fetch public visual tracks only for local review."""
from pathlib import Path
import hashlib, json, re, subprocess, sys, time
from urllib.request import Request,urlopen
from urllib.parse import urljoin,urlsplit
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
project=here.parent.parent
w=here.parent/'local/studio/edition2'
gallery=w/'media'
def read(f):return json.loads(f.read_text(encoding='utf8'))
def save(f,o):f.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def get(url):
    assert urlsplit(url).hostname in ('pbs.twimg.com','video.twimg.com','api.fxtwitter.com')
    for i in range(4):
        try:
            with urlopen(Request(url,headers={'User-Agent':'VideoEditing/1.0'}),timeout=23) as r:return r.read()
        except Exception:
            if i==3:raise
            time.sleep(.6+i)
def rows():
    for tid in ('2138552003668107323','2137519419169689610','2135679028124061747'):
        p=w/(tid+'.json')
        if not p.exists():p.write_bytes(get('https://api.fxtwitter.com/cla_kuro37459/status/'+tid))
    article=read(w/'2138552003668107323.json')['tweet']['article']
    c=article['content']
    em={str(z['key']):z['value'] for z in c['entityMap']}
    media={s['media_id']:s['media_info'] for s in article['media_entities']}
    yield 0,article['cover_media']['media_info'],''
    for i,z in enumerate(c['blocks']):
        for q in z['entityRanges']:
            d=em[str(q['key'])]['data']
            if 'mediaItems' in d:
                assert len(d['mediaItems'])==1
                yield i,media[d['mediaItems'][0]['mediaId']],d.get('caption','')
            if 'tweetId' in d:
                post=read(w/(d['tweetId']+'.json'))['tweet']
                yield i,post['media']['all'][0],post['url']
def fetch(row):
    i,v,caption=row
    target=gallery/f'{i:03}'
    if 'variants' in v:
        src=next(x['url'] for x in v['variants'] if 'mpegURL' in x['content_type'])
        master=get(src).decode()
        streams=[(int(a)*int(b),urljoin(src,l)) for a,b,l in re.findall(r'RESOLUTION=(\d+)x(\d+)[^\n]*\n([^\n]+)',master) if '/avc1/' in l]
        url=max(streams)[1].strip()
        body=get(url).decode()
        assert '#EXT-X-KEY' not in body and 'mp4a' not in url
        path=target.with_suffix('.mp4')
        if not path.exists():
            init=re.search(r'#EXT-X-MAP:URI="([^"]+)"',body)[1]
            lines=[init]+[s.strip() for s in body.splitlines() if s and not s.startswith('#')]
            with target.with_suffix('.tmp').open('wb') as f:
                for l in lines:
                    u=urljoin(url,l)
                    assert '/avc1/' in u and 'mp4a' not in u
                    f.write(get(u))
            subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-threads','1','-i',str(target.with_suffix('.tmp')),'-map','0:v:0','-an','-c:v','copy','-movflags','+faststart','-y',str(path)],check=True)
            target.with_suffix('.tmp').unlink()
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,duration,width,height,avg_frame_rate','-of','json',str(path)]))['streams']
        assert len(probe)==1 and probe[0]['codec_type']=='video'
        p=probe[0]
    else:
        from PIL import Image
        src=v['original_img_url']
        url=src+':orig'
        path=target.with_suffix('.jpg')
        if not path.exists():
            try:b=get(url)
            except Exception:
                url=src;b=get(url)
            path.write_bytes(b)
        with Image.open(path) as im:
            p=dict(width=im.width,height=im.height)
            im.verify()
    print(i,p,flush=True)
    return dict(block=i,file=path.name,link=src,caption=caption,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),**p)
def main():
    gallery.mkdir(parents=True,exist_ok=True)
    items=list(rows())
    print('ordered blocks', [i for i,_,_ in items])
    def task(row):
        try:return fetch(row)
        except Exception as ex:print('ERR',row[0],repr(ex),flush=True)
    with ThreadPoolExecutor(5) as ex: m=list(ex.map(task,items))
    save(w/'assets.json',m)
    assert len(m)==28 and all(m)
if __name__=='__main__':main()
