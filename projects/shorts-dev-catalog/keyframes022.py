"""Read the encoded step before and after each measured change, including the last inventory count."""
from verify022 import *
def review():
 validate_encoded()
 events=[(f,rect)for frames,rect in [
 ([2819,2820,2850],(350,590,880,1130)),([6141,6142,6180],(420,605,918,1120)),
 ([7026,7085,7124],(302,763,741,1202)),([7125,7140,7160,7180,7330,7420,7455,7468,7472],(168,512,412,760))] for f in frames]
 with reserve('events-022'):
  raw=dest/'captioned.mp4';panel=Image.new('RGB',(6*202,3*226),navy);pen=ImageDraw.Draw(panel)
  with av.open(str(raw))as file:
   video=file.streams.video[0];video.thread_count=2
   current=-1
   for index,(n,crop) in enumerate(events):
    if n-current>120:file.seek(int((n/60)/video.time_base),stream=video)
    f=next(w for w in file.decode(video) if w.time>=n/60-.000001)
    assert round(f.time*60)==n
    x,y=index%6*202,index//6*226
    panel.paste(f.to_image().crop(crop).resize((200,200),Image.Resampling.LANCZOS),(x,y))
    pen.text((x+11,y+201),str(n),font=font(16),fill=white);current=n
  file=qa/'events.jpg';panel.save(file,quality=98)
  with Image.open(dest/'cover.jpg')as cover:cover.resize((375,667),Image.Resampling.LANCZOS).save(qa/'cover-small.png')
  store(qa/'events.json',dict(impl=sha(Path(__file__)),source=sha(raw),examples=events,sha256=sha(file),cover=sha(qa/'cover-small.png')))
  print(sha(qa/'events.json'))
if __name__=='__main__':review()
