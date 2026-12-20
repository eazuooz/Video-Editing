"""Remux the verified 100 pair into a separate edition. Preserve all picture slices and AAC.
The third edit requested BT.709 but two VUI fields were left unspecified by the muxer.
"""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys

import av
import edit100_v3 as original
import paired100_v3 as paired
from series import P,Q,W,read,reserve,sha,store

PREVIEW='2762641d16044e59a6247f1ac02453b694528eec0228be94d64b891ccd0fc6b4'
ENCODED='1930ecec39fe5714d12f3c1570860d4674fe1dc11ae3f78cf13fd081515d0523'
START='860e7fa69d9d49add0d1084676261adef3bf9a0c2bec1df13d3bde578e3e6135'
BASE='6324dc615d0de749baa2'
BEFORE=Q/'100'/('edition-'+BASE)
RAW=W/('edition100-'+BASE)
FILTER='h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1'
SOURCE=P/'trials/100-bt709-source-v1.json'
configure_original=original.configure


def scope(key):
    if not __debug__ or sha(SOURCE)!=key:
        raise RuntimeError('Require the explicit colour correction record')
    spec=read(SOURCE)
    assert spec['input']==ENCODED==sha(BEFORE/'encoded.json')
    assert spec['preview']==PREVIEW and spec['filter']==FILTER
    assert sha(BEFORE/'verify100.py.start.json')==START and not (BEFORE/'validation.json').exists()
    assert all(sha(P/name)==value for name,value in spec['programs'].items())
    paired.checked(BEFORE,PREVIEW)
    paired.check_result(BEFORE,RAW,0)
    version=sha256((BASE+key).encode()).hexdigest()[:20]
    return Q/'100'/('edition-'+version),W/('edition100-'+version)


def inspect(path,expected):
    """Hash length-delimited NAL units other than SPS, packet clocks, and audio bytes."""
    audio=sha256()
    video=sha256()
    frames=0
    with av.open(str(path)) as media:
        stream,=media.streams.video
        sound,=media.streams.audio
        c=stream.codec_context
        assert c.name=='h264' and c.extradata[4]&3==3 and sound.codec_context.name=='aac'
        assert tuple(int(getattr(c,k)) for k in ('color_primaries','color_trc','colorspace'))==expected
        for packet in media.demux():
            if not packet.size:
                continue
            data=bytes(packet)
            dest=video if packet.stream==stream else audio
            dest.update(str((packet.pts,packet.dts,packet.duration,str(packet.time_base))).encode())
            if dest==audio:
                dest.update(len(data).to_bytes(4,'big')+data)
                continue
            assert packet.pts*packet.time_base*60==frames
            frames+=1
            i=0
            while i<len(data):
                size=int.from_bytes(data[i:i+4],'big')
                stop=i+4+size
                assert size>0 and stop<=len(data)
                if data[i+4]&31!=7:
                    dest.update(data[i:stop])
                i=stop
    assert frames==9640
    return dict(video=video.hexdigest(),audio=audio.hexdigest(),frames=frames)


def remux(key):
    with reserve('bt709-100'):
        import verify100
        qa,dest=scope(key)
        doc=verify100.validate_encoded()
        assert original.qa==BEFORE and original.dest==RAW
        assert not qa.exists() and not dest.exists()
        qa.mkdir()
        dest.mkdir()
        names={'inputs.json','patch.json','levels.json','preview-check.json','subtitles.json',
               'preview.json','inspection.json','proof.jpg'}
        names.update(read(BEFORE/'inspection.json')['sheets'])
        names.update(read(BEFORE/'preview.json')['images'])
        for name in names:
            assert Path(name).name==name
            shutil.copyfile(BEFORE/name,qa/name)
            assert sha(BEFORE/name)==sha(qa/name)
        audit={}
        for name in sorted(doc['files']):
            path=RAW/name
            out=dest/name
            if name.endswith('.srt'):
                shutil.copyfile(path,out)
                assert sha(out)==sha(path)
            else:
                before=inspect(path,(2,2,1))
                subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-xerror','-n','-i',path,
                                '-map','0:v:0','-map','0:a:0','-c','copy','-bsf:v',FILTER,
                                '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
                                '-video_track_timescale','60000','-movflags','+faststart+write_colr',out],check=True)
                after=inspect(out,(1,1,1))
                if before!=after:
                    raise ValueError((name,before,after))
                audit[name]=dict(original=sha(path),result=sha(out),matched=before)
        scope(key)
        store(qa/'colour.json',dict(source=key,original=ENCODED,filter=FILTER,tracks=audit))
        store(qa/'encoded.json',dict(doc,dest=dest.as_posix(),files={k:sha(dest/k) for k in doc['files']},
                                     colour=sha(qa/'colour.json')))
        print('BT.709 matched stream copies',qa.name,sha(qa/'encoded.json'),flush=True)


def select(key):
    """In this process route only the 100 edition paths. Keep all original validators."""
    qa,dest=scope(key)
    colour=read(qa/'colour.json')
    assert colour['source']==key and colour['original']==ENCODED
    assert sha(qa/'colour.json')==read(qa/'encoded.json')['colour']
    for name in ('clean.mp4','captioned.mp4'):
        item=colour['tracks'][name]
        assert item['original']==sha(RAW/name) and item['result']==sha(dest/name)
    def configure():
        configure_original()
        assert original.qa==BEFORE and original.dest==RAW
        assert all(sha(qa/n)==sha(BEFORE/n) for n in (
            'inputs.json','preview-check.json','patch.json','levels.json','inspection.json','subtitles.json'))
        original.qa,original.dest=qa,dest
    original.configure=configure


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Expected pinned correction')
    remux(sys.argv[1])
