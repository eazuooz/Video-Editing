"""The shared caption aligner with one addition: the recogniser writes numbers as digits ("2026", "22살", "20%"), the script writes them as spoken.
Digits are spelled out the way they are read before the comparison, so a scene with many numbers is still compared letter by letter (the 93 % limit stays)."""
from pathlib import Path
import sys
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'qwen3-tts')); sys.path.insert(0, str(Path(__file__).resolve().parent)); import align_project_subtitles as A; from spoken_numbers import spell
base = A.normalized; A.normalized = lambda t: base(spell(t))
if __name__ == '__main__': A.main()
