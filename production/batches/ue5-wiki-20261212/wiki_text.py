"""Print the text of one wiki section with its picture numbers, the way collect_pictures.py counts them.

  python wiki_text.py PAGES_DIR 1.1
"""
import sys
from pathlib import Path

from collect_pictures import FIRST, SECTION, blocks, plain

MARK = {'header': '# ', 'sub_header': '## ', 'sub_sub_header': '### ', 'bulleted_list': '- ', 'numbered_list': '1. ',
        'quote': '> ', 'callout': '! ', 'toggle': '+ ', 'to_do': '[] '}


def main():
    pages, want = Path(sys.argv[1]), sys.argv[2]
    page = '3.1' if want in ('3.2', '3.3') else '5.1' if want == '5.2' else want
    data = blocks(pages / f'{page}.html')
    root = next(i for i, b in data.items() if b.get('type') == 'page' and b.get('content'))
    state, count = dict(section=page), {}

    def walk(i, depth):
        b = data.get(i)
        if not b:
            return
        kind, props = b.get('type'), b.get('properties') or {}
        text = plain(props.get('title'))
        if kind in ('header', 'sub_header', 'sub_sub_header') and (m := SECTION.match(text)) and m[1][0] == page[0]:
            state['section'] = m[1]
        here = state['section']
        if kind in ('image', 'video'):
            if kind == 'video' and 'youtu' in plain(props.get('source')):
                return
            count[here] = count.get(here, FIRST.get(here, 0)) + 1
            text = f"[그림 {count[here]:02d}] {plain(props.get('caption'))}"
        elif kind == 'table_row':
            order = (data[b['parent_id']].get('format') or {}).get('table_block_column_order') or list(props)
            text = ' | '.join(plain(props.get(c)) for c in order)
        if here == want and text.strip() and i != root:
            print('  ' * max(0, depth - 1) + MARK.get(kind, '') + text)
        for child in b.get('content') or []:
            if kind != 'page' or i == root:
                walk(child, depth + 1)
    walk(root, 0)


if __name__ == '__main__':
    main()
