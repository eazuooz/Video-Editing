"""Render clean and Korean-burned editions in one pass. CPU only."""
from design import *
import sys,time
def pilot():
    frames=[]
    for i,u in [(1,.13),(6,.73),(10,.48),(11,.49),(12,.06),(14,.41),(15,.41),(16,.58)]:
        frame=pane(i,u,1.2)
        frame.paste(caption(script[i-1]['ko']),(0,1440))
        frames.append(frame.resize((375,667),Image.Resampling.LANCZOS))
    grid=Image.new('RGB',(4*379,2*671),'#334250')
    for k,f in enumerate(frames):grid.paste(f,(379*(k%4),671*(k//4)))
    grid.save(Q/'pilot.jpg',quality=95)
def cover():
    # A full-size still from the actual running program, with the key question above the boat.
    out=Image.new('RGB',(1080,1920),'#061224')
    scene=lake(1.4,.06)
    out.paste(scene.resize((1080,1080),Image.Resampling.NEAREST),(0,608))
    for s,y,n,c in [('PIXELCORE',556,43,mint),('물에 비친 빛도',643,83,white),('한 칸씩 찍을까?',735,87,gold)]:
        text(out,540,y,s,n,c,'code' if s=='PIXELCORE' else 'Black',6,862)
    out.save(O/'cover.jpg',quality=97,subsampling=0)
    grid=Image.new('RGB',(1131,667),'#151c27')
    for j,h in enumerate([1920,1350,1080]):
        grid.paste(out.crop((0,960-h//2,1080,960+h//2)).resize((375,round(375*h/1080)),Image.Resampling.LANCZOS),(j*378,0))
    grid.save(Q/'cover.jpg',quality=96)
def render():
    t=load(H/'timeline.json')
    assert sha(A/'sound.m4a')==load(Q/'mix.json')['aac']
    assert [sha(p) for p in files]==[row['sha256'] for row in load(H/'sources.json')['inputs']]
    assert not any((O/f'{P.name}.{s}.mp4').exists() for s in ['captioned','clean'])
    graph=('[0:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,split=2[a][b];'
           '[a]crop=1080:1920:0:0,split=2[clean][base];[b]crop=1080:240:0:1920[cap];'
           '[base][cap]overlay=x=0:y=1440[captioned]')
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-y','-filter_complex_threads','2',
         '-f','rawvideo','-pixel_format','rgb24','-video_size','1080x2160','-framerate','60','-i','pipe:0',
         '-i',str(A/'sound.m4a'),'-filter_complex',graph]
    for tag in ['clean','captioned']:
        cmd+=['-map',f'[{tag}]','-map','1:a:0','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-g','120',
              '-bf','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
              '-video_track_timescale','60000','-c:a','copy','-movflags','+faststart',str(W/(tag+'.mp4'))]
    mark=time.monotonic()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        try:
            for cue in t['cues']:
                i,f0,f1=cue['num'],cue['first'],cue['stop']
                print('scene',i,f0,'to',f1,'elapsed',round(time.monotonic()-mark,1),flush=True)
                cap=caption(cue['ko']).tobytes()
                for n in range(f0,f1):
                    im=pane(i,(n-f0)/(f1-f0),n/60)
                    proc.stdin.write(im.tobytes())
                    proc.stdin.write(cap)
        finally:proc.stdin.close()
        assert proc.wait()==0
    for tag in ['clean','captioned']:
        (W/(tag+'.mp4')).rename(O/f'{P.name}.{tag}.mp4')
    print('Done',t['frames'],'frames in',round(time.monotonic()-mark,1),'s')
if __name__=='__main__':
    if 'pilot' in sys.argv:pilot();cover()
    else:render()
