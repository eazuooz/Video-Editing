"""Preserve peaks above full scale internally until the approved final master limiter."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import build_pc_review as edit

def narration_audio(takes,lengths,destination):
    pads=[]
    for index,(take,frames) in enumerate(zip(takes,lengths,strict=True)):
        target=destination/f'scene-{index}-mix.wav'
        shift=-22-take['review']['levels']['activeMedianDbfs']
        if abs(shift)>12:raise ValueError('Active narration level requires review')
        fade_start=take['samples']/take['sampleRate']-.006
        treatment=(f'volume={shift:.2f}dB,afade=d=0.006,afade=t=out:st={fade_start:.5f}:d=0.006,'
                   'adelay=130:all=1,apad')
        edit.ffmpeg('-i',take['path'],'-af',treatment,'-t',frames/60,'-ar',48000,'-ac',1,'-c:a','pcm_f32le',target)
        pads.append(target)
    target=destination/'narration-timed.wav'
    edit.ffmpeg('-f','concat','-safe',0,'-i',edit.concat_list(pads,destination/'narration.txt'),'-c:a','pcm_f32le',target)
    return target
