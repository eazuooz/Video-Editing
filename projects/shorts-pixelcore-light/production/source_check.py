from core import *
out=Image.new('RGB',(950,1190),'#173245')
sources=[]
for j,(name,(i,a,b,box,role)) in enumerate(shots.items()):
    data=decode(name)
    p=excerpt(name,.48)
    p.thumbnail((290,206))
    out.paste(p,(j%3*313+10,j//3*264+8))
    text(out,j%3*313+150,j//3*264+231,role,19)
    sources.append(dict(shot=name,input=i,start=a,end=b,crop=list(box),meaning=role,decodedFrames=len(data)))
for j in (1,4):put(out,brand(j),987,220 if j==1 else 546)
for c in script:caption(c['ko'])
out.save(Q/'input.jpg',quality=94)
save(H/'sources.json',dict(inputs=[dict(index=j+1,sha256=sha(p),frame='720x960',rate=30,audio=False) for j,p in enumerate(files)],parts=sources,primary='https://github.com/xikhar/pixelcore',scope='User-provided clips for local edit. Original posts and permissions to redistribute have not been verified. No outside upload.'))
