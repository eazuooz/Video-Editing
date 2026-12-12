from assemble import *
def joins():
    ledger=read(OUT/'plan.json')['cuts']
    pairs=[(a['endFrame'],a['key'],b['key']) for a,b in zip(ledger,ledger[1:]) if a['replaced'] or b['replaced']]
    indices=[n+dt for n,_,_ in pairs for dt in (-9,-1,0,8)]
    select='+'.join('('+'+'.join(f'eq(n,{n})' for n in indices[i:i+12])+')' for i in range(0,len(indices),12))
    data=sp.check_output(['ffmpeg','-v','error','-threads','4','-filter_threads','2','-i',CLEAN,'-vf',f"select='{select}',scale=256:144:flags=area",'-fps_mode','vfr','-pix_fmt','rgb24','-f','rawvideo','-'])
    frames=np.frombuffer(data,np.uint8).reshape(len(pairs),4,144,256,3)
    assert all(q.max()>45 for q in frames.reshape(-1,144,256,3))
    for page,i in enumerate(range(0,len(pairs),12)):
        grid=Image.new('RGB',(1040,169*min(12,len(pairs)-i)))
        for j,(n,a,b) in enumerate(pairs[i:i+12]):
            ImageDraw.Draw(grid).text((10,j*169),f'{n/60:.2f}   {a} / {b}',fill='white')
            for k,pic in enumerate(frames[i+j]):grid.paste(Image.fromarray(pic),(k*260,21+j*169))
        grid.save(OUT/f'joins-{page}.jpg',quality=91)
    save(OUT/'joins.json',dict(sha=sha(CLEAN),offsets=[-9,-1,0,8],joins=pairs))
    print('joins',len(pairs))
if __name__=='__main__':joins()
