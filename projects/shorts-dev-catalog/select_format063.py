from series import *
import av
root=D/'game/stMu49nKLwY'
target=root/'evidence.json'
prior=root/'original-120fps.json'
chosen=root/'fhd60/evidence.json'

def select():
    if not prior.exists():
        assert sha(target)==read(chosen)['prior']
        with prior.open('xb') as fp:fp.write(target.read_bytes())
    record=read(chosen)
    assert sha(prior)==record['prior'] and read(prior)['sha256']==sha(root/'game.mp4')
    assert all(read(prior)[k]==record[k] for k in ('url','license','id','author','title'))
    assert record['id']=='stMu49nKLwY' and 'Creative Commons Attribution' in record['license']
    assert record['lead']==sha(Q/'leads/063/stMu49nKLwY.json') and not record['publicUseConfirmed']
    assert sha(root/record['name'])==record['sha256']=='0747e33ea2e23459a100400b7bdb6ff6109f0a6c00b4b20bf8a2d199e25604fe'
    with av.open(str(root/record['name']))as stream:
        st,=stream.streams
        assert st.type=='video' and st.width==1920 and st.height==1080
        assert st.average_rate==60 and st.time_base.denominator==15360
    if sha(target)==sha(prior):
        assert not (P/'plans/063.json').exists() and not (P/'trials/063-input.json').exists()
        store(target,record)
    assert sha(target)==sha(chosen)

if __name__=='__main__':select()
