"""Keep the full original frame and magnify its real measurement overlay for30."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw
import render_reference as renderer
from prepare_reference_edit import read,save,sha
original_compose=renderer.legacy.compose_cut

def compose(painter,index,frames,source,offset,phase,dest,native=False):
    base=original_compose(painter,index,frames,source,offset,phase,dest,native)
    if native:return base
    receipt=dest/f'{index}-detail-cut.json';target=dest/f'{index}-detail.mp4'
    if receipt.exists():
        row=read(receipt);assert sha(target)==row['sha256'];return row
    label=dest/f'{index}-detail-label.png';im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im)
    d.text((492,1150),'원본 평균 FPS · 프레임타임 그래프 확대',font=painter.label.font_variant(size=30),anchor='mm',fill='white');im.save(label)
    # Crop only the already-recorded overlay, synchronized to the full frame.
    # It is not a newly calculated graph and it never replaces the source UI.
    renderer.edit.ffmpeg('-threads',2,'-i',base['path'],'-ss',offset,'-threads',2,'-i',source,
      '-loop',1,'-framerate',60,'-i',label,'-filter_complex_threads',2,
      '-filter_complex','[1:v]fps=60,crop=500:122:0:100,scale=900:220:flags=lanczos,setsar=1[detail];[0:v][detail]overlay=42:1190:shortest=1[a];[a][2:v]overlay=shortest=1[out]',
      '-map','[out]','-an','-frames:v',frames,'-c:v','libx264','-threads',4,'-preset','ultrafast','-crf',19,'-pix_fmt','yuv420p','-movflags','+faststart',target)
    row=dict(base,path=str(target),sha256=sha(target),originalComposedCut=base['path'],originalComposedSha256=base['sha256'],detailCrop=[0,100,500,122],detailRect=[42,1190,900,220],detailSourceTimeSameAsBody=True,manufacturedMeasurements=False)
    save(receipt,row);return row

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--edit',type=Path,required=True);p.add_argument('--capture',type=Path,required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    plan=read(a.edit);assert plan['episode']=='30'
    assert dict((r['path'],r['sha256']) for r in plan['inputs'])[str(Path(__file__))]==sha(Path(__file__))
    renderer.legacy.compose_cut=compose
    renderer.run(a.edit,a.capture,a.execute)
