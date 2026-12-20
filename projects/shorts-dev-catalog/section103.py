"""Pixel-aligned cross section for the two Unity panels of episode 103.

section(height, count) returns one flat JsonUtility record. All coordinates are
continuous pixels from the TOP LEFT of the relevant 1080 x 540 panel. All XY
pairs, polylines and RGB triples are flat lists. An absent marker or invisible
curve is []. Clip boundaries x=1080 and y=540 are edges, not pixel indices.

Upper panel
    upperA/B/C and degA/B/C are the designed centre-column marks and angles.
    pixelA/B/C are the sampled pixel CENTRES (floor for integer indices).
    pixelDegA/B/C use the true 3D directions. Angles and positive dip in degrees.
    horizon is the visible polyline, upperTangent its centre-column point.
Lower panel
    ground, outer are visible arcs. Join their ends to the bottom of the panel
    when filling the two discs. tangent is the surface contact, lineTangent
    runs there from camera. The plot scale is the same in both dimensions.
    lineA/B/C: four XY pairs, camera -> gas entry -> gas exit -> guide end.
    Draw the middle span solid and the other two dashed. Ignore zero-length
    spans. A ground hit ends AT the first surface. A miss of the atmosphere
    repeats camera three times, followed by the guide end.
    anchorA/B/C lie on the rays. nameA/B/C are suggested label positions.
    pointsA/B/C contain all 32 midpoint XY pairs or [] for an empty path.
    sunArrows, eyeArrows are XYXY from tail to tip, one per revealed B point.
    They depict direction, not magnitude. A drawing can select every eighth
    arrow to keep the diagram clear. All guides use the actual pixel rays.
Light
    gasKm is path length. column is density integrated over that length.
    linearA/B/C and rgbA/B/C give full scattered light only, excluding terrain.
    count reveals a prefix of B without changing the 32-cell integration grid.
    shown is the number revealed. swatch gives their linear RGB sum, rgb its
    encoded bytes. Compare against an unobstructed sky pixel before overlays.
"""
from math import atan2, ceil, cos, degrees, floor, hypot, isfinite, radians, sin, sqrt, tan

from scatter103 import BLACK, HALF_WIDTH, HEIGHT, SKY, SUN, VIEW_STEPS, WIDTH, pixel, rgb8

PX = 1.35
X0, Y0 = 146., 214.
CY = Y0 + SKY.radius * PX
FOV = radians(108)
MID = WIDTH / 2
ANGLES = (('A', 15.), ('B', -24.), ('C', -30.))


def _marker(x, y):
    return [x, y] if 0 <= x <= WIDTH and 0 <= y <= HEIGHT else []


def _advance(origin, direction, length):
    """Advance from a visible point to the first panel edge or the requested end."""
    x, y = origin
    dx, dy = direction
    for start, delta, edge in ((x, dx, WIDTH), (y, dy, HEIGHT)):
        if delta:
            length = min(length, ((edge if delta > 0 else 0) - start) / delta)
    return [min(WIDTH, max(0., x + dx*length)), min(HEIGHT, max(0., y + dy*length))]


def _knots(left, right):
    # Include both clipped endpoints exactly, even between regular columns.
    yield left
    yield from range(6*(floor(left/6)+1), 6*ceil(right/6), 6)
    if right > left:
        yield right


def _arc(radius):
    r = PX * radius
    right = min(WIDTH, X0 + sqrt(r*r - (CY-HEIGHT)**2))
    curve = []
    for x in _knots(0., right):
        y = CY - sqrt(r*r - (x-X0)**2)
        curve.extend((x, min(HEIGHT, y)))
    return curve


def _horizon(height, dip):
    # Solve y_ndc = -1 for the visible interval. Do not join invisible
    # endpoints with a horizontal line along the lower image border.
    ratio = HALF_WIDTH / (tan(dip) * (WIDTH/HEIGHT))
    if ratio < 1:
        return []
    span = MID * min(1., sqrt(ratio*ratio-1) / HALF_WIDTH)
    curve = []
    for x in _knots(MID-span, MID+span):
        y = SKY.horizon(height, (x-MID)/MID, FOV, WIDTH/HEIGHT)
        if y is not None:
            curve.extend((x, min(HEIGHT, HEIGHT*.5*(1-y))))
        elif x == MID-span or x == MID+span:
            # The analytical edge can round a few ulps below the viewport.
            curve.extend((x, float(HEIGHT)))
    return curve


