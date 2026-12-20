"""English subtitle alternatives for catalog_edit. Leave narration and the measured clock untouched."""
from series import P, read, sha

FILE = P/'trials/110-132-english-v1.json'
PIN = '862a6195992b67fdbb7412f526a70693f2c80e7eb56f8188ff7eb91c15aca1bb'


SOURCES = (
    (range(110, 133), FILE, PIN),
    (range(133, 151), P/'trials/133-150-english-v1.json',
     '1dedb8d68268aed8ac82a56c29a63234c3beece5215c368e8552c1410883ce37'),
    (range(151, 169), P/'trials/151-168-english-v1.json',
     '8767f669823cb27551fc63f2335c1132f52730d5eaf0458a16712c54e1ad9184'),
    (range(169, 187), P/'trials/169-186-english-v1.json',
     'df3f0dca8584b94592e736146d10a6057bb12ef0f2125e3252bf298d77d9903f'),
    (range(187, 205), P/'trials/187-204-english-v1.json',
     'f98e3ec89ec5d907a18fd71b27e7ec11f60b8f6b89627ef4140901d3fa16edeb'),
)


def source(n):
    return next(((path, pin) for episodes, path, pin in SOURCES if n in episodes), None)


def options(n, lines):
    """Assign this to the episode's SHORT map. Include this script and source(n)[0] in its edit pins.

    Pass the actual locked lines. A missing or stale alternative stays in the
    normal English hold report. Never lengthen a shot to accommodate text.
    """
    entry = source(n)
    if not entry:
        return {}
    path, pin = entry
    if sha(path)!=pin:
        raise ValueError('English subtitle list changed')
    choices = read(path)['episodes'].get(str(n), {})
    compact = {}
    for row in lines:
        old = row['en']
        if old in choices:
            match = choices[old]
            if all(row[k]==match[k] for k in ('id','shot','ko')):
                text = match['short']
                if not (0<len(text)<=36 and text==' '.join(text.split())):
                    raise ValueError((n,row['id'],'Check proposed subtitle'))
                compact[old] = text
    # catalog_edit indexes by English source, so never substitute one cue's
    # rewrite into a second cue that has the same original English.
    keys = [row['en'] for row in lines]
    return {old:new for old,new in compact.items() if keys.count(old)==1}
