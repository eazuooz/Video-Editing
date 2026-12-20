"""Toy bell and two receivers. CPU timing only, no output or platform calls.

The two probes are in open air without a head. This isolates arrival time.
It is not an HRTF and cannot resolve front from back. All times are in s.
"""
from math import cos, hypot, isfinite, log10, radians, sin

SPEED = 343.0
RATE = 48000
FPS = 60
SPAN = .1715
NEAR, FAR = 34.3, 343.0


def distance_model(metres):
    if not isfinite(metres) or metres < 1:
        raise ValueError('Distances in this example start at 1 metre')
    # A point source in free space. Levels relative to one metre.
    loss = -20*log10(metres)
    return dict(distance=metres, seconds=metres/SPEED,
                samples=round(metres*RATE/SPEED), physicalDb=loss,
                # A design choice for the demonstration, not atmospheric data.
                designedDb=max(-24,loss*.4))


def receivers(degrees, radius=NEAR):
    """Angle clockwise from ahead. Positive goes to the listener's right."""
    if not isfinite(degrees):
        raise ValueError('Expected a finite angle')
    distance_model(radius)
    x = sin(radians(degrees))*radius
    z = cos(radians(degrees))*radius
    paths = [hypot(x-ear,z) for ear in (-SPAN/2,SPAN/2)]
    samples = [round(m*RATE/SPEED) for m in paths]
    return dict(source=[x,z],paths=paths,samplesLR=samples,
                leftMinusRight=samples[0]-samples[1])


def wavefront(metres, tick):
    """A white flash at frame zero. First sample at which the bell is heard."""
    if type(tick)!=int or tick < 0:
        raise ValueError('Non-negative frame index required')
    d = distance_model(metres)
    at = tick * (RATE//FPS)
    return dict(tick=tick, radius=tick*SPEED/FPS, seen=True,
                audibleOnsetReached=at>=d['samples'], onset=d['samples'])


def listening_plan():
    # An onset shift of 24 samples is too short to see at 60 frames/sec.
    # Draw it with a separate sample ruler. Never move one video frame.
    scenes = {name:receivers(angle) for name,angle in
              [('ahead',0),('right',90),('behind',180),('left',-90)]}
    for name,row in scenes.items():
        first=min(row['samplesLR'])
        row['relativeOnsets'] = [v-first for v in row['samplesLR']]
        row['resolvesFrontBack'] = False
    return scenes


def report():
    return dict(soundSpeed=SPEED,hz=RATE,fps=FPS,receiverSpacing=SPAN,
        near=distance_model(NEAR),far=distance_model(FAR),
        referenceComparison=distance_model(400),angles=listening_plan(),
        edgeFrames=[wavefront(d,t) for d in (NEAR,FAR)
                    for t in (0,round(d*FPS/SPEED)-1,round(d*FPS/SPEED))],
        partialsHz=[440,3520],brightHighToLowDb=-6,dullHighToLowDb=-24,
        spectra='Change the high partial only. The two levels are illustrative.',
        note='Parallel timing demonstration. Stereo preview pending. No pinna or room model.',
        originalSoundUsed=False,spatialFilterMeasured=False,audioRendered=False)
