"""Join the selected roster to the research index by video id. No transcript redistribution."""
import csv, json, io
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit, parse_qs
from collections import Counter
HERE=Path(__file__).resolve().parent
BOARD=HERE.parents[1]/'planning/sakurai-progress'
# Since the 2026-12-21 move, local is a link on D to the same relative folder on E.
LOCAL=(HERE/'local').resolve()
DRIVES=('D:','E:')
REF='https://raw.githubusercontent.com/flossbud/sakurai-game-design/b6ddbf46278d828affc4e625d4ae3deadb522919/'
def load(file):return json.loads(file.read_text('utf-8-sig'))
def save(file,value):
    temp=file.with_suffix('.writing')
    temp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n','utf8')
    temp.replace(file)
def inventory():
    with urlopen(REF+'episodes/index.csv',timeout=25) as resp:
        items=list(csv.DictReader(io.StringIO(resp.read().decode('utf8').replace('\r',''))))
    docs={r['video_id']:r for r in items}
    db=load(BOARD/'progress.json')
    topics=[r for r in db['rows'] if r['status']!='참고']
    assert len(topics)==len({r['source'] for r in topics})==258
    new=[r for r in topics if r['status']=='미착수']
    assert len(new)==192 and len({r['id'] for r in new})==192
    queue=[]
    for i,row in enumerate(sorted(new,key=lambda r:(r['cat'],r['pos'][r['cat']])),1):
        code=row['id'].split()[0]
        video=parse_qs(urlsplit(row['source']).query)['v'][0]
        item=docs.get(video)
        if item:assert item['url']==row['source'] and item['transcript'].startswith('episodes/transcripts/')
        queue.append(dict(order=i,id=code,also='S04' if code=='N13' else None,category=row['cat'],topic=row['ko'],
                    title=row['title'],source=row['source'],seconds=int(item['duration_s']) if item else None,
                    reading=REF+item['transcript'] if item else None))
    assert queue[0]['id']=='A01' and queue[-1]['id']=='S03'
    assert len({it['id'] for it in queue})==len(queue)
    save(HERE/'queue.json',queue)
    print('by list',Counter(it['category'] for it in queue),'unmapped',[it['id'] for it in queue if not it['reading']])
if __name__=='__main__':inventory()
