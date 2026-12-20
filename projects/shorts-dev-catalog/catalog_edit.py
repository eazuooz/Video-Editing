"""Shared local edit for reviewed native captures and silent inserts.

An episode supplies a validated (plan, clock, capture, rush, pins) tuple,
the panel reader and the text layout. An edit cannot choose or change takes.
"""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess

import numpy as np
from PIL import Image, ImageDraw
import soundfile as sf

from edit103 import (M, VARIANTS, audio_hash, check_pair, english_report, ff, measure,
                     mix_filters, place_take, sidecar)
from layout100 import cat, font, text, white, gold, mint
from layout103 import captioned
from paired103_bt709 import encode_args
import run_remaining as queue
from series import A, O, P, Q, R, W, guard, prev, read, reserve, sha, store


SHARED = {
    'edit103.py':'dae08be6398c13b7d983d5994415991ffb285aeeaebd0130dd7f6ab37720ac90',
    'paired103_bt709.py':'67805e6cdf998e37375dded742b8d2ee311202e053b7536eeae3fb7c68315a6f',
    'layout100.py':'e3217ea0f789cc81303e8a396fca166307fb9fe0116e949115adb856a777651d',
    'layout103.py':'c831d1a73c26a5206ae01e738b88b35801754657b929905f5f037f0ba66310c6',
}


def check_sources(n, scripts):
    if not __debug__ or n not in queue.scope_check(read(O/'status.json')) or queue.sibling_exists(n):
        raise ValueError('Outside the remaining local catalog')
    if (P/f'delivery/{n}.json').exists() or (O/str(n)).exists():
        raise FileExistsError('Check the existing delivery')
    if any(sha(P/k)!=h for k,h in SHARED.items()) or sha(M)!=read(prev/'levels-01.json')['music']:
        raise ValueError('Recheck the shared editor and music')
    return {k:sha(P/k) for k in (*SHARED,'catalog_edit.py',*scripts)}


def once(path, data):
    if not path.exists():
        store(path,data)
    if read(path)!=data:
        raise ValueError('Review previous output '+str(path))


def subtitle_lines(line, preferred=None):
    if not line or line!=' '.join(line.split()):
        raise ValueError('Malformed subtitle')
    face=font(49,False)
    lines=[line]
    if face.getlength(line)>731:
        if preferred and line.startswith(preferred+' '):
            lines=[preferred,line[len(preferred)+1:]]
        else:
            pairs=[[line[:j],line[j+1:]] for j,ch in enumerate(line) if ch==' ']
            if pairs:
                clear=[p for p in pairs if not p[1].startswith(('수 ','줄 ','번 ','쪽 ','칸','때 ','걸 '))]
                lines=min(clear or pairs,key=lambda p:max(map(face.getlength,p)))
    for size in range(49,43,-1):
        width=max(map(font(size,False).getlength,lines))
        if width<=790:
            return lines,size,math.ceil(width/2)+24
    raise ValueError('Rephrase for a 375px screen: '+line)


def label(title, question, line, preferred=None, pose=None):
    layer=Image.new('RGB',(1080,2160))
    d=ImageDraw.Draw(layer)
    for y,s,z,colour in [(137,title[0],60,white),(238,title[1],51,gold),(345,question,41,mint)]:
        if text(d,540,y,s,z,colour,884)<40:
            raise ValueError('Heading too small for the centered title '+s)
    lines,z,w=subtitle_lines(line,preferred)
    ht=32*len(lines)+14
    d.rectangle((554-w,2062-ht,554+w,2062+ht),'#074c32')
    d.rectangle((540-w,2040-ht,540+w,2040+ht),'white','#161b18',3)
    for j,part in enumerate(lines):
        text(d,540,2040+(2*j-len(lines)+1)*32,part,z,'#080b09',790,False)
    if pose:
        reaction=cat(pose).resize((88,88),Image.Resampling.LANCZOS)
        layer.paste(reaction,(496,1386),reaction.getchannel('A'))
    return layer


