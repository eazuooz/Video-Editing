"""Film the UE 5.8 level viewport for the lessons of chapters 1-5: camera, actors, gizmos, view modes.

Run through scripts/Invoke-ProductionJob.ps1 from the repository root.

  film.py build                   copy the room project and compile Stage.cpp (again after a change)
  film.py look  1.2 [take ...]    every 15th frame only, as a contact sheet (fast check, no clip)
  film.py shoot 1.2 [take ...]    all frames at 60 Hz -> work/ue-native-v1/clips/<take>.mp4 + .json
  film.py ui script.txt label     run the commands of a file; for pictures of the editor's own windows and menus ("ui" in Stage.cpp)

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
TRY = MEDIA / 'engine-projects/YamStageBuild'          # compiled here first, so that a mistake never breaks a waiting film job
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
    for home in (TRY, PROJECT):
        (home / 'Source/Yam').mkdir(parents=True, exist_ok=True)
        (home / 'Config').mkdir(exist_ok=True)
        shutil.copyfile(SOURCE / 'Yam.uproject', home / 'Yam.uproject')
        shutil.copyfile(SOURCE / 'Source/YamEditor.Target.cs', home / 'Source/YamEditor.Target.cs')
        rules = (SOURCE / 'Source/Yam/Yam.Build.cs').read_text('utf8')          # the landscape headers need Foliage
        (home / 'Source/Yam/Yam.Build.cs').write_text(rules.replace('"LandscapeEditor"', '"LandscapeEditor","Foliage"'), 'utf8')
        (home / 'Config/DefaultEngine.ini').write_text(SETTINGS, 'utf8')
    shutil.copyfile(HERE / 'Stage.cpp', TRY / 'Source/Yam/Yam.cpp')
    log = TRY / 'compile.log'
    args = [ENGINE / 'Binaries/ThirdParty/DotNet/10.0/win-x64/dotnet.exe', ENGINE / 'Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.dll',
            'YamEditor', 'Win64', 'Development', f'-Project={TRY / "Yam.uproject"}', '-WaitMutex', '-MaxParallelActions=2', '-UBADisableWaitOnMem',
            '-NoHotReloadFromIDE', '-NoUBA', '-NoXGE', f'-Log={TRY / "ubt.log"}']
    with log.open('wb') as out:
        code = subprocess.call([str(a) for a in args], cwd=ENGINE / 'Source', stdout=out, stderr=subprocess.STDOUT, creationflags=QUIET)
    text = log.read_text('utf8', errors='replace')
    if code:
        print('\n'.join([x[-260:] for x in text.splitlines() if 'error' in x.lower()][:24]) or text[-1500:])
        sys.exit(code)
    (PROJECT / 'Binaries/Win64').mkdir(parents=True, exist_ok=True)
    for made in (TRY / 'Binaries/Win64').iterdir():          # Windows refuses this while an editor of ours has the library open
        if made.suffix in ('.dll', '.modules'):
            shutil.copyfile(made, PROJECT / 'Binaries/Win64' / made.name)
    shutil.copyfile(HERE / 'Stage.cpp', PROJECT / 'Source/Yam/Yam.cpp')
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

    def fx(self, *words_):
        """A Niagara command of Stage.cpp (Effect); names are written with _ for spaces."""
        return self.do(words('fx', *words_))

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


# half sizes, height of the centre above the origin and radius of round things, in cm, of the meshes used in the lessons
SIZES = {'Cube': (50, 50, 50, 0), 'Sphere': (29, 29, 29, 0, 50), 'Cone': (40, 40, 50, 0), 'Cylinder': (40, 40, 50, 0), 'Plane': (50, 50, 1, 0), 'SM_Chair': (36, 36, 55, 55),
         'SM_TableRound': (55, 55, 38, 38), 'SM_Statue': (60, 60, 110, 110), 'Shape_WideCapsule': (45, 45, 50, 50)}


def corners(place, size):
    p, y = (math.radians(a) for a in place['rot'][:2])
    ends = [(a * size[0], b * size[1], c * size[2]) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    if len(size) > 4:
        ends += [tuple(sign * size[4] * (i == k) for k in range(3)) for i in range(3) for sign in (-1, 1)]
    for a, b, c in ends:
        u, v, w = a * place['scale'][0], b * place['scale'][1], (c + size[3]) * place['scale'][2]
        u, w = u * math.cos(p) - w * math.sin(p), u * math.sin(p) + w * math.cos(p)
        yield place['loc'][0] + u * math.cos(y) - v * math.sin(y), place['loc'][1] + u * math.sin(y) + v * math.cos(y), place['loc'][2] + w


def followed(take, icons):
    """Every tenth frame with the corners of everything in it: objects as the script places, moves, hides and attaches them.
    Lights, cameras and the like count only while their icons are shown."""
    here, held, cloud, count, sprites = {}, {}, [], -1, True

    def move(name, to):
        old = here[name][1]['loc']
        here[name][1]['loc'] = to
        for child in held.get(name, ()):
            if child in here:
                move(child, [c + b - a for a, b, c in zip(old, to, here[child][1]['loc'])])
    for line in take.lines:
        w = line.split()
        if w[0] == 'mesh':
            n = [float(x) for x in w[3:]]
            size = SIZES.get(w[2].split('.')[-1])
            if size:
                here[w[1]] = size, dict(loc=n[:3], rot=(n[3:6] + [0.] * 3)[:3], scale=n[6:9] or [1., 1., 1.], off=False)
        elif w[0] == 'actor' and icons:
            here[w[1]] = (30, 30, 30, 0), dict(loc=[float(x) for x in w[3:6]], rot=[0., 0., 0.], scale=[1., 1., 1.], off=False)
        elif w[0] == 'loc' and w[1] not in here and icons:            # an actor of the level that the take brings into the picture
            here[w[1]] = (30, 30, 30, 0), dict(loc=[float(x) for x in w[2:5]], rot=[0., 0., 0.], scale=[1., 1., 1.], off=False)
        elif w[0] == 'attach':
            held.setdefault(w[2], []).append(w[1])
        elif w[0] in ('hide', 'remove') and w[1] in here:
            here[w[1]][1]['off'] = w[0] == 'remove' or w[2] == '1'
        elif w[0] == 'loc' and w[1] in here:
            move(w[1], [float(x) for x in w[2:5]])
        elif w[0] in ('rot', 'scale') and w[1] in here and here[w[1]][0] != (30, 30, 30, 0):
            here[w[1]][1][w[0]] = [float(x) for x in w[2:5]]
        elif w[:2] == ['show', 'BillboardSprites']:
            sprites = w[2] != '0'
        elif w[0] == 'frame':
            count += 1
            if count % 10 == 0:
                cloud.append((take.states[count], [q for size, place in here.values() if not place['off'] and (sprites or size != (30, 30, 30, 0)) and max(place['scale']) <= 4 and math.hypot(*place['loc']) < 2000 for q in corners(place, size)]))
    return cloud


def fill(take, wide=.72, tall=.62, least=40., icons=True):
    """Turn and narrow the camera of a whole take so that its objects fill the picture. The eye keeps its places."""
    cloud = followed(take, icons)
    down = right = 0.
    for _ in range(8):
        xs, ys = [], []
        for s, points in cloud:
            view = dict(eye=s['eye'], turn=(s['turn'][0] - down, s['turn'][1] + right, 0.), fov=90.)
            for q in filter(None, (project(view, p) for p in points)):
                xs.append(q[0] / 960 - 1), ys.append((q[1] - 540) / 960)
        right += math.degrees(math.atan((min(xs) + max(xs)) / 2))
        down += math.degrees(math.atan((min(ys) + max(ys)) / 2))
    half = max((max(xs) - min(xs)) / 2 / wide, (max(ys) - min(ys)) / 2 * 16 / 9 / tall)
    fov = max(least, min(take.states[0]['fov'], math.degrees(math.atan(half)) * 2))
    for i, line in enumerate(take.lines):
        w = line.split()
        if w[0] == 'cam':
            n = [float(x) for x in w[1:]]
            take.lines[i] = words('cam', tuple(n[:3]), (n[3] - down, n[4] + right, 0.), fov)
    for s in take.states:
        s['turn'], s['fov'] = [s['turn'][0] - down, s['turn'][1] + right, 0.], fov
    return take


ROUGH, ROUND, SHRINK = '/Engine/BasicShapes/Sphere.Sphere', '/Engine/EditorMeshes/EditorSphere.EditorSphere', 50 / 160


def rounder(take):
    """The basic sphere has so few faces that its shadow edge looks like stairs. Film a finer one of the same size; the states keep the usual scale."""
    balls = set()
    for i, line in enumerate(take.lines):
        w = line.split()
        if w[0] == 'mesh':
            balls.discard(w[1])
            if w[2] == ROUGH:
                balls.add(w[1])
                n = [float(x) for x in w[3:]]
                n += [0.] * (6 - len(n)) if len(n) < 6 else []
                size = n[6:9] or [1., 1., 1.]
                take.lines[i] = words('mesh', w[1], ROUND, tuple(n[:6]), tuple(x * SHRINK for x in size))
        elif w[0] == 'scale' and w[1] in balls:
            take.lines[i] = words('scale', w[1], tuple(float(x) * SHRINK for x in w[2:5]))
    return take


# --- running the editor -------------------------------------------------------------------------

def card():
    """Free memory in MiB and load in percent."""
    out = subprocess.check_output(['nvidia-smi', '--query-gpu=memory.free,utilization.gpu', '--format=csv,noheader,nounits'], creationflags=QUIET)
    return tuple(map(int, out.decode().splitlines()[0].split(',')))


def our_narration():
    """This batch's own voice job holds the card; it loads it by about 15 percent and leaves room for the editor."""
    try:
        data = json.loads(LEASE.read_text('utf8'))
    except (OSError, ValueError):
        return False
    return data.get('project', '').startswith('ue5-wiki-') and data.get('state') == 'tts_running' and card()[0] >= 6000


