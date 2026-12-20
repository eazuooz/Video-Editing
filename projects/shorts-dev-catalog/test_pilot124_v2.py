"""124 V2 CPU-only regressions. No raster images, jobs or captured files are made."""
import json
import math
import unittest
from unittest.mock import patch

import pilot124 as original
import pilot124_v2 as pilot
import score124 as score
from test_pilot124 import synthetic


class Axis:
    size=(1080,1080)
    mode='RGB'

    def __init__(self,inverted=False):
        self.inverted=inverted

    def getpixel(self,xy):
        x,y=xy
        if self.inverted:
            y=1079-y
        return pilot.COPPER if x==12 and 92<=y<96 else pilot.INK


def run_length(y,x0,x1,cy,r,left,right):
    """Closed capsule, integer row, pixel centres. Return half-open column bounds."""
    dy=y+.5-cy
    if abs(dy)>r:
        return left,left
    half=math.sqrt(max(0.,r*r-dy*dy))
    return max(left,math.ceil(x0-half-.5)),min(right,math.floor(x1+half-.5)+1)


def independent_counts(n,shot):
    # Count integer pixel centres by horizontal runs. Never use the continuous
    # area formula from the production verifier as a simulated observation.
    r=synthetic(n,shot)
    width=1080//len(r['meters'])
    area=r['area']
    area[40]=pilot.OVERHEAD
    area[0]-=pilot.OVERHEAD
    for j,meter in enumerate(r['meters']):
        cx,cy,k=score.lens(shot,j)
        x,_,tx,_,_,_=r['result']['metrics']
        u,v,radius,enabled=meter['trace']
        left,right=width*j,width*(j+1)
        counts=[0]*5
        moments=[0]*4
        for y in range(403,730):
            a,b=run_length(y,cx+x*k,cx+x*k,cy,3*k,left,right)
            c,d=run_length(y,cx+tx*k,cx+tx*k,cy-3*k,2*k,left,right)
            e,f=run_length(y,cx+u*k,cx+v*k,cy,max(radius*k,1.5),left,right) if enabled else (0,0)
            first,second,sweep=b-a,d-c,f-e
            ab=max(0,min(b,d)-max(a,c))
            ac=max(0,min(b,f)-max(a,e))
            bc=max(0,min(d,f)-max(c,e))
            abc=max(0,min(b,d,f)-max(a,c,e))
            for index,value in enumerate((first,second,ab,sweep,bc)):
                counts[index]+=value
            moments[0]+=first*(a+b)/2
            moments[1]+=first*(y+.5)
            moments[2]+=second*(c+d)/2
            moments[3]+=second*(y+.5)
            tagged=(first-ab-ac+abc,second-ab-bc+abc,ab-abc,sweep-ac-bc+abc,ac-abc,bc-abc,abc)
            area[40]-=sum(tagged)
            for code,value in enumerate(tagged,41):
                area[code]+=value
        meter['counts']=counts
        meter['observed']=[value for i in range(2)
                           for value in (moments[2*i]/counts[i],moments[2*i+1]/counts[i],
                                         math.sqrt(counts[i]/math.pi))]
    return r


