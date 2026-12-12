"""Check rendered 017 labels immediately around both the light and roof transitions."""
from edit017 import *
import av
def review():
 doc=read(qa/'validation.json')
 f=dest/'captioned.mp4';assert sha(f)==doc['files']['captioned.mp4']
 base=Path(engine['folder']).parent
 normal=read(base/'doll.json')['cheek']['normal']
 scale=math.sqrt(sum(x*x for x in normal))
 assert normal==[-.80831,.54903,-.21259] and abs(scale-1)<1e-5
 assert 'step(.42,incidence)' in (P/'doll017-shade.hlsl.txt').read_text('utf8')
 traceRows=trace(engine['folder'],engine['trace']);targets=[];cross=[];count=0;prev=None
 for j,k,t,r in traceRows:
  if 4<=k<=7:
   a=math.radians(r['sun'])
   raw=max(0,-normal[0]*math.cos(a)+normal[1]*math.sin(a));score=raw/scale
   displayed=math.floor(100*raw)/100
   assert (displayed>=.42)==(score>=.42)
   count+=1
   if round(raw,2)==.42 and score<.42:targets.append(j)
   if prev!=None and prev!=(score>=.42):cross.append(j)
   prev=score>=.42
 assert targets==[339,426,427,778,1048] and len(cross)==4
 roof=next(j for j,k,t,r in traceRows if k==22 and r['shaded'])
 assert traceRows[roof-1][3]['hit'] and traceRows[roof][3]['hit']
 samples=sorted(set(targets+cross+[roof-1,roof]))
 selected={}
 for j in samples:
  row=traceRows[j];c=cues[row[1]-1];n=c['start']+j-c['nativeStart']
  selected[n]=(j,c)
 sheet=Image.new('RGB',(375*3,350*math.ceil(len(samples)/3)),navy);d=ImageDraw.Draw(sheet)
 errors=[]
 with av.open(str(f)) as video:
  stream=video.streams.video[0];stream.thread_count=2
  for i,(n,(j,c)) in enumerate(selected.items()):
   video.seek(int((n/60)/stream.time_base),stream=stream)
   frame=next(v for v in video.decode(stream) if round(v.time*60)>=n)
   assert round(frame.time*60)==n
   got=frame.to_image().crop((48,396,1032,1380))
   model=material(c,n)
   delta=np.abs(np.asarray(got).astype(np.int16)-np.asarray(model))
   total=round(float(delta.mean()),3);label=round(float(delta[862:966,40:944].mean()),3)
   assert total<10 and label<10,(j,total,label)
   errors.append(dict(frame=n,source=j,mae=total,lower=label))
   x=i%3*375;y=i//3*350
   sheet.paste(got.resize((322,322),Image.Resampling.LANCZOS),(x,y))
   d.text((x+6,y+325),f'{j} / {n}',font=font(14),fill=white)
 sheet.save(qa/'threshold.png')
 result=dict(source=sha(f),script=sha(Path(__file__)),doll=sha(base/'doll.json'),trace=engine['trace'],normal=normal,meterFrames=count,corrected=targets,switch=cross,roof=roof,decoded=errors,sheet=sha(qa/'threshold.png'))
 store(qa/'threshold.json',result)
 print('Label samples',count,targets,cross,roof,max(r['lower'] for r in errors))
if __name__=='__main__':
 with reserve('qa-meter-017'):review()
