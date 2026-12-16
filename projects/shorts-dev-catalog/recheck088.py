from package088 import qa, read, sha, reserve, playback, O
with reserve('review-088'):
    f=qa/'player-playback.json'
    archive=qa/'player-observation-1.json'
    assert sha(f)=='b8b9aa5665bcdf9ea11584a72461e650603cafbe00ce8831a57a90c00d98a61b'
    a=read(f)
    assert a['decoded']==8215 and a['dropped']==0 and a['callbacks']==8212
    assert a['sha']==sha(O/'088/captioned.mp4') and not archive.exists()
    f.rename(archive)
    r=playback('player')
    assert r['sha']==a['sha'] and r['method']==a['method'] and r['source']==a['source']
    assert r['decoded']==8215 and not r['dropped'] and r['callbacks']>=8214
