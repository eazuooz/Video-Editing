"""Audit or build a copy of the original Yamyam UE 5.8 labs. No GPU capture here."""
import argparse
import contextlib
import hashlib
import json
import msvcrt
import os
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
MEDIA = Path("D:/YamyamProduction/ue5-wiki/v1")
BASE = MEDIA / "work/ue-native-v1"
# Engine project copies moved from %LOCALAPPDATA%\Temp to E on 2026-12-21 (no C-drive engine work).
ORIGINAL = Path(r"E:\YamyamProduction\ue5-wiki\engine-projects")
ENGINE = Path("C:/Program Files/Epic Games/UE_5.8/Engine")
EDITOR = ENGINE / "Binaries/Win64/UnrealEditor-Cmd.exe"
DOTNET = ENGINE / "Binaries/ThirdParty/DotNet/10.0/win-x64/dotnet.exe"
UBT = ENGINE / "Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.dll"
GUARD = REPO / "scripts/production-storage.cjs"
WORKERS = {
    "copper": ("YamUE6Videos", "CopperLab", "CopperMode.cpp",
               "87cc3567ea208df0a24043325063ae209818ccbfcb619754743fa995961b79b3"),
    "meadow": ("YamUE7Video", "Meadow", "MeadowMode.cpp",
               "ad1b982c09a4f655a10ddaa5ed2d2991cd75855713dd4ae3738117b98ae1a1bd"),
    "contact": ("YamUE7Contact", "Meadow", "MeadowMode.cpp",
                "805213a00a7445d96c84855af6448b19c625d94c0f7690d2c399f98748fcadcf"),
}


def require(test, message):
    if not test:
        raise RuntimeError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inside(path, parent=BASE):
    target = path.resolve()
    require(target.drive.upper() == "D:" and target.is_relative_to(parent.resolve())
            and target.is_relative_to(MEDIA), f"Refusing path outside worker: {path}")
    return target


