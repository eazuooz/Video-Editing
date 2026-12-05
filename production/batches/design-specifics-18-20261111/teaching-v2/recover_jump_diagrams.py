"""Re-render lost DS03 Manim diagrams to D using Cairo and two encoder threads."""
import os
import argparse
from pathlib import Path
import importlib.util
import json
import subprocess
from config import BASE, HERE, ROOT, save, sha

OUTPUT = HERE / 'local/DS03/recovered-manim'
TEMP = OUTPUT / 'temp'
SCENE_NAMES = ('VerticalJump', 'HorizontalControl', 'CommittedJump', 'PiledriverTempo', 'JumpSquat', 'InitialLift')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scenes', nargs='+', choices=SCENE_NAMES, default=list(SCENE_NAMES))
    args = parser.parse_args()
    subprocess.run(['node', str(ROOT/'scripts/production-storage.cjs'), str(OUTPUT), str(TEMP)], check=True)
    TEMP.mkdir(parents=True, exist_ok=True)
    os.environ.update(TEMP=str(TEMP), TMP=str(TEMP), CUDA_VISIBLE_DEVICES='-1',
                      OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', MKL_NUM_THREADS='2')
    from manim import config, Text, VGroup, RIGHT
    from manim.scene.scene_file_writer import SceneFileWriter
    open_stream = SceneFileWriter.open_partial_movie_stream

    def bounded_stream(self, file_path=None):
        open_stream(self, file_path)
        self.video_stream.codec_context.thread_count = 2

    SceneFileWriter.open_partial_movie_stream = bounded_stream
    baseline = BASE / 'DS03/jump_studies.py'
    original = HERE / 'DS03/jump_studies_recovered.py'
    spec = importlib.util.spec_from_file_location('jump_studies', original)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def simple_equation(*parts, font_size, color):
        # The single formula has no fractions, roots, or other LaTeX layout.
        assert parts == ('v_y(t)', '=', 'v_{y,0}', '-', 'gt')
        return VGroup(*(Text(s, font='Cambria', font_size=font_size, color=color)
                        for s in ('vᵧ(t)', '=', 'vᵧ,₀', '−', 'gt'))).arrange(RIGHT, buff=.12)

    module.MathTex = simple_equation
    config.update({'renderer': 'cairo', 'media_dir': str(OUTPUT), 'pixel_width': 1920,
        'pixel_height': 1080, 'frame_rate': 60, 'disable_caching': True,
        'write_to_movie': True, 'preview': False, 'progress_bar': 'none',
        'input_file': str(original)})
    receipt_path = OUTPUT / 'recovery-receipt.json'
    previous = json.loads(receipt_path.read_text(encoding='utf-8')) if receipt_path.exists() else {}
    previous_scenes = {item['name']: dict(item) for item in previous.get('scenes', [])}
    for item in previous_scenes.values():
        item.setdefault('source', previous.get('source'))
        item.setdefault('sourceSha256', previous.get('sourceSha256'))
    receipt = {'source': str(original), 'sourceSha256': sha(original), 'gpuUsed': False,
        'baseline': str(baseline), 'baselineSha256': sha(baseline), 'baselinePreserved': True,
        'renderer': 'Cairo', 'encoderThreads': 2,
        'formulaRendering': 'Cambria Unicode glyphs for the same v_y(t)=v_y,0−gt equation; no external TeX installed.',
        'regeneratedScenes': args.scenes, 'scenes': list(previous_scenes.values())}
    for name in args.scenes:
        config.output_file = name
        scene = getattr(module, name)()
        scene.render()
        path = Path(scene.renderer.file_writer.movie_file_path)
        assert path.is_relative_to(OUTPUT) and path.stem == name
        probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
            '-show_format', '-of', 'json', str(path)]))
        video = next(s for s in probe['streams'] if s['codec_type']=='video')
        assert [video['width'], video['height']] == [1920, 1080] and video['avg_frame_rate'] == '60/1'
        previous_scenes[name] = {'name': name, 'path': str(path), 'sha256': sha(path),
            'durationSeconds': float(probe['format']['duration']), 'visualReviewed': False,
            'source': str(original), 'sourceSha256': sha(original)}
        receipt['scenes'] = [previous_scenes[n] for n in SCENE_NAMES if n in previous_scenes]
        save(receipt_path, receipt)
        print(name, path, flush=True)
    assert len({x['path'] for x in receipt['scenes']}) == len(receipt['scenes'])
    assert all(sha(x['path']) == x['sha256'] for x in receipt['scenes'])


if __name__ == '__main__':
    main()
