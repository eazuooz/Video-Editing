"""Keep previously completed sibling productions out of the local rendering queue."""
from series import P, read, scope, sha


def excluded():
    manifest = read(P/'external-completions.json')
    if manifest['queue'] != sha(P/'queue.json'):
        raise ValueError('Catalog changed')
    rows = manifest['episodes']
    if len(rows) != len({r['n'] for r in rows}):
        raise ValueError('Duplicate exclusion')
    for r in rows:
        if r['n'] not in scope or scope[r['n']]['code'] != r['code']:
            raise ValueError('Mismatched catalog number')
    return {r['n']: r for r in rows}


def production_order(completed):
    skip = excluded()
    if set(skip).intersection(completed) or len(completed) != len(set(completed)):
        raise ValueError('Conflicting production records')
    if not set(completed).issubset(scope):
        raise ValueError('Unknown episode')
    return [n for n in scope if n not in skip and n not in completed]
