"""Materials of chapter 3, built in the editor from the nodes the lesson uses, with parameters where a take changes a value.

Stage.cpp makes each material once per editor run; a second take with the same definition reuses it.
"""
import math

from film import smooth

RED = (1., 0., 0.)
GOLD_ = (1., .62, .08)


def graph(t, name, blend, nodes, links, values=()):
    """nodes: (id, class[, function]); links: (from, output, input) or (from, output, node, input); values: (id, property, value)."""
    t.do(f'material {name} {blend}')
    t.do(*(f'node {name} ' + ' '.join(n) for n in nodes))
    t.do(*(f'value {name} {i} {p} {v}' for i, p, v in values))
    t.do(*(f'link {name} ' + ' '.join(x) for x in links))
    return t.do(f'compile {name}')


def named(*pairs):
    return [(i, 'ParameterName', i) for i, _ in pairs] + [(i, 'DefaultValue', v) for i, v in pairs]


def solid(t):
    """3.2: a color, two numbers, and the color times a number for the light."""
    return graph(t, 'Solid', 'Opaque', [('Color', 'VectorParameter'), ('Metallic', 'ScalarParameter'), ('Roughness', 'ScalarParameter'), ('Glow', 'ScalarParameter'), ('Times', 'Multiply')],
                 [('Color', '-', 'BaseColor'), ('Metallic', '-', 'Metallic'), ('Roughness', '-', 'Roughness'), ('Color', '-', 'Times', 'A'), ('Glow', '-', 'Times', 'B'), ('Times', '-', 'EmissiveColor')],
                 named(('Color', '(R=1,G=0,B=0,A=1)'), ('Metallic', '0'), ('Roughness', '0.5'), ('Glow', '0')))


def clear(t):
    """3.2: the blend mode set to Translucent and a number for Opacity."""
    return graph(t, 'Clear', 'Translucent', [('Color', 'VectorParameter'), ('Opacity', 'ScalarParameter')], [('Color', '-', 'BaseColor'), ('Opacity', '-', 'Opacity')],
                 named(('Color', '(R=1,G=0,B=0,A=1)'), ('Opacity', '0.5')))


def tune(t, actor, slot=0, **values):
    """Change parameters of an actor's material and remember them for the value panels."""
    kept = t.values.setdefault(actor, {})
    for name, value in values.items():
        kept[name] = value
        t.do(f'param {actor} {slot} {name} ' + (' '.join(f'{v:.4f}' for v in value) if isinstance(value, (tuple, list)) else f'{value:.4f}'))
    return t


def shape(t, name, mesh, loc, rot=(0, 0, 0), scale=(1, 1, 1), stuff='@Solid', **values):
    t.do(f'mesh {name} {mesh} ' + ' '.join(f'{v:.3f}' for v in (*loc, *rot, *scale)), f'mat {name} 0 {stuff}')
    t.put(name, loc, rot, scale)
    return tune(t, name, **values)


def window(t, at=(-300., -330., 300.), target=(0., 0., 60.), power=14., pane=(70., 92.), gap=16.):
    """Four panes of light in a frame: a shape whose edges can be followed in a reflection."""
    d = [b - a for a, b in zip(at, target)]
    yaw, pitch = math.atan2(d[1], d[0]), math.atan2(d[2], math.hypot(d[0], d[1]))
    right = (-math.sin(yaw), math.cos(yaw), 0.)
    up = (-math.sin(pitch) * math.cos(yaw), -math.sin(pitch) * math.sin(yaw), math.cos(pitch))
    for i, (u, v) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        p = [at[k] + right[k] * u * (pane[0] + gap) / 2 + up[k] * v * (pane[1] + gap) / 2 for k in range(3)]
        t.do(f'actor Pane{i} /Script/Engine.RectLight ' + ' '.join(f'{x:.2f}' for x in (*p, math.degrees(pitch), math.degrees(yaw), 0)))
        for prop, value in (('IntensityUnits', 'Candelas'), ('Intensity', power), ('SourceWidth', pane[0]), ('SourceHeight', pane[1]), ('BarnDoorLength', 0), ('AttenuationRadius', 1600), ('CastShadows', 'False')):
            t.do(f'set Pane{i}.RectLightComponent.{prop} {value}')
    return t


def orbit(t, centre, radius, height, start, end, seconds, target=None, ease=smooth, fov=None):
    """The camera walks around centre; angles in degrees, 180 = looking along +X."""
    def step(q, _):
        a = math.radians(start + (end - start) * q)
        t.cam((centre[0] + radius * math.cos(a), centre[1] + radius * math.sin(a), height), target or centre, fov=fov)
    return t.play(seconds, step, ease)


def around_at(centre, radius, height, angle):
    a = math.radians(angle)
    return centre[0] + radius * math.cos(a), centre[1] + radius * math.sin(a), height


def evening(t, sun=.5, sky=.35):
    """A room dark enough to see a surface that makes its own light."""
    return t.do(f'set DirectionalLight.DirectionalLightComponent.Intensity {sun}', f'set SkyLight.SkyLightComponent.Intensity {sky}')


def sky(t, on):
    """Everything a metal could mirror above the floor."""
    t.do(*(f'hide {n} {0 if on else 1}' for n in ('SM_SkySphere', 'SkyAtmosphere', 'VolumetricCloud', 'ExponentialHeightFog')))
    return t.do(f'set SkyLight.SkyLightComponent.Intensity {1 if on else 0}')
