from series import *
if __name__=='__main__':
    page=O/'review.html'
    digest=sha(page)
    assert digest=='9a9286d13e4ca5b4bf5a94041e7d5b0cd2c1e51bafd06fdbd4735ed53eb1b300'
    trial=Q/'039/edition-603a6b94816fb481'/('startup-'+digest[:16]+'-playback.json')
    script=P/'probe039-startup.cjs'
    if not trial.exists():
        with reserve('start-039'):
            subprocess.run(['node',str(script),str(D),'startup'],check=True,timeout=65)
    x=read(trial)
    assert x['source']==digest and x['method']==sha(script) and x['sha']==sha(O/'039/captioned.mp4')
    print(sha(trial),x['decoded'],x['dropped'])
