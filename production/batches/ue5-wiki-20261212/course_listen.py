"""Scene-level listening pages, built from the delivered edit and its caption timings."""
from html import escape

from course_scope import save


def write_listening(folder, script, rows, asr):
    key = script['key']
    title = escape(script['title'])
    parts = ["""<!doctype html><html lang="ko"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}body{max-width:900px;margin:0 auto;padding:0 4% 10vh;background:#f6f6f0;color:#132e2d;font:16px/1.65 Pretendard,"Malgun Gothic",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
header{padding:20px 0 8px}a{color:#06574b;text-underline-offset:4px}h1{margin:12px 0 6px;font-size:clamp(22px,4vw,34px);line-height:1.25;letter-spacing:-.04em}
#player{position:sticky;top:0;background:#f6f6f0;z-index:1;padding-bottom:10px}
video{width:100%;display:block;aspect-ratio:16/9;background:#0d2326;max-height:43vh}#bar{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 0 0;font-size:14px;color:#075546}#now{font-weight:700}label{white-space:nowrap;cursor:pointer}input{accent-color:#075546;vertical-align:middle}
main{padding-bottom:55vh}
article{background:white;padding:16px;border-bottom:1px solid #becac4;border-left:4px solid transparent}
article[aria-current]{background:#e4f3ed;border-left-color:#075546}
button{cursor:pointer;width:100%;border:0;background:transparent;color:#075546;font:inherit;font-weight:700;text-align:left;display:flex;gap:12px;align-items:baseline;padding:6px 0}
button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #db9514}time{background:#075546;color:#fff;padding:3px 9px;border-radius:4px;font-size:14px;font-variant-numeric:tabular-nums}
p{margin:8px 0}p[lang=en]{word-break:normal;color:#364e49;font-size:15px}
details{color:#465e59;font-size:14px}summary{cursor:pointer}header p{font-size:14px}
</style>""", f"""<title>{title} · 발음과 자막 확인</title>
<header><a href="../../course.html#{key}">← 강의 검수표</a>　{escape(script.get('chapter', ''))}
<h1>{title}</h1><p>시간을 누르면 해당 장면부터 재생됩니다. 한영 자막과 음성을 비교해 보세요.</p></header>
<div id="player"><video controls playsinline preload="metadata" id="v" src="{key}.captioned.mp4"></video>
<div id="bar"><span id="now"></span><label><input type="checkbox" checked id="follow"> 대사 따라가기</label></div></div><main>"""]
    for row, scene, item in zip(rows, script['scenes'], asr['items'], strict=True):
        assert row['scene'] == item['scene']
        t = row['start'] / 60
        ko, en = (escape(' '.join(c[i] for c in row['cues'])) for i in (1, 2))
        parts.append(f"""<article data-start="{t}">
<button type="button" onclick="let v=document.getElementById('v');v.currentTime={t};v.play()"><time>{int(t//60)}:{int(t%60):02}</time><span>{escape(scene['label'])}</span></button>
<p>{ko}</p><p lang="en">{en}</p>
<details><summary>자동 전사 비교</summary>도구 이름이나 숫자를 잘못 인식할 수 있어요.<p>{escape(item['recognized'])}</p></details></article>""")
    parts.append("""</main><script>
const v=document.getElementById('v'), scenes=Array.from(document.querySelectorAll('article'));
const follow=document.getElementById('follow'), player=document.getElementById('player');
let last=-1;
function reveal(){
 if(last<0||!follow.checked)return;
 const bounds=scenes[last].getBoundingClientRect();
 const top=player.getBoundingClientRect().bottom;
 if(bounds.top<top||bounds.bottom>innerHeight)
   window.scrollBy(0,bounds.top-player.offsetHeight);
}
function mark(){
 const i=Math.max(0,scenes.findLastIndex(item=>Number(item.dataset.start)<=v.currentTime+.0001));
 if(i===last)return;
 if(last>=0)scenes[last].removeAttribute('aria-current');
 scenes[i].setAttribute('aria-current','true');
 document.getElementById('now').textContent=(i+1)+' / '+scenes.length+'　'+scenes[i].querySelector('span').textContent;
 const first=last<0;
 last=i;
 if(!first)reveal();
}
v.addEventListener('timeupdate',mark);v.addEventListener('seeked',()=>{mark();reveal()});
follow.addEventListener('change',reveal);mark();
</script></html>""")
    save(folder / 'listen.html', '\n'.join(parts))
