"""Close an internally reviewed exact file; this never records user approval."""
import argparse
from pathlib import Path
from config import FPS, paths, load, save, sha
from encoded_audit import validate_receipt_plan
from render_episode import assert_input_hashes

def finish(episode):
    source,work,out=paths(episode)
    receipt=load(out/'delivery.json');qa=load(work/'qa/evidence.json')
    plan_path=work/'render-plan.json';plan=load(plan_path);plan_digest=sha(plan_path)
    total_frames=validate_receipt_plan(receipt,plan,plan_digest)
    assert_input_hashes(receipt['renderInputs'])
    master=out/f'{episode}.captioned.mp4'
    digest=sha(master)
    assert qa['masterSha256']==digest
    assert qa['renderPlanSha256']==plan_digest and qa['ptsAndEndpointsPassed']
    assert qa['encodedNarrationAlignmentPassed']
    alignment=load(qa['encodedNarrationAlignmentEvidence'])
    assert alignment['masterSha256']==digest and alignment['passed']
    assert qa['visualReviewed'] and qa['finalMixAsrReviewed'], 'Actual current-master review is still pending.'
    asr=load(qa['finalMixAsr'])
    assert asr['masterSha256']==digest and asr['renderPlanSha256']==plan_digest and asr['reviewed']
    assert receipt['narrationSha256']==sha(source/'narration.json')
    assert receipt['teachingPlanSha256']==sha(source/'teaching-plan.json')
    required={f'{episode}.{suffix}' for suffix in ('clean.mp4','captioned.mp4','ko.srt','en.srt')}
    actual=[Path(entry['path']).name for entry in receipt['files']]
    assert set(actual)==required and len(actual)==len(required)
    for entry in receipt['files']:
        assert sha(entry['path'])==entry['sha256']
        if entry['path'].endswith('.mp4'):
            assert entry['fullDecode']=='passed'
            clock=qa['mediaClocks'][Path(entry['path']).name]
            assert clock['passed'] and clock['sha256']==entry['sha256']
            assert abs(clock['expectedDurationSeconds']-total_frames/FPS)<.0001
    assert 0 <= receipt['gameFrames'] <= receipt['bodyFrames'] and receipt['bodyFrames'] > 0
    points=[];seen=set();at=0
    titles={s['id']:s['title'] for s in load(source/'narration.json')['scenes']}
    for part in plan['segments']:
        if part['scene'] in titles and part['scene'] not in seen:
            points.append({'seconds':at/FPS,'label':titles[part['scene']]});seen.add(part['scene'])
        at+=part['frames']
    assert set(titles)==seen
    assert at==total_frames and abs(qa['durationSeconds']-at/FPS)<.0001
    assert sha(plan_path)==plan_digest
    receipt.update(stage='local-final-review-ready',status='awaiting-user-review',masterSha256=digest,
        durationSeconds=at/FPS,reviewPoints=points,humanReviewed=False,
        renderPlanSha256=plan_digest,
        qa={'fullDecode':True,'visualReviewed':True,'finalMixAsrReviewed':True,'ptsAndEndpointsPassed':True,
            'evidence':str(work/'qa/evidence.json'),'evidenceSha256':sha(work/'qa/evidence.json'),
            'asrSha256':sha(qa['finalMixAsr'])})
    save(out/'delivery.json',receipt)
    print(episode,'current exact master ready for user review',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('episode');finish(parser.parse_args().episode)
