"""Audit the serial queue and all currently served media without conferring user approval."""
import sys, urllib.request as u, json, subprocess
from inventory import BOARD,load,HERE,save
from existing import verify as verify_existing
from review_local import PLAN,LABELS,cards,route,regions
from inspect_design import RECEIPTS,sha,OUT,folder
from repair import BASE,OUTPUT
URL='http://127.0.0.1:9357/'
def validate():
    queue=load(HERE/'queue.json')
    allrows=[x for x in load(BOARD/'progress.json')['rows'] if x['status']!='참고']
    assert len({r['source'] for r in allrows})==len(allrows)==258
    assert [i['source'] for i in queue]==[i['source'] for i in allrows if i['status']=='미착수']
    assert len(queue)==192
    verify_existing(load(HERE/'existing.json'))
    assert set(PLAN)==set(range(1,19))-{1,5}
    assert all(name in LABELS for spans in PLAN.values() for a,b,name in regions(spans))
    assert len(load(OUT/'delivery-audit.json'))==18
    info=json.load(u.urlopen(URL+'index.json',timeout=10))
    assert len(info)==18 and info==cards()
    for endpoint in ['http://127.0.0.1:9355/',URL]:
        text=u.urlopen(endpoint,timeout=15).read().decode('utf8')
        subprocess.run(['node','--check'],input=text.split('<script>')[1].split('</script>')[0].encode(),check=True)
    page=u.urlopen(URL+'queue').read().decode('utf8')
    assert page.count('<tr id=')==len(queue)
    for row in queue:
        assert '<tr id="'+row['id']+'">' in page
    for code in load(HERE/'state.json')['delivered']:
        for part in ('captioned.mp4','clean.mp4','ko.srt','en.srt'):
            path='work/'+code+'/'+part
            assert '/'+path in page
            with u.urlopen(u.Request(URL+path,headers={'Range':'bytes=0-127'})) as result:
                assert result.status==206 and len(result.read())==128
    new=[]
    for item,rec in zip(info,RECEIPTS,strict=True):
        e=item['id']
        assert rec['episode']==e
        _,work,output=route(e)
        if output!=folder(e):
            status=load(output/'checks.json')
            assert len(status['hashes'])==4 and status['source']==rec['hashes']
            if '--hash' in sys.argv:
                assert all(sha(output/p)==digest for p,digest in status['hashes'].items()),e
            new.append(status)
        for name in ('captioned.mp4','clean.mp4','ko.srt','en.srt','shots.jpg'):
            path=work/'qa/shots.jpg' if name=='shots.jpg' else output/f'{e}.{name}'
            with path.open('rb') as stream:
                for q in ('0-127','-128'):
                    if q.startswith('-'):stream.seek(-128,2)
                    request=u.Request(URL+e+'/'+name,headers={'Range':'bytes='+q})
                    with u.urlopen(request,timeout=10) as resp:
                        assert resp.status==206 and resp.read()==stream.read(128),(e,name,q)
    print('verified',len(allrows),'topics',len(queue),'queued',len(new),'corrected',sum(len(x['cuts']) for x in new),'cuts',18*5*2,'range checks')
    if '--final' in sys.argv:
        assert '--hash' in sys.argv and len(new)==16 and not any(i['stage']=='이전본' for i in info)
        save(OUT/'revisions.json',dict(url=URL,retained=['DS01','DS05'],userApproved=False,fullListening=False,checks=new))
if __name__=='__main__':validate()
