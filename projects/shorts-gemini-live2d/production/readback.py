from edition import *
import shutil
target=Q/'readback'
(target/'chunks').mkdir(exist_ok=True,parents=True)
with reserve('asr'):
 shutil.copyfile(A/'narration.wav',target/'chunks/01-scene.wav')
 ff('-i',A/'sound.m4a','-c:a','pcm_f32le',target/'chunks/02-scene.wav')
 lines=read(H/'script.json')['scenes'][0]['lines']
 save(target/'both.json',dict(scenes=[dict(id=s,lines=lines) for s in ['01','02']]))
 save(H/'readback-manifest.json',dict(slug=P.name,paths=dict(script=str(target/'both.json')),tts=dict(outputDir=str(target),filenameStem='short',tailRatioThreshold=.12,tailDecayMsThreshold=70)))
 model=Path('C:/Users/1/.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots/41f01f3fe87f28c78e2fbf8b568835947dd65ed9')
 assert (model/'model.safetensors').exists()
 subprocess.run([sys.executable,'-u','-X','utf8',R/'qwen3-tts/review_project_narration.py','--project',P.name,'--manifest',str((H/'readback-manifest.json').relative_to(R)),'--model',str(model),'--device','cuda'],env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
 for s in read(target/'short.asr-review.json')['scenes']: print(s['scene'],s['similarity'],s['differences'])
