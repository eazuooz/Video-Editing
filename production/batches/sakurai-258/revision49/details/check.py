"""Require the original video payload and clock, a legible opt-in track, and aligned sound."""
from hashlib import sha256
import struct
import sys

import av
from deliver import AUDIT, EDITS, FILES, OUTPUT, REPORT, SOUND, WORK, load, save, sha, srt
from inspect_three import audio


def media(path, expected=None):
    hashes = [sha256(),sha256()]
    subtitles = []
    with av.open(str(path)) as movie:
        pic = movie.streams.video[0]
        assert (pic.width,pic.height,pic.average_rate)==(1920,1080,60)
        if expected is not None:
            [track] = movie.streams.subtitles
            assert track.metadata['language'] == 'eng' and not (int(track.disposition) & 1)
        for packet in movie.demux():
            if not packet.size:
                continue
            if packet.stream.type == 'subtitle':
                if packet.size>2:
                    raw=bytes(packet)
                    count=int.from_bytes(raw[:2], 'big')
                    unit=packet.time_base
                    subtitles.append((round(float(packet.pts*unit),3),
                                      round(float((packet.pts+packet.duration)*unit),3),
                                      raw[2:2+count].decode('utf8')))
                continue
            if packet.stream.type not in ('video','audio'):
                continue
            digest=hashes[packet.stream.type=='audio']
            digest.update(struct.pack('>qqqI',packet.pts,packet.dts,packet.time_base.denominator,packet.size))
            digest.update(packet)
        if expected is not None:
            assert len(subtitles)==len(expected), (path, len(subtitles), len(expected))
            for embedded, cue in zip(subtitles,expected,strict=True):
                assert embedded==(round(cue[0],3),round(cue[1],3),cue[2]), (path, embedded, cue)
        return [h.hexdigest() for h in hashes]


def check(code):
    folder = OUTPUT / code
    row = FILES[code]
    final = folder / (code+'.captioned.mp4')
    receipt = load(WORK/f'{code}.export.json')
    assert sha(final)==receipt['final']
    en = srt(dict(en=folder/(code+'.en.srt')), 'en')[0]
    ko = srt(dict(ko=folder/(code+'.ko.srt')), 'ko')[0]
    old=media(row['file'])
    updated=media(final,en)
    assert old[0]==updated[0], (code,'picture')
    assert (old[1]==updated[1])==(code in EDITS), (code,'sound')
    result=dict(videoBytesAndPTSMatch=True, originalAudio=old[1]==updated[1],
                englishTrackEqualsSRT=True, englishOptional=True,
                en=len(en), ko=len(ko), revisedEnglish=len(EDITS.get(code,{})))
    if code in SOUND:
        metrics=audio(final,ko)
        assert not metrics['silent'] and not metrics['quietOnCue'],metrics
        source=load(AUDIT/'analysis'/f'{code}.json')['audio']
        assert abs(metrics['lufs']-source['lufs'])<=.4 and metrics['peak'] < -.1
        result.update(originalGaps=source['silent'], gaps=metrics['silent'],
                      lufs=metrics['lufs'], peak=metrics['peak'], previousLufs=source['lufs'])
    save(WORK / f'{code}.checked.json', result)
    print(code, result['revisedEnglish'], result.get('lufs',''), 'OK',flush=True)


if __name__=='__main__':
    for requested in sys.argv[1:] or [*EDITS,*SOUND]:
        check(requested)
