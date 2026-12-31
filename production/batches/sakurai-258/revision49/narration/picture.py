"""Clock-matched comparison annotations. Re-encode only the edited closed GOPs."""
from bisect import bisect_right, bisect_left
from pathlib import Path
import av
import importlib.util
import subprocess as sp
import sys
from source import WORK, OUT, ROSTER, CODES, load, save

# Inclusive-in, exclusive-out at 60 fps. The first and last frames are expanded to IDR boundaries.
WINDOWS={
 'B12':[(1800,2563)],
 'B14':[(1248,2016),(6598,7084)],
 'B18':[(120,1675),(18130,19431)],
 'B20':[(12451,13373),(16502,17453)],
 'B26':[(120,1128)],
 'E15':[(12631,12898)],
 'J09':[(1886,2208)],
 'M26':[(4637,5486)]
}
# Reuse only the original diagrams and demonstrations. All independent gameplay retains its timing.
SEQUENCE={
 'B12':[(1800,1940,1800,1921),(1940,2088,2032,2204),(2088,2339,2204,2310),
        (2339,2451,2310,2414),(2451,2563,2414,2563)],
 'B20':[(12451,12662,12796,12985),(12662,12861,12592,12796),(12861,13096,12985,13151),
        (13096,13373,13151,13373),(16502,16706,17068,17263),(16706,16900,16685,16835),
        (16900,17164,16835,17068),(17164,17453,17263,17453)],
 'B26':[(838,911,838,911)],
 'J09':[(1886,2118,1886,2195),(2118,2208,2195,2208)]
}

def stamp(frame):
    cs=frame*100//60
    return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'

def marks(k):
    teal='7DD7C6';gold='F8D887';white='F5F6F0';bg='0A1412';muted='BCC8BF'
    items=[]
    def draw(a,b,x,y,col,content,layer=6):
        bgr=col[4:6]+col[2:4]+col[:2]
        items.append(f'Dialogue: {layer},{stamp(a)},{stamp(b)},Default,,0,0,0,,'
                     f'{{\\pos({x},{y})\\bord0\\shad0\\1c&H{bgr}&}}{content}\n')
    def box(a,b,x,y,w,h,col=bg):
        draw(a,b,x,y,col,f'{{\\an7\\p1}}m 0 0 l {w} 0 {w} {h} 0 {h}',5)
    def text(a,b,x,y,size,content,col=white):
        draw(a,b,x,y,col,f'{{\\an5\\b700\\fs{round(size*1.17)}\\bord1.35\\3c&H{col[4:6]+col[2:4]+col[:2]}&}}'+content)
    if k=='B12':
        box(2088,2563,391,758,512,75,'24352f')
        text(2096,2563,646,798,50,'연구진의 해석  ·  불안',gold)
    elif k=='B14':
        box(1248,1700,1393,776,452,72)
        text(1248,1646,1620,808,49,'다시 선 순간',muted)
        text(1646,1700,1620,808,49,'다시 선 순간',teal)
        text(6608,6793,1004,652,41,'화면 복귀',teal)
        text(6793,6908,1004,746,42,'조작 재개',teal)
        text(7013,7084,1004,746,42,'조작 재개',teal)
    elif k=='B18':
        box(120,1675,60,35,720,92)
        text(120,1675,370,79,63,'클래식 조작  ·  승룡권',gold)
        box(18149,19431,78,36,940,90)
        text(18149,19431,450,79,63,'클래식 조작  ·  위험과 보상',gold)
    elif k=='B20':
        box(16502,17453,73,32,601,98)
        text(16502,17453,346,79,67,'놀이가 주는 시간',gold)
    elif k=='B26':
        text(240,488,581,81,46,'같은 상대  ·  서로 다른 기술',teal)
        box(673,1128,60,36,946,90)
        text(673,1128,446,79,65,'같은 병력으로 배치만 바꾸면?',gold)
    elif k=='E15':
        box(12631,12898,1170,364,625,355)
        text(12631,12898,1470,424,56,'예상   2시간',white)
        text(12720,12898,1470,522,55,'가구 수정   +2시간',gold)
        box(12720,12898,1231,583,478,3,'405C52')
        text(12720,12898,1470,654,63,'총   4시간',teal)
    elif k=='J09':
        frames=[1886,1911,1947,1982,2018,2060,2105,2150,2195]
        transitions=[1886+round((f-1886)*232/309) for f in frames]+[2208]
        for n,(a,b) in enumerate(zip(transitions,transitions[1:])):
            text(a,b,565,687,50,f'{n}회  /  8회',gold if n==8 else white)
        text(2118,2208,565,310,45,'1번 곡 → 9번 곡',teal)
    elif k=='M26':
        box(4637,5486,943,502,812,2,'39564C')
        text(4637,5486,1096,571,42,'드래곤 퀘스트',gold)
        text(4637,5486,1501,571,43,'암호를 적고 다시 입력',white)
        text(4715,5486,1096,670,42,'젤다의 전설',teal)
        text(4715,5486,1501,670,43,'디스크에 진행 상황 저장',white)
    return ''.join(items)

