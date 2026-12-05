"""Bounded CPU asset inspection; this does not certify final episode renders."""
import json
import re
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
from config import paths, save, sha
from detail_plates_13_18 import SPECS, ANIMATION_ANCHORS, font, BG

for ep in SPECS:
    source,work,_=paths(ep); folder=work/'details'
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    narration=json.loads((source/'narration.json').read_text(encoding='utf-8'))
    sentences={s['id']:re.split(r'(?<=[.!?])\s+',' '.join(s['lines'])) for s in narration['scenes']}
    assert manifest['narrationSha256']==sha(source/'narration.json')
    tiles=[]
    for sid,scene in manifest['scenes'].items():
        for asset in scene['assets']:
            im=Image.open(asset['path']); assert im.size==(1920,1080)
            assert im.crop((0,920,1920,1080)).getextrema()==((10,10),(17,17),(13,13))
            assert sha(asset['path'])==asset['sha256']
            assert 0<=asset['sentenceIndex']<len(sentences[sid])
            asset['sentenceText']=sentences[sid][asset['sentenceIndex']]
            tiles.append((Path(asset['path']).name,im.copy()))
        animation=scene.get('animation')
        if animation:
            kind=SPECS[ep][sid][0]
            animation['sentenceIndex']=ANIMATION_ANCHORS[kind]
            animation['sentenceText']=sentences[sid][animation['sentenceIndex']]
            assert sha(animation['path'])==animation['sha256']
            probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',animation['path']]))
            v=probe['streams'][0]; assert(v['width'],v['height'])==(1920,1080)
            assert v['r_frame_rate']=='60/1'
            duration=float(probe['format']['duration'])
            animation['ffprobe']={'duration':duration,'fps':v['r_frame_rate'],'frames':int(v['nb_frames']),'resolution':[1920,1080]}
            samples=[]
            for n,t in enumerate([1.1,duration*.4,duration*.65,duration-.2]):
                target=folder/f'qa-{sid}-{n}.png'
                subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-ss',str(t),'-i',animation['path'],'-frames:v','1','-filter_threads','2',str(target)],check=True)
                samples.append((f'{sid}: {t:.1f}s',Image.open(target).copy()))
            contact=Image.new('RGB',(1920,1080),BG)
            for n,(label,im) in enumerate(samples):
                th=im.resize((960,540)); ImageDraw.Draw(th).text((25,480),label,font=font(24),fill='white')
                contact.paste(th,((n%2)*960,(n//2)*540))
            contact.save(folder/f'qa-animation-{sid}.jpg',quality=90)
    for page,start in enumerate(range(0,len(tiles),6)):
        group=tiles[start:start+6]; contact=Image.new('RGB',(1920,540*((len(group)+1)//2)),BG)
        for n,(label,im) in enumerate(group):
            th=im.resize((960,540)); ImageDraw.Draw(th).text((25,480),label,font=font(24),fill='white')
            contact.paste(th,((n%2)*960,(n//2)*540))
        contact.save(folder/f'qa-states-{page+1:02}.jpg',quality=90)
    manifest['technicalChecks']={'nativeDimensions':[1920,1080],'captionStripEmpty':True,'sha256Matches':True,'sentenceAnchorsInRange':True,'narrationUnchanged':True}
    save(folder/'manifest.json',manifest)
    print(ep,len(tiles),'state files checked; manual visual inspection still required',flush=True)
