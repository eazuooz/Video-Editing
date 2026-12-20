"""Keep the WE01 command working. Shared episodes use ../../cue_clock.py --code A02."""
from pathlib import Path
from runpy import run_path

if __name__ == "__main__":
    run_path(str(Path(__file__).resolve().parents[2] / "cue_clock.py"), run_name="__main__")