def cmd(work,*args):
    sp.run(['ffmpeg','-loglevel','error','-nostdin','-y','-xerror','-threads','2',
            '-filter_threads','1','-filter_complex_threads','2',*map(str,args)],cwd=work,check=True)

def intervals(path,k):
    with av.open(str(path)) as video:
        stream=video.streams.video[0]
        assert stream.time_base.denominator==60000
        pts=[(p.pts,p.dts,p.is_keyframe) for p in video.demux(stream) if p.pts is not None and p.size]
        assert len(pts)==ROSTER[k]['frames']
        keys=[i for i,(p,d,key) in enumerate(pts) if key]
        assert keys[0]==0 and all(pts[i][0]==i*1000 and pts[i][1]==(i-2)*1000 for i in keys)
        keys.append(len(pts))
    groups=[]
    head=0
    for a,b in WINDOWS[k]:
        left=keys[bisect_right(keys,a)-1]
        right=keys[bisect_left(keys,b)]
        if head<left:groups.append((head,left,False))
        groups.append((left,right,True))
        head=right
    if head<len(pts):groups.append((head,len(pts),False))
    return groups

def keep(path,groups,folder):
    with av.open(str(path)) as source:
        video=source.streams.video[0]
        packets=(p for p in source.demux(video) if p.pts is not None and p.size)
        for i,(a,b,changed) in enumerate(groups):
            if changed:
                for _ in range(a,b):next(packets)
                continue
            with av.open(str(folder/f'part{i}.mp4'),'w',options={'video_track_timescale':'60000'}) as out:
                stream=out.add_stream_from_template(video)
                for n in range(a,b):
                    packet=next(packets)
                    assert packet.dts==(n-2)*1000 and a*1000<=packet.pts<b*1000
                    packet.stream=stream
                    packet.dts-=a*1000
                    packet.pts-=a*1000
                    out.mux(packet)

def timing(k,a,b):
    head=a
    for start,end,x,y in SEQUENCE.get(k,[]):
        if start>=b or end<=a:continue
        assert head<=start<end<=b
        if head<start:yield head,start,head,start
        yield start,end,x,y
        head=end
    if head<b:yield head,b,head,b

