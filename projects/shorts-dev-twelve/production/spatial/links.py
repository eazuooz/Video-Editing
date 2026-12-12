from notes3 import *
from html.parser import HTMLParser
from urllib.parse import unquote
import re
def verify():
 page=(O/'compare.html').read_text('utf8')
 assert '/*PAIRS*/' not in page
 js=page.split('<script>')[1].split('</script>')[0]
 table=json.JSONDecoder().raw_decode(js.split('const table=')[1])[0]
 assert list(table)==list(book)
 test="""const assert=require('node:assert/strict'),els={};
function el(){return {readyState:1,children:[],duration:200,
querySelector(){return {}},load(){},pause(){},scrollIntoView(){},replaceChildren(){this.children=[]},append(b){this.children.push(b)},setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]},insertBefore(x){x.parentNode=this}}}
const document={getElementById:k=>els[k]??=el(),createElement:el};
"""+js+"""
let total=0;
for(let [k,value] of Object.entries(table)){
 for(let i=0;i<value.points.length;i++){
   const r=value.points[i];match(k,i);
   assert.equal(left.currentTime,r.ref);assert.equal(right.currentTime,r.sec);
   assert.equal(left.src,value.src);assert.equal(right.src,k+'/captioned.mp4');
   assert.equal(get('points').children.length,value.points.length);
   assert.equal(get('line').textContent,r.text);assert.equal(panel.hidden,false);
   get('hide').onclick();assert.equal(panel.hidden,true);total++
 }
}
console.log(total)
"""
 proc=subprocess.run(['node','-'],input=test.encode(),capture_output=True)
 if proc.returncode:print(proc.stderr.decode('utf8')[-1200:]);proc.check_returncode()
 assert int(proc.stdout)==page.count('class="point"')==93
 pairs=read(Z/'paired.json');comparison=read(Z/'comparison.json')
 result={}
 for k,row in table.items():
  ep=read(Z/f'timeline-{k}.json');batch=pairs[k];source=ref[k]
  f=refs/(source['code']+'.analysis.mp4')
  assert f.as_uri()==row['src'] and sha(f)==source['sourceSha']==batch['original']
  assert sha(O/k/'captioned.mp4')==batch['file']
  assert sha(Q/f'paired-{k}.jpg')==batch['sheet']
  assert len(row['points'])==len(batch['anchors'])==len(comparison[k]['mapping'])
  assert (O/k/'player.html').exists() and (V/'output'/k/'captioned.mp4').exists()
  assert (O/k/'title.ko.txt').read_text('utf8').startswith(row['title']+' #')
  for j,(x,y,z) in enumerate(zip(row['points'],batch['anchors'],comparison[k]['mapping'])):
   assert all(x[a]==y[a]==z[a] for a in ('ref','sec','why'))
   assert 0<=x['ref']<source['duration'] and 0<=x['sec']<ep['frames']/60
   assert y['sourceWords']>0 and abs(y['originalFrameSec']-x['ref'])<0.11
   c=ep['cues'][y['cueIndex']]
   assert x['text']==c['ko'] and round(c['start']/60,2)==x['sec']
   assert c['start']/60<=y['reviewFrameSec']<(c['start']+c['count'])/60
   assert f"""match('{k}',{j})""" in page and f"""review.html#{source['code']}@{x['sec']}""" in page
  result[k]=dict(points=len(row['points']),duration=ep['frames']/60,title=row['title'],sceneCount=len({c['stage'] for c in ep['cues'] if c['kind']=='unity'}))
 print('All 93 links verified',sum(c['sceneCount'] for c in result.values()),'3D scenes')
 return result
if __name__=='__main__':verify()
