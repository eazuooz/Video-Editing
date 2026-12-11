"""Editable cinematic courtyard and native animation shots in a private UE project."""
from pathlib import Path
import json, math, random, traceback, sys
import unreal as u

W=Path('D:/YamyamProduction/reference-video-20261210/unreal-cinematic-v2')
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
import technical_scenes as tech
A='/Game/ShaderJourneyV2'
TOOLS=u.AssetToolsHelpers.get_asset_tools()
ED=u.EditorLevelLibrary
MESH='/Game/MC_Sample/Demo/Characters/MCUE5v2/Meshes/SKM_MCUE5v2'
IDLE='/Game/MC_Sample/Animations/Idle/am_Stand_Idle_03_LookAround'
REACH='/Game/MC_Sample/Animations/Idle/am_Stand_LookAt_05_PointRHand'

def asset(name,folder,cls,factory):
    path=A+'/'+folder+'/'+name
    return u.load_asset(path) or TOOLS.create_asset(name,A+'/'+folder,cls,factory)

def expr(m, cls, x=0, y=0):return u.MaterialEditingLibrary.create_material_expression(m,cls,x,y)
def link(a,out,b,inp):u.MaterialEditingLibrary.connect_material_expressions(a,out,b,inp)
def prop(a,name):u.MaterialEditingLibrary.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+name))
def scalar(m,value):
    n=expr(m,u.MaterialExpressionConstant);n.r=value;return n
def color(m,rgb):
    n=expr(m,u.MaterialExpressionConstant3Vector);n.constant=u.LinearColor(*rgb,1);return n
def custom(m,code,inputs,kind=u.CustomMaterialOutputType.CMOT_FLOAT3):
    n=expr(m,u.MaterialExpressionCustom);n.set_editor_property('code',code);n.set_editor_property('output_type',kind)
    sockets=[]
    for name in inputs:
        socket=u.CustomInput();socket.set_editor_property('input_name',name);sockets.append(socket)
    n.set_editor_property('inputs',sockets)
    for name,obj in inputs.items():link(obj,'',n,name)
    return n

def material(name,rgb,metal=0.,rough=.55,emissive=0.,wire=False):
    m=asset(name,'Materials',u.Material,u.MaterialFactoryNew())
    u.MaterialEditingLibrary.delete_all_material_expressions(m)
    m.set_editor_property('used_with_skeletal_mesh',True)
    c=color(m,rgb);prop(c,'BASE_COLOR');prop(scalar(m,rough),'ROUGHNESS');prop(scalar(m,metal),'METALLIC')
    if emissive:prop(custom(m,'return C*'+str(emissive)+';',{'C':c}),'EMISSIVE_COLOR')
    if wire:m.set_editor_property('wireframe',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);prop(c,'EMISSIVE_COLOR')
    u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
    return m

def import_texture(path,normal=False):
    name=Path(path).stem;destination=A+'/Textures/'+name
    obj=u.load_asset(destination)
    if not obj:
        task=u.AssetImportTask();task.filename=str(path);task.destination_path=A+'/Textures';task.destination_name=name;task.automated=True;task.save=True
        TOOLS.import_asset_tasks([task]);obj=u.load_asset(destination)
    if normal:obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);obj.set_editor_property('srgb',False)
    u.EditorAssetLibrary.save_loaded_asset(obj,False);return obj

def pbr(name,asset_id,floor=False):
    rows=json.loads((H/'texture-sources.json').read_text('utf8'))
    maps={r['kind']:import_texture(r['file'],r['kind']=='nor_dx') for r in rows if r['asset']==asset_id}
    m=asset(name,'Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m)
    wp=expr(m,u.MaterialExpressionWorldPosition);normal=expr(m,u.MaterialExpressionVertexNormalWS)
    tex=expr(m,u.MaterialExpressionTextureObject);tex.texture=maps['diff']
    # Centimetre-based world projection avoids stretched bricks on long walls.
    code='float3 w=pow(abs(N),8);w/=max(w.x+w.y+w.z,0.001);float3 a=Texture2DSample(T,TSampler,P.yz/180).rgb;float3 b=Texture2DSample(T,TSampler,P.xz/180).rgb;float3 c=Texture2DSample(T,TSampler,P.xy/180).rgb;return (a*w.x+b*w.y+c*w.z)*0.72;'
    prop(custom(m,code,{'P':wp,'N':normal,'T':tex}),'BASE_COLOR')
    prop(scalar(m,.29 if floor else .78),'ROUGHNESS');prop(scalar(m,.04),'METALLIC')
    n=expr(m,u.MaterialExpressionTextureSample);n.texture=maps['nor_dx'];n.sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL
    uv=custom(m,'return '+('P.xy' if floor else 'float2(P.x+P.y,P.z)')+'/180;',{'P':wp},u.CustomMaterialOutputType.CMOT_FLOAT2)
    link(uv,'',n,'Coordinates');prop(n,'NORMAL')
    u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False);return m

