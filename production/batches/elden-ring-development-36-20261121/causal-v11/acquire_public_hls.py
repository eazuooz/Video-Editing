"""Acquire a bounded, unencrypted public source; retain exact media and provenance."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from urllib.parse import urljoin
import requests
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from make_approved_voice_v2 import read,save,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('metadata',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--format',required=True);p.add_argument('--start',type=float,required=True);p.add_argument('--end',type=float,required=True)
    p.add_argument('--download-only',action='store_true',help='Acquire and join source transport segments without starting a media process.')
    a=p.parse_args();m=json.loads(a.metadata.read_text('utf-8-sig'))
    assert 0<=a.start<a.end<=m['duration'] and 'Creative Commons Attribution' in m.get('license','')
    f=next(x for x in m['formats'] if x['format_id']==a.format)
    assert f['width']>=1920 and f['height']>=1080
    identity=dict(metadataSha256=sha(a.metadata),format=a.format,requestedRange=[a.start,a.end])
    proof=a.output.with_suffix('.provenance.json')
    if proof.exists():
        old=read(proof);assert old['identity']==identity and old['sha256']==sha(a.output)
        print('Exact source preserved:',a.output);return
    assert not a.output.exists()
    session=requests.Session();response=session.get(f['url'],timeout=25);response.raise_for_status()
    playlist=response.text
    assert '#EXT-X-KEY' not in playlist and '#EXT-X-BYTERANGE' not in playlist,'Unsupported source packaging'
    elapsed=0;duration=None;selected=[]
    for line in playlist.splitlines():
        if line.startswith('#EXTINF:'):duration=float(line[8:].split(',')[0])
        elif line and not line.startswith('#'):
            assert duration is not None
            if elapsed<a.end and elapsed+duration>a.start:selected.append((elapsed,duration,urljoin(f['url'],line)))
            elapsed+=duration;duration=None
    assert selected
    staging=a.output.with_suffix('.segments');staging.mkdir(parents=True,exist_ok=True)
    stage_identity=staging/'identity.json'
    if stage_identity.exists():assert read(stage_identity)==identity,'Existing segments belong to another source identity'
    else:
        assert not list(staging.glob('*.ts')),'Unpinned existing segments require separate provenance review'
        save(stage_identity,identity)
    rows=[]
    for i,(start,duration,url) in enumerate(selected):
        segment=staging/f'{i:04}.ts'
        if not segment.exists():
            r=session.get(url,timeout=25);r.raise_for_status();assert len(r.content)>188 and r.content[0]==0x47
            segment.write_bytes(r.content)
        rows.append(dict(index=i,playlistStart=start,duration=duration,sha256=sha(segment),bytes=segment.stat().st_size))
        if i%20==0:print(f'Acquired {i+1}/{len(selected)} source segments',flush=True)
    transport=staging/'joined.ts'
    with transport.open('wb') as dst:
        for i in range(len(selected)):dst.write((staging/f'{i:04}.ts').read_bytes())
    if a.download_only:
        save(staging/'download-proof.json',dict(identity=identity,sourceUrl=m['webpage_url'],creator=m['channel'],license=m['license'],segments=rows,transport=str(transport),sha256=sha(transport),nominalPlaylistRange=[selected[0][0],selected[-1][0]+selected[-1][1]],finalSelectionApproved=False))
        print('Source transport acquired; no remux started:',transport,flush=True)
        return
    subprocess.run(['ffmpeg','-v','error','-threads','1','-i',str(transport),'-map','0:v:0','-an','-c:v','copy','-avoid_negative_ts','make_zero','-movflags','+faststart',str(a.output)],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(a.output)]))
    s=probe['streams'][0];assert (s['width'],s['height'])==(f['width'],f['height']) and len(probe['streams'])==1
    save(proof,dict(identity=identity,path=str(a.output),sha256=sha(a.output),url=m['webpage_url'],creator=m['channel'],title=m['title'],license=m['license'],
       sourceMetadata=str(a.metadata),segments=rows,sourceSize=[s['width'],s['height']],fps=s['r_frame_rate'],seconds=float(probe['format']['duration']),
       nominalPlaylistRange=[selected[0][0],selected[-1][0]+selected[-1][1]],timestampPolicy='Select footage using decoded local timestamps; nominal playlist bounds are not frame-exact original seek mappings.',
       videoTranscoded=False,originalAudioAcquired=False,continuousPlaybackReviewed=False,finalSelectionApproved=False))
    print(a.output,flush=True)
if __name__=='__main__':main()
