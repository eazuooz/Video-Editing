"""Materials of chapter 3, built in the editor from the nodes the lesson uses, with parameters where a take changes a value.

Stage.cpp makes each material once per editor run; a second take with the same definition reuses it.
"""
import math

from film import mix, smooth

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


# --- patterns made of the place on the surface (3.3) ---------------------------------------------

GRADIENT = '/Engine/Functions/Engine_MaterialFunctions01/Gradient/'
BLACK, WHITE, BLUE = (0., 0., 0.), (1., 1., 1.), (0., 0., 1.)
TO_GREEN, TO_RED, TO_BLUE = (0., 1., 0.), (1., 0., 0.), (0., 0., 1.)


def function(name):
    return f'{GRADIENT}{name}.{name}'


def places(t):
    """The coordinates straight into the base color."""
    return graph(t, 'Places', 'Opaque', [('Uv', 'TextureCoordinate')], [('Uv', '-', 'BaseColor')])


def pattern(t, name, nodes, links, value, extra=(), blend='Opaque'):
    """One number per place, put into red, green or blue: color = Fixed + Moves x number (what MakeFloat4 does with its four pins)."""
    numbers = [('Fixed', '(R=0,G=0,B=0,A=1)'), ('Moves', '(R=1,G=1,B=1,A=1)'), *extra]
    nodes = [*nodes, ('Fixed', 'VectorParameter'), ('Moves', 'VectorParameter'), *((i, 'ScalarParameter') for i, _ in extra), ('Part', 'Multiply'), ('Sum', 'Add')]
    links = [*links, ('Moves', '-', 'Part', 'A'), (value[0], value[1], 'Part', 'B'), ('Fixed', '-', 'Sum', 'A'), ('Part', '-', 'Sum', 'B'), ('Sum', '-', 'BaseColor')]
    if blend == 'Translucent':
        links.append((value[0], value[1], 'Opacity'))
    return graph(t, name, blend, nodes, links, named(*numbers))


def line(t):
    """LinearGradient; Down 0 = UGradient, 1 = VGradient; Hard 1 = a border in the middle."""
    return pattern(t, 'Line', [('Uv', 'TextureCoordinate'), ('Split', 'MaterialFunctionCall', function('LinearGradient')), ('Way', 'LinearInterpolate'), ('Edge', 'Round'), ('Kind', 'LinearInterpolate')],
                   [('Uv', '-', 'Split', '-'), ('Split', 'UGradient', 'Way', 'A'), ('Split', 'VGradient', 'Way', 'B'), ('Down', '-', 'Way', 'Alpha'), ('Way', '-', 'Edge', '-'),
                    ('Way', '-', 'Kind', 'A'), ('Edge', '-', 'Kind', 'B'), ('Hard', '-', 'Kind', 'Alpha')], ('Kind', '-'), [('Down', '0'), ('Hard', '0')])


def diamond(t, name='Diamond', blend='Opaque'):
    return pattern(t, name, [('Shape', 'MaterialFunctionCall', function('DiamondGradient'))], [('Falloff', '-', 'Shape', 'Falloff')], ('Shape', '-'), [('Falloff', '1')], blend)


def circle(t, name='Circle', blend='Opaque'):
    """RadialGradientExponential with its centre, radius and density as numbers."""
    return pattern(t, name, [('Uv', 'TextureCoordinate'), ('Shape', 'MaterialFunctionCall', function('RadialGradientExponential')), ('Centre', 'AppendVector')],
                   [('Uv', '-', 'Shape', 'UVs'), ('Across', '-', 'Centre', 'A'), ('Down', '-', 'Centre', 'B'), ('Centre', '-', 'Shape', 'CenterPosition'), ('Radius', '-', 'Shape', 'Radius'), ('Density', '-', 'Shape', 'Density')],
                   ('Shape', '-'), [('Across', '0.5'), ('Down', '0.5'), ('Radius', '0.75'), ('Density', '3')], blend)


def pulse(seconds):
    """Time - Sine - times 0.5 - plus 0.5 - Lerp(0.25, 0.5): the radius after so many seconds."""
    return mix(.25, .5, math.sin(2 * math.pi * seconds) * .5 + .5)


# --- image files on a surface (3.4) --------------------------------------------------------------

def file(name):
    return f'/Game/StarterContent/Textures/{name}.{name}'


CLAY_D, CLAY_M, CLAY_N = (file('T_Brick_Clay_New_' + x) for x in 'DMN')


def place(also=()):
    """TextureCoordinate times (U, V): how often the picture is repeated."""
    return ([('Uv', 'TextureCoordinate'), ('U', 'ScalarParameter'), ('V', 'ScalarParameter'), ('Often', 'AppendVector'), ('Place', 'Multiply')],
            [('U', '-', 'Often', 'A'), ('V', '-', 'Often', 'B'), ('Uv', '-', 'Place', 'A'), ('Often', '-', 'Place', 'B')], [('U', '1'), ('V', '1')])