def shape(name,pos,scale,mat,kind='Cube',rot=None):
    a=ED.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),rot or u.Rotator())
    a.set_actor_label(name);a.set_actor_scale3d(u.Vector(*scale));a.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/'+kind));a.static_mesh_component.set_material(0,mat)
    return a

def rod(name,a,b,r,mat):
    va,vb=u.Vector(*a),u.Vector(*b);delta=vb-va;length=delta.length()
    actor=shape(name,tuple((x+y)/2 for x,y in zip(a,b)),(r/50,r/50,length/100),mat,'Cylinder')
    actor.set_actor_rotation(u.MathLibrary.make_rot_from_z(delta),False);return actor

def key_transform(seq,actor,points):
    actor.root_component.set_mobility(u.ComponentMobility.MOVABLE)
    binding=seq.add_possessable(actor);track=binding.add_track(u.MovieScene3DTransformTrack);section=track.add_section();section.set_range(0,seq.get_playback_end())
    channels=section.get_all_channels()
    scale=actor.get_actor_scale3d();previous_angles=None
    for frame,pos,rot in points:
        angles=[rot.roll,rot.pitch,rot.yaw]
        if previous_angles is not None:angles=[p+(a-p+180)%360-180 for a,p in zip(angles,previous_angles)]
        previous_angles=angles
        values=[*pos,*angles,scale.x,scale.y,scale.z]
        for channel,value in zip(channels,values):channel.add_key(u.FrameNumber(frame),float(value))
    return binding

def environment():
    brick=pbr('M_Brick','brick_wall_001');floor=pbr('M_Cobble','cobblestone_floor_04',True)
    stone=material('M_Sandstone',(.32,.27,.19),rough=.8);black=material('M_Iron',(.035,.047,.055),metal=.8,rough=.3)
    warm=material('M_Window',(.65,.30,.10),emissive=.8);dark=material('M_WindowDark',(.045,.10,.16),metal=.5,rough=.14)
    green=material('M_Leaves',(.055,.16,.06),rough=.65);bark=material('M_Bark',(.105,.05,.023),rough=.8)
    shape('Wet cobbled courtyard',(0,700,-18),(15,60,.35),floor)
    shape('Courtyard far facade',(0,3350,530),(16,2,10.6),brick)
    for x in range(-600,601,180):
        for z in (180,480,780):
            shape('Far facade window',(x,3245,z),(1.0,.10,1.4),dark)
            shape('Far facade sill',(x,3225,z-78),(1.18,.5,.12),stone)
    for side in (-1,1):
        shape('Raised pavement',(side*530,700,0),(3,40,.22),stone)
        for j in range(5):
            y=j*600;z=900+(j%3)*120
            shape('Brick building',(side*690,y,z/2),(4,5.75,z/100),brick)
            for h in (25,300,600,z):shape('Stone cornice',(side*480,y,h),(.5,5.95,.18),stone)
            for wy in (-180,0,180):
                for wz in (170,470,750):
                    if wz>z-70:continue
                    x=side*480
                    shape('Window recess',(x,y+wy,wz),(.12,1.07,1.52),black)
                    shape('Window glazing',(x-side*9,y+wy,wz),(.05,.88,1.32),warm if (j+wy//180+wz//300)%3==0 else dark)
                    shape('Window horizontal mullion',(x-side*14,y+wy,wz),(.12,.95,.035),black)
                    shape('Window vertical mullion',(x-side*14,y+wy,wz),(.12,.035,1.4),black)
                    shape('Window sill',(x-side*25,y+wy,wz-82),(.7,1.25,.10),stone)
            for corner in (-283,283):shape('Building corner trim',(side*474,y+corner,z/2),(.32,.18,z/100),stone)
        for y in (-50,850,1750):
            x=side*360
            rod('Lamp pedestal',(x,y,0),(x,y,330),6,black)
            shape('Lamp base',(x,y,15),(.25,.25,.3),black,'Cylinder')
            shape('Lamp cap',(x,y,353),(.42,.42,.12),black)
            shape('Lamp glass',(x,y,335),(.29,.29,.30),warm)
            lamp=ED.spawn_actor_from_class(u.PointLight,u.Vector(x,y,335));lamp.light_component.set_editor_property('intensity',90.);lamp.light_component.set_light_color(u.LinearColor(1,.55,.22,1));lamp.light_component.set_editor_property('attenuation_radius',650.)
        tree_mesh=tech.tree_asset(globals())
        for ty in (420,1480):
            x=side*420
            shape('Planter',(x,ty,24),(1.1,1.1,.48),stone,'Cylinder')
            tr=ED.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x,ty,30));tr.set_actor_label('CC0 scanned tree');tr.static_mesh_component.set_static_mesh(tree_mesh)
            size=tree_mesh.get_bounds().box_extent.z*2;scale=440/max(size,1);tr.set_actor_scale3d(u.Vector(scale,scale,scale))
    # Foreground obstruction is the same physical wall in all depth comparisons.
    wall=shape('Depth comparison low wall',(-145,75,60),(3.7,.35,1.2),brick)
    shape('Low wall cap',(-145,75,125),(3.85,.5,.12),stone)
    for y in (450,1250,2150):rod('Overhead cable',(-475,y,690),(475,y-100,640),1.0,black)
    sun=ED.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,1000,1600),u.Rotator(pitch=-23,yaw=-115,roll=0));sun.light_component.set_editor_property('intensity',3.0);sun.light_component.set_light_color(u.LinearColor(1,.78,.56,1));sun.light_component.set_editor_property('light_source_angle',3.)
    sky=ED.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,1000));sky.light_component.set_editor_property('intensity',.15)
    hdr=import_texture(W/'textures/spruit_sunrise_1k.hdr');sky.light_component.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP);sky.light_component.set_editor_property('cubemap',hdr);sky.light_component.set_editor_property('real_time_capture',False)
    sun.light_component.set_editor_property('atmosphere_sun_light',True)
    fill=ED.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1200),u.Rotator(pitch=-38,yaw=50,roll=0));fill.light_component.set_editor_property('intensity',.45);fill.light_component.set_light_color(u.LinearColor(.52,.68,1,1));fill.light_component.set_editor_property('cast_shadows',False)
    ED.spawn_actor_from_class(u.SkyAtmosphere,u.Vector())
    fog=ED.spawn_actor_from_class(u.ExponentialHeightFog,u.Vector(0,0,-50));fog.component.set_editor_property('fog_density',.007);fog.component.set_editor_property('fog_height_falloff',.25)
    return wall

