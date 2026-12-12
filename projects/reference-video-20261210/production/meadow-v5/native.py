"""Build a separate local UE map set. Never modify previous captures or shared assets."""
from pathlib import Path
import json,shutil,sys,subprocess as sp,os
HERE=Path(__file__).resolve().parent
V2=HERE.parent/'unreal-cinematic-v2'
sys.path.insert(0,str(V2))
import prepare as prep,render_film as mrq
OLD=prep.WORK
W=OLD.parent/'meadow-v5'
prep.WORK=mrq.WORK=W
prep.PROJECT=mrq.PROJECT=W/'Unreal/ShaderJourney.uproject'
prep.HERE=W/'job'
def setup():
    prep.setup()
    for folder in ['job','edit','textures','captures','logs']:(W/folder).mkdir(exist_ok=True)
    for folder in ['Environment','Materials','Textures']:
        old=OLD/'Unreal/Content/ShaderJourneyV2'/folder
        dest=W/'Unreal/Content/ShaderJourneyV2'/folder
        if not dest.exists():shutil.copytree(old,dest)
    for n in ['compute-heights.npy','compute-height-atlas.png','spruit_sunrise_1k.hdr']:
        target=W/'textures'/n
        if not target.exists():shutil.copyfile(OLD/'textures'/n,target)
    shutil.copyfile(OLD/'wave-compute.json',W/'wave-compute.json')
if __name__=='__main__' and sys.argv[1]=='setup':setup()


JOBS=dict(overview=480,water_render=480,order_near=241,occlusion=480,depth=241,interior=266)
def scripts():
    s=(V2/'build_film.py').read_text('utf8').replace(OLD.as_posix(),W.as_posix())
    lighting=s[s.index('    sun=ED.'):s.index('    return wall')]
    lighting=lighting.replace('intensity\',3.0','intensity\',1.15').replace('1,.78,.56,1','.32,.56,1,1').replace('intensity\',.15','intensity\',.18').replace('intensity\',.45','intensity\',.65').replace('.52,.68,1,1','1,.33,.72,1').replace("fog_density',.007","fog_density',.055")
    scene=(HERE/'neon.py').read_text('utf8').replace('    return None',lighting+'    return None')
    s=s[:s.index('def environment():')]+scene+'\n'+s[s.index('def stage_lights():'):]
    s=s.replace('if exterior:environment()','if exterior:environment(mode)')
    (W/'job/build_neon.py').write_text(s,'utf8')
    t=(V2/'technical_scenes.py').read_text('utf8')
    t=t[:t.index('        rim=mat(\'M_PoolRim')]+t[t.index('        light=g[\'ED\'].spawn_actor_from_class(u.RectLight'):]
    t=t.replace('append_rectangle_xy(dm,u.GeometryScriptPrimitiveOptions(),u.Transform(),300,300,127,127)','append_disc(dm,u.GeometryScriptPrimitiveOptions(),u.Transform(),151,320,104)').replace('ComputeWaterGrid','RadialSpring').replace('(.04,.18,.15)','(.017,.102,.17)')
    t=t.replace("uv=ex(m,u.MaterialExpressionTextureCoordinate);frame=param", """uv=cu(m,'return (P.xy-float2(0,350))/300.+.5;',{'P':ex(m,u.MaterialExpressionWorldPosition)},u.CustomMaterialOutputType.CMOT_FLOAT2);frame=param""")
    (W/'job/technical_scenes.py').write_text(t,'utf8')
def build(modes):
    scripts()
    prep.save(W/'build-request.json',[dict(mode=k,frames=JOBS[k]) for k in modes])
    prep.command('build_neon.py','build-'+'-'.join(modes))
    for k in modes:
        assert (W/(k+'-build.json')).is_file()
if __name__=='__main__':
    action=sys.argv[1];modes=sys.argv[2:] or list(JOBS)
    if action in ('build','all'):build(modes)
    if action in ('render','all'):
        for mode in modes:mrq.main(mode)
