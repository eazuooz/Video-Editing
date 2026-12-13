"""034. Display amplitudes of the actual test signals, on shared axes."""
from grid032 import caption,points,sample,Image,ImageDraw,white,gold,mint,navy
from score034 import slots, names, example, examples
import numpy as np

from series import Q,read,sha,P
fix=Q/'034/listener-fix.json'
assert sha(fix)=='1db2d0da6c8e166f50ff10c16ca7d37caeb6330f8c0d992479f6d2e20171fba8'
revised=read(fix)
assert revised['config']['source']==sha(P/'CatalogSound034.cs.txt')
assert revised['driver']==sha(P/'pickup034.py')

pcm=examples()
def bands(signal):
    hz=np.fft.rfftfreq(len(signal),1/48000)
    power=abs(np.fft.rfft(signal))**2
    return np.sqrt([power[hz<500].sum(),power[hz>=1800].sum()])
level={k:bands(pcm[k])/max(bands(pcm['near'])) for k in ('near','quiet','distant','open','screen')}
# Compare equal spans. A common peak reference preserves the faster decay with absorbers.
envelope={k:np.max(abs(np.pad(pcm[k],(0,57600-len(pcm[k]))).reshape(96,-1)),axis=1) for k in ('hard','soft','open')}
peak=max(np.max(v) for v in envelope.values())
def meters(d,tone):
    for y,value,s,col in zip([756,835],level[tone],['낮은 음','높은 음'],[mint,gold]):
        caption(d,165,y,s,col,38,200,False)
        d.rounded_rectangle((285,y-14,815,y+14),10,fill='#324661')
        d.rounded_rectangle((285,y-14,285+round(530*value),y+14),9,fill=col)
def tail(d,tone,clock=None):
    x=115
    for j,v in enumerate(envelope[tone]):
        h=round(64*np.sqrt(v/peak))
        color=mint if j<2 else gold
        if clock is not None and j>clock*96:color='#567085'
        d.line((x,791-h,x,791+h),fill=color,width=5)
        x+=7
    if clock is not None:
        x=115+round(672*clock)
        d.line((x,716,x,866),fill=white,width=4)
def grid(c,t,engine):
    i=c['id']
    label,v,index=c['views'][t-len(c.get('sourcePts',[]))]
    assert label==('D3' if i==33 else c['shot']) and t==v
    name=f'{index:05}.png'
    if name in revised['patch']:
        piece=revised['patch'][name]
        im=sample(revised['folder'],piece['name'],piece['sha256'])
    else:
        im=sample(engine['folder'],name,engine['hashes'][name])
    panel=im.resize((902,902),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(panel)
    r=points(engine['folder'],engine['trace'])[index]
    assert int(r['id'])==i and int(r['view'])==int(label[1:])
    tone=names[int(r['tone'])]
    tick=t-c['speechFrames']
    live=tick>=0
    if live:
        item,row=example(i,tick)
        assert item['asset']==tone and abs(row['t']-float(r['t']))<.0001
        items=slots[i]['items']
        suffix=f"   {items.index(item)+1} / {len(items)}" if len(items)>1 else ''
        top='시연음'+suffix+'   ·   '+item['label']
    elif label=='D1':
        top={3:'왼쪽은 발, 오른쪽은 듣는 사람',4:'멀리서 들리는 발소리',5:'두 소리의 크기 비교',6:'줄어도 들리는 높은 음',7:'높은 음까지 줄여 보면?',8:'끝이 뭉툭해진 발소리',9:'공기를 지날 때의 변화'}[i]
    elif label=='D2':
        top='차가 내는 소리   440 Hz'
    elif label=='D3':
        top={20:'한 번만 구를게요',21:'발이 멈춘 뒤에도',22:'초록색   ·   곧장 오는 길',23:'노란색   ·   튕겨 오는 길',24:'늦게 도착한 소리의 꼬리',25:'잔향   ·   소리가 남는 현상',26:'같은 복도, 다른 벽',27:'울림을 줄이는 흡음재'}[i]
    else:
        top={28:'발과 귀의 위치는 그대로',29:'가운데에 벽을 세우면?',30:'직접 닿는 경로가 끊겨요',31:'점선은 약해진 소리'}[i]
    caption(d,451,78,top,gold if live else white,44)
    if label in ('D1','D4'):
        meters(d,tone)
    elif label=='D2':
        freq={'coming':'다가올 때    479 Hz','still':'멈출 때    440 Hz','going':'멀어질 때    407 Hz'}[tone]
        caption(d,451,756,'귀에 들리는 음',white,35)
        caption(d,451,833,freq,mint if tone=='coming' else white if tone=='still' else gold,45)
    elif not live and i in (22,23):
        caption(d,451,797,'짧은 길이라 먼저 도착' if i==22 else '긴 길이라 늦게 도착',mint if i==22 else gold,41)
    else:
        tail(d,tone,min(1,max(0,(tick-item['firstFrame'])/72)) if live else None)
    return panel