def stage_lights():
    for pos,rot,intensity,col in [((0,-250,350),(-25,120,0),4,(.78,.9,1)),((0,350,300),(-20,-90,0),3,(1,.72,.45)),((0,-300,100),(-10,150,0),1.8,(.8,.9,1))]:
        a=ED.spawn_actor_from_class(u.DirectionalLight,u.Vector(*pos),u.Rotator(pitch=rot[0],yaw=rot[1],roll=0));a.light_component.set_editor_property('intensity',intensity);a.light_component.set_light_color(u.LinearColor(*col,1))
    floor=material('M_StageFloor',(.028,.042,.047),metal=.3,rough=.38)
    shape('Technical stage',(0,0,-7.5),(20,20,.15),floor)
    grid=material('M_StageGrid',(.055,.085,.10),rough=.7,emissive=.1)
    for x in range(-800,801,100):
        shape('Grid X',(x,0,.1),(.008,20,.004),grid)
        shape('Grid Y',(0,x,.1),(20,.008,.004),grid)

def character(seq,frames,mode):
    a=ED.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector(0,240 if mode in ('overview','occlusion','depth','order_far','order_near','postprocess','water_render') else 0,0),u.Rotator(pitch=0,yaw=200,roll=0));a.set_actor_label('Native sample character')
    c=a.skeletal_mesh_component;c.set_skeletal_mesh(u.load_asset(MESH));c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    clip=u.load_asset(REACH if mode in ('skinning','weights') else IDLE)
    assert clip.get_editor_property('skeleton')==c.skeletal_mesh.get_editor_property('skeleton')
    binding=seq.add_possessable(a);cb=seq.add_possessable(c);cb.set_parent(binding)
    track=cb.add_track(u.MovieSceneSkeletalAnimationTrack);s=track.add_section();s.set_range(0,frames)
    params=u.MovieSceneSkeletalAnimationParams();params.animation=clip;s.params=params
    if mode in ('solid','mesh','normal'):
        m=material('M_Character_'+mode,(.15,.65,.61) if mode=='mesh' else (.38,.45,.48),metal=.25,wire=mode=='mesh')
        for i in range(c.get_num_materials()):c.set_material(i,m)
    return a

