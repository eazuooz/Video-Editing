"""Use the wiki's book, chapter and section titles without inferring them from scene text."""
from course_scope import HERE, read

def catalog():
    batch=read(HERE/'batch.json')
    selected=set(batch['policy']['activeSelection'])
    sections={}
    for entry in batch['notes']:
        key=entry['key']
        if key not in selected:continue
        title=entry['topic']
        assert title.startswith(key+' ') and key not in sections
        sections[key]=dict(title=title,chapter=batch['chapters'][key.split('.')[0]],
                           videoTitle=batch['bookTitle']+' | '+title,wiki=entry['wiki'])
    assert set(sections)==selected
    return dict(bookTitle=batch['bookTitle'],wikiTitle=batch['wikiTitle'],source=batch['source'],sections=sections)

def titled(key,script,book):
    row=book['sections'][key]
    assert script['key']==key and script['title']==row['title'],key
    return dict(script,bookTitle=book['bookTitle'],chapter=row['chapter'],videoTitle=row['videoTitle'])
