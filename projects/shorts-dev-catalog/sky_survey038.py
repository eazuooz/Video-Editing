"""Find sustained views above the treeline. Reuse the CC-labeled FHD source, excluding 032."""
from series import P,Q,D,sha,read,store,reserve
import av
from pathlib import Path
from fractions import Fraction
from PIL import Image,ImageDraw

# Keep the start and end of candidate runs visible. Do not use a still as a confirmed clip.
times=[(43,60),(94,103),(263,304),(318,347),(362,414),(480,506)]
def source_inputs():
    earlier=P/'trials/032-game-survey.json'
    assert sha(earlier)=='a2a1f2e50aa45a5eb1d696d7fbefe4a3f9ece0c6885601f0305ccd733813285e'
    doc=read(earlier)
    v=doc['source']
    root=D/'game'/v['id']
    assert v['id']=='FZysTBC5850' and v['author']=='Improvised Gameplay'
    assert sha(root/'evidence.json')==doc['metadata'] and read(root/'evidence.json')==v
    assert 'Creative Commons Attribution' in v['license'] and not v['publicUseConfirmed']
    assert sha(root/v['name'])==v['sha256']
    prior=P/'plans/032.json'
    assert sha(prior)=='159fb2a1d54e8f1786a373257daaf1c22efaecf3797cd37557fd8d23d8cf876b'
    for shot in read(prior)['gameShots'].values():
        assert all(a>=shot['end'] or b<=shot['start'] for a,b in times)
    guide=P/'trials/038-reference-listening.json'
    assert sha(guide)== '03bbdf98c9f22b3ca9e89e3934ebd640d6d277be6b9a6300dcd1873c06ce6210'
    assert read(guide)['survey']==sha(Q/'038/reference-survey.json')
    return root/v['name'],dict(script=sha(Path(__file__)),game=v['sha256'],evidence=doc['metadata'],notes=sha(guide),exclude=sha(prior),priorSurvey=sha(earlier))

def survey():
    file,inputs=source_inputs()
    stem='sky-'+inputs['script'][:16]
    folder=Q/'038'
    dest=folder/(stem+'.json')
    if dest.exists():
        original=read(dest)
        assert original['inputs']==inputs and all(sha(folder/k)==v for k,v in original['sheets'].items())
        print(dest);return
    samples=[];sheets={}
    with reserve('cloud-survey-038'),av.open(str(file)) as movie:
        video,=movie.streams.video;video.thread_count=2
        assert not movie.streams.audio and (video.width,video.height)==(1920,1080)
        assert video.time_base==Fraction(1,30000) and video.average_rate==Fraction(30000,1001)
        for group,(a,b) in enumerate(times):
            movie.seek(a*30000,stream=video)
            sheet=Image.new('RGB',(1280,200*((b-a+3)//4)))
            d=ImageDraw.Draw(sheet)
            stream=movie.decode(video)
            for j,sec in enumerate(range(a,b)):
                frame=next(x for x in stream if x.pts>=sec*30000)
                assert 0<=frame.pts-sec*30000<1001
                x,y=(j%4)*320,(j//4)*200
                sheet.paste(frame.reformat(320,180,'rgb24').to_image(),(x,y))
                d.text((x+4,y+180),f'{frame.time:.3f}s')
                samples.append(dict(group=group,t=sec,pts=frame.pts))
            image=folder/f'{stem}-{group}.jpg'
            assert not image.exists()
            sheet.save(image,quality=97)
            sheets[image.name]=sha(image)
        assert len({x['pts']for x in samples})==sum(b-a for a,b in times)
        store(dest,dict(inputs=inputs,samples=samples,sheets=sheets,sourceScale='1/30000',selectionConfirmed=False,continuous=False,publicUseConfirmed=False))
        print(dest,sha(dest),len(samples))

if __name__=='__main__':survey()
