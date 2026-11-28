"""Read-only bounded searches; store metadata locally, never print stream URLs."""
import json
from urllib.parse import urlencode
import yt_dlp
from prepare_reference_edit import WORK,save

def main():
    queries=['Elden Ring трассировка сравнение','エルデンリング レイトレーシング 比較','Elden Ring raytracing comparison ps5','Elden Ring ray tracing on off 1.09.1']
    root=WORK/'sources';dest=root/'rt-international-round9.json'
    if dest.exists():print('Preserved existing search');return
    results=[]
    for query in queries:
        url='https://www.youtube.com/results?'+urlencode({'search_query':query,'sp':'EgIwAQ=='})
        with yt_dlp.YoutubeDL({'quiet':True,'no_warnings':True,'extract_flat':True,'playlistend':15,'socket_timeout':20}) as y:
            d=y.extract_info(url,download=False)
        rows=[dict(id=e.get('id'),title=e.get('title'),url=e.get('url')) for e in d.get('entries',[]) if e.get('id')]
        results.append(dict(query=query,results=rows));print(json.dumps(results[-1],ensure_ascii=False),flush=True)
    save(dest,results)
if __name__=='__main__':main()
