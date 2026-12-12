"""Third pass: compare encoded subtitle edges and demonstration transitions against source pixels."""
from movie import *
def error(decoded,source):
 return round(float(np.mean(abs(decoded.astype('float32')-source))),4)
def probe(k):
 ep=read(Z/f'timeline-{k}.json');cs=ep['cues']
 src=O/k/'captioned.mp4'
 assert sha(src)==read(Z/'paired.json')[k]['file']
 edges={c['start']+j:(i,j) for i,c in enumerate(cs) for j in (0,c['count']-1)}
 scores=[];u=0;g=0
 with av.open(str(src)) as container:
  stream=container.streams.video[0];stream.thread_count=4
  for n,fr in enumerate(container.decode(stream)):
   if n not in edges:continue
   i,j=edges[n];c=cs[i]
   assert round(fr.time*60)==n
   pic=fr.to_ndarray(format='rgb24')
   layout=film.label(k,i)
   row=dict(frame=n,index=i,heading=error(pic[:384],layout[:384]),sub=error(pic[1480:1720],layout[1920:2160]))
   assert row['sub']<6 and row['heading']<6,(k,row)
   if c['kind']=='unity':
    target=compose(k,i,c,j)[396:1380,48:1032]
    row['unity']=error(pic[396:1380,48:1032],target);u+=1
    assert row['unity']<10,(k,row)
   elif c['offset']==0 and j==0:
    seq=render.sequence(ep['sources'][c['block']])
    try:img=next(seq)
    finally:seq.close()
    h,w=img.shape[:2];x=48+(984-w)//2;y=396+(984-h)//2
    row['game']=error(pic[y:y+h,x:x+w],img);g+=1
    assert row['game']<10,(k,row)
   scores.append(row)
 assert len(scores)==len(cs)*2 and g==3
 worst={v:max(s.get(v,0) for s in scores) for v in ('heading','sub','unity','game')}
 print(k,len(scores),u,g,worst,flush=True)
 return dict(file=sha(src),subtitleEdges=len(scores),unityEdges=u,gameStarts=g,worstMeanAbsRgbError=worst)
if __name__=='__main__':
 with reserve('encoded-edges'):
  result={k:probe(k) for k in book}
  assert sum(x['unityEdges'] for x in result.values())==376
  save(Z/'edges.json',result)