def job_env():
    config = json.loads(subprocess.check_output(
        ["node", GUARD, "--job", "ue5-wiki", "v1"], creationflags=subprocess.CREATE_NO_WINDOW))
    require(Path(config["paths"]["root"]) == MEDIA, "Unexpected production storage root")
    for path in config["directories"]:
        inside(Path(path), MEDIA).mkdir(parents=True, exist_ok=True)
    inside(BASE).mkdir(parents=True, exist_ok=True)
    subprocess.run(["node", GUARD, BASE, *config["directories"]], check=True,
                   stdout=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
    return {**os.environ, **config["environment"], "DOTNET_CLI_TELEMETRY_OPTOUT": "1"}


@contextlib.contextmanager
def locked():
    # The byte-range lock is released by Windows even after an interrupted job.
    with inside(BASE / "worker.lock").open("a+b") as handle:
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            yield
        finally:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


def replace_once(source, old, new):
    require(source.count(old) == 1, f"Unexpected source markers: {old}")
    return source.replace(old, new)


def patch_source(worker, path):
    source = path.read_text(encoding="utf-8-sig")
    helper = (HERE / "SelectTake.inl").read_text(encoding="utf-8")
    source = replace_once(source, '#include "Misc/Paths.h"', '#include "Misc/Paths.h"\n' + helper)
    if worker == "copper":
        # Original BeginPlay print expires before capture. The new tick starts
        # it once at f=0 instead. Keep all original actors, widget and triggers.
        source = replace_once(source[:source.index("void ACopperMode::Capture(")],
                              '    UKismetSystemLibrary::PrintString(this,TEXT("This is Sample Message!"),true,true,FLinearColor(0.0f,0.66f,1.0f),2.f);\n', '')
        source += (HERE / "CopperTick.inl").read_text(encoding="utf-8")
    elif worker == "meadow":
        # Simulation already ticks at 60 Hz. Preserve the sequence of events
        # leading into each round, but only write the requested range.
        start = source.index("        if (N < 0 || N%2) return;")
        end = source.index("        if (N%30==0)", start)
        source = source[:start] + """        if (N < 0 || LessonClip() != Clip) return;
        FScreenshotRequest::RequestScreenshot(LessonFrame(N),false,false);
""" + source[end:]
        source = replace_once(source, "Clip,N/2,*Hero", "Clip,N,*Hero")
        source = replace_once(source, "Stage++; Frame=120; InRound=false;\n",
                              'Stage++; Frame=120; InRound=false;\n            if (LessonClip()==TEXT("gravity")) Stage=3;\n')
        source = replace_once(source, "Stage++; Frame=120; InRound=false; LocalTime=0;",
                              'Stage++; Frame=120; InRound=false; LocalTime=0;\n                if (LessonClip()==TEXT("game-over")) Stage=3;')
        # Allow several ticks for the last screenshot to finish before exit.
        source = replace_once(source, "if(Frame>18)", "if(Frame>128)")
    else:
        start = source.index("    if (N<405 && N%2==0)")
        end = source.index("    if (N>=420)", start)
        source = source[:start] + """    if (LessonClip()==TEXT("hit-overlap") && N<406)
        FScreenshotRequest::RequestScreenshot(LessonFrame(N),false,false);
""" + source[end:]
        source = replace_once(source, "N/2,Elapsed,Stage", "N,Elapsed,Stage")
    return source.encode("utf-8")


def plan(worker, parent):
    folder, name, cpp, expected = WORKERS[worker]
    src = (parent / folder).resolve()
    desc = src / (name + ".uproject")
    mode = src / "Source" / name / cpp
    for path in [desc, mode, DOTNET, UBT, EDITOR]:
        require(path.is_file(), f"Missing input: {path}")
    version = json.loads((ENGINE / "Build/Build.version").read_bytes())
    association = json.loads(desc.read_bytes())["EngineAssociation"]
    require(association == "5.8" == f"{version['MajorVersion']}.{version['MinorVersion']}",
            "Engine and descriptor must both target UE 5.8")
    require(digest(mode) == expected, f"Re-audit changed {mode} before patching")
    target = src / "Source" / (name + "Editor.Target.cs")
    require("EngineIncludeOrderVersion.Unreal5_8" in target.read_text(), "Unexpected editor target")
    patch = patch_source(worker, mode)
    deps = [desc]
    for folder in ("Content", "Config", "Source"):
        deps.extend(sorted(p for p in (src / folder).rglob("*") if p.is_file()))
    require(all(p.resolve().is_relative_to(src) for p in deps), "Linked external content")
    manifest = {
        "engine": version, "project": name, "worker": worker, "projectFile": desc.name,
        "sourceMode": mode.relative_to(src).as_posix(), "originalRoot": str(src),
        "originals": {p.relative_to(src).as_posix(): digest(p) for p in deps},
        "compiledSourceSha256": hashlib.sha256(patch).hexdigest()
    }
    key = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()[:12]
    return inside(BASE / (worker + "-" + key)), manifest, patch


def write_worker(project, manifest, patch):
    project.mkdir(exist_ok=True)
    for rel, sha in manifest["originals"].items():
        f = inside(project / rel, project)
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            if rel == manifest["sourceMode"]:
                f.write_bytes(patch)
            else:
                shutil.copyfile(Path(manifest["originalRoot"]) / rel, f)
        expected = manifest["compiledSourceSha256"] if rel == manifest["sourceMode"] else sha
        require(digest(f) == expected, f"Staged input differs, preserving local edits: {f}")
    (project / "inputs.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def build(project, manifest, env):
    name = manifest["project"]
    build_log = project / "compile.log"
    uba = inside(MEDIA / "cache/unreal-uba", MEDIA)
    uba.mkdir(exist_ok=True)
    args = [DOTNET, UBT, name + "Editor", "Win64", "Development",
            "-Project=" + str(project / manifest["projectFile"]), "-WaitMutex",
            "-MaxParallelActions=1", "-NoHotReloadFromIDE", "-NoUBA", "-NoXGE",
            "-UBARootDir=" + str(uba), "-Log=" + str(project / "ubt.log")]
    print("Building", project, flush=True)
    with build_log.open("wb") as log:
        code = subprocess.call(args, cwd=ENGINE / "Source", env=env, stdout=log,
                               stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
    binary = project / "Binaries/Win64" / f"UnrealEditor-{name}.dll"
    require(code == 0 and binary.is_file(), f"Build failed, see {build_log}")
    receipt = {"dll": str(binary), "sha256": digest(binary), "buildLog": str(build_log),
               "temp": env["TEMP"], "cache": env["UE-LocalDataCachePath"]}
    (project / "build.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print("Compiled", binary, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["audit", "prepare", "build"])
    parser.add_argument("workers", choices=list(WORKERS), nargs="+")
    parser.add_argument("--sources", type=Path, default=ORIGINAL)
    args = parser.parse_args()
    for key in args.workers:
        project, manifest, source = plan(key, args.sources)
        print(f"{key} -> {project}, {len(manifest['originals'])} inputs verified", flush=True)
        if args.action != "audit":
            env = job_env()
            with locked():
                write_worker(project, manifest, source)
                if args.action == "build":
                    build(project, manifest, env)
