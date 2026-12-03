from pathlib import Path
P=Path(__file__).resolve().parents[1];f=P/'production/finish-video.py';s=f.read_text('utf-8')
a=s.index("A=R/'production/batches/");b=s.index('\ndef cuts():',a)
s=s[:a]+"""M=R/'projects/animation-assigning/production/local/grid-v1/edit'
SOURCES={k:L/'assets'/f'{k}.mp4' for k in ['slotbound','northend','industry']}
CLIPS=[('01','slotbound',0,10,'Slotbound · 공식 게임 영상'),('12','northend',5.5,10,'Northend Tower Defense · 공식 게임 영상'),('13','industry',19,10,'Rise of Industry · 공식 게임 영상'),('20','slotbound',33,15,'Slotbound · 공식 게임 영상')]
"""+s[b:]
a=s.index("  if key=='acnh':");b=s.index('  inp=',a);s=s[:a]+s[b:]
a=s.index(" m=read(P/'project.json');voice=");b=s.index(' levels=',a)
s=s[:a]+""" m=read(P/'project.json');voice=R/m['paths']['narration'];bgm=R/m['audio']['backgroundMusic']['file']
 jobs=read(L/'visual-jobs.json');assert jobs['measured'];total=12+jobs['totalFrames']/60
 out=E/'final-mix.m4a';inp={'voice':sha(voice),'bgm':sha(bgm),'total':total,'script':sha(Path(__file__)),'sourceAudio':'promotional music omitted; no isolated game audio supplied'}
 if existing(out,inp):return
"""+s[b:]
s=s.replace("[('voice',voice),('bgm',bgm),('game',game)]","[('voice',voice),('bgm',bgm)]").replace("[('voice',-16),('bgm',-28),('game',-23)]","[('voice',-16),('bgm',-28)]")
a=s.index(' filters.append(f"[2:a]');b=s.index(" ffile=",a)
s=s[:a]+""" filters+=['[0:a]asplit=2[narration][key]',
           '[bgm][key]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=280:makeup=1[ducked]',
           f'[narration][ducked]amix=inputs=2:normalize=0,atrim=0:{total},alimiter=limit=0.77:level=false:latency=true[mix]']
"""+s[b:]
s=s.replace("'-i',bgm,'-i',game,","'-i',bgm,")
s=s.replace("'gameWindow':[start,start+game_dur],", "'gameAudio':'not mixed: unverified trailer music excluded',")
s=s.replace(",'gameSync':alignment",'')
f.write_text(s,'utf-8');print('Finisher uses three sourced games and continuous approved music')
