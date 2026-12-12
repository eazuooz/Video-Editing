"""Render CPU cuts only after the relevant UE movie receipt exists."""
from revision import *
import time
groups=[
 ('overview','R02-scene R14-before R24-scene R33-answer'),
 ('water_render','R20-water R21-impulse R23-result compute wave compiler hardware stutter cache'),
 ('order_near','R19-near R19-far overview early'),
 ('occlusion','R14-bad-depth occlusion depth'),
 ('depth','buffer focus'),
 ('interior','R13-interior'),
]
def main():
    start=time.monotonic()
    assert set(' '.join(x[1] for x in groups).split())==REPLACE-{'post','bloom'}
    for mode,keys in groups:
        receipt=W/(mode+'-capture.json')
        while not receipt.exists():
            if time.monotonic()-start>2200:raise TimeoutError(mode)
            time.sleep(4)
        src=read(receipt)
        assert src['sha256']==sha(W/'captures'/(mode+'.mp4'))
        assert src['sourceCharacter']==read(PREV/(mode+'-capture.json'))['sourceCharacter']
        rows=select(keys.split())
        with ThreadPoolExecutor(2) as pool:list(pool.map(make,rows))
        print(mode,'done',flush=True)
if __name__=='__main__':main()
