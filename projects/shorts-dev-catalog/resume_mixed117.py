"""Finish the 19 previously completed blind reads after the lease closed.
Only the audit was missing. No transcription or change to prior speech.
"""
import mixed117 as m
from mixed117 import sha, read, canonical, require

PIN = '9d4e0c4b74b59c66181771b72ad95df962d36f825c5b6b4195315f742a56bc45'
FILES = {
    "input.json": "a364684617aa4bc017de63e75fd19f94a7f3101a7d906dfc6ecc6f50ed886566",
    "job.json": "d04d36f5ddf555993e4fabc8b373978b78ae7de3bad65aa19922a44835820fc9",
    "mix.asr-review.json": "14f3a3868a705f4bbffaec1e965d7d09d5cbda95b76dd43d1dca4bf56333a8c1",
    "mix.asr-review.txt": "bc34ca441acb369f3495ebac9fbc893b9dd635ad280aff66013b876e63e7c1d8",
    "asr/m001.json": "467a94e4ed0189b09230569527afb4e3453b6aab89e5f563961ac680689a977e",
    "asr/m002.json": "40ccec5522680a9e75335eae2975f7cd462051734171da4508319671a3806875",
    "asr/m003.json": "0fd48a08ea988fa5a12869fdfb35936dbe8d637fc2b28e90ae00048b3f97412d",
    "asr/m004.json": "fae05de82a71f58c15d92c21ae2b6086541b7a05d3cf5fe11e8c959602d337e9",
    "asr/m005.json": "cada1ceb6df5c7d40ed19f86697d5a4946e5ac7ee6342d9a1c76fd8cd37562a4",
    "asr/m006.json": "b76bf28ab88919c4305d76f53d167ab8d9abe1d04e67d5186015f63458a52a6d",
    "asr/m007.json": "f2c04a24bf99f2c169ba7ea69c853f8ccca211e4c15542e622230cf40af0f046",
    "asr/m008.json": "7e03f299599182f93807303430d5604cb26fac252f24f359c721ca14798f6950",
    "asr/m009.json": "b2a433115b1e66ab9d035dab0e9e34fe60cb21c5696ecdf33e7af0617a0b5025",
    "asr/m010.json": "af83f61eedbce36ac306aba7049f2f0896c43c349fc66786bac0e4801eefbe58",
    "asr/m011.json": "04388b67fd0758cd6a9d0507181352bba3826ed55ebbff38d4a2ef7d2806d318",
    "asr/m012.json": "8dc766f04e8e1c682214f71ab1e202e39d35aab854c9bfa497b198bd66e325e2",
    "asr/m013.json": "3bbb7054efb368adf07cc429a47d5a31e2e1c23b551a41aa0f131b99160aed4d",
    "asr/m014.json": "0ecb106c61571f0c9e7d04ffb479fdb2d10d4a986e16c7905d7ddacb448e6cc8",
    "asr/m015.json": "6c20781d283640456198fb934352cd5ede30c5089da3a8f7756a07b218adb8d9",
    "asr/m016.json": "6a99ab648fa1ca258eff87b1a603fbe3a84c1690b3aa30d9e6759657cb1b2f5f",
    "asr/m017.json": "e90deaad8b66cbf1de2ea40cd82d4b66217003088c604b4b25d0bf06134a9e2c",
    "asr/m018.json": "19630e902fa7401026cc92ddf4cdb20b4803381d215bb09fcc2db16321a7021f",
    "asr/m019.json": "40068f47804df827b95e9918070b9ecdb1ebc6297cfc299ff714d16650ebd60c"
}


def complete(root):
    require(all(sha(canonical(root/name)) == pin for name,pin in FILES.items())
            and not (root/'audit.json').exists()
            and not (root/'audit.json').is_symlink(), 'Check interrupted output')


def run(a):
    with a.resource('asr'):
        token = a.owned('asr')[1]['token']
        m.ownership(a, token)
        b = a.inputs()
        files = m.paths(b)
        qa, dest, _, root, manifest = files
        complete(root)
        pins = m.inputs(a,b,PIN,files)
        job = b[2]
        data, size = m.decode(dest/'captioned.mp4', job['samples48'])
        require(pins['audio'] == dict(samples48=job['samples48'], decodedSamples48=size,
                                       mono24=m.digest(data)), 'Changed decode')
        records, stats = m.measure(job, b[4], data)
        script, cfg = m.mix103.blind(root, range(1,len(records)+1))
        require(read(manifest) == cfg and read(root/'input.json') == script, 'Blind request changed')
        mon = dict(aac=pins['aac'], file=pins['files']['captioned.mp4'], decoded=PIN,
                   pcm=m.wav(canonical(qa/'listen-24k.wav'),data,False), pcmBytes=m.digest(data),
                   source=pins['driver'], decodedSamples48=size, samples48=job['samples48'], rate=m.blind.RATE)
        for item in records:
            segment = data[item['startSample']*2:item['endSample']*2]
            item['audio'] = m.wav(root/'chunks'/(item['scene']+'-scene.wav'),segment,False)
        meta = dict(pins,manifest=sha(manifest),script=sha(root/'input.json'),monitor=mon,
                    chunks={r['scene']:r['audio'] for r in records})
        require(meta == read(root/'job.json') and mon == read(qa/'listening-source.json'),
                'Changed manifest, scenes or audio')
        out = m.report(root,job,meta,mon,records,stats)
        require(out['files']==FILES, 'Changed recognition evidence')
        m.ownership(a,token)
        complete(root)
        m.save(canonical(root/'audit.json'),out)
        require(m.run(a,PIN,start=False)==out,'Readback failed')
        print('Audit',sha(root/'audit.json'))
