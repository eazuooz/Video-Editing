"""Native, single-clip UE 5.8 lecture capture. No rendering without --render."""
import argparse
import contextlib
import json
import re
import ctypes
import secrets
import shutil
import struct
import subprocess
import time
import uuid
from pathlib import Path

from stage import (BASE, EDITOR, MEDIA, ORIGINAL, REPO, digest, inside, job_env,
                   locked, plan, require)

# Physics shots end on the recorded game event. Check the event as well as a
# duration window, never pad the sequence with repeated frames.
CLIPS = {
    "c61": ("copper", "6.1-24", 360, 360, ["This is Sample Message!", "WIKI c61 f=359"]),
    "c62": ("copper", "6.2-47", 420, 420, ["WIKI c62 f=30", "WIKI c62 f=419"]),
    "c63": ("copper", "6.3-21", 360, 360, ["widget=Hello Widget!", "WIKI c63 f=359"]),
    "c64": ("copper", "6.4-21", 480, 480, ["-> Count:1", "-> Count:2", "-> Count:3"]),
    "jump": ("meadow", "7.1-07", 220, 220, ["FILM jump frame 0", "FILM jump frame 210"]),
    "gravity": ("meadow", "7.2-18", 216, 252, ["FILM gravity frame 0", "FILM gravity frame 210"]),
    "hit-overlap": ("contact", "7.3-17", 406, 406, ["CONTACT HIT", "CONTACT BEGIN", "CONTACT END"]),
    "game-over": ("meadow", "7.4-38", 230, 270, ["MEADOW end -1 item 0"]),
    "collect": ("meadow", "7.4-48", 320, 372, ["MEADOW Overlap", "MEADOW end 1 item 4"]),
}
OUTPUT = inside(BASE / "clips")
CREATE = subprocess.CREATE_NO_WINDOW


def commit_free():
    # Windows page-file free space is not the amount of uncommitted memory.
    class Performance(ctypes.Structure):
        _fields_ = ([("cb", ctypes.c_ulong)]
                    + [(s, ctypes.c_size_t) for s in (
                        "CommitTotal", "CommitLimit", "CommitPeak", "PhysicalTotal",
                        "PhysicalAvailable", "SystemCache", "KernelTotal", "KernelPaged",
                        "KernelNonpaged", "PageSize")]
                    + [(s, ctypes.c_ulong) for s in ("HandleCount", "ProcessCount", "ThreadCount")])
    metrics = Performance()
    metrics.cb = ctypes.sizeof(metrics)
    require(ctypes.windll.psapi.GetPerformanceInfo(ctypes.byref(metrics), metrics.cb),
            "Could not check Windows memory")
    return (metrics.CommitLimit - metrics.CommitTotal) * metrics.PageSize


def arguments(project, descriptor, clip, take_id, log, env):
    if clip.startswith("c6"):
        level = "/Engine/Maps/Templates/Template_Default?game=/Script/CopperLab.CopperMode"
    else:
        level = ("/Game/ThirdPerson/Lvl_ThirdPerson" if clip == "jump" else "/Engine/Maps/Entry")
        level += "?game=/Script/Meadow.MeadowMode"
    args = [EDITOR, project / descriptor, level, "-game", "-RenderOffscreen",
            "-Unattended", "-NoSplash", "-NoSound", "-NoLiveCoding", "-NoLoadingScreen",
            "-NoTextureStreaming", "-ForceRes", "-Res=1920x1080w", "-ResX=1920",
            "-ResY=1080", "-windowed", "-UseFixedTimeStep", "-FPS=60", "-NoVSync",
            "-NoCrashDialog", "-NoP4", "-NoSourceControl", "-MaxCoreCount=4",
            "-DDC=NoZenLocalFallback", "-LocalDataCachePath=" + env["UE-LocalDataCachePath"],
            "-YYClip=" + clip, f"-YYTake={take_id}", "-abslog=" + str(log)]
    if clip != "c61":
        args.append("-NoScreenMessages")
    return [str(a) for a in args]


