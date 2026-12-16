"""Repeat the player run in the full PC viewport while retaining the narrow test."""
from package083 import *

if __name__ == '__main__':
    probe = P/'probe083-desktop.cjs'
    with reserve('desktop-083'):
        small = playback('player')
        assert small['ended'] and small['decoded']==6514
        assert not (qa/'player-desktop.json').exists()
        subprocess.run(['node',str(probe),str(D),'player'],check=True,timeout=275)
        pc = read(qa/'player-desktop.json')
        assert pc['viewport']==[1366,860] and pc['method']==sha(probe)
        assert all(pc[k]==small[k] for k in ('sha','source','duration','rate','dimensions','decoded','ended'))
        print(sha(qa/'player-desktop.json'),pc['dropped'])