def picture(t, name, texture):
    """One picture straight into the base color. Grey 1 = only its R."""
    nodes, links, numbers = place()
    numbers = [*numbers, ('Grey', '0')]
    return graph(t, name, 'Opaque', [*nodes, ('Look', 'TextureSample'), ('Grey', 'ScalarParameter'), ('Color', 'LinearInterpolate')],
                 [*links, ('Place', '-', 'Look', '-'), ('Look', 'RGB', 'Color', 'A'), ('Look', 'R', 'Color', 'B'), ('Grey', '-', 'Color', 'Alpha'), ('Color', '-', 'BaseColor')],
                 [('Look', 'Texture', texture), *named(*numbers)])


def bricks(t):
    """D, M and N of one brick wall, with every step of the lesson as a number.

    Print 0 = plain clay instead of D; Bumpy and Rough 0 = without N and M; Ratio = height ratio of BumpOffset; Which 0 = height from D's R, 1 = from M's G;
    Loose 1 = N and M still read the old place; Deep = times M's B into the pixel depth offset.
    """
    nodes, links, numbers = place()
    numbers += [('Print', '1'), ('Bumpy', '1'), ('Rough', '1'), ('Ratio', '0.05'), ('Which', '1'), ('Loose', '0'), ('Deep', '0')]
    colors = [('Clay', '(R=0.20,G=0.075,B=0.04,A=1)')]
    nodes += [*((n, 'TextureSample') for n in ('HighD', 'HighM', 'D', 'M', 'N')), *((n, 'ScalarParameter') for n, _ in numbers[2:]), ('Clay', 'VectorParameter'), ('Flat', 'Constant3Vector'), ('Usual', 'Constant'),
              *((n, 'LinearInterpolate') for n in ('High', 'Read', 'Color', 'Slope', 'Skin')), ('Bump', 'BumpOffset'), ('Far', 'Multiply')]
    links += [('Place', '-', 'HighD', '-'), ('Place', '-', 'HighM', '-'), ('HighD', 'R', 'High', 'A'), ('HighM', 'G', 'High', 'B'), ('Which', '-', 'High', 'Alpha'),
              ('Place', '-', 'Bump', 'Coordinate'), ('High', '-', 'Bump', 'Height'), ('Ratio', '-', 'Bump', 'HeightRatioInput'),
              ('Bump', '-', 'D', '-'), ('Bump', '-', 'Read', 'A'), ('Place', '-', 'Read', 'B'), ('Loose', '-', 'Read', 'Alpha'), ('Read', '-', 'M', '-'), ('Read', '-', 'N', '-'),
              ('Clay', '-', 'Color', 'A'), ('D', 'RGB', 'Color', 'B'), ('Print', '-', 'Color', 'Alpha'), ('Color', '-', 'BaseColor'),
              ('Flat', '-', 'Slope', 'A'), ('N', 'RGB', 'Slope', 'B'), ('Bumpy', '-', 'Slope', 'Alpha'), ('Slope', '-', 'Normal'),
              ('Usual', '-', 'Skin', 'A'), ('M', 'R', 'Skin', 'B'), ('Rough', '-', 'Skin', 'Alpha'), ('Skin', '-', 'Roughness'),
              ('M', 'B', 'Far', 'A'), ('Deep', '-', 'Far', 'B'), ('Far', '-', 'PixelDepthOffset')]
    return graph(t, 'Bricks', 'Opaque', nodes, links, [('HighD', 'Texture', CLAY_D), ('HighM', 'Texture', CLAY_M), ('D', 'Texture', CLAY_D), ('M', 'Texture', CLAY_M), ('N', 'Texture', CLAY_N),
                                                       ('Flat', 'Constant', '(R=0,G=0,B=1,A=1)'), ('Usual', 'R', '0.5'), *named(*numbers, *colors)])


def tiles(t):
    """The colors of one picture, and the blue of another one decides what stays."""
    return graph(t, 'Tiles', 'Masked', [('Look', 'TextureSample'), ('Cut', 'TextureSample')], [('Look', 'RGB', 'BaseColor'), ('Cut', 'B', 'OpacityMask')],
                 [('Look', 'Texture', file('T_Ceramic_Tile_M')), ('Cut', 'Texture', file('T_Tech_Dot_M'))])


def fade(t, name, blend):
    """The same round slope, 0 in the middle and 1 outside, as opacity (Translucent) or as opacity mask (Masked)."""
    return graph(t, name, blend, [('Round', 'MaterialFunctionCall', function('RadialGradientExponential')), ('Wide', 'Constant'), ('Fast', 'Constant'), ('Rest', 'OneMinus'), ('Color', 'VectorParameter')],
                 [('Wide', '-', 'Round', 'Radius'), ('Fast', '-', 'Round', 'Density'), ('Round', '-', 'Rest', '-'), ('Color', '-', 'BaseColor'), ('Rest', '-', 'OpacityMask' if blend == 'Masked' else 'Opacity')],
                 [('Wide', 'R', '0.62'), ('Fast', 'R', '3'), *named(('Color', '(R=0.02,G=0.25,B=0.85,A=1)'))])