class RailRevision(unittest.TestCase):
    def test_read_only_inputs_and_evidence(self):
        with patch.object(pilot,'guard',side_effect=AssertionError), \
             patch.object(pilot,'reserve',side_effect=AssertionError), \
             patch.object(pilot,'record',side_effect=AssertionError), \
             patch.object(pilot,'write_once',side_effect=AssertionError), \
             patch.object(pilot.subprocess,'Popen',side_effect=AssertionError):
            key,cfg,settings,data=pilot.prepare()
            previous,base,old_settings,old_data=original.prepare()
        self.assertEqual(key,pilot.digest(json.dumps(cfg,sort_keys=True).encode())[:16])
        self.assertEqual((cfg['previous'],previous),(pilot.PREVIOUS,)*2)
        self.assertNotEqual(key,previous)
        self.assertEqual((settings,data),(old_settings,old_data))
        self.assertEqual((cfg['count'],cfg['gameplayIncluded']),(263,False))
        self.assertEqual(cfg['entry'],'Yamyam124.Rail124.RunV2')
        self.assertEqual(cfg['baseDriver'],base['driver'])
        self.assertEqual(set(cfg['unity']),set(base['unity'])|set(pilot.staged))
        for name,checksum in base['unity'].items():
            self.assertEqual(cfg['unity'][name],checksum)
        self.assertEqual(len(list(pilot.FAILED.glob('*.png'))),0)
        self.assertEqual((pilot.FAILED/'trace.jsonl').stat().st_size,0)
        mesh=pilot.geometry((pilot.FAILED/'geometry.csv').read_text('utf-8-sig'))
        self.assertEqual((mesh['vertices'],mesh['triangles']),('932','638'))
        log=pilot.FAILED.with_suffix('.log').read_bytes()
        self.assertTrue(all(item in log for item in (b'Direct3D:',b'InvalidDataException: Missing overhead view',
                                                      b'Yamyam124.Rail124.Measure',b'Rail124.cs:64')))
        for attr in ('LAUNCH','ATTEMPT','LOG'):
            with patch.object(pilot,attr,'0'*64):
                self.assertRaises(AssertionError,pilot.check_previous,base)

    def test_shader_diff_and_unchanged_render(self):
        old=(pilot.P/'Rail124.shader.txt').read_text('utf8')
        new=(pilot.P/'Rail124_v2.shader.txt').read_text('utf8')
        a,b=new.index('    // Top-left'),new.index('o.uv=uv;')
        self.assertIn('float clipY=1-v.y/540;',new[a:b])
        self.assertIn('#if UNITY_UV_STARTS_AT_TOP\n      clipY=-clipY;\n    #endif',new[a:b])
        self.assertIn('o.pos=float4(v.x/540-1,clipY,depth,1);',new[a:b])
        restored=new[:a]+'    o.pos=float4(v.x/540-1,1-v.y/540,depth,1);'+new[b:]
        self.assertEqual(restored.replace('Rail124_v2"','Rail124"').strip(),old.strip())
        entry=(pilot.P/'Rail124_v2.cs.txt').read_text('utf8')
        for item in ('Root+"v2-"+key','Rail124_v2.shader','GL.Viewport(new Rect(0,0,1080,1080))',
                     'data[x+(1079-y)*1080]','Plan(s,result,0,mat)','RenderTexture.active=prior'):
            self.assertIn(item,entry)
        self.assertLess(entry.index('CheckAxesV2(s,mat,raw,path)'),entry.index('Render(s,serial++'))
        self.assertIs(pilot.check_trace,original.check_trace)
        self.assertIs(pilot.pixels,original.pixels)

    def test_projected_y_for_both_origins_and_original_missing_rows(self):
        for direct3d in (True,False):
            before=[]
            for y in range(1080):
                clip_y=1-(y+.5)/540
                def readback(clip):
                    return 1079-int((1-clip if direct3d else 1+clip)*540)
                self.assertEqual(readback(-clip_y if direct3d else clip_y),y)
                if 403<=y<730:
                    before.append(readback(clip_y))
            missing=set(range(403,730))-set(before)
            self.assertEqual(missing,set(range(677,730)) if direct3d else set())
            self.assertEqual(len(missing)*1080,57240 if direct3d else 0)

    def test_first_sample_boundary_and_centres(self):
        shot=next(score.pilot())
        old=json.loads(pilot.FAILED.with_suffix('.jsonl').read_text('utf-8-sig').splitlines()[0])
        self.assertEqual(shot,old)
        self.assertEqual((shot['id'],shot['tick'],shot['timeMilli']),(4,0,8000))
        first=independent_counts(0,shot)['meters'][0]
        self.assertEqual(first['predicted'],[371,588,78,540,510,52])
        axes=[403,729,353160,0,40,40,0,41,42,211,150,83,10,27,43]
        text=lambda v:','.join(map(str,v))
        self.assertEqual(pilot.orientation(text(axes))['centres'],[41,42])
        for j in range(len(axes)):
            bad=axes.copy()
            bad[j]+=1
            self.assertRaises(ValueError,pilot.orientation,text(bad))
        self.assertRaises(ValueError,pilot.orientation,text(axes[:-1]))

    def test_all_clocks_and_plan_masks_at_true_pixel_centres(self):
        rows=list(score.pilot())
        self.assertEqual(len(rows),263)
        self.assertEqual(len(score.KEYS),30)
        for n,s in enumerate(rows):
            with self.subTest(serial=n,cue=s['id']):
                r=independent_counts(n,s)
                pilot.check_trace(n,s,r)
                pilot.check_axis(Axis(),r)
                self.assertRaises(ValueError,pilot.check_axis,Axis(True),r)
                r['area'][40]-=1
                self.assertRaises(ValueError,pilot.check_axis,Axis(),r)
                r['area'][41]+=1
                self.assertRaises(ValueError,pilot.check_axis,Axis(),r)

    def test_unsupported_math_glyphs_in_two_guide_lines(self):
        face=pilot.guide.font(46)
        missing=bytes(face.getmask(chr(0x10ffff)))
        for ch in '≈−':
            self.assertEqual(bytes(face.getmask(ch)),missing)
        modified=set()
        for n,s in enumerate(score.pilot()):
            r=synthetic(n,s)
            old=pilot.guide.explanation(s,r)
            new=pilot.explanation(s,r)
            self.assertEqual(new[0],old[0])
            self.assertEqual(new[1],old[1].replace('≈','약').replace('−','-'))
            if new!=old:
                modified.add(s['id'])
                self.assertLessEqual(face.getlength(new[1]),1028)
                for c in set(new[1])-{' '}:
                    self.assertNotEqual(bytes(face.getmask(c)),missing)
        self.assertEqual(modified,{38,39,45,46,47,48})


if __name__=='__main__':
    unittest.main()
