"""Read the selected script with the channel's approved Korean reference."""
from pathlib import Path
import json,sys,hashlib,os,shutil
H=Path(__file__).resolve().parent
R=H.parents[2]
A=Path(os.environ['TEMP']).parent/'audio'
assert A.parent.parent.name==H.parent.name
sys.path.insert(0,str(R/'qwen3-tts'))
import render_narration as e

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

pins = {
    'reference': 'f0d59e79530ffc06bf0eb1541d31040042c6f108f2222e4991669748624ee089',
    'referenceText': 'a22dbc1cc8a7d5bcaa8a412b5212439b86b51035bcaf692622374db48cffec20',
}
assert sha(e.REFERENCE)==pins['reference'] and sha(e.REFERENCE_TEXT_PATH)==pins['referenceText']
cues=json.loads((H/'script.json').read_bytes())['cues']
e.CHUNK_DIR=e.OUTPUT_DIR=A
e.INFERENCE_DEVICE='cpu'
e.MAX_RENDER_ATTEMPTS=1
e.MAX_NEW_TOKENS=210
items=[]
for c in cues:
    name=c['key']
    say=c.get('spoken',c['ko'])
    dst=A/(name+'.wav')
    tag=dst.with_suffix('.txt')
    if sys.argv[1:] and name not in sys.argv[1:]:continue
    if c.get("reuse") and not dst.exists():
        src=A.parents[2]/'shorts-pixelcore-light'/'v1'/'audio'/(c["reuse"]+'.wav')
        assert src.with_suffix(".txt").read_text("utf-8")==say
        shutil.copyfile(src,dst)
        tag.write_text(say,"utf8")
    if dst.exists():
        if tag.read_text('utf8')==say: continue
        raise ValueError('Archive changed take before replacing '+name)
    tag.write_text(say,'utf8')
    items.append(e.RenderItem(name,say,dst))
if items:
    e.load_tts_dependencies()
    e.torch.manual_seed(127)
    def boundary():
        if (A/'pause.after.take').exists(): raise SystemExit('stopped at take boundary')
    items.sort(key=lambda x:len(x.text))
    e.render_chunks(items,batch_size=8,before_batch=boundary)
