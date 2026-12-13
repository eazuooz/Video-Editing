from series import *
if __name__=='__main__':
    page=O/'review.html'
    digest=sha(page)
    assert digest=='8f2571659d0e44dbdf93b3fe2cd26f9c2d5cc026e3b1b188e779c60d95e5b97d'
    trial=Q/'038/edition-9f94b519b14e9ef4'/('startup-'+digest[:16]+'-playback.json')
    script=P/'probe038-startup.cjs'
    if not trial.exists():
        with reserve('start-038'):
            subprocess.run(['node',str(script),str(D),'startup'],check=True,timeout=65)
    x=read(trial)
    assert x['source']==digest and x['method']==sha(script) and x['sha']==sha(O/'038/captioned.mp4')
    print(sha(trial),x['decoded'],x['dropped'])
