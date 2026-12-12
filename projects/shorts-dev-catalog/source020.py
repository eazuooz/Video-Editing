"""Acquire one inspected city walkthrough for the shadow comparison, without reusing the reference film."""
from cc_sources import *
from survey import game
ident='rE7gkKXOyzE'
def candidate():
 info=inspect('020',ident)
 assert info['id']==ident and info['author'].strip()=='Slice of Life'
 assert 'Creative Commons Attribution' in info['license'] and 1812<info['duration']<2400 and info['formats']
 assert ident not in [source(k)['url'][-11:] for k in codes]
 base=G/ident
 if not (base/'evidence.json').is_file():
  with reserve('source-020'):
   assert not (base/'evidence.json').exists()
   fetch('020',ident)
 e=read(base/'evidence.json')
 assert all(e[k]==info[k]for k in ['id','url','author','title','license'])
 assert not e['publicUseConfirmed'] and sha(base/e['name'])==e['sha256']
 stream,=e['probe']['streams']
 assert stream['codec_type']=='video' and stream['width']==1920 and stream['height']==1080
 game(20,ident,'12','1805','40')
if __name__=='__main__':candidate()
