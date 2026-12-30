"""Serial local completion of the two reviewed previews. Does not install a board or publish."""
import sys
import time
from revision_assembly import Assembly, approved, guard, voice, P, Q, W, R, read, require, sha
from wind116_clock import Wind
import revised_encode as encoder
import revised_finish as finish
import revised_mixed as mixed

PINS={
    115:('7b96f46c927cd70016470683fdc1f06d5fb8b50b984cba640ee5302003cff350','0e74c4111145f06cb233a1c20f3e8963b929ebde5744232d4e56677019a7fcee','4eda7fdc03d01522b2a684f4a5ab76b0a29658fc2c29f2ec57f58854a48fe49c'),
    116:('27853f26e4a8f3f52f53f380ef7fe6b7d5f9439f1d5a98f68a8eca4191476b40','ddfebdb7086b54bec657a59d2e0b6a16cfd7d26595f0c462a299a4230b9b9bd4','df8a0bfbb5a14c771815d712a452d435b30470eac4d6e4bcc88f76c1ed9a19b9')}
PAIR115='0a8eb9fda603695830215207e56214cf2f9c9c5bc2055a43e01b5c662f5f77a9'


def available(n,stage):
    g=guard()
    for i in range(1800):
        voice.scope(n)
        require(not (W/'remaining98.stop').exists(),'Stop requested')
        if not g.LEASE.exists() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists():
            if not g.busy_reason() and approved.headroom()[0]>=(9216 if stage=='asr' else 8192):
                voice.base.field.idle(g)
                return
        if i%12==0:
            print('Resource pending',n,stage,flush=True)
        time.sleep(8)
    raise TimeoutError('Resources in use')


def render(n):
    a=Assembly(115) if n==115 else Wind()
    edition,review,copy=PINS[n]
    q=Q/str(n)/('edition-'+edition[:20])
    require(a.inputs()[0]==edition==sha(q/'inputs.json') and
            sha(P/f'trials/{n}-preview-review-v1.json')==review and
            sha(P/f'trials/{n}-copy-v1.json')==copy,'Different edition')
    encoded=q/'encoded.json'
    if not encoded.exists():
        require(n==116 and not (q/'encode-start.json').exists(),'Check the previous encode')
        available(n,'encode')
        encoder.make(a,review)
    pair=sha(encoded)
    require(n!=115 or pair==PAIR115,'Different Noita pair')
    print('Pair',n,pair,flush=True)
    decoded=q/'decoded.json'
    if not decoded.exists():
        require(not (q/'decode-start.json').exists(),'Check the previous decode')
        available(n,'decode')
        finish.run(a,review,pair,copy)
    else:
        finish.checked(a,review,pair,copy,decoded_sha=sha(decoded))
    audit=q/'mix-readback/audit.json'
    if not audit.exists():
        require(not (q/'mix-readback').exists(),'Check incomplete readback')
        available(n,'asr')
        data=mixed.run(a,sha(decoded),start=True)
    else:
        data=mixed.run(a,sha(decoded),start=False)
    print('Listening evidence',n,sha(decoded),sha(audit),data['listenAgain'],flush=True)


if __name__=='__main__':
    require(sys.argv[1:] in (['115'],['116'],['115','116']),'Explicit local edition order required')
    for entry in sys.argv[1:]:
        render(int(entry))
