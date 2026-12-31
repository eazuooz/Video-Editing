"""Re-cut five D lessons, keeping their original 60 fps clock, dialogue and subtitles."""
import json
from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import repair as timeline
from visual import PLAN, CHANGES

ROOT = Path("D:/YamyamProduction/sakurai-revision49")
WORK = ROOT / "design-qa"
CATALOGUE = Path("D:/YamyamProduction/sakurai-audit-20261230/core.json")
CODES = ("D03", "D04", "D09", "D15", "D18")
ROWS = {item["code"]: item for item in json.loads(CATALOGUE.read_text(encoding="utf-8-sig"))}


def stage(code):
    record = ROWS[code]
    folder = WORK / code
    folder.mkdir(parents=True, exist_ok=True)
    for name, digest in record["hashes"].items():
        file = folder / name
        if not file.exists():
            shutil.copyfile(Path(record["file"]).parent / name, file)
        assert timeline.sha(file) == digest, file
    print(code, "source verified", flush=True)



def build(code):
    folder = WORK / code
    dst = ROOT / code
    dst.mkdir(parents=True, exist_ok=True)
    rec = ROWS[code]
    ep = "DS" + code[1:]
    cuts = PLAN[code]
    asm = timeline.V3 / ep / 'update.ass'
    if not asm.exists():
        asm = timeline.OLD / ep / 'captions/captions.ko.ass'
    assert asm.is_file()
    for ext in ('ko.srt', 'en.srt'):
        shutil.copyfile(folder / f'{ep}.{ext}', dst / f'{code}.{ext}')

    src = {tag: folder / f'{ep}.{tag}.mp4' for tag in timeline.TAGS}
    spans = {}
    for tag, master in src.items():
        count, keys = timeline.r.packet(master)
        assert count == rec["frames"]
        # Patch from the preceding IDR through the next one.
        spans[tag] = timeline.windows(keys, [(cuts[0][0], cuts[-1][1], None)])
    timeline.encode(ep, src['clean'], folder, spans, cuts, asm)

    info = {'episode': code, 'source': rec['hashes'], 'frames': count,
            'rendered': spans, 'edits': timeline.regions(cuts), 'hashes': {}}
    for tag in ('captioned', 'clean'):
        target = dst / f'{code}.{tag}.mp4'
        timeline.mux(src[tag], tag, folder, target, count, spans[tag], src[tag])
        assert timeline.audio_hash(target) == timeline.audio_hash(src[tag])
        for start, end in spans[tag]:
            timeline.r.ff('-xerror', '-threads', '2', '-ss', max(0,start/60-.5),
                           '-i', target, '-an', '-t', (end-start)/60+1, '-f', 'null', '-')
        info['hashes'][target.name] = timeline.sha(target)
        print('validated', code, tag, count, 'frames, audio bit-identical', flush=True)
    info['samples'] = timeline.check_pictures(ep, dst/f'{code}.captioned.mp4', folder, cuts, count)
    for lang in ('ko', 'en'):
        path = dst/f'{code}.{lang}.srt'
        info['hashes'][path.name] = timeline.sha(path)
        assert info['hashes'][path.name] == rec['hashes'][f'{ep}.{lang}.srt']
    timeline.r.save(dst/'design-verification.json', info)
    timeline.r.save(dst/'changes.json', [{'at': at, 'change': change} for at, change in CHANGES[code]])


if __name__ == "__main__":
    for code in sys.argv[1:] or CODES:
        assert code in CODES
        stage(code)
        build(code)
