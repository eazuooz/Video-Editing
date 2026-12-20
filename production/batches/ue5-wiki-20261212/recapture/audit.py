"""Read-only provenance and staging check. Does not start an editor or encode."""
import argparse
import json
import subprocess
from pathlib import Path

import capture
import stage


def inspect_original(key, original):
    cached = stage.MEDIA / "captures" / (key + ".mp4")
    stage.require(original.is_file() and cached.is_file(), f"Missing reference {key}")
    sha = stage.digest(original)
    stage.require(sha == stage.digest(cached), f"{key} differs from wiki reference")
    fields = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,avg_frame_rate,nb_frames", "-of", "json", cached],
        creationflags=subprocess.CREATE_NO_WINDOW)
    stream = json.loads(fields)["streams"][0]
    return dict(asset=key, originalSha256=sha, wikiBytesMatch=True, stream=stream)


def audit(parent, built):
    workers = {}
    report = {"workers": {}, "wikiReferences": [], "runtimeVerification": "not run by audit.py"}
    for worker in stage.WORKERS:
        root, manifest, patched_source = stage.plan(worker, parent)
        workers[worker] = (root, manifest)
        source = patched_source.decode("utf-8")
        stage.require("LessonFrame(" in source and "N%2" not in source, f"Frame subsampling: {worker}")
        if worker == "copper":
            stage.require("FRotator(0,0,10)" in source and "100.f*deltaSeconds" in source, "Check X rotation and speed")
        status = report["workers"][worker] = dict(project=root.name, inputs=len(manifest["originals"]))
        if built:
            receipt = json.loads((root / "build.json").read_text(encoding="utf-8"))
            stage.require(stage.digest(stage.inside(Path(receipt["dll"]), root)) == receipt["sha256"],
                          f"Binary changed: {worker}")
            stage.require("Result: Succeeded" in (root / "compile.log").read_text(errors="replace"),
                          f"Missing build proof: {worker}")
            for rel, sha in manifest["originals"].items():
                expected = manifest["compiledSourceSha256"] if rel == manifest["sourceMode"] else sha
                stage.require(stage.digest(stage.inside(root / rel, root)) == expected, f"Staging changed: {rel}")
            status["verifiedDllSha256"] = receipt["sha256"]
    for clip, (worker, stem, low, high, _) in capture.CLIPS.items():
        root, manifest = workers[worker]
        folder = Path(manifest["originalRoot"])
        if worker != "copper":
            folder /= "Final"
        item = inspect_original(stem, folder / (clip + ".mp4"))
        stage.require(low <= 2 * int(item["stream"]["nb_frames"]) <= high, f"Timing mismatch: {clip}")
        cmd = capture.arguments(root, manifest["projectFile"], clip, 1, root / "example.log",
                                {"UE-LocalDataCachePath": str(stage.MEDIA / "cache/unreal-ddc")})
        for option in ["-ResX=1920", "-ResY=1080", "-UseFixedTimeStep", "-FPS=60",
                       "-RenderOffscreen", "-YYClip=" + clip]:
            stage.require(option in cmd, f"Missing launch option: {option}")
        stage.require(("-NoScreenMessages" in cmd) == (clip != "c61"), "Check Print String")
        item["captureSelector"] = clip
        report["wikiReferences"].append(item)
    for stem, file in [("4.2-14", "pair/twospray.mp4"), ("5.4-56", "focus/idlewalk.mp4")]:
        item = inspect_original(stem, parent / "YamUE5Wiki1220" / file)
        item["captureSelector"] = None
        report["wikiReferences"].append(item)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=stage.ORIGINAL)
    parser.add_argument("--built", action="store_true")
    options = parser.parse_args()
    print(json.dumps(audit(options.sources, options.built), indent=2))