@contextlib.contextmanager
def one_editor():
    """Never two editors of ours at once."""
    import psutil
    lock = WORK / 'editor.lock'
    while True:
        try:
            with lock.open('x', encoding='utf8') as f:
                f.write(str(os.getpid()))
            break
        except FileExistsError:
            try:
                alive = psutil.pid_exists(int(lock.read_text('utf8') or 0))
            except (OSError, ValueError):
                alive = True
            if not alive:
                lock.unlink(missing_ok=True)
            else:
                time.sleep(3)
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


@contextlib.contextmanager
def turn_on_gpu(label):
    """Take the shared reservation file, like gpu_handoff_guard.py: wait for others, never remove their record."""
    import psutil
    began = time.time()
    while True:
        if our_narration():
            print(f'beside our own narration job after {time.time() - began:.0f} s', flush=True)
            yield
            return
        if not LEASE.exists():
            free, used = card()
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


# Without this the editor picks "medium" by itself, and the sun's shadow then disappears under everything that stands on the floor.
QUALITY = ['cmd Scalability 3', 'cmd r.Shadow.Virtual.SMRT.SamplesPerRayDirectional 8']


def run(lines, label):
    WORK.mkdir(parents=True, exist_ok=True)
    lines = QUALITY + lines
    script, log = WORK / f'{label}.txt', WORK / f'{label}.log'
    args = [ENGINE / 'Binaries/Win64/UnrealEditor.exe', PROJECT / 'Yam.uproject', f'-YamStage={script}', '-RenderOffscreen', '-Unattended', '-NoSplash',
            '-NoSound', '-NoLiveCoding', '-NoTextureStreaming', '-NoVSync', '-NoCrashDialog', '-NoP4', '-NoSourceControl', '-NoScreenMessages',
            '-UseFixedTimeStep', '-FPS=60', '-DDC=NoZenLocalFallback', f'-abslog={log}']
    if os.environ.get('UE-LocalDataCachePath'):
        args.append('-LocalDataCachePath=' + os.environ['UE-LocalDataCachePath'])
    began = time.time()
    with one_editor(), turn_on_gpu(label):
        script.write_text('\n'.join(lines) + '\n', 'utf8')          # only now: jobs waiting in line share this name
        code = subprocess.call([str(a) for a in args], cwd=PROJECT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=QUIET)
    text = log.read_text('utf8', errors='replace')
    if 'STAGE FINISHED' not in text:
        print('\n'.join([x[-240:] for x in text.splitlines() if 'STAGE' in x or 'Error:' in x or 'Fatal' in x][-16:]))
        sys.exit(f'editor ended with {code}, see {log}')
    print(f'editor run {time.time() - began:.0f} s', flush=True)
    return text


