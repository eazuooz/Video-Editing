"""Validate the expanded source map and prepare isolated narration manifests."""
import argparse
import re
from config import BASE, EPISODES, HERE, ROOT, load, paths, save, sha

def sentences(text):
    return re.split(r'(?<=[.!?])\s+', text.strip())

def prepare(episode):
    source, work, output = paths(episode)
    narration = load(source / 'narration.json')
    plan = load(source / 'teaching-plan.json')
    mapping = load(source / 'source-order-review.json')
    assert mapping and len(narration['scenes']) >= 6
    ids = [s['id'] for s in narration['scenes']]
    assert len(set(ids)) == len(ids)
    assert isinstance(plan['scenes'], dict) and set(ids) == set(plan['scenes'])
    for row in narration['scenes']:
        ko, en = sentences(' '.join(row['lines'])), sentences(row['en'])
        assert len(ko) == len(en), (episode, row['id'], len(ko), len(en))
        screen = plan['scenes'][row['id']]
        assert screen.get('visualIntent') and screen.get('diagramConcept'), row['id']
        for ref in screen.get('sourceWindowRefs', []):
            assert ref.get('source') and ref['end'] > ref['start'], (row['id'], ref)
    old = load(BASE / 'local' / episode / 'tts-manifest.json')
    old['slug'] = f'design-specifics-{episode[2:]}-teaching-v2'
    old['revision'] = 'teaching-v2'
    old['paths']['script'] = (source / 'narration.json').relative_to(ROOT).as_posix()
    old['tts']['outputDir'] = (work / 'voice').as_posix()
    old['tts']['filenameStem'] = episode.lower() + '-teaching-v2'
    work.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    save(work / 'tts-manifest.json', old)
    report = {'episode': episode, 'stage': 'expanded-script-structure-validated',
              'narrationSha256': sha(source / 'narration.json'),
              'teachingPlanSha256': sha(source / 'teaching-plan.json'),
              'sourceMapSha256': sha(source / 'source-order-review.json'),
              'sceneCount': len(ids),
              'koreanCharacters': sum(len(' '.join(s['lines'])) for s in narration['scenes']),
              'humanReviewed': False, 'voiceGenerated': False}
    save(work / 'preflight.json', report)
    print(episode, report['sceneCount'], report['koreanCharacters'], 'validated', flush=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('episodes', nargs='+', choices=EPISODES)
    args = parser.parse_args()
    for ep in args.episodes:
        prepare(ep)
