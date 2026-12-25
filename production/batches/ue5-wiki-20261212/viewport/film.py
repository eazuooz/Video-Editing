"""Film the UE 5.8 level viewport for the lessons of chapters 1-5: camera, actors, gizmos, view modes.

Run through scripts/Invoke-ProductionJob.ps1 from the repository root.

  film.py build                   copy the room project and compile Stage.cpp (again after a change)
  film.py look  1.2 [take ...]    every 15th frame only, as a contact sheet (fast check, no clip)
  film.py shoot 1.2 [take ...]    all frames at 60 Hz -> work/ue-native-v1/clips/<take>.mp4 + .json

takes_1_2.py has TAKES = {'1.2-zoom': function(Take)}. Commands are listed in Stage.cpp (Run).
The state of every frame (camera, values) is kept in the .json, so that a lesson can show the real numbers.
"""
import contextlib
import hashlib
import importlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
MEDIA = Path('D:/YamyamProduction/ue5-wiki')
SOURCE = MEDIA / 'engine-projects/YamUE5Wiki1220/Yam'
PROJECT = MEDIA / 'engine-projects/YamStage'
CLIPS = MEDIA / 'v1/work/ue-native-v1/clips'
WORK = MEDIA / 'v1/work/viewport'
ENGINE = Path('C:/Program Files/Epic Games/UE_5.8/Engine')
LEASE = REPO / 'shared/output/GPU_HANDOFF.json'
QUIET = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
SETTINGS = '''[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Engine/Maps/Entry
GameDefaultMap=/Engine/Maps/Entry

[/Script/Engine.RendererSettings]
r.DefaultFeature.AutoExposure=False
r.AntiAliasingMethod=4
r.GenerateMeshDistanceFields=True
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.Shadow.Virtual.Enable=1
r.Shadow.Virtual.Cache=0
r.DefaultFeature.MotionBlur=False
r.RayTracing=False

[/Script/Engine.Engine]
NearClipPlane=2.0
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    if not (PROJECT / 'Content/StarterContent').is_dir():
        print('copying the room project', flush=True)
        shutil.copytree(SOURCE / 'Content', PROJECT / 'Content', dirs_exist_ok=True)
        shutil.copytree(SOURCE / 'Config', PROJECT / 'Config', dirs_exist_ok=True)
    (PROJECT / 'Source/Yam').mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE / 'Yam.uproject', PROJECT / 'Yam.uproject')
    shutil.copyfile(SOURCE / 'Source/YamEditor.Target.cs', PROJECT / 'Source/YamEditor.Target.cs')
    shutil.copyfile(SOURCE / 'Source/Yam/Yam.Build.cs', PROJECT / 'Source/Yam/Yam.Build.cs')
    shutil.copyfile(HERE / 'Stage.cpp', PROJECT / 'Source/Yam/Yam.cpp')
    (PROJECT / 'Config/DefaultEngine.ini').write_text(SETTINGS, 'utf8')
    log = PROJECT / 'compile.log'
    args = [ENGINE / 'Binaries/ThirdParty/DotNet/10.0/win-x64/dotnet.exe', ENGINE / 'Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.dll',
            'YamEditor', 'Win64', 'Development', f'-Project={PROJECT / "Yam.uproject"}', '-WaitMutex', '-MaxParallelActions=4',
            '-NoHotReloadFromIDE', '-NoUBA', '-NoXGE', f'-Log={PROJECT / "ubt.log"}']
    with log.open('wb') as out:
        code = subprocess.call([str(a) for a in args], cwd=ENGINE / 'Source', stdout=out, stderr=subprocess.STDOUT, creationflags=QUIET)
    text = log.read_text('utf8', errors='replace')
    if code:
        print('\n'.join([x[-260:] for x in text.splitlines() if 'error' in x.lower()][:24]) or text[-1500:])
        sys.exit(code)
    (PROJECT / 'build.json').write_text(json.dumps(dict(source=sha(HERE / 'Stage.cpp'), dll=sha(PROJECT / 'Binaries/Win64/UnrealEditor-Yam.dll'))), 'utf8')
    print('compiled', PROJECT)


# --- describing a take -------------------------------------------------------------------------

def smooth(q):
    q = min(1., max(0., q))
    return q * q * (3 - 2 * q)


def mix(a, b, q):
    if isinstance(a, (tuple, list)):
        return tuple(mix(x, y, q) for x, y in zip(a, b))
    return a + (b - a) * q


def aim(eye, target):
    d = [b - a for a, b in zip(eye, target)]
    return math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0])), 0.


def words(*parts):
    return ' '.join(' '.join(f'{x:.4f}' for x in p) if isinstance(p, (tuple, list)) else f'{p:.4f}' if isinstance(p, float) else str(p) for p in parts)


def wide(centimetres):
    """Zoom value for `ortho` that shows this many centimetres across the 1920 pixels (Unreal divides by 15 and scales by width / 500)."""
    return centimetres * 15 / 3.84


class Take:
    """Lines for Stage.cpp and the state of every frame."""

    def __init__(self):
        self.lines, self.states, self.eye, self.turn, self.fov, self.values = [], [], None, None, 90., {}
        self.gain, self.gains = 1., {}          # brightness of the saved frames, for thin wireframe lines

    def do(self, *lines):
        self.lines += lines
        return self

    def settle(self, ticks):
        return self.do(f'settle {ticks}')

    def cam(self, eye, target=None, turn=None, fov=None):
        self.eye, self.fov = tuple(map(float, eye)), float(fov or self.fov)
        self.turn = tuple(map(float, turn)) if turn else aim(eye, target)
        return self.do(words('cam', self.eye, self.turn, self.fov))

    def put(self, name, loc=None, rot=None, scale=None):
        kept = self.values.setdefault(name, {})
        for word, usual in (('loc', (0., 0., 0.)), ('rot', (0., 0., 0.)), ('scale', (1., 1., 1.))):
            kept.setdefault(word, usual)
        for word, value in (('loc', loc), ('rot', rot), ('scale', scale)):
            if value is not None:
                kept[word] = tuple(map(float, value))
                self.do(words(word, name, kept[word]))
        return self

    def give(self, path, value):
        """`set Actor.Component.Property value`, remembered as values[Actor][Property] for the lesson's value panels."""
        name, prop = path.split('.')[0], path.split('.')[-1]
        self.values.setdefault(name, {})[prop] = value
        return self.do(f'set {path} ' + (f'{value:.5f}' if isinstance(value, float) else str(value)))

    def frame(self):
        if self.gain != 1:
            self.gains[len(self.states)] = self.gain
        self.states.append(json.loads(json.dumps(dict(eye=self.eye, turn=self.turn, fov=self.fov, values=self.values))))
        return self.do('frame')

    def play(self, seconds, step=None, ease=smooth):
        """step(q, seconds since the start of this part) sets the state of one frame, q = 0..1 after easing."""
        n = round(seconds * 60)
        for i in range(n):
            if step:
                step(ease(i / max(1, n - 1)), i / 60)
            self.frame()
        return self

    def hold(self, seconds):
        return self.play(seconds)


def project(state, point):
    """Screen position (1920 x 1080) of a world point in one frame; None behind the camera."""
    pitch, yaw, roll = (math.radians(a) for a in state['turn'])
    assert abs(roll) < 1e-6
    d = [p - e for p, e in zip(point, state['eye'])]
    forward = (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))
    right = (-math.sin(yaw), math.cos(yaw), 0)
    up = (-math.sin(pitch) * math.cos(yaw), -math.sin(pitch) * math.sin(yaw), math.cos(pitch))
    z, x, y = (sum(a * b for a, b in zip(d, v)) for v in (forward, right, up))
    if z <= 1:
        return None
    f = 960 / math.tan(math.radians(state['fov']) / 2)
    return 960 + f * x / z, 540 - f * y / z


# --- running the editor -------------------------------------------------------------------------

@contextlib.contextmanager
def turn_on_gpu(label):
    """Take the shared reservation file, like gpu_handoff_guard.py: wait for others, never remove their record."""
    import psutil
    began = time.time()
    while True:
        if not LEASE.exists():
            out = subprocess.check_output(['nvidia-smi', '--query-gpu=memory.free,utilization.gpu', '--format=csv,noheader,nounits'], creationflags=QUIET)
            free, used = map(int, out.decode().splitlines()[0].split(','))
            if free >= 8192 and used < 40:
                me = psutil.Process()
                data = dict(schemaVersion=1, project='ue5-wiki-viewport-' + label, state='unreal_rendering', token=str(uuid.uuid4()), requestedAt=time.time(),
                            idleGpu=True, queueDir=None, coordinator=dict(pid=me.pid, createTime=me.create_time()))
                try:
                    with LEASE.open('x', encoding='utf8') as f:
                        json.dump(data, f)
                    break
                except FileExistsError:
                    pass
        if time.time() - began > 3 * 3600:
            sys.exit('the graphics card stayed busy for three hours')
        time.sleep(5)
    print(f'graphics card after {time.time() - began:.0f} s', flush=True)
    try:
        yield
    finally:
        if LEASE.is_file() and json.loads(LEASE.read_text('utf8'))['token'] == data['token']:
            LEASE.unlink()


def run(lines, label):
    WORK.mkdir(parents=True, exist_ok=True)
    script, log = WORK / f'{label}.txt', WORK / f'{label}.log'
    script.write_text('\n'.join(lines) + '\n', 'utf8')
    args = [ENGINE / 'Binaries/Win64/UnrealEditor.exe', PROJECT / 'Yam.uproject', f'-YamStage={script}', '-RenderOffscreen', '-Unattended', '-NoSplash',
            '-NoSound', '-NoLiveCoding', '-NoTextureStreaming', '-NoVSync', '-NoCrashDialog', '-NoP4', '-NoSourceControl', '-NoScreenMessages',
            '-UseFixedTimeStep', '-FPS=60', '-DDC=NoZenLocalFallback', f'-abslog={log}']
    if os.environ.get('UE-LocalDataCachePath'):
        args.append('-LocalDataCachePath=' + os.environ['UE-LocalDataCachePath'])
    began = time.time()
    with turn_on_gpu(label):
        code = subprocess.call([str(a) for a in args], cwd=PROJECT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=QUIET)
    text = log.read_text('utf8', errors='replace')
    if 'STAGE FINISHED' not in text:
        print('\n'.join([x[-240:] for x in text.splitlines() if 'STAGE' in x or 'Error:' in x or 'Fatal' in x][-16:]))
        sys.exit(f'editor ended with {code}, see {log}')
    print(f'editor run {time.time() - began:.0f} s', flush=True)
    return text


def takes_of(lesson, names):
    table = importlib.import_module('takes_' + lesson.replace('.', '_')).TAKES
    for name in names or table:
        take = Take()
        table[name](take)
        yield name, take


def brighten(folder, take):
    from PIL import Image
    for i, gain in take.gains.items():
        file = folder / f'{i:05d}.png'
        if file.exists():
            with Image.open(file) as im:
                out = im.convert('RGB').point(lambda v: min(255, round(v * gain)))
            out.save(file, compress_level=1)


def folder_for(name):
    folder = WORK / 'frames' / f'{name}-{uuid.uuid4().hex[:8]}'
    folder.mkdir(parents=True)
    return folder


def look(lessons, names, every=15):
    """Every 15th frame of all takes on one sheet per take; lessons like 2.1,2.2 share one editor run."""
    from PIL import Image, ImageDraw
    lines, jobs = [], []
    for name, take in (x for lesson in lessons.split(',') for x in takes_of(lesson, names)):
        folder, i = folder_for(name), -1
        lines.append(f'out {folder.as_posix()}')
        for line in take.lines:
            if line == 'frame':
                i += 1
                line = 'frame' if i % every == 0 else None
            if line:
                lines.append(line)
        jobs.append((name, folder, len(take.states)))
    problem = None
    try:
        run(lines, f"{lessons.replace(',', '+')}-look")
    except SystemExit as e:
        problem = e                                                 # show what was filmed anyway
    for name, folder, total in jobs:
        files = sorted(folder.glob('*.png'))
        if not files:
            print('nothing filmed of', name)
            continue
        cols = 5
        sheet = Image.new('RGB', (cols * 384, -(-len(files) // cols) * 216))
        for i, file in enumerate(files):
            with Image.open(file) as im:
                sheet.paste(im.convert('RGB').resize((384, 216)), (i % cols * 384, i // cols * 216))
            ImageDraw.Draw(sheet).text((i % cols * 384 + 8, i // cols * 216 + 6), str(i * every), fill='yellow', stroke_width=2, stroke_fill='black')
        out = WORK / f'look-{name}.jpg'
        sheet.save(out, quality=86)
        print(name, total, 'frames ->', out)
    if problem:
        raise problem


def shoot(lesson, names, again=False):
    sys.path.insert(0, str(HERE.parent / 'recapture'))
    from capture import encode
    lines, jobs = [], []
    for name, take in takes_of(lesson, names):
        if (CLIPS / (name + '.json')).exists() and not again:
            print('kept', name)
            continue
        folder = folder_for(name)
        lines += [f'out {folder.as_posix()}', *take.lines]
        jobs.append((name, folder, take))
    if not jobs:
        return
    text = run(lines, f'{lesson}-shoot')
    version = json.loads((ENGINE / 'Build/Build.version').read_bytes())
    for name, folder, take in jobs:
        files, count = sorted(folder.glob('*.png')), len(take.states)
        assert [f.name for f in files] == [f'{i:05d}.png' for i in range(count)], (name, len(files), count)
        brighten(folder, take)
        made = folder / (name + '.mp4')
        encoded = encode(folder, made, count, dict(os.environ))
        proof = dict(clip=name, project='YamStage', stage=sha(HERE / 'Stage.cpp'), engine=version, sourceFrames=count, nativeSize=[1920, 1080], requestedFPS=60,
                     sourceUpdatedAt60=True, audio='silent UE editor viewport demonstration', script=hashlib.sha256('\n'.join(take.lines).encode()).hexdigest(),
                     encoded=encoded, sha256=sha(made), states=take.states, manualReview='pending')
        made.replace(CLIPS / (name + '.mp4'))
        (CLIPS / (name + '.json')).write_text(json.dumps(proof), 'utf8')
        for f in files:
            f.unlink()          # only the frames written by this run
        print('clip', name, count, 'frames', flush=True)


if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    mode, rest = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith('--')]
    if mode == 'build':
        build()
    elif mode == 'look':
        look(rest[0], rest[1:])
    elif mode == 'shoot':
        shoot(rest[0], rest[1:], '--again' in sys.argv)
    else:
        sys.exit(__doc__)
