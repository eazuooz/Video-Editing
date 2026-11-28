"""Separate immutable edits for issues found in final composed-frame review."""
from copy import deepcopy
from pathlib import Path
from prepare_reference_edit import HERE, WORK, read, save, sha, pin

def main():
    for n in ('27','28','29'):
        source=HERE/f'edit-{n}-reference.json';p=deepcopy(read(source))
        p['inputs'] += [pin(source),pin(Path(__file__))]
        if n=='27':
            c=p['cuts'][-1];c['sourceStart']=16.5;c['sourceEnd']=16.5+c['frames']/60
            p['finalPictureCorrection']='Replace late item-popup ending with independently inspected uninterrupted field movement16.5–20.583s. No timing/voice/native changes.'
            p['inputs'].append(pin(WORK/'field-final-selection-review.jpg'))
        elif n=='28':
            # Reserve first6seconds of the original festival entry for music
            # listening without the later Blaidd/Jerren spoken conversation.
            for c in p['cuts']:
                if c['kind']=='gameplay':c['sourceStart']+=6;c['sourceEnd']+=6
            c=p['cuts'][-1];quiet=deepcopy(c);c['frames']-=360;c['endFrame']-=360;c['sourceEnd']-=6
            quiet.update(id='28-song-listening',startFrame=c['endFrame'],frames=360,sourceStart=0,sourceEnd=6,
                         label='실제 축제 노래 · 내레이션 없이 듣기',role='audible-evidence')
            p['cuts'].append(quiet)
            p['finalPictureCorrection']='Reserve original0–6s for the final no-narration song interval. Other source ranges shift6seconds without overlap; no native, voice, duration or ratio change.'
            p['inputs'].append(pin(WORK/'festival-final-selection-review.jpg'))
        else:
            p['openingTitleLines']=['카메라를 돌려도 붉은 흔적이','왜 바닥에 붙어 있을까?']
            p['inputs'].append(pin(HERE/'render_reference_surface_title.py'))
            p['finalPictureCorrection']='Title now describes the actual red surface marks; does not misidentify the footage as footprints. Narration/capture unchanged.'
        target=HERE/f'edit-{n}-reference-final.json'
        if target.exists():assert read(target)==p
        else:save(target,p)
        print(target.name)

if __name__=='__main__':main()
