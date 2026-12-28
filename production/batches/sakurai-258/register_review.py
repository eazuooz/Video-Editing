"""Add a reviewed take to the local board after checking its evidence. No upload."""
import argparse
from inventory import HERE, LOCAL, load, save
from inspect_design import sha


def register(code, receipt_sha):
    path = HERE/'state.json'
    state = load(path)
    active = state['activeVoice']
    assert active['code'] == code == state['next']
    queue = load(HERE/'queue.json')
    idx = len(state['delivered'])
    assert list(state['delivered']) == [row['id'] for row in queue[:idx]]
    row = queue[idx]
    assert row['id']==code
    source = HERE/state['draftRoot'][row['category']]/code
    script = load(source/'narration.json')
    episode = script['episode']
    take = (HERE/active['folder']).resolve()
    assert take.is_relative_to(LOCAL)
    folder = take/'output'/episode
    receipt = folder/'receipt.json'
    data = load(receipt)
    audit = load(take/'qa/delivery-audit.json')
    assert receipt_sha == sha(receipt) == audit['receipt']
    assert data['episode']==episode==audit['id']
    assert sha(source/'plates.py') == data['plates']
    assert sha(take/'clock/clock.json') == data['clock']
    assert audit['decodedBoth'] and audit['identicalAudio'] and audit['hashesVerified']==4
    assert audit['frames']==data['frames'] and audit['cues']==data['captionPairs']
    assert all(sha(folder/name)==digest for name,digest in data['hashes'].items())
    assert (source/'wiki.md').is_file() and (take/'qa/captioned.jpg').is_file()
    url = 'http://127.0.0.1:9357/work/'+code+'/captioned.mp4'
    assert url in (source/'review.md').read_text(encoding='utf-8-sig')
    record = dict(folder=active['folder'],episode=episode,receipt=receipt_sha,frames=data['frames'],
                  cuePairs=data['captionPairs'],review=url)
    save(source/'delivery.json',dict(record, files=data['hashes'], audit=audit,
          status='local-editorial-sample-checked', userReviewed=False, published=False))
    state['delivered'][code] = record
    state['prepared'].pop(code,None)
    state['activeVoice'] = state.pop('aheadVoice',{})
    state['next'] = queue[idx+1]['id'] if idx+1<len(queue) else None
    if state['activeVoice'] and state['activeVoice']['code']!=state['next']:
        raise ValueError('Review queue and selected successor do not match')
    save(path,state)
    print(code,url,'next',state['next'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('code')
    parser.add_argument('receipt_sha',help='SHA-256 of the receipt reviewed with the media')
    args=parser.parse_args()
    register(args.code,args.receipt_sha)
