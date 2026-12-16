"""Compare every flagged edge after decoding, including the last pouch close-up."""
from verify083 import *
from PIL import ImageDraw


def inspect():
    validate_encoded()
    sources = {}
    for name in ('captioned','clean'):
        doc = read(qa/(name+'-audit.json'))
        assert doc['file']==sha(dest/(name+'.mp4'))
        flags={r[1]:r[3] for r in doc['rawFlags']}
        assert len(flags)==len(doc['rawFlags'])
        for i,err,detail in doc['lowContrastCompared']:
            assert detail>.96 and err<10
            flags[i]=None
        samples=[]
        sheet=Image.new('RGB',(704,176*len(flags)),(19,32,48))
        draw=ImageDraw.Draw(sheet)
        with av.open(str(dest/(name+'.mp4'))) as stream:
            src=stream.streams.video[0]
            src.thread_count=2
            last=-1000
            for row,(i,xy) in enumerate(sorted(flags.items())):
                if i-last>60:
                    stream.seek(i*1000,stream=src)
                    cursor=stream.decode(src)
                frame=next(f for f in cursor if f.pts>=i*1000)
                assert frame.pts==i*1000
                last=i
                c=next(c for c in cues if c['start']<=i<c['start']+c['count'])
                ref=material(c,i)
                decoded=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[396:1380,48:1032]
                rgb=Image.fromarray(decoded)
                if xy is None:
                    box=(308,280,676,648)
                else:
                    x,y=xy
                    box=(41+x-48,82+y-48,41+x+48,82+y+48)
                for col,tile in enumerate([ref,rgb,ref.crop(box),rgb.crop(box)]):
                    sheet.paste(tile.resize((156,156),Image.Resampling.LANCZOS),(col*176,176*row))
                draw.text((1,176*row+157),f'{i}  |  direct vs decoded, then enlarged pair')
                samples.append(i)
        file=qa/f'{name}-flags.png'
        if file.exists():
            with Image.open(file) as prev:assert prev.tobytes()==sheet.tobytes()
        else:sheet.save(file)
        sources[name]=dict(samples=samples,sha256=sha(file),video=doc['file'],metrics=sha(qa/(name+'-audit.json')))
    store(qa/'flags.json',dict(impl=sha(Path(__file__)),cuts=sources))
    print(sha(qa/'flags.json'),[q['samples'] for q in sources.values()])


if __name__=='__main__':
    with reserve('flagged-083'):inspect()
