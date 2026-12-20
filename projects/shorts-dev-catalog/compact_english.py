"""English subtitle alternatives for catalog_edit. Leave narration and the measured clock untouched."""
from series import P, read, sha

FILE = P/'trials/110-132-english-v1.json'
PIN = '862a6195992b67fdbb7412f526a70693f2c80e7eb56f8188ff7eb91c15aca1bb'


def options(n, lines):
    """Assign this to the episode's SHORT map. Include this script and FILE in its edit pins.

    Pass the actual locked lines. A missing or stale alternative stays in the
    normal English hold report. Never lengthen a shot to accommodate text.
    """
    if sha(FILE)!=PIN:
        raise ValueError('English subtitle list changed')
    choices = read(FILE)['episodes'].get(str(n), {})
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