def hand_result(folder):
    # The former label overlapped the departing red hand for 20 frames.
    # Call the existing drawing routine, moving the result into the vacant left lane.
    script=Path(ROSTER['B26']['draft'])/'plates.py'
    spec=importlib.util.spec_from_file_location('b26_plates',script)
    lesson=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lesson)
    clock=load(folder/'source/clock.json')
    scene=clock['scenes'][0]
    start=scene['startFrame']
    n=scene['actionEndFrameExclusive']-start
    lesson.REFERENCE_SECONDS['01']=n/60
    lesson.CUE_FRAMES['01']=[c['startFrame']-start for c in clock['cues'] if c['scene']=='01']
    show=lesson.said
    def slide(f,x,y,s,size,color,i,first):
        assert s=='압승'
        show(f,494,y,s,round(size*.85),color,i,first)
    lesson.said=slide
    for frame in range(838,911):
        lesson.s01(None,frame-start,n).save(folder/f'hand-{frame}.png',compress_level=1)

def replacement(k,folder,i,a,b):
    filters=[]
    args=[]
    segments=list(timing(k,a,b))
    for j,(t,u,x,y) in enumerate(segments):
        count=u-t
        if k=='B26' and x==838:
            hand_result(folder)
            args+=['-threads','2','-framerate','60','-start_number','838','-i','hand-%d.png']
        else:
            args+=['-threads','2','-ss',f'{x/60:.8f}','-i','source/clean.mp4']
        filters.append(f'[{j}:v]trim=end_frame={y-x},format=yuv420p,setsar=1,settb=1/60000,setpts=(PTS-STARTPTS)*{count}/{y-x},'
                       f'fps=fps=60:start_time=0,tpad=stop_mode=clone:stop=4,trim=end_frame={count},'
                       f'settb=1/60000,setpts=N*1000[p{j}]')
    tags=''.join(f'[p{j}]'for j in range(len(segments)))
    filters.append(f'{tags}concat=n={len(segments)}:v=1:a=0,settb=1/60000,setpts=(N+{a})*1000,'
                   'ass=edit.ass,setpts=PTS-STARTPTS[out]')
    part=f'part{i}.mp4'
    cmd(folder,*args,'-filter_complex',';'.join(filters),'-map','[out]','-an','-c:v','libx264',
        '-pix_fmt','yuv420p','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-preset','veryfast','-crf','14','-g','120','-bf','2','-r','60','-threads','4',
        '-video_track_timescale','60000',part)
    with av.open(str(folder/part)) as out:
        st=out.streams.video[0];pkt=next(out.demux(st))
        assert st.frames==b-a and pkt.dts==-2000,(k,part,st.frames,b-a,pkt.dts)

def render(k):
    folder=WORK/k
    base=folder/'source/captioned.mp4'
    groups=intervals(base,k)
    ass=(folder/'captions.ass').read_text(encoding='utf-8-sig')
    (folder/'edit.ass').write_text(ass+marks(k),encoding='utf-8-sig')
    print(k,groups,flush=True)
    keep(base,groups,folder)
    for i,(a,b,changed) in enumerate(groups):
        if changed:replacement(k,folder,i,a,b)
    timeline=''.join(f"file 'part{i}.mp4'\nduration {(b-a)/60:.8f}\n" for i,(a,b,_)in enumerate(groups))
    (folder/'join.txt').write_text(timeline,encoding='utf8')
    audio='mix.m4a' if k!='M26' else 'source/captioned.mp4'
    outfile=OUT/k/(k+'.captioned.mp4')
    cmd(folder,'-f','concat','-safe','0','-i','join.txt','-i',audio,
        '-map','0:v:0','-map','1:a:0','-c','copy','-video_track_timescale','60000',
        '-metadata','title='+(OUT/k/'title.txt').read_text(encoding='utf8').strip(),
        '-movflags','+faststart',outfile)
    with av.open(str(outfile)) as c:
        st=c.streams.video[0]
        timestamps=[p.pts for p in c.demux(st) if p.size]
        assert sorted(timestamps)==list(range(0,ROSTER[k]['frames']*1000,1000)),(k,timestamps[:3],timestamps[-3:])
    save(folder/'groups.json',groups)
    print(k,'done',flush=True)

if __name__=='__main__':
    for k in sys.argv[1:] or CODES:
        render(k)
