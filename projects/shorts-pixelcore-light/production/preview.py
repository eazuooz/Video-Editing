from design import *
import sys
def sample():
    out=Image.new('RGB',(5*276,4*490),'#364856')
    for i,c in enumerate(script,1):
        im=pane(i,.58,1.2)
        im.paste(caption(c['ko']),(0,1440))
        out.paste(im.resize((272,484),Image.Resampling.LANCZOS),((i-1)%5*276,(i-1)//5*490))
    out.save(Q/'draft.jpg',quality=96)
    print('all views')
if __name__=='__main__':sample()