def segments(lines, timeline, compact):
    result=[]
    start=0
    for i,(c,line) in enumerate(zip(timeline['cues'],lines,strict=True),1):
        if (c['id']!=i or line['id']!=i or c['shot']!=line['shot']
                or c['start']!=start or type(c['count'])!=int or c['count']<=0):
            raise ValueError(('Caption and narration disagree',i))
        en=line['en']
        if len(en)>36 or len(en)*60>18*c['count']:
            en=compact.get(en,en)
        end=start+c['count']
        if not all(t and t==' '.join(t.split()) for t in (line['ko'],en)):
            raise ValueError(('Review subtitle whitespace',i))
        result.append(dict(id=i,start=start,end=end,ko=line['ko'],en=en))
        start=end
    if not result or start!=timeline['frames']:
        raise ValueError('Incomplete caption coverage')
    return result


class Edition:
    def __init__(self, episode):
        self.episode=episode
        self.n=episode.N
        self.plan,self.timeline,self.engine,self.game,self.pins=episode.inputs()
        k=str(self.n)
        self.h=self.pins['plan']
        self.cues=self.timeline['cues']
        key=hashlib.sha256(json.dumps(self.pins,sort_keys=True).encode()).hexdigest()[:20]
        self.dest,self.media,self.qa=W/('edition'+k+'-'+key),A/k/key,Q/k/('edition-'+key)
        self.poses=[json.loads(line) for line in (W/self.timeline['score']).read_bytes().splitlines()]
        assert len(self.poses)==self.timeline['nativeImages']
        self.gameIndex={row['frame']:row for row in self.game['frames']}
        assert len(self.gameIndex)==len(self.game['frames'])==self.timeline['gameFrames']
        for folder in (self.dest,self.media,self.qa):
            assert folder.resolve()==folder
            folder.mkdir(exist_ok=True,parents=True)
        once(self.qa/'inputs.json',self.pins)
        self.unchanged()

    def unchanged(self):
        assert sha(self.episode.GATE)==self.pins['voiceGate']
        assert sha(P/f'plans/{self.n}.json')==self.h and sha(M)==self.pins['music']
        assert check_sources(self.n,self.episode.SCRIPTS)==self.pins['sources']
        assert read(self.qa/'inputs.json')==self.pins
        assert sha(W/self.timeline['score'])==self.timeline['scoreSha']

    def material(self,c,n):
        panel=self.episode.material(self,c,n)
        if panel.size!=(984,984) or panel.mode!='RGB':
            raise ValueError('Unexpected panel format')
        return panel

    def compose(self,c,n,base):
        out=base.copy()
        out.paste(self.material(c,n),(48,396))
        return out

    def captions(self):
        seg=segments(self.plan['lines'],self.timeline,self.episode.SHORT)
        once(self.qa/'subtitles.json',seg)
        english=english_report(seg,self.plan['lines'])
        once(self.qa/'english.json',english)
        if english['holds']:
            raise ValueError(('Review English reading times',english['holds']))
        for lang in ('ko','en'):
            data=sidecar(seg,lang).encode()
            path=self.dest/(lang+'.srt')
            if not path.exists():
                with path.open('xb') as f:
                    f.write(data)
            assert path.read_bytes()==data
        return seg

    def pilot(self, segs):
        sheet = Image.new('RGB',(6*225,400*math.ceil(len(segs)/6)),'#322734')
        for i,s in enumerate(segs):
            c = self.cues[s['id']-1]
            n = (s['start']+s['end'])//2
            im = captioned(self.compose(c,n,self.episode.label(c,s)))
            with (self.qa/f'check-{i:02}.png').open('xb') as out:
                im.save(out,format='PNG')
            with (self.qa/f'phone-{i:02}.png').open('xb') as out:
                im.resize((375,667),Image.Resampling.LANCZOS).save(out,format='PNG')
            sheet.paste(im.resize((225,400),Image.Resampling.LANCZOS),(i%6*225,i//6*400))
        with (self.qa/'proof.jpg').open('xb') as out:
            sheet.save(out,format='JPEG',quality=96)
        print('Preview',self.qa,sha(self.qa/'proof.jpg'))

    def verify_mix(self):
        levels = read(self.qa/'levels.json')
        assert levels['plan']==self.h and levels['frames']==self.timeline['frames']*800
        assert levels['aac']==sha(self.media/'master.m4a') and levels['music']==sha(M)
        assert levels['voice']==sha(self.media/'voice.wav') and levels['mix']==sha(self.media/'mix.wav')
        assert [v['source'] for v in levels['items']]==[c['sha256'] for c in self.cues]
        assert float(levels['final']['input_tp'])<=-1.5
        return levels

    def sound(self):
        out, master = self.qa/'levels.json', self.media/'master.m4a'
        if out.exists():
            return self.verify_mix()
        with reserve(f'mix-{self.n}'):
            self.unchanged()
            if out.exists():
                return self.verify_mix()
            assert not list(self.media.iterdir()), 'Inspect partial mix first'
            raw,mix = self.media/'voice.wav', self.media/'mix.wav'
            n = self.timeline['frames']*800
            voice = np.zeros(n//2,np.float32)
            details = []
            for c in self.cues:
                f = A/str(self.n)/c['file']
                assert sha(f)==c['sha256']
                x,sr = sf.read(f,dtype='float32')
                assert sr==24000
                details.append(place_take(voice,c,x))
            sf.write(raw,voice,24000,subtype='FLOAT')
            narration = measure(raw)
            bg = measure(M,music_samples=n)
            gain = -16-float(narration['input_i'])
            music_gain = -32-float(bg['input_i'])
            ff('-i',raw,'-stream_loop','-1','-ss','13','-i',M,'-filter_complex',mix_filters(n,gain,music_gain),
               '-map','[mix]','-c:a','pcm_f32le',mix)
            assert sf.info(mix).frames==n and sf.info(mix).samplerate==48000 and sf.info(mix).channels==2
            correction = 0
            for j in range(3):
                test = self.media/f'test-{j}.m4a'
                ff('-i',mix,'-af',f'volume={correction}dB','-c:a','aac','-b:a','256k',test)
                final = measure(test)
                if float(final['input_tp'])<=-1.5:
                    break
                correction += -1.85-float(final['input_tp'])
            else:
                raise ValueError('Review AAC true peak')
            with master.open('xb') as target, test.open('rb') as src:
                shutil.copyfileobj(src,target)
            assert sha(master)==sha(test)
            self.unchanged()
            once(out,dict(plan=self.h,items=details,voice=sha(raw),music=sha(M),gainDb=gain,
                                  narration=narration,background=bg,musicGainDb=music_gain,
                                  correction=correction,final=final,mix=sha(mix),frames=n,aac=sha(master)))
            print('Speech and music',n,final['input_i'],final['input_tp'])
            return self.verify_mix()

    def preview_check(self):
        doc = read(self.qa/'preview.json')
        assert doc['inputs']==sha(self.qa/'inputs.json') and doc['sheet']==sha(self.qa/'proof.jpg')
        assert set(doc['images'])=={f'{s}-{j:02}.png' for j in range(len(self.cues)) for s in ('check','phone')}
        assert all(sha(self.qa/file)==digest for file,digest in doc['images'].items())
        assert doc['english']==sha(self.qa/'english.json') and doc['subtitles']==sha(self.qa/'subtitles.json')

    def encode(self, segs):
        levels = self.verify_mix()
        output = self.qa/'encoded.json'
        master = self.media/'master.m4a'
        self.unchanged()
        assert segs==self.captions()
        if output.exists():
            record = read(output)
            assert record['plan']==self.h and record['inputs']==sha(self.qa/'inputs.json')
            assert record['aac']==levels['aac'] and record['frames']==self.timeline['frames']
            assert all(sha(self.dest/file)==digest for file,digest in record['files'].items())
            check_pair(levels['final'],record['masterPackets'],record['audio'])
            return
        opts = encode_args(self.dest,master)
        worker = guard()
        ticket = worker.SingleWorker(path=W/f'encode{self.n}-worker.json')
        ticket.acquire()
        try:
            with reserve(f'encode-{self.n}'):
                self.unchanged()
                self.preview_check()
                assert not read(self.qa/'english.json')['holds']
                review = read(self.qa/'preview-check.json')
                assert review['humanApproved'] is False and review['encoded'] is False
                assert review['inspection']==sha(self.qa/'inspection.json')
                self.check_inspection()
                assert review['preview']==sha(self.qa/'preview.json') and review['holds']==[]
                assert review['levels']==sha(self.qa/'levels.json') and review['inputs']==sha(self.qa/'inputs.json')
                assert levels==self.verify_mix() and not any(self.dest.glob('*.mp4'))
                with subprocess.Popen(opts,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
                    try:
                        ticket.update(child=worker.identity(proc.pid))
                        for sub in segs:
                            c = self.cues[sub['id']-1]
                            base = self.episode.label(c,sub)
                            print('Encoding',sub['id'],sub['start'],sub['end'],flush=True)
                            for n in range(sub['start'],sub['end']):
                                proc.stdin.write(self.compose(c,n,base).tobytes())
                    finally:
                        proc.stdin.close()
                    assert proc.wait()==0
                audio = {name:dict(packets=audio_hash(self.dest/(name+'.mp4')),levels=measure(self.dest/(name+'.mp4')))
                         for name in VARIANTS}
                packets = audio_hash(master)
                check_pair(levels['final'],packets,audio)
                self.unchanged()
                assert levels==self.verify_mix()
                once(output,dict(plan=self.h,inputs=sha(self.qa/'inputs.json'),source=sha(Path(__file__)),
                             annotation=sha(P/f'guide{self.n}.py'),simulation=sha(P/f'score{self.n}.py'),dest=self.dest.as_posix(),
                             frames=self.timeline['frames'],files={f.name:sha(f) for f in self.dest.iterdir() if f.is_file()},
                             aac=levels['aac'],masterPackets=packets,audio=audio,approved=False))
        finally:
            ticket.close()

    def main(self, mode):
        if mode=='inspection':
            return self.inspect()
        if mode not in ('mix','preview','encode'):
            raise ValueError('preview | mix | encode')
        segs = self.captions()
        if mode=='preview':
            if (self.qa/'preview.json').exists():
                return self.preview_check()
            with reserve(f'preview-{self.n}'):
                self.unchanged()
                if not (self.qa/'preview.json').exists():
                    self.pilot(segs)
                    once(self.qa/'preview.json',dict(images={f.name:sha(f) for f in sorted(self.qa.glob('*.png'))},
                                 sheet=sha(self.qa/'proof.jpg'),inputs=sha(self.qa/'inputs.json'),
                                 english=sha(self.qa/'english.json'),subtitles=sha(self.qa/'subtitles.json')))
                self.preview_check()
        elif mode=='mix':
            self.sound()
        else:
            self.encode(segs)


    def check_inspection(self):
        record=read(self.qa/'inspection.json')
        assert record['n']==self.n and record['samples']==self.episode.samples(self.cues)
        for key in ('inputs','preview','levels'):
            assert record[key]==sha(self.qa/(key+'.json'))
        count=math.ceil(len(record['samples'])/24)
        assert set(record['sheets'])=={f'sequence-{j:02}.jpg' for j in range(count)}
        assert all(sha(self.qa/file)==h for file,h in record['sheets'].items())
        return record

    def inspect(self):
        self.preview_check()
        self.verify_mix()
        if (self.qa/'inspection.json').exists():
            return self.check_inspection()
        with reserve(f'inspect-{self.n}'):
            self.unchanged()
            samples=self.episode.samples(self.cues)
            pages={}
            for first in range(0,len(samples),24):
                group=samples[first:first+24]
                sheet=Image.new('RGB',(4*375,399*math.ceil(len(group)/4)),'#101d32')
                draw=ImageDraw.Draw(sheet)
                for pos,(i,n) in enumerate(group):
                    c=self.cues[i-1]
                    frame=self.material(c,n)
                    x,y=pos%4*375,pos//4*399
                    sheet.paste(frame.resize((375,375),Image.Resampling.LANCZOS),(x,y))
                    j=n-c['start']
                    mark='pts '+str(c['sourcePts'][j]) if 'sourcePts' in c else 'tick '+str(c['clockFrames'][j])
                    draw.text((x+4,y+378),f"{i:02} {c['shot']}   +{j}   frame {n}   {mark}")
                path=self.qa/f'sequence-{first//24:02}.jpg'
                with path.open('xb') as output:
                    sheet.save(output,format='JPEG',quality=96,subsampling=0)
                pages[path.name]=sha(path)
            self.unchanged()
            once(self.qa/'inspection.json',dict(n=self.n,samples=samples,sheets=pages,
                 inputs=sha(self.qa/'inputs.json'),preview=sha(self.qa/'preview.json'),
                 levels=sha(self.qa/'levels.json'),fullPlayback=False,
                 mixedListening=False,humanApproved=False,encoded=False))
            return self.check_inspection()
