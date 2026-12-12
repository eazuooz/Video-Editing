"""Isolated narration replacements. All unmodified lines stay on their original clock."""
from pathlib import Path
import sys,subprocess,os,json
BASE=Path(__file__).resolve().parents[1]
WORK=BASE/'local/evidence-v3'
ROOT=BASE.parents[3]
lines={
 (7,11):('한 프레임에 한 픽셀씩 움직이면,\n이백오십육 픽셀을 가는 데 이백오십육 프레임이 걸리죠.','At one pixel a frame, crossing 256 pixels\ntakes 256 frames.'),
 (7,12):('초당 육십 프레임이라면, 이백오십육을 육십으로\n나눠서 약 사 점 이칠 초가 나옵니다.','At 60 frames a second, divide 256 by 60.\nThe trip takes about 4.27 seconds.'),
 (9,26):('도로 옆의 노란 표지판을 보세요.\n화살표가 가리키는 쪽으로 길이 휘어집니다.','Look at the yellow signs beside the road.\nThe bend follows the arrows.'),
 (12,35):('표적 하나를 더 놓아도, 캐릭터마다 닿는지,\n실패하고 다시 도전할 수 있는지 확인해야 하죠.','Even one extra target means checking reach\nand retries for each character.')}
def prepare():
 WORK.mkdir(parents=True,exist_ok=True)
 manifest=json.loads((BASE/'local/DS07/tts-manifest.json').read_text('utf-8-sig'))
 script=WORK/'line-script.json'
 script.write_text(json.dumps(dict(scenes=[dict(id=f'{i:02}',title=f'D{n:02} · {k}',lines=[x[0].replace('\n',' ')])for i,((n,k),x) in enumerate(lines.items(),1)]),ensure_ascii=False),'utf8')
 manifest['paths']['script']=script.relative_to(ROOT).as_posix()
 manifest['tts'].update(outputDir=(WORK/'takes').as_posix(),filenameStem='revision')
 m=WORK/'manifest.json';m.write_text(json.dumps(manifest,ensure_ascii=False),'utf8')
 subprocess.run([sys.executable,'-u','-X','utf8',str(ROOT/'qwen3-tts/render_narration.py'),'--project',manifest['slug'],'--manifest',str(m),'--batch-size','1','--device','cpu'],check=True,cwd=ROOT,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
if __name__=='__main__':prepare()
