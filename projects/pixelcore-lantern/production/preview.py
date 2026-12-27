from design import *
import sys
def preview():
    for k in 'abcdefg':
        rows=[r for r in script if r['key'].startswith(k)]
        grid=Image.new('RGB',(4*390,226*math.ceil(len(rows)/4)),'#35353c')
        for i,r in enumerate(rows):
            im=pane(r['key'],.57,1.2,2.47)
            grid.paste(im.resize((384,216),Image.Resampling.LANCZOS),(390*(i%4),226*(i//4)))
        grid.save(Q/(k+'.jpg'),quality=94)
        print(k,len(rows),flush=True)
if __name__=='__main__':preview()