def _arrows(out, points, ray):
    # Project sunlight onto the radial plane containing the actual pixel ray.
    dx, _, dz = ray.direction
    along = (SUN[0]*dx + SUN[2]*dz) / hypot(dx, dz)
    length = hypot(along, SUN[1])
    to_sun = along/length, -SUN[1]/length
    cx, cy = out['camera']
    incoming, outgoing = [], []
    for i in range(out['shown']):
        x, y = points[2*i:2*i+2]
        start = _advance((x, y), to_sun, 51.)
        incoming.extend((*start, x, y))
        dist = hypot(cx-x, cy-y)
        tip = _advance((x, y), ((cx-x)/dist, (cy-y)/dist), min(44., dist))
        outgoing.extend((x, y, *tip))
    out.update(sunArrows=incoming, eyeArrows=outgoing)


def _sight(out, name, degrees_up):
    x = MID
    y = HEIGHT*.5 - MID*tan(radians(degrees_up))/HALF_WIDTH
    i, j = floor(x), floor(y)
    ray = pixel(out['height'], i, j)
    dx, dy, dz = ray.direction
    horizontal = hypot(dx, dz)
    elevation = atan2(dy, horizontal)
    # Rotate each ray's vertical plane into the section, preserving its
    # path length, closest approach, and first surface intersection.
    def at(km):
        return _advance(out['camera'], (horizontal, -dy), km*PX)

    gas = SKY.segment(out['height'], elevation)
    start, stop = gas[:2] if gas else (0., 0.)
    end = stop if ray.ground else max(192., stop + (0. if name=='A' else 52.))
    line = out['camera'] + at(start) + at(stop) + at(end)
    pts = [v for p in ray.samples for v in at(p.distance)]
    if name == 'A':
        anchor, offset = at(.72*end), (76., -21.)
    elif name == 'B':
        anchor, offset = at(start + .76*(stop-start)), (75., -62.)
    else:
        anchor, offset = at(stop), (-58., 74.)
    data = dict(deg=degrees_up, upper=_marker(x, y), pixel=[i+.5, j+.5],
                pixelDeg=degrees(elevation), hit=ray.ground, line=line,
                points=pts, anchor=anchor, name=_marker(anchor[0]+offset[0], anchor[1]+offset[1]),
                gasKm=stop-start, column=ray.column, linear=list(ray.scattered),
                rgb=list(rgb8(ray.scattered)))
    out.update({key+name: value for key, value in data.items()})
    if name == 'B':
        shown = min(out['count'], len(ray.samples))
        swatch = ray.samples[shown-1].accumulated if shown else BLACK
        out.update(shown=shown, swatch=list(swatch), rgb=list(rgb8(swatch)))
        _arrows(out, pts, ray)


def section(height, count=32):
    """A deterministic, seekable shot. Height in km, integer B prefix in 0..32."""
    if type(height) not in (int, float) or not 2 <= height <= 75 or not isfinite(height):
        raise ValueError('Expected a model height in 2..75 km')
    if type(count) is not int or not 0 <= count <= VIEW_STEPS:
        raise ValueError('Expected an integer reveal count in 0..32')
    height = float(height)
    dip = SKY.dip(height)
    distance = sqrt(height*(2*SKY.radius+height))
    camera = [X0, Y0-height*PX]
    contact = _marker(X0+PX*distance*cos(dip), camera[1]+PX*distance*sin(dip))
    centre = SKY.horizon(height, 0., FOV, WIDTH/HEIGHT)
    out = dict(height=height, count=count, camera=camera, dip=degrees(dip),
               ground=_arc(SKY.radius), outer=_arc(SKY.radius+SKY.thickness),
               horizon=_horizon(height, dip), tangent=contact,
               lineTangent=camera+contact if contact else [],
               upperTangent=_marker(MID, HEIGHT*.5*(1-centre)) if centre is not None else [])
    for name, angle in ANGLES:
        _sight(out, name, angle)
    return out
