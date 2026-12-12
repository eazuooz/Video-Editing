"""Create a portable review index. Keep the prior delivery and its web address intact."""
from assemble import *
from http.server import ThreadingHTTPServer
import re
sys.path.insert(0,str(P/'production'))
import review
review.D=DEST
sections=[
(22.18,'파이프라인','캐릭터가 정점에서 최종 화면까지 이어지나?'),
(41.34,'투영','같은 높이의 기둥을 뒤로 옮기면 화면에서는 어떻게 달라지나?'),
(84,'스키닝','한 정점에 영향을 주는 뼈와 가중치를 확인할 수 있나?'),
(107.74,'메시 → 픽셀','가슴의 세 점이 격자로 옮겨지는 과정을 따라갈 수 있나?'),
(151.64,'UV 보간','삼각형 안에서 위치가 바뀔 때 텍스처의 어느 곳을 읽나?'),
(202.77,'광원과 법선','빛이 정면에서 옆으로 옮겨질 때 밝기가 어떻게 달라지나?'),
(241.22,'가림과 오버드로','벽과 몸이 겹치는 위치와 여러 번 덧칠하는 이유가 보이나?'),
(266,'깊이 비교','건물은 탈락하고 벽의 색만 남는 이유가 보이나?'),
(344.78,'물결 계산','높이표에서 수면으로 바뀌는 과정이 이어지나?'),
(395.77,'높이와 반사','계산한 높이와 표면의 기울기를 이어 볼 수 있나?'),
(418,'후처리','가로등의 빛과 인물 뒤의 흐림을 전후로 비교할 수 있나?'),
(478.6,'컴파일','기기마다 실행할 명령이 달라지는 과정이 보이나?'),
(517.64,'끊김과 캐시','게임 도중 멈추는 이유와 다시 준비하는 조건을 이해할 수 있나?'),
(572.42,'처음 질문으로','게임을 설치한 뒤에도 기다리는 이유를 한 문장으로 답할 수 있나?')]
def page():
    previous=(OLD/'delivery/index.html').read_text('utf8')
    head=previous.split('<nav><button')[0].replace('언리얼 수정본','셰이더 설명 보강본').replace('셰이더 · 셰이더','얌얌코딩 · 셰이더')
    head=head.replace('</style>','video{max-height:66vh}button:hover,button:focus-visible{color:#ffd479;border-color:#ffd479}#steps{gap:8px}button{font-size:16px}#question{min-height:2em;color:#ffd479}td:first-child{white-space:nowrap}body{padding-bottom:64px}</style>')
    head+='<p id="question" aria-live="polite">아래에서 확인할 장면을 선택하면 해당 위치에서 재생됩니다.</p><nav id="steps">'
    for sec,label,q in sections:
        head+=f'<button data-time="{sec}" data-q="{q}">{int(sec//60)}:{int(sec%60):02d}　{label}</button>'
    head+="""</nav><script>
const v=document.querySelector('video');
document.querySelectorAll('[data-time]').forEach(b=>b.onclick=()=>{
 document.querySelector('#question').textContent=b.dataset.q;
 v.currentTime=Number(b.dataset.time); v.play(); v.scrollIntoView({block:'center'});
});
</script>
<h2>이번 수정에서 확인할 부분</h2>
<table><tr><td>한 면 추적</td><td>메시에서 선택한 세 점이 화면의 어떤 칸을 덮는지 확인합니다.</td></tr>
<tr><td>같은 위치 비교</td><td>벽과 몸이 겹친 위치를 표시하고, 그리는 순서를 바꿔 봅니다.</td></tr>
<tr><td>물결과 조명</td><td>GPU 높이표와 단면을 언리얼 수면 옆에서 비교합니다. 밝기는 단순 확산광 모형입니다.</td></tr>
<tr><td>준비 시간</td><td>컴파일을 언제 하느냐에 따라 달라지는 끊김을 모형으로 보여 줍니다.</td></tr></table>
<p>검수용 로컬 파일입니다. 내레이션과 한영 자막은 이전 버전과 같습니다. <a href="http://127.0.0.1:9348/">이전 검수본 비교</a></p>"""
    (DEST/'index.html').write_text(head+previous[previous.index('<p class="muted">원래'):],'utf8')
if __name__=='__main__':
    if 'serve' in sys.argv:
        assert (DEST/'index.html').exists()
        print('http://127.0.0.1:9351/',flush=True)
        ThreadingHTTPServer(('127.0.0.1',9351),review.RangeHandler).serve_forever()
    else:page()