def build(mode,frames):
    assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==(W/'Unreal').resolve()
    level=A+'/Levels/'+mode;u.EditorAssetLibrary.make_directory(A+'/Levels')
    if u.EditorAssetLibrary.does_asset_exist(level):
        ED.load_level(level)
        for a in ED.get_all_level_actors():
            if not isinstance(a,(u.WorldSettings,u.Brush)):ED.destroy_actor(a)
    else:ED.new_level(level)
    seq=asset(mode,'Sequences',u.LevelSequence,u.LevelSequenceFactoryNew());seq.set_display_rate(u.FrameRate(60,1));seq.set_playback_start(0);seq.set_playback_end(frames)
    for binding in seq.get_bindings():binding.remove()
    for track in seq.get_tracks():seq.remove_track(track)
    exterior=mode in ('overview','occlusion','depth','order_far','order_near','water_render','postprocess','interior')
    if exterior:environment()
    else:stage_lights()
    a=character(seq,frames,mode)
    if mode in ('overview','postprocess'):a.set_actor_location(u.Vector(70,-50,0),False,False)
    tech.setup(globals(),seq,frames,mode,a)
    if exterior:
        start=(240,-850,260);end=(180,-780,245);target=(70,-50,100)
        if mode in ('occlusion','depth','order_far','order_near'):start=end=(50,-520,195);target=(0,240,100)
        if mode=='interior':start=(330,-180,200);end=(330,210,200);target=(0,40,150)
        if mode=='water_render':start=(390,-250,380);end=(250,-180,330);target=(0,350,65)
    else:start=(430,-700,150);end=(400,-680,150);target=(0,0,100)
    camera=ED.spawn_actor_from_class(u.CineCameraActor,u.Vector(*start));camera.set_actor_label('Cinematic teaching camera')
    cc=camera.get_cine_camera_component();cc.set_editor_property('current_focal_length',38. if exterior else 55.)
    if mode=='interior':cc.set_editor_property('current_focal_length',22.)
    cc.set_editor_property('current_aperture',5.6);cc.filmback=u.CameraFilmbackSettings(sensor_width=36.,sensor_height=20.25)
    focus=cc.focus_settings;focus.focus_method=u.CameraFocusMethod.MANUAL;focus.manual_focus_distance=(u.Vector(*target)-u.Vector(*start)).length();cc.focus_settings=focus
    pp=cc.post_process_settings;pp.override_auto_exposure_method=True;pp.auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL;pp.override_auto_exposure_apply_physical_camera_exposure=True;pp.auto_exposure_apply_physical_camera_exposure=False;pp.override_auto_exposure_bias=True;pp.auto_exposure_bias=-.2 if exterior else -.35
    pp.override_bloom_intensity=True;pp.bloom_intensity=.35;pp.override_motion_blur_amount=True;pp.motion_blur_amount=0.;cc.post_process_settings=pp
    tech.camera_setup(globals(),camera,mode)
    points=[(0,start,u.MathLibrary.find_look_at_rotation(u.Vector(*start),u.Vector(*target))),(frames-1,end,u.MathLibrary.find_look_at_rotation(u.Vector(*end),u.Vector(*target)))]
    bind=key_transform(seq,camera,points);ct=seq.add_track(u.MovieSceneCameraCutTrack);cs=ct.add_section();cs.set_range(0,frames);bid=u.MovieSceneObjectBindingID();bid.set_editor_property('guid',bind.get_id());cs.set_camera_binding_id(bid)
    u.EditorAssetLibrary.save_loaded_asset(seq,False);ED.save_current_level()
    config=asset(mode+'_Capture','Capture',u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory())
    output=config.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);output.output_directory=u.DirectoryPath(str(W/'captures'/mode));output.output_resolution=u.IntPoint(1920,1080);output.use_custom_frame_rate=True;output.output_frame_rate=u.FrameRate(60,1);output.file_name_format='{frame_number}';output.zero_pad_frame_numbers=6;output.override_existing_output=True
    config.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase);config.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
    aa=config.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.spatial_sample_count=1;aa.temporal_sample_count=1;aa.engine_warm_up_count=32;aa.render_warm_up_count=8
    game=config.find_or_add_setting_by_class(u.MoviePipelineGameOverrideSetting);game.game_mode_override=u.MoviePipelineGameMode;game.cinematic_quality_settings=False
    u.EditorAssetLibrary.save_loaded_asset(config,False)
    row={'mode':mode,'level':level,'sequence':seq.get_path_name(),'config':config.get_path_name(),'frames':frames,'resolution':[1920,1080],'fps':60,'nativeClip':clip_path(mode),'sourceCharacter':MESH,'camera':{'start':start,'end':end,'target':target,'focalLength':cc.current_focal_length},'stage':'built-not-rendered'}
    (W/(mode+'-build.json')).write_text(json.dumps(row,indent=2),encoding='utf8');u.log('SHADER_BUILD_OK '+mode)

def clip_path(mode):return REACH if mode in ('skinning','weights') else IDLE

try:
    jobs=json.loads((W/'build-request.json').read_text('utf8'))
    for j in jobs:build(j['mode'],j['frames'])
except Exception:
    (W/'build-error.txt').write_text(traceback.format_exc(),encoding='utf8');raise
