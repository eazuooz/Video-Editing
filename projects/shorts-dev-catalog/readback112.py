"""112 only. Start one blind review after both master files have decoded cleanly."""
import sys

import catalog_readback as audio
import decode112 as verify
from series import P, W, R, read, reserve, sha
from verify103_terms import require

SOURCES={
    'catalog_readback.py':'0b0ece531d36f80d3ad2fe75b0371ef65601270343af2884cad5932d98f93d3e',
    'decode112.py':'a069fc30d4ab14cfb013e7ab73b90f5545f29096860022834d38bd1cd53123f2',
    'listen103.py':'593564e717c95bc7d18300e8d414164fc79328597dfa29679ef792146dd74433',
    'continuity103.py':'d661998a5fe665bf11df75d1d083f32038271a42f632b3d0d2a996271069fec6',
    'mix103.py':'48db2cf4a26115d478a530117fb715c194f13a034d3d745d9f8383caae1197f3',
    'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
}


def sources():
    require(__debug__ and all(sha(P/name)==h for name,h in SOURCES.items()),'Readback sources changed')
    verify.metadata()


def identity(proof,key,assembly):
    require(proof['n']==112 and proof['encoded']==key and proof['assembly']==assembly
            and proof['sources']==verify.PINS and proof['verifier']==SOURCES['decode112.py']
            and proof['localReviewOnly'] is True
            and all(proof[k] is False for k in ('humanApproved','publicUseConfirmed','registered',
                                                 'decodedListening','fullPlayback'))
            and len(proof['images'])==110 and len(proof['checks'])==len(proof['audio']['takes'])==55,
            'Expected the local decoded 112 pair')


def run(key):
    sources()
    path,=verify.ROOT.glob('edition-*/decoded.json')
    require(sha(path)==key,'Use the decoded receipt digest')
    with reserve('asr'):
        sources()
        require(not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                and not any(p.name!='worker.json' for p in W.glob('*worker.json')),
                'Existing editor or catalog job')
        proof=read(path)
        assembly=sha(verify.ASSEMBLY)
        job=verify.assembly()
        identity(proof,sha(path.parent/'encoded.json'),assembly)
        e=verify.cut.Edition(verify.edit)
        require(e.timeline==job and proof['frames']==job['frames'] and path.parent==e.qa
                and proof['plan']==e.h and len(e.cues)==55, 'Different speech or edit')

        def check():
            sources()
            require(sha(path)==key and sha(verify.ASSEMBLY)==assembly
                    and sha(e.qa/'encoded.json')==proof['encoded']
                    and sha(e.qa/'preview-check.json')==proof['previewReview']
                    and all(sha(e.dest/k)==h for k,h in proof['files'].items())
                    and all(sha(e.qa/k)==h for k,h in proof['images'].items()), 'Changed files')
            e.unchanged()

        check()
        rec,_=verify.decode.inputs(e)
        require(verify.decode.check_sound(e,rec)==proof['audio'], 'Changed audio on either cut')
        out=audio.run(e,proof,check)
        print('Decoded mix',len(out['records']),'listen again',out['listenAgain'])


if __name__=='__main__':
    if len(sys.argv)==1:
        sources()
        print('112 decoded receipts',len(list(verify.ROOT.glob('edition-*/decoded.json'))))
    elif len(sys.argv)==3 and sys.argv[1]=='--mix':
        run(sys.argv[2])
    else:
        raise SystemExit('Use --mix with the decoded.json SHA-256 or omit arguments')