def takes_of(lesson, names):
    module = importlib.import_module('takes_' + lesson.replace('.', '_'))
    for name in [n for n in names if n in module.TAKES] if names else module.TAKES:
        take = Take()
        module.TAKES[name](take)
        how = getattr(module, 'FILL', {}).get(name)
        yield name, rounder(take if how is None else fill(take, **how))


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
        moving = any(line.startswith('fx place') for line in take.lines)          # particles live on between the filmed frames
        for line in take.lines:
            if line == 'frame':
                i += 1
                line = 'frame' if i % every == 0 else 'settle 1' if moving else None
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


def encode(folder, out, count):
    """PNG frames -> H.264 in the settings of recapture/capture.py; every frame is decoded again and its time checked."""
    def call(*args):
        return subprocess.run([str(a) for a in args], check=True, stdout=subprocess.PIPE, creationflags=QUIET).stdout
    call('ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-n', '-framerate', '60', '-start_number', '0', '-i', folder / '%05d.png', '-an', '-frames:v', count,
         '-vf', 'scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-threads', '3', '-preset', 'fast', '-crf', '15',
         '-profile:v', 'high', '-level:v', '4.2', '-color_primaries', 'bt709', '-colorspace', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out)
    probe = json.loads(call('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                            'stream=codec_name,width,height,nb_frames,r_frame_rate,avg_frame_rate,duration:frame=pts_time', '-of', 'json', out))
    v = probe['streams'][0]
    assert (v['width'], v['height'], v['avg_frame_rate'], v['r_frame_rate'], int(v['nb_frames'])) == (1920, 1080, '60/1', '60/1', count), v
    assert len(probe['frames']) == count and all(abs(float(f['pts_time']) - i / 60) < .00001 for i, f in enumerate(probe['frames'])), 'bad frame times'
    lines = call('ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-threads', '3', '-i', out, '-an', '-f', 'framemd5', '-').decode('ascii').splitlines()
    ids = [x.split(',')[-1].strip() for x in lines if x and not x.startswith('#')]
    assert len(ids) == count, (len(ids), count)
    return dict(stream=v, decodedFrames=len(ids), distinctFrames=len(set(ids)), fullPtsVerified=True)


def particles(folder, states):
    """particles.txt of Stage.cpp -> states[i]['fx'][actor] = [[id, age, lifetime, x, y, z, size, alpha], ...]"""
    file, order = folder / 'particles.txt', {}
    if file.exists():
        for line in file.read_text('utf8').splitlines():
            frame, actor, emitter, *rest = line.split()
            here = states[int(frame)].setdefault('fx', {}).setdefault(actor, [])
            first = 100000 * order.setdefault(actor, {}).setdefault(emitter, len(order[actor]))      # each emitter counts its own drops from 0
            here += [[int(q[0]) + first, *map(float, q[1:])] for q in (x.split(',') for x in rest)]
        file.unlink()
    return states


def shoot(lesson, names, again=False):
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
    stage = sha(HERE / 'Stage.cpp')

    def finish(job):
        name, folder, take = job
        files, count = sorted(folder.glob('*.png')), len(take.states)
        assert [f.name for f in files] == [f'{i:05d}.png' for i in range(count)], (name, len(files), count)
        brighten(folder, take)
        made = folder / (name + '.mp4')
        encoded = encode(folder, made, count)
        proof = dict(clip=name, project='YamStage', stage=stage, engine=version, sourceFrames=count, nativeSize=[1920, 1080], requestedFPS=60,
                     sourceUpdatedAt60=True, audio='silent UE editor viewport demonstration', script=hashlib.sha256('\n'.join(take.lines).encode()).hexdigest(),
                     encoded=encoded, sha256=sha(made), states=particles(folder, take.states), manualReview='pending')
        made.replace(CLIPS / (name + '.mp4'))
        (CLIPS / (name + '.json')).write_text(json.dumps(proof), 'utf8')
        for f in files:
            f.unlink()          # only the frames written by this run
        return f'clip {name} {count} frames'
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as pool:
        for text in pool.map(finish, jobs):
            print(text, flush=True)


if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    mode, rest = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith('--')]
    if mode == 'build':
        build()
    elif mode == 'look':
        look(rest[0], rest[1:], next((int(a[8:]) for a in sys.argv if a.startswith('--every=')), 15))
    elif mode == 'shoot':
        shoot(rest[0], rest[1:], '--again' in sys.argv)
    elif mode == 'ui':          # film.py ui <script.txt> <label>: the commands of a file as they are (pictures of the editor's own windows, Stage.cpp "ui")
        text = run(Path(rest[0]).read_text('utf8').splitlines(), rest[1])
        print('\n'.join(x.split('LogTemp: Display: ')[-1] for x in text.splitlines() if 'UI ' in x))
    else:
        sys.exit(__doc__)