@contextlib.contextmanager
def gpu_lease(clip, desktop_checked=False):
    # Use the same exclusive file and owner identity as gpu_handoff_guard.py,
    # but never launch its training-queue handoff or identify this job as TTS.
    import psutil
    lease = REPO / "shared/output/GPU_HANDOFF.json"
    require(not lease.exists(), "GPU reserved by another job. Retry at a completed-job boundary.")
    for proc in psutil.process_iter(["name"]):
        name = (proc.info["name"] or "").lower()
        require(not name.startswith(("unrealeditor", "shadercompileworker")),
                "Another Unreal worker is active. No capture started.")
    # Only off-screen UE graphics after checking Windows GPU engine counters.
    # The shared TTS/training guard and its separate limits never change.
    min_mem, max_pct = (9216, 23) if desktop_checked else (8192, 15)
    if desktop_checked:
        for p in psutil.process_iter(["pid","name","cmdline"]):
            name = (p.info["name"] or "").lower()
            if name in ("python.exe", "pythonw.exe", "ffmpeg.exe", "unity.exe", "blender.exe", "ollama.exe"):
                cmd = " ".join(p.info["cmdline"] or []).lower()
                require("cuda" not in cmd and "nvenc" not in cmd and "torchrun" not in cmd
                        and name not in ("unity.exe","blender.exe","ollama.exe"), "A GPU worker is active")
    for i in range(31):
        require(not lease.exists(), "GPU now reserved by another job")
        metric = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.free,utilization.gpu",
                                          "--format=csv,noheader,nounits"], text=True, creationflags=CREATE)
        free, util = map(int, metric.splitlines()[0].split(","))
        if free >= min_mem and util < max_pct:
            break
        if i < 30:
            time.sleep(2)
    for proc in psutil.process_iter(["name"]):
        require(not (proc.info["name"] or "").lower().startswith(("unrealeditor", "shadercompileworker")),
                "Another Unreal worker became active")
    require(free >= min_mem and util < max_pct, f"GPU busy ({free} MiB free, {util}% used). No capture started.")
    remaining = commit_free()
    require(remaining >= 6 * 2**30, "Insufficient Windows commit headroom.")
    pid = psutil.Process()
    data = dict(schemaVersion=1, project="ue5-wiki-native-" + clip, state="unreal_rendering",
                token=str(uuid.uuid4()), requestedAt=time.time(), idleGpu=True, queueDir=None,
                coordinator=dict(pid=pid.pid, createTime=pid.create_time()),
                gpuBeforeRender=dict(freeMiB=free, utilization=util, commitFreeBytes=remaining, desktopChecked=desktop_checked))
    lease.parent.mkdir(parents=True, exist_ok=True)
    with lease.open("x", encoding="utf-8") as f:
        json.dump(data, f)
    try:
        yield data
    finally:
        if lease.is_file() and json.loads(lease.read_text(encoding="utf-8"))["token"] == data["token"]:
            lease.unlink()


def verify_motion(clip, raw):
    """Read actual engine coordinates/events, not just the PNG sequence length."""
    if clip.startswith("c6"):
        rows = [s for s in raw.splitlines() if f"WIKI {clip} f=" in s]
        require(rows and all("dt=0.016667" in s for s in rows), "Expected 60 Hz updates")
        def samples(pattern):
            return [float(re.search(pattern, s)[1]) for s in rows]
        if clip == "c61":
            x = samples(r"sphere=X=([-\d.]+)")
            require(abs(x[0]-500)<1 and abs(x[-1]-1033.333)<1, "Check 100 cm/s path")
        if clip == "c62":
            roll = samples(r" R=([-\d.]+)")
            yaw = samples(r"turn=P=[-\d.]+ Y=([-\d.]+)")
            require(max(map(abs, roll)) > 90 and max(map(abs, yaw)) < 1, "Check local X rotation")
        if clip in ("c62", "c63"):
            y = samples(r"camera=X=[-\d.]+ Y=([-\d.]+)")
            require(min(y) < -100 and max(y) > 100, "Check camera motion")
        if clip == "c64":
            require(re.findall(r"COPPER overlap .*? -> Count:(\d+)", raw) == ["1", "2", "3"],
                    "Trigger count or order changed")
    elif clip == "jump":
        z = [float(value) for value in re.findall(r"FILM jump frame \d+ loc .*? Z=([-\d.]+)", raw)]
        require(len(z) >= 8 and max(z[2:4]) > z[0]+50 and max(z[5:7]) > z[4]+50
                and z[-1] < z[5], "Check both jumps")
    elif clip == "gravity":
        data = re.findall(r"FILM gravity X=[-\d.]+ Y=[-\d.]+ Z=([-\d.]+) ([\d.]+)", raw)
        require(len(data) >= 7 and float(data[0][0])-float(data[-1][0])>100
                and float(data[0][1])-float(data[-1][1])>60, "Check fall and approach")
    elif clip == "hit-overlap":
        require("hidden=1 collision=0" in raw and "hidden=0 collision=1" in raw, "Contact mismatch")
    elif clip == "collect":
        require(re.findall(r"MEADOW Overlap \S+ item (\d+)", raw) == ["1", "2", "3", "4"],
                "Verify collectible events")


