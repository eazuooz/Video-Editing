"""Find independently attributed gameplay. The filter is a lead only, recheck each source before use."""
from footage import *
from urllib.parse import quote_plus
def candidates(n,term):
 assert int(n) in scope and n==f'{int(n):03}'
 disk();url='https://www.youtube.com/results?search_query='+quote_plus(term)+'&sp=EgIwAQ%253D%253D'
 f=G/f'{n}-cc-{hashlib.sha256(term.encode()).hexdigest()[:14]}.json'
 if not f.exists():
  with setup(extract_flat=True,playlistend=20) as y:
   it=y.extract_info(url,download=False)['entries']
   store(f,dict(n=n,query=term,url=url,items=[{k:i.get(k)for k in ['id','channel','title','duration']} for i in it if i and i.get('id') and len(i['id'])==11]))
 return read(f)['items']
def inspect(n,key):
 disk()
 assert int(n) in scope and re.fullmatch('[a-zA-Z0-9_-]{11}',key)
 assert any(i['id']==key for p in G.glob(n+'-cc-*.json') for i in read(p)['items'])
 dst=Q/'leads'/n/(key+'.json')
 if not dst.exists():
  url='https://www.youtube.com/watch?v='+key
  with setup() as y:
   info=y.extract_info(url,download=False)
   assert info['id']==key
   fm=[{k:z.get(k) for k in ('format_id','vcodec','ext','fps','filesize','filesize_approx')} for z in info['formats'] if z.get('width')==1920 and z.get('height')==1080 and z.get('acodec')=='none']
   store(dst,dict(id=key,url=url,title=info.get('title'),author=info.get('uploader'),license=info.get('license'),channel=info.get('channel_url'),description=info.get('description'),duration=info.get('duration'),formats=fm,approved=False))
 return read(dst)
if __name__=='__main__':
 action,n,term=sys.argv[1:4]
 if action=='clean':
  orig=inspect(n,term)
  matched=re.search(r'clean version .{0,40}https://youtu\.be/([A-Za-z0-9_-]{11})',orig['description'])
  assert matched
  c=matched.group(1)
  dst=G/f'{n}-cc-linked-{term}.json'
  store(dst,dict(n=n,linkedFrom=orig['url'],items=[dict(id=c)]))
  lead=inspect(n,c)
  assert lead['channel']==orig['channel']
  print(c,lead['title'],lead['license'],lead['duration'],lead['formats'][:2],(lead['description'] or '')[:240])
 elif action=='find':
  for i in candidates(n,term):print(i['id'],i['duration'],i['channel'],i['title'][:64])
 elif action=='inspect':
  for key in sys.argv[3:]:
   x=inspect(n,key);print(key,x['license'],x['duration'],[(v['format_id'],v['fps']) for v in x['formats']],(x['description'] or '')[:200])
 elif action=='acquire':
  i=inspect(n,term)
  assert 'Creative Commons Attribution' in (i['license'] or '') and i['duration']<=2400 and i['formats']
  fetch(n,term)
  e=read(G/term/'evidence.json')
  assert (e['license'],e['title'],e['author'])==(i['license'],i['title'],i['author'])
 else:raise ValueError('find | inspect | acquire')
