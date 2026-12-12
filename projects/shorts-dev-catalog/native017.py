"""Entry point for an isolated Unreal Editor Python run. 017 original material trials."""
from pathlib import Path
import unreal as u, math,json,os,traceback
P=Path(os.environ['STUDIO017'])
read=lambda n:json.loads((P/n).read_bytes())
def log(s):
 with (P/'trace.txt').open('a',encoding='utf8') as f:f.write(str(s)+'\n')
def prop(obj,**kw):
 for k,v in kw.items():obj.set_editor_property(k,v)
 return obj
lib=u.MaterialEditingLibrary
assets=u.AssetToolsHelpers.get_asset_tools()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
V=u.Vector
C=u.LinearColor
def color(h):return C(*[((int(h[j:j+2],16)/255+.055)/1.055)**2.4 for j in (0,2,4)],1)
spec=read('doll.json');inputs=read('inputs.json')
def node(mat,kind,x,y,**kw):
 return prop(lib.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y),**kw)
def create(name):
 m=assets.create_asset('M_'+name,'/Game/Study',u.Material,u.MaterialFactoryNew())
 return prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
def material(name):
 log('start '+name)
 m=create(name);cfg=inputs['checks'][name]
 if name=='shade':
  prop(m,shading_model=u.MaterialShadingModel.MSM_DEFAULT_LIT)
  black=node(m,'Constant',-450,-250,r=0.)
  for propid in (u.MaterialProperty.MP_BASE_COLOR,u.MaterialProperty.MP_SPECULAR):assert lib.connect_material_property(black,'',propid)
 if name=='shell':prop(m,two_sided=True,blend_mode=u.BlendMode.BLEND_MASKED)
 if name=='border':prop(m,material_domain=u.MaterialDomain.MD_POST_PROCESS)
 code=(P/cfg['node']).read_text('utf8')
 if name=='shade':
  cfg['inputs'].update(dict(Forehead='float',ShowEye='float',Eye='float3'))
  code=code.replace('return result +', (P/'paint017.hlsl.txt').read_text('utf8')+'\nreturn result +')
 if name=='border':code=code.replace('return lerp(SceneColor', (P/'edges017.hlsl.txt').read_text('utf8')+'\nreturn lerp(SceneColor')
 custom=node(m,'Custom',-400,30,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,inputs=[prop(u.CustomInput(),input_name=k) for k in cfg['inputs']])
 for i,(k,ty) in enumerate(cfg['inputs'].items()):
  kind={'WorldNormal':'VertexNormalWS' if name=='shell' else 'PixelNormalWS','ToCamera':'CameraVectorWS','UV':'TextureCoordinate'}.get(k)
  xy=(-900,i*170)
  if name=='border':
   v=scene_sample(m,k,i)
  elif kind:v=node(m,kind,*xy)
  elif ty=='float':v=node(m,'ScalarParameter',*xy,parameter_name=k,default_value=0.0)
  else:v=node(m,'VectorParameter',*xy,parameter_name=k,default_value=C(1,1,1,1))
  assert lib.connect_material_expressions(v,'',custom,k),k
 if name=='shell':
  assert lib.connect_material_property(custom,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
  sign=node(m,'TwoSidedSign',-720,-370)
  invert=node(m,'OneMinus',-450,-370)
  assert lib.connect_material_expressions(sign,'',invert,'')
  assert lib.connect_material_property(invert,'',u.MaterialProperty.MP_OPACITY_MASK)
  ink=node(m,'VectorParameter',-450,-500,parameter_name='Ink',default_value=color('23112e'))
  assert lib.connect_material_property(ink,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 else:assert lib.connect_material_property(custom,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 lib.recompile_material(m)
 assert u.EditorAssetLibrary.save_loaded_asset(m,False)
 log('saved '+name)
 return m
def spawn(cls,pos,rot=None):
 return actors.spawn_actor_from_class(cls,V(*pos),rot or u.Rotator(),False)
def shape(name,pos,scale,roll,mat):
 actor=spawn(u.StaticMeshActor,pos,u.Rotator(roll=roll));actor.set_actor_label(name)
 comp=actor.static_mesh_component
 comp.set_mobility(u.ComponentMobility.MOVABLE)
 comp.set_static_mesh(sphere)
 actor.set_actor_scale3d(V(*scale));comp.set_material(0,mat)
 mi=comp.create_dynamic_material_instance(0,mat)
 return actor,bind(actor,mat,mi)
bindings={}
def bind(a,parent,mi):
 bindings[a]=(parent,mi,{})
 return mi
def params(mi,**kwargs):
 for parent,instance,values in bindings.values():
  if mi==instance:values.update(kwargs);break
 for n,x in kwargs.items():
  if isinstance(x,(int,float)):mi.set_scalar_parameter_value(n,float(x))
  else:mi.set_vector_parameter_value(n,x)
def scene_sample(m,k,i):
 xy=(-1070,i*370)
 if k=='InkColor':return node(m,'Constant3Vector',*xy,constant=color('2f182e'))
 if k=='Opacity':return node(m,'Constant',*xy,r=1.0)
 depth='Depth' in k
 kind='PPI_SCENE_DEPTH' if depth else 'PPI_POST_PROCESS_INPUT0' if k=='SceneColor' else 'PPI_WORLD_NORMAL'
 sample=node(m,'SceneTexture',*xy,scene_texture_id=getattr(u.SceneTextureId,kind))
 if k in ('NormalD','NormalR','DepthD','DepthR'):
  # Pass an actual scene-texture reference to retain the required buffer in the graph.
  index='1' if depth else '8'
  offset='1,0' if k.endswith('R') else '0,1'
  hlsl=f'float2 uv = GetDefaultSceneTextureUV(Parameters,{index}); return SceneTextureLookup(uv+float2({offset})*View.BufferSizeAndInvSize.zw,{index},false).rgb;'
  cn=node(m,'Custom',-790,i*370,code=hlsl,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,inputs=[prop(u.CustomInput(),input_name='SourceTexture')])
  assert lib.connect_material_expressions(sample,'',cn,'SourceTexture')
  sample=cn
 out=node(m,'ComponentMask',-570,i*370,r=True,g=not depth,b=not depth,a=False)
 assert lib.connect_material_expressions(sample,'',out,'')
 return out
def save_flat():
 mat=create('flat')
 c=node(mat,'VectorParameter',-400,0,parameter_name='Paint',default_value=color('cedbe2'))
 assert lib.connect_material_property(c,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 lib.recompile_material(mat)
 assert u.EditorAssetLibrary.save_loaded_asset(mat,False)
 return mat
def simple(name,mesh,pos,scale,mat,rot=None):
 a=spawn(u.StaticMeshActor,pos,rot);a.set_actor_label(name)
 comp=a.static_mesh_component;comp.set_mobility(u.ComponentMobility.MOVABLE)
 geo=u.load_asset('/Engine/BasicShapes/'+mesh if mesh!='Cube' else '/Game/LevelPrototyping/Meshes/SM_Cube')
 assert geo
 comp.set_static_mesh(geo)
 if mesh=='Cube':
  log(('vertex count',u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_number_verts(geo,0)))
  bounds=geo.get_bounds()
  xyz=lambda v:(v.x,v.y,v.z)
  scale=[50*j/s for j,s in zip(scale,xyz(bounds.box_extent))]
  a.set_actor_location(V(*[v-o*s for v,o,s in zip(pos,xyz(bounds.origin),scale)]),False,True)
  log((name,xyz(bounds.origin),xyz(bounds.box_extent),scale))
 a.set_actor_scale3d(V(*scale))
 comp.set_material(0,mat)
 return a,bind(a,mat,comp.create_dynamic_material_instance(0,mat))
def put(a,pos,scale,roll=0,yaw=0):
 a.set_actor_location_and_rotation(V(*pos),u.Rotator(roll=roll,yaw=yaw),False,True)
 a.set_actor_scale3d(V(*scale))
def setup():
 global sphere,scene,cam,rt,parts,mat,outline,dark,waves,water,canopy,ground,decor,beams
 log(u.SystemLibrary.get_engine_version())
 assert levels.new_level('/Game/Study/Studio017',False)
 global world
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 sphere=u.load_asset('/Engine/BasicShapes/Sphere')
 assert sphere
 mat,outline,waves,dark=[material(n)for n in ['shade','shell','pond','border']]
 flat=save_flat()
 parts=[]
 for i,origin in enumerate(spec['origins']['twins']):
  for p in spec['parts']:
   paint=p['paint'];light,cold=spec['colorsSRGB'][paint]
   pos=[a+b for a,b in zip(origin,p['cm'])];tag=str(i)+'_'+p['id']
   a,mi=shape(tag,pos,p['scale'],p['roll'],mat)
   params(mi,LightTint=color(light),ColdShadow=color(cold),WarmShadow=color('c15529' if paint=='skin' else '80312a'),IsHair=paint=='hair',IsSkin=paint=='skin',Bands=i,FaceFront=C(-1,0,0,1),HairAxis=C(0,1,0,1),ToSun=C(-1,0,0,1))
   shell=None
   if i==0 and p['id'] in ('head','jacket','collarL','collarR','sleeveL','sleeveR','lockR','lockL','crown','bun','bob','nose'):
    shell=shape('inside_out_'+tag,pos,p['scale'],p['roll'],outline)
    params(shell[1],FrameHeight=1080,TanHalfAngle=math.tan(math.radians(20)),CameraFront=C(1,0,0,1))
   parts.append((a,mi,p,i,shell))
 ground,bg=simple('studio wall','Cube',(600,0,0),(.25,5,5),flat)
 params(bg,Paint=color('93c9d5'))
 decor=[]
 for j in [-1,1]:
  circle,c=shape('inlay'+str(j),(534,90*j,2),(.15,1.65,1.65),0,flat)
  params(c,Paint=color('bbebeb'));decor.append(circle)
 water,tide=simple('wave layers','Plane',(427,0,0),(3.2,3.2,1),waves,u.Rotator(pitch=90))
 params(tide,DeepWater=color('125979'),ShallowWater=color('3aa6b4'),Foam=color('bbead9'))
 water=(water,tide)
 roof,pig=simple('awning','Cube',(167,0,61),(.95,1.18,.09),flat)
 params(pig,Paint=color('ce572e'));canopy=(roof,roof.get_actor_location()-V(167,0,61))
 beams=[]
 for j in range(3):
  shaft,c=simple('ray_'+str(j),'Cylinder',(0,0,-300),(.02,.02,.12),flat)
  params(c,Paint=C(3.,.76,.004,1))
  cap,c=simple('arrow_'+str(j),'Cone',(0,0,-300),(.06,.06,.08),flat)
  params(c,Paint=C(3.,.76,.004,1))
  beams.append((shaft,cap))
 log('stage complete')
 scene=spawn(u.SceneCapture2D,(0,0,0));cam=scene.capture_component2d
 rt=u.RenderingLibrary.create_render_target2d(world,1080,1080,u.TextureRenderTargetFormat.RTF_RGBA8_SRGB,C(0,0,0,1))
 prop(cam,post_process_blend_weight=1.0,always_persist_rendering_state=True,capture_every_frame=False,capture_on_movement=False,fov_angle=40.0,texture_target=rt,capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
 log('capture configured')
 for j,(cue,t) in enumerate([(3,.07),(4,.86),(5,.05),(5,.84),(6,.81),(7,.39),(8,.8),(9,.0),(9,.97),(10,.72),(11,.04),(11,.97),(12,.4),(14,.02),(14,.99),(15,.56),(16,.95),(17,.08),(17,.99),(18,.6),(19,.45),(20,.98),(21,.0),(21,.86),(22,.42),(22,.84),(23,.04),(23,.47),(23,.98),(24,.73),(25,.08),(25,.76),(26,.92),(4,.4),(4,.4)]):
  trace=pose(cue,t,[.21,.45][j-33] if j>=33 else .85 if cue==23 else 1.35 if 14<=cue<=22 else j*.36)
  cam.capture_scene()
  u.RenderingLibrary.export_render_target(world,rt,str(P/'frames'),f'{j:03}.png')
  log(json.dumps([j,cue,t,trace]))
 snapshots()
 (P/'done.json').write_text(json.dumps(dict(engine=u.SystemLibrary.get_engine_version(),count=j+1)),encoding='utf8')
def sat(t):
 t=max(0,min(t,1))
 return t*t*(3-2*t)
def pose(cue,f,secs):
 twins=cue<=9
 pond=10<=cue<=12
 enabled=cue in (21,22)
 c=sat((f-.08)/.72)
 x=251 if twins else 184
 if cue==16:x+=184*sat(f)
 if cue in (19,20):x=135
 if cue in (24,25):x=151
 if cue==26:x=151+33*c
 angle={3:-62+110*sat(f),4:48-80*c,5:-32+80*c,6:48-110*c,7:-62+98*c,8:36-74*c,9:-38-15*c,19:-60,20:-60,24:-74+32*c,25:-42+86*c}.get(cue,30*math.sin(secs*.85))
 if 14<=cue<=18:angle=-24.
 t=math.radians(angle)
 if cue in (21,22):sun=C(-.7,.53,1,1)
 else:sun=C(-math.cos(t),math.sin(t),.48 if cue>=8 else 0.,1.)
 # Test a ray from the head against the same rectangular roof that is rendered.
 yroof=142*(1-c) if cue==21 else 0
 canopy[0].set_actor_location(V(167,yroof,61 if enabled else 500)+canopy[1],False,True)
 z=11 if cue not in (19,20,24,25) else -1
 dy=0
 collision=False
 if enabled:
  u0=(56.5-z)/sun.b
  collision=u0>0 and abs(x+sun.r*u0-167)<=47.5 and abs(dy+sun.g*u0-yroof)<=59
 roofmix=float(collision and cue==22 and f>.46)
 face=c if cue==20 else float(21<=cue<=23)
 water[0].set_actor_location(V(427 if pond else 799,0,0),False,True)
 params(water[1],Seconds=secs,SecondLayer=c if cue==11 else float(cue==12))
 for j,a in enumerate(decor):put(a,(534,90*(j*2-1) if twins else 0,2),(.15,1.65 if twins else 3,1.65 if twins else 3))
 detect=1. if cue in (18,19) else sat((f-.25)*2) if cue==17 else (1.-c if cue==20 else 0.)
 if detect>.5:cam.add_or_update_blendable(dark,1.0)
 else:cam.remove_blendable(dark)
 blink=0 if cue==23 else sat(1-abs((secs+1.5)%3.9-1.95)/.15)
 yaw=0 if twins or cue in (19,20,21,22,23) else math.sin(secs*1.5)*8
 for i,(shaft,tip) in enumerate(beams):
  if i<2 and cue in (4,5,6,7):
   d=V(*spec['cheek']['normal']);start=V(*spec['origins']['twins'][i])+V(*spec['cheek']['at']);length=23.*(sat(f*3) if cue==4 else 1)
  elif i==2 and cue==22:
   d=V(sun.r,sun.g,sun.b);length=(56.5-z)*d.length()*sat(f*2.7)
   d=d/d.length();start=V(x,0,z)
  else:length=0
  if length<5:
   for actor in (shaft,tip):actor.set_actor_location(V(-300,0,0),False,True)
  else:
   size=6.0 if twins else 4.5
   rot=u.MathLibrary.make_rot_from_z(d)
   for a0,s0,k0 in [(shaft,(.022,.022,max(.005,(length-size)/100)),max(.25,(length-size)/2)),(tip,(.057,.057,size/100),length-size)]:
    a0.set_actor_location_and_rotation(start+d*k0,rot,False,True)
    a0.set_actor_scale3d(V(*s0))
 rad=math.radians(yaw)
 for a,mi,p,i,shell in parts:
  if i and not twins:
   a.set_actor_location(V(-300,0,0),False,True)
   continue
  name=p['id'];paint=p['paint'];head=p['parent']=='skull'
  tilt=yaw if head else 0
  X,Y,Z=p['cm'];scale=p['scale'][:]
  if name.startswith(('pupil','glint','eye','iris')):
   Z=2+(Z-2)*(1-blink)
   scale[2]*=1-.94*blink
   if name.startswith(('iris','pupil','glint')):Y+=.32*math.sin(secs*2)
  if name.startswith('sleeve'):
   Y*=.93;scale[1]*=1.15
  if head:X,Y=X*math.cos(rad)-Y*math.sin(rad),Y*math.cos(rad)+X*math.sin(rad)
  if cue==23 and name=='bang4':
   Z-=9.5;scale[2]*=1.32;X-=9;Y-=5.7
  orgx=x if not pond else 235+(40*c if cue==10 else 40.)
  orgy=spec['origins']['twins'][i][1] if twins else (-38*c if cue==10 else -38 if pond else 0.)
  orgz=z+(0 if twins or enabled else (.75 if head else .42)*math.sin(secs*2))
  pos=(orgx+X,orgy+Y,orgz+Z)
  put(a,pos,scale,p['roll'],tilt)
  gloss=(c if cue in (8,25) else 1 if cue>=9 and cue!=24 else 0) if paint in ('metal','hair') else 0
  cold=spec['colorsSRGB'][paint][1]
  if paint=='skin' and cue<10:cold='875097'
  if cue==23:
   if name=='eyeR':eye=C(*pos,1)
   if name=='head':params(mi,Forehead=sat(f*3.1))
   if name=='bang4':params(mi,Eye=eye,ShowEye=sat((f-.48)*3))
  elif name in ('bang4','head'):params(mi,Forehead=0,ShowEye=0)
  params(mi,ColdShadow=color(cold),ToSun=sun,Bands=i if twins else 1,Gloss=gloss*.66,Evening=c if cue==9 else 0,RimWeight=(c if cue==26 and paint in ('hair','denim') else 0),FaceMode=face,FaceFront=C(-math.cos(rad),-math.sin(rad),0,1),RoofHit=roofmix)
  if shell:
   b,inst=shell
   line=cue>=14 and name!='nose' and (cue<19 or paint!='skin')
   if line:
    put(b,pos,scale,p['roll'],tilt)
    width=4 if paint=='skin' else (9 if paint=='denim' else 5)
    w=(6*c if cue==14 else width)
    params(inst,Ink=color('63282b' if paint=='skin' else '101b43' if paint=='denim' else '23112e'),SceneDistance=pos[0],PixelWidth=max(w,.01))
   else:b.set_actor_location(V(-300,0,0),False,True)
 return dict(x=x,sun=angle,outline=detect,hit=collision,shaded=roofmix,blink=blink,yaw=yaw)
def snapshots():
 # Persist editable pose studies, without a transient render target or a dynamic material.
 prop(cam,texture_target=None)
 library={}
 for shot,cue,f in [(1,5,.72),(2,12,.56),(3,18,.26),(4,22,.92),(5,26,.9)]:
  pose(cue,f,1.35)
  for actor,(parent,inst,params0) in bindings.items():
   active=actor.get_actor_location().x>0
   actor.set_actor_hidden_in_game(not active)
   chosen=parent
   if active:
    key=(parent.get_name(),tuple((k,float(v) if isinstance(v,(float,int)) else (v.r,v.g,v.b,v.a))for k,v in params0.items()))
    if key not in library:
     chosen=assets.create_asset('MI_D'+str(shot)+'_'+str(len(library)),'/Game/Study/Palette',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
     lib.set_material_instance_parent(chosen,parent)
     for k,v in params0.items():
      if isinstance(v,(int,float)):lib.set_material_instance_scalar_parameter_value(chosen,k,float(v))
      else:lib.set_material_instance_vector_parameter_value(chosen,k,v)
     lib.update_material_instance(chosen)
     assert u.EditorAssetLibrary.save_loaded_asset(chosen,False)
     library[key]=chosen
    chosen=library[key]
   actor.static_mesh_component.set_material(0,chosen)
  assert u.EditorLoadingAndSavingUtils.save_map(world,'/Game/Study/D'+str(shot))
  log('stored D'+str(shot)+' '+str(len(library)))
try:setup()
except BaseException:
 log(traceback.format_exc())
 raise
