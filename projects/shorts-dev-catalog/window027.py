"""Inspect the fire from outside, above the roof and in the hall, at the source time base."""
from candidate_windows import *
name='yDpw9_oe1Eg'
pins={
 '69568cd5b512':'a59d955dd2dc07b0212700cd125ab6e67f2ca5b5a50efcbe748e5bddf9f72cdb',
 '8aba9b3a8ff4':'b1aedc62d5e772a96e5f7fb9d7e88d60aeca6aa1f9ea45f18d2a617a48583f69',
 'cee6db8dd132':'787ad13c99e26fd325fb6d908a41478c9e447f69b581cc7003e5675607acb935',
 '8661cfc70b01':'8cec081339699e85ff580ebc1219f3289bb6d57e9d98362c20c8f1cee04927b9',
 '755c12eaec9b':'c5b3dd51663dcc52c9614806d54f3c4a6667145490b38426fda3a39844ac8f8f',
 '4090bc554818':'c86554d85314afd0d15eda1728e8ad9065a4d238e059237dc759e799372f09fc'}
view=[
 ('G1',389200,401300,240,0,1080,'8aba9b3a8ff4'),
 ('G2a',557900,561000,314,0,1080,'cee6db8dd132'),
 ('G2b',739860,742780,494,0,1080,'8661cfc70b01'),
 ('G3a',831750,834490,312,0,1080,'755c12eaec9b'),
 ('G3b',850810,859750,360,0,1080,'4090bc554818')]
def probe():
 base=Q/'027';folder=D/'game'/name;meta=folder/'evidence.json';game=read(meta)
 assert sha(meta)=='062e73d105112db8af65e8fa4a2154f955e12930fc058620670b1861350e827c'
 for sample,digest in pins.items():
  survey=base/f'survey-{name}-{sample}.json';a=read(survey)
  assert sha(survey)==digest and sha(survey.with_suffix('.jpg'))==a['sheet']
  assert a['file']==game['sha256'] and a['scale']=='1/60000'
 src=P/'trials/027-reference-listening.json'
 assert sha(src)=='4e772595f231be79633119e70b5a71c98465b1a08d0e373aa346512a823af393'
 assert game['license']=='Creative Commons Attribution license (reuse allowed)'
 assert game['sha256']==sha(folder/game['name'])=='7fca948f2dcb234a3bc7b94bedb6f41bb3c828bed1d52cc74ecd05ceeb65ef9b'
 h=dict(input=sha(src),metadata=sha(meta),video=game['sha256'],surveys=pins,driver=sha(Path(__file__)),helper=sha(P/'candidate_windows.py'),reference=sha(base/'reference-survey.json'))
 key=hashlib.sha256(json.dumps(h,sort_keys=True).encode()).hexdigest()[:16]
 dst=base/('windows-'+key+'.json');photo=dst.with_suffix('.jpg')
 if dst.exists():
  assert read(dst)['header']==h and sha(photo)==read(dst)['photo'];print(dst,sha(dst));return
 with reserve('valheim-027'):
  assert not dst.exists() and not photo.exists()
  sheet=Image.new('RGB',(1284,len(view)*238),'#101725')
  with av.open(str(folder/game['name']))as f:
   s=f.streams.video[0];s.thread_count=2
   assert not f.streams.audio and (s.width,s.height)==(1920,1080) and str(s.time_base)=='1/60000' and s.average_rate==Fraction(60000,1001)
   items=[inspect_cut(f,s,cut,sheet,i)for i,cut in enumerate(view)]
   pts=[q for item in items for q in item['pts']]
   assert pts==sorted(set(pts))
   assert all(b-a==1001 for item in items for a,b in zip(item['pts'],item['pts'][1:]))
  sheet.save(photo,quality=96)
  store(dst,dict(header=h,items=items,photo=sha(photo),scale='1/60000',locked=False,fullPlayback=False,publicApproval=False))
  print(dst,sha(dst),[(s['shot'],len(s['pts']),s['adjacentEqual'])for s in items])
if __name__=='__main__':probe()