def verify_render(folder, clip, log):
    _, _, low, high, cues = CLIPS[clip]
    names = sorted(folder.glob("*.png"))
    require(low <= len(names) <= high, f"{len(names)} frames outside {low}..{high} for {clip}")
    for n, path in enumerate(names):
        require(path == folder / f"{n:05d}.png" and path.resolve() == path,
                f"Unexpected file or gap at {path}")
        with path.open("rb") as f:
            header = f.read(24)
        require(header[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", header[16:]) == (1920, 1080),
                f"Source frame is not native FHD: {path}")
    raw = log.read_text(encoding="utf-8-sig", errors="replace")
    pos = -1
    for event in cues:
        pos = raw.find(event, pos + 1)
        require(pos != -1, f"Missing engine event {event}. Check {log}")
    verify_motion(clip, raw)
    return names


def run(args, env):
    return subprocess.check_output(args, env=env, creationflags=CREATE)


def encode(folder, out, count, env):
    # The conversion specifies only color range/matrix, never size or cadence.
    run(["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-n", "-framerate", "60",
         "-start_number", "0", "-i", folder / "%05d.png", "-an", "-frames:v", str(count),
         "-vf", "scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p",
         "-c:v", "libx264", "-threads", "3", "-preset", "fast", "-crf", "15",
         "-profile:v", "high", "-level:v", "4.2", "-color_primaries", "bt709",
         "-colorspace", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], env)
    probe = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                           "-show_entries", "stream=codec_name,width,height,nb_frames,r_frame_rate,avg_frame_rate,duration:frame=pts_time",
                           "-of", "json", out], env))
    v = probe["streams"][0]
    require((v["width"], v["height"], v["avg_frame_rate"], v["r_frame_rate"], int(v["nb_frames"]))
            == (1920, 1080, "60/1", "60/1", count), "Incorrect encoded stream")
    require(len(probe["frames"]) == count and all(abs(float(f["pts_time"]) - i / 60) < .00001
            for i, f in enumerate(probe["frames"])), "Bad frame timing")
    decoded = run(["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-threads", "3",
                   "-i", out, "-an", "-f", "framemd5", "-"], env).decode("ascii")
    ids = [line.split(",")[-1].strip() for line in decoded.splitlines() if line and not line.startswith("#")]
    require(len(ids) == count and len(set(ids)) >= 30, "Short or static capture")
    return dict(stream=v, decodedFrames=len(ids), distinctFrames=len(set(ids)), fullPtsVerified=True)


def capture(clip, parent, env, keep_frames, desktop_checked=False):
    worker, stem, _, _, events = CLIPS[clip]
    project, meta, _ = plan(worker, parent)
    built = inside(project / "build.json")
    require(built.exists(), f"First run stage.py build {worker}")
    proof = json.loads(built.read_text(encoding="utf-8"))
    require(digest(inside(Path(proof["dll"]), project)) == proof["sha256"], "Binary changed")
    for rel, sha in meta["originals"].items():
        expected = meta["compiledSourceSha256"] if rel == meta["sourceMode"] else sha
        require(digest(inside(project / rel, project)) == expected, f"Worker file changed: {rel}")
    OUTPUT.mkdir(exist_ok=True)
    final = inside(OUTPUT / (stem + ".mp4"))
    receipt = inside(final.with_suffix(".json"))
    if final.exists() or receipt.exists():
        old = json.loads(receipt.read_text(encoding="utf-8"))
        require(old["sha256"] == digest(final) and old["worker"] == project.name,
                f"Preserving another version at {final}")
        print("Already verified", final, flush=True)
        return
    require(shutil.disk_usage(MEDIA).free >= 8*2**30, "D: requires 8 GiB free for a new take")
    tid = secrets.randbelow(2_000_000_000) + 1
    take = inside(project / "Takes" / str(tid), project)
    take.mkdir(parents=True, exist_ok=False)
    png = take / "png"
    png.mkdir()
    logfile = take / "engine.log"
    args = arguments(project, meta["projectFile"], clip, tid, logfile, env)
    print("Capturing", clip, take, flush=True)
    with gpu_lease(clip, desktop_checked) as lease, (take / "console.log").open("xb") as console:
        subprocess.run(args, check=True, cwd=project, env=env, stdout=console,
                       stderr=subprocess.STDOUT, creationflags=CREATE)
    names = verify_render(png, clip, logfile)
    tmp = take / (stem + ".mp4")
    result = encode(png, tmp, len(names), env)
    evidence = dict(clip=clip, worker=project.name, build=proof, engine=meta["engine"],
                    sourceFrames=len(names), nativeSize=[1920,1080], requestedFPS=60,
                    sourceUpdatedAt60=True, audio="silent UE educational demonstration",
                    engineLog=str(logfile), engineEvents=events, argv=args,
                    gpuLease=lease, sourceSha256=meta["compiledSourceSha256"],
                    encoded=result, sha256=digest(tmp), output=str(final),
                    manualReview="pending", rawFramesRetained=keep_frames)
    tmp.rename(final)  # Windows rename does not replace an existing destination.
    with receipt.open("x", encoding="utf-8") as f:
        json.dump(evidence, f, indent=2)
    require(digest(final) == evidence["sha256"], "Output changed after encode")
    if not keep_frames:
        # Only this new, random take's exact sequential PNGs. No recursive removal.
        for i, path in enumerate(names):
            require(path == take / "png" / f"{i:05d}.png" and inside(path, take) == path,
                    "Refusing cleanup outside this take")
            path.unlink()
    print("Ready for visual review", final, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", choices=list(CLIPS))
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--keep-frames", action="store_true")
    parser.add_argument("--desktop-checked", action="store_true", help="After a Windows GPU engine check shows desktop activity only")
    parser.add_argument("--sources", type=Path, default=ORIGINAL)
    options = parser.parse_args()
    key = CLIPS[options.clip][0]
    if options.render:
        settings = job_env()
        with locked():
            capture(options.clip, options.sources, settings, options.keep_frames, options.desktop_checked)
    else:
        work, info, _ = plan(key, options.sources)
        print("Audit only", options.clip, "project", work, "compiled", (work / "build.json").exists())
