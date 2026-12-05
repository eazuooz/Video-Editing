"""Publish the local integrated review only after all 18 exact files pass QA."""
import html
from pathlib import Path
from config import EPISODES, FPS, REVISION, load, paths, save, sha
from encoded_audit import validate_receipt_plan
from render_episode import assert_input_hashes

STYLE = '''body{background:#0a110d;color:#f5f4ec;font:17px/1.65 system-ui,sans-serif;max-width:1200px;margin:36px auto;padding:0 22px}h1{color:#f2d786}a{color:#79d2ca}table{width:100%;border-collapse:collapse}td,th{padding:13px;border-bottom:1px solid #304239;text-align:left}video{width:100%;background:black}small{color:#b7c9bf}nav{display:flex;gap:20px;flex-wrap:wrap}.note{padding:18px;background:#122019}'''

def page(title, body):
    return '<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + html.escape(title) + '</title><style>' + STYLE + '</style><body>' + body + '</body></html>'

def main():
    rows, records, pending_pages = [], [], []
    for ep in EPISODES:
        source, work, out = paths(ep)
        receipt = load(out / 'delivery.json')
        assert receipt['stage'] == 'local-final-review-ready', ep
        assert receipt['revision'] == 'teaching-v2', ep
        assert receipt['narrationSha256'] == sha(source / 'narration.json'), ep
        assert receipt['teachingPlanSha256'] == sha(source / 'teaching-plan.json'), ep
        assert receipt['qa']['fullDecode'] and receipt['qa']['visualReviewed'] and receipt['qa']['finalMixAsrReviewed'], ep
        plan_path=work/'render-plan.json';plan_digest=sha(plan_path)
        total_frames=validate_receipt_plan(receipt,load(plan_path),plan_digest)
        assert_input_hashes(receipt['renderInputs'])
        assert abs(receipt['durationSeconds']-total_frames/FPS)<.0001
        qa_path=Path(receipt['qa']['evidence'])
        assert sha(qa_path)==receipt['qa']['evidenceSha256']
        evidence=load(qa_path)
        assert evidence['renderPlanSha256']==plan_digest
        assert evidence['masterSha256']==receipt['masterSha256']
        assert receipt['qa']['ptsAndEndpointsPassed'] and evidence['ptsAndEndpointsPassed']
        assert evidence['visualReviewed'] and evidence['finalMixAsrReviewed']
        assert sha(evidence['finalMixAsr'])==receipt['qa']['asrSha256']
        asr=load(evidence['finalMixAsr'])
        assert asr['masterSha256']==receipt['masterSha256'] and asr['renderPlanSha256']==plan_digest and asr['reviewed']
        required = {f'{ep}.{ext}' for ext in ('captioned.mp4', 'clean.mp4', 'ko.srt', 'en.srt')}
        actual = {Path(entry['path']).name for entry in receipt['files']}
        assert required == actual and len(receipt['files'])==len(required), ep
        for entry in receipt['files']:
            assert sha(entry['path']) == entry['sha256'], (ep, entry['path'])
            if entry['path'].endswith('.mp4'):
                clock=evidence['mediaClocks'][Path(entry['path']).name]
                assert entry['fullDecode']=='passed' and clock['passed'] and clock['sha256']==entry['sha256']
        assert sha(out/f'{ep}.captioned.mp4')==receipt['masterSha256']
        title = load(source / 'narration.json')['title']
        seconds = receipt['durationSeconds']
        minutes, remainder=divmod(round(seconds),60)
        duration = f'{minutes}분 {remainder:02}초'
        points = ''.join(f'<li><button data-time="{p["seconds"]}">{html.escape(p["label"])}</button></li>' for p in receipt['reviewPoints'])
        body = f'<nav><a href="../index.html">18편 전체 검수표</a></nav><h1>{html.escape(title)}</h1><p>{ep} · 설명 보강 v2 · 1080p 60fps · {duration}</p>'
        body += f'<video controls playsinline preload="metadata" src="{ep}.captioned.mp4"></video><ul>{points}</ul>'
        body += '<script>document.querySelectorAll("[data-time]").forEach(b=>b.onclick=()=>{const v=document.querySelector("video");v.currentTime=Number(b.dataset.time);v.play()})</script>'
        body += '<nav>' + ''.join(f'<a href="{ep}.{ext}">{label}</a>' for ext,label in [('captioned.mp4','전체 자막 영상'),('clean.mp4','클린 영상'),('ko.srt','한국어 자막'),('en.srt','영어 자막')]) + '</nav>'
        body += '<p class="note">원본의 설명 순서와 세부 논리를 대조하고 관찰·설명·비교를 보강했습니다. 이 파일의 최종 사용자 검수는 대기 상태입니다.</p>'
        pending_pages.append((out/'index.html',page(title,body)))
        rows.append(f'<tr><td>{ep}</td><td><a href="{ep}/index.html">{html.escape(title)}</a></td><td>{duration}</td><td>검수 대기</td></tr>')
        records.append({'episode':ep,'title':title,'durationSeconds':seconds,'masterSha256':receipt['masterSha256'],
                        'renderPlanSha256':plan_digest,'qaEvidenceSha256':receipt['qa']['evidenceSha256'],'humanReviewed':False})
    root = Path(load(REVISION)['deliveryRoot'])
    body = '<h1>게임 설계 디테일 18편 · 통합 검수 v2</h1><p>원본 설명 순서·중간 과정 복원 / 충분한 실제 장면과 해설·비교 / 1080p 60fps</p><p>각 제목을 누르면 해당 편 전체를 재생할 수 있습니다.</p><table><thead><tr><th>편</th><th>영상</th><th>길이</th><th>상태</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>'
    # No episode page or integrated index changes until all eighteen validations pass.
    for target,content in pending_pages:
        temporary=target.with_suffix('.html.writing')
        temporary.write_text(content,encoding='utf-8');temporary.replace(target)
    save(root/'review-manifest.json', {'revision':'teaching-v2','humanReviewed':False,'episodes':records})
    target=root/'index.html';temporary=target.with_suffix('.html.writing')
    temporary.write_text(page('게임 설계 디테일 18편 검수 v2',body),encoding='utf-8');temporary.replace(target)
    print(root/'index.html')

if __name__ == '__main__':
    main()
