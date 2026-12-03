"""Preserve image/audio packets while correcting sub-millisecond concat times."""
from pathlib import Path
import subprocess,json,hashlib,shutil
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';E=P/'production/local/edit';Q=P/'production/local/qa'
src=E/'indie-publishing-trap.clean.mp4';dst=E/'indie-publishing-trap.clean-clock.mp4'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not dst.exists()
subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(src),'-map','0','-c','copy','-bsf:v','setts=pts=round(PTS/256)*256:dts=round(DTS/256)*256','-video_track_timescale','15360','-movflags','+faststart',str(dst)],check=True)
def packets(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_packets','-show_data_hash','sha256','-show_entries','packet=stream_index,data_hash','-of','json',str(p)]))['packets']
# Interleaving may change. Every packet in each stream must stay identical.
before=packets(src);after=packets(dst)
for stream in [0,1]:assert [p['data_hash'] for p in before if p['stream_index']==stream]==[p['data_hash'] for p in after if p['stream_index']==stream]
report={'originalSha256':sha(src),'correctedSha256':sha(dst),'allVideoAndAudioPacketHashesEqual':True,'reason':'6concatjoins differed by0.326ms; snap to exact60fps grid','captionedAlreadyExact60fps':True}
archive=E/'pre-clock-fix';archive.mkdir(exist_ok=True)
for f in [src,src.with_suffix('.mp4.json')]:
 assert f.resolve().is_relative_to(E.resolve()) and not (archive/f.name).exists()
 shutil.move(str(f),str(archive/f.name))
shutil.move(str(dst),str(src))
receipt=json.loads((archive/(src.name+'.json')).read_text('utf8'));receipt.update(sha256=sha(src),clockCorrection=report)
src.with_suffix('.mp4.json').write_text(json.dumps(receipt,indent=2)+'\n','utf8')
(Q/'clean-clock-correction.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
# Wiki frames contain exactly the same decoded packets; update current master identity.
f=P/'production/wiki-frames.json';d=json.loads(f.read_text('utf8'));d['originalMasterSha256']=d['masterSha256'];d['masterSha256']=sha(src);d['clockCorrection']=report;f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
print(json.dumps(report))
