"""Current expanded narration ASR and bilingual subtitles, outside old delivery."""
import argparse
import sys
import soundfile as sf
from config import BASE, ROOT, load, paths, save, sha
from prepare import sentences
from timing_integrity import validate_voice_timing

sys.path.insert(0, str(ROOT / 'production/batches/animation-18-20261031/contrast-v5/review-notes-20261110'))
sys.path.insert(0, str(ROOT / 'projects/animation-breaking-down-attack-animations/production/grid-v1'))
from read_observations import initialize
import caption_pipeline

def main(episode, validate_only=False):
    source, local, _ = paths(episode)
    narration = load(source / 'narration.json')
    manifest = load(local / 'tts-manifest.json')
    spellings = narration.get('captionDisplay', {})
    def text(row):
        value = ' '.join(row['lines'])
        for spoken, written in spellings.items():
            value = value.replace(spoken, written)
        return value
    def units(row):
        return [{'ko': ko, 'en': en, 'twoLineReason': 'Keep the cause and its immediate consequence readable.'}
                for ko, en in zip(sentences(text(row)), sentences(row['en']), strict=True)]
    if validate_only:
        from pathlib import Path
        font_path = Path('C:/Windows/Fonts/NotoSansKR-VF.ttf')
        if not font_path.exists():
            font_path = Path('C:/Windows/Fonts/malgun.ttf')
        font = caption_pipeline.measured_font(font_path, 500)
        failures = []
        for row in narration['scenes']:
            for pair in units(row):
                for language in ('ko', 'en'):
                    if caption_pipeline.wrap(pair[language], font) is None:
                        failures.append((episode, row['id'], language, pair[language]))
        for failure in failures:
            print('Caption overflow:', failure, flush=True)
        assert not failures, f'{len(failures)} caption units overflow'
        print(episode, 'caption widths validated', flush=True)
        return
    voice = local / 'voice'
    timing = load(voice / (manifest['tts']['filenameStem'] + '.timing.json'))
    integrity = validate_voice_timing(timing, narration,
        voice / (manifest['tts']['filenameStem'] + '.wav'), voice / 'chunks')
    starts = {sid: value['start'] for sid, value in integrity['scenes'].items()}
    recognize = None
    paragraphs = []
    for row in narration['scenes']:
        name = row['id']
        audio = voice / 'chunks' / f'{name}-scene.wav'
        digest = sha(audio)
        proof_path = local / 'asr' / f'{name}.json'
        proof = load(proof_path) if proof_path.exists() else {}
        if proof.get('audio_sha256') != digest:
            if recognize is None:
                recognize = initialize()
            result = recognize(str(audio), generate_kwargs={'language': 'korean', 'task': 'transcribe'},
                               return_timestamps='word', batch_size=1)
            assert result.get('chunks')
            proof = {'audio_sha256': digest, 'words': result['chunks'], 'text': result['text'].strip(), 'humanListened': False}
            save(proof_path, proof)
        print(name, proof['text'], flush=True)
        paragraphs.append({'id': episode + '-v2-' + name, 'scene': name, 'start': 2 + starts[name],
            'duration': sf.info(str(audio)).duration, 'ko': text(row), 'en': row['en'],
            'audioFile': str(audio), 'asrFile': str(proof_path), 'captionUnits': units(row),
            'aliases': {written: spoken for spoken, written in spellings.items()}})
    output = (local / 'captions').resolve()
    def safe_output(value):
        from pathlib import Path
        value = Path(value).resolve()
        assert value.is_relative_to(output), value
        return value
    caption_pipeline.routed_write_path = safe_output
    caption_pipeline.build({'fps': 60, 'paragraphs': paragraphs,
        'bodyEndFrame': 120 + round(timing['duration_seconds'] * 60)}, output)
    save(local / 'caption-input.json', {'fps': 60, 'paragraphs': paragraphs,
        'narrationSha256': sha(source / 'narration.json'),
        'timingSha256': sha(voice / (manifest['tts']['filenameStem'] + '.timing.json')),
        'voiceSha256': integrity['voiceSha256'], 'timingIntegrity': integrity})
    print(episode, 'ASR-aligned subtitles created', flush=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('episode')
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()
    main(args.episode, args.validate_only)
