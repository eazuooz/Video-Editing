from film import *
import film
# Cut ranges are half-open at exactly 60 fps. Unchanged cuts remain byte copies.
def ranges():
    spec=[(2480,3994,'projection'),(14779,15958,'painter'),(29779,31058,'compiler'),(33338,34310,'cache'),(1331,2035,'overview'),(5035,6139,'weights'),(6464,7049,'mesh'),(7049,8189,'grid'),(8189,8766,'pixel'),(9098,10195,'uv'),(10195,11132,'interp'),(12166,12749,'normal'),(14473,14779,'occlusion'),(15958,16445,'depth'),(16445,16877,'buffer'),(16877,18391,'depth'),(18391,19526,'early'),(20686,21478,'compute'),(22274,24506,'wave'),(25076,26117,'post'),(26117,26940,'bloom'),(26940,27874,'focus'),(27874,28274,'overview'),(28716,29779,'hardware'),(31058,32232,'stutter'),(32551,33338,'stutter'),(34310,35144,'overview')]
    return [(a,b,s) for a,b,s in spec if hasattr(film,s)]
def draw(s,f):return getattr(film,s)(f/60)
def sample(items,name,step=172):
    frames=[(s,i) for a,b,s in items for i in range(a+15,b,step)]
    sheet=Image.new('RGB',(1440,290*((len(frames)+2)//3)))
    for j,(s,f) in enumerate(frames):
        xy=(480*(j%3),290*(j//3))
        sheet.paste(draw(s,f).resize((480,270)),xy)
        ImageDraw.Draw(sheet).text((xy[0]+12,xy[1]+270),f"{s}  {f/60:.1f}",fill='white')
    sheet.save(OUT/f'{name}.jpg',quality=94)
def make(item):
    a,b,s=item;dest=OUT/f'{a}-{s}.mp4'
    tmp=dest.with_suffix('.tmp.mp4')
    cmd=['ffmpeg','-loglevel','error','-y','-nostdin','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-threads','5','-g','120','-bf','0','-video_track_timescale','60000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(tmp)]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for f in range(a,b):
            im=draw(s,f);proc.stdin.write(im.tobytes())
    assert proc.returncode==0
    tmp.replace(dest)
    print('finished',s,a,b,flush=True)
if __name__=='__main__':
    args=sys.argv[2:];items=[i for i in ranges() if not args or i[2] in args]
    if sys.argv[1]=='sample':sample(items,args[0] if args else 'all')
    elif sys.argv[1]=='render':
        with ThreadPoolExecutor(2) as pool:list(pool.map(make,items))
