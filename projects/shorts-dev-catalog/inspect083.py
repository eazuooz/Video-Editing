from verify083 import *
from grid083 import trace
from pilot083 import projections
from score083 import pose
def inspect():
 validate_encoded()
 with av.open(str(dest/'captioned.mp4')) as f:
  src=f.streams.video[0];src.thread_count=2
  pic=Image.new("RGB",(160*4,8*160))
  for row,n in enumerate([393,405,411,412,413,426,474,505]):
   c=next(q for q in cues if q['start']<=n<q['start']+q['count'])
   j=n-c['start']
   f.seek(n*1000,stream=src);frame=next(z for z in f.decode(src)if z.pts>=n*1000)
   assert frame.pts==n*1000
   rgb=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[478:1380,89:991].astype(np.int16)
   ref=np.array(grid(c,j,engine),dtype=np.int16)
   idx=c['views'][j][2];r=trace(engine['folder'])[idx][0]
   centres=np.rint(np.array(list(projections(pose(c['id'],int(r['tick'])))))*(902/1080)).astype(int)
   scores=[]
   for x,y in centres:
    a=rgb[y-12:y+13,x-12:x+13]
    b=ref[y-12:y+13,x-12:x+13]
    scores.append((round(float(np.abs(a-b).mean()),2),int(x),int(y)))
   d,x,y=max(scores)
   a=rgb[y-20:y+20,x-20:x+20]
   b=ref[y-20:y+20,x-20:x+20]
   luma=np.array([.2126,.7152,.0722])
   aligned=np.array(compose(c,n,label(c,split()[c['id']-1])),dtype=np.uint8)
   sub=av.VideoFrame.from_ndarray(aligned,format='rgb24').reformat(format='yuv420p',dst_colorspace='ITU709')
   sub=sub.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[478:1380,89:991].astype(np.int16)
   diff=sub[y-20:y+20,x-20:x+20]
   print(n,d,x,y,round(float(np.abs((a-b)@luma)[8:33,8:33].mean()),2),round(float(np.abs(a-diff)[8:33,8:33].mean()),2))
   for col,im in enumerate([b,a,diff,np.abs(a-diff)*3]):
    pic.paste(Image.fromarray(im.clip(0,255).astype(np.uint8)).resize((160,160),Image.Resampling.NEAREST),(160*col,160*row))
  pic.save(qa/'magnified-412.png')
if __name__=='__main__':
 with reserve('inspect-083'):inspect()
