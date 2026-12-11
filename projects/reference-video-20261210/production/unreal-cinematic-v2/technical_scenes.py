"""Observable shader experiments on the same native mesh and courtyard."""
import json, math
import unreal as u

def tree_asset(g):
    path=g['A']+'/Environment/Tree'
    mesh=u.load_asset(path)
    if mesh:return mesh
    task=u.AssetImportTask();task.filename=str(g['W']/'textures/tree_small_02/tree_small_02_2k.fbx');task.destination_path=g['A']+'/Environment';task.destination_name='Tree';task.automated=True;task.save=True
    options=u.FbxImportUI();options.import_as_skeletal=False;options.import_materials=True;options.import_textures=True;options.automated_import_should_detect_type=False;options.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
    options.static_mesh_import_data.combine_meshes=True;options.static_mesh_import_data.auto_generate_collision=False
    task.options=options;task.factory=u.FbxFactory();g['TOOLS'].import_asset_tasks([task])
    meshes=[u.load_asset(p) for p in task.imported_object_paths if isinstance(u.load_asset(p),u.StaticMesh)]
    assert len(meshes)==1,task.imported_object_paths
    mesh=meshes[0]
    if mesh.get_path_name().split('.')[0]!=path:u.EditorAssetLibrary.rename_asset(mesh.get_path_name(),path);mesh=u.load_asset(path)
    # Explicit cutout leaves, DirectX normal convention, no opaque leaf cards.
    for i,slot in enumerate(mesh.static_materials):
        label=str(slot.material_slot_name).lower();part='leaves' if 'leav' in label else 'branch' if 'branch' in label else ''
        name='M_Tree_'+(part or 'trunk');m=g['asset'](name,'Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m)
        stem='tree_small_02_'+(part+'_' if part else '')
        texpath=g['W']/'textures/tree_small_02/textures'/(stem+'diff_2k.'+('png' if part else 'jpg'))
        node=g['expr'](m,u.MaterialExpressionTextureSample);node.texture=g['import_texture'](texpath);g['prop'](node,'BASE_COLOR');g['prop'](g['scalar'](m,.8),'ROUGHNESS')
        if part=='leaves':
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);m.set_editor_property('two_sided',True);m.set_editor_property('opacity_mask_clip_value',.35)
            alpha=g['expr'](m,u.MaterialExpressionTextureSample);alpha.texture=g['import_texture'](g['W']/'textures/tree_small_02/textures/tree_small_02_leaves_alpha_2k.png');g['prop'](alpha,'OPACITY_MASK')
        u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False);mesh.set_material(i,m)
    u.EditorAssetLibrary.save_loaded_asset(mesh,False)
    (g['W']/'tree-import.json').write_text(json.dumps({'mesh':mesh.get_path_name(),'bounds':str(mesh.get_bounds()),'slots':[str(s.material_slot_name) for s in mesh.static_materials]}),encoding='utf8')
    return mesh

def param(g,m,name,value):
    n=g['expr'](m,u.MaterialExpressionScalarParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',value);return n

def animate_material(seq,actor,component,index,values,frames):
    actor_binding=next((b for b in seq.get_bindings() if b.get_name()==actor.get_name()),None)
    binding=seq.add_possessable(component)
    track=binding.add_track(u.MovieSceneComponentMaterialTrack)
    info=u.ComponentMaterialInfo();info.set_editor_property('material_slot_index',index);info.set_editor_property('material_type',u.ComponentMaterialType.INDEXED_MATERIAL);track.set_material_info(info)
    section=track.add_section();section.set_range(0,frames)
    for name,keys in values.items():
        for f,value in keys:
            if isinstance(section,u.MovieSceneComponentMaterialParameterSection):
                parameter=u.MaterialParameterInfo();parameter.set_editor_property('name',name)
                tick=seq.get_tick_resolution();display=seq.get_display_rate()
                tick_frame=round(f*tick.numerator/tick.denominator*display.denominator/display.numerator)
                section.add_scalar_parameter_key(parameter,u.FrameNumber(tick_frame),value,'','',u.MovieSceneKeyInterpolation.LINEAR)
            else:section.add_scalar_parameter_key(name,u.FrameNumber(f),value,u.MovieSceneKeyInterpolation.LINEAR)

def override(component,m):
    for i in range(component.get_num_materials()):component.set_material(i,m)

def static_mesh(g,name,dm,mat):
    path=g['A']+'/Meshes/'+name;mesh=u.load_asset(path)
    if not mesh:
        opts=u.GeometryScriptCreateNewStaticMeshAssetOptions();opts.enable_collision=False;opts.enable_nanite=False
        mesh,outcome=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts)
        assert mesh,outcome
    for i in range(max(1,len(mesh.static_materials))):mesh.set_material(i,mat)
    u.EditorAssetLibrary.save_loaded_asset(mesh,False);return mesh

def actual_mesh(g):
    dm=u.DynamicMesh();u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(u.load_asset(g['MESH']),dm,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD());return dm

def setup(g,seq,frames,mode,actor):
    c=actor.skeletal_mesh_component;mat=g['material'];ex=g['expr'];pr=g['prop'];cu=g['custom'];sc=g['scalar'];co=g['color'];shape=g['shape'];rod=g['rod']
    if mode in ('vertices','weights','uv'):
        actor.set_actor_hidden_in_game(True);data=json.loads((g['W']/'character-data.json').read_text('utf8'))
        if mode=='vertices':
            dm=u.DynamicMesh();opts=u.GeometryScriptPrimitiveOptions();selected=[];seen=set()
            for i,p in enumerate(data['positions']):
                if p is None:continue
                cell=tuple(round(x/2.4) for x in p)
                if cell in seen:continue
                seen.add(cell);selected.append(i)
                u.GeometryScript_Primitives.append_box(dm,opts,u.Transform(location=u.Vector(*p)),.7,.7,.7)
            m=mat('M_ActualPoints',(.16,.76,.69),emissive=.9)
            mesh=static_mesh(g,'MC_ActualVertexSample',dm,m)
            (g['W']/'point-selection.json').write_text(json.dumps({'mesh':g['MESH'],'sourceVertices':len(data['positions']),'shownVertexIds':selected,'spacingCm':2.4,'noInventedPositions':True}),encoding='utf8')
        else:
            dm=actual_mesh(g);m=g['asset']('M_Actual_'+mode,'Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m)
            if mode=='weights':
                bone=next(i for i,b in enumerate(data['bones']) if b['name']=='lowerarm_twist_01_r')
                colors=[]
                for row in data['weights']:
                    w=sum(v for b,v in row if b==bone);colors.append(u.LinearColor(.025+.91*w,.12+.53*(1-abs(w-.5)*2),.65*(1-w)+.06,1))
                u.GeometryScript_VertexColors.set_mesh_per_vertex_colors(dm,u.GeometryScript_List.convert_array_to_color_list(colors))
                n=ex(m,u.MaterialExpressionVertexColor);pr(n,'BASE_COLOR');pr(cu(m,'return C*0.35;',{'C':n}),'EMISSIVE_COLOR')
                select=sorted([(abs(sum(v for b,v in row if b==bone)-.65),i) for i,row in enumerate(data['weights']) if sum(v for b,v in row if b==bone)>.15])[0][1]
                (g['W']/'selected-weight.json').write_text(json.dumps({'vertex':select,'position':data['positions'][select],'bone':bone,'boneName':'lowerarm_twist_01_r','influences':[{'name':data['bones'][b]['name'],'weight':v} for b,v in data['weights'][select] if v>.0001]}),encoding='utf8')
            else:
                uv=ex(m,u.MaterialExpressionTextureCoordinate);pr(cu(m,'float2 q=frac(U*12);float edgeMask=step(q.x,.04)+step(q.y,.04);return lerp(float3(U.x,U.y,.18),float3(.04,.04,.04),saturate(edgeMask));',{'U':uv}),'BASE_COLOR')
            pr(sc(m,.7),'ROUGHNESS');u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
            mesh=static_mesh(g,'MC_Reference_'+mode,dm,m)
        a=g['ED'].spawn_actor_from_class(u.StaticMeshActor,actor.get_actor_location(),actor.get_actor_rotation());a.set_actor_label('Real character geometry '+mode);a.static_mesh_component.set_static_mesh(mesh)
        override(a.static_mesh_component,m)
    elif mode=='mesh':
        # Real sample topology, simplified for readable triangle edges at 1080p.
        actor.set_actor_hidden_in_game(True);dm=actual_mesh(g)
        u.GeometryScript_MeshSimplification.apply_editor_simplify_to_triangle_count(dm,3500)
        m=mat('M_ReadableMesh',(.06,.48,.39),wire=True)
        mesh=static_mesh(g,'MC_ReadableTriangleMesh',dm,m)
        a=g['ED'].spawn_actor_from_class(u.StaticMeshActor,actor.get_actor_location(),actor.get_actor_rotation());a.static_mesh_component.set_static_mesh(mesh)
    elif mode=='skinning':
        m=mat('M_BoneMarkers',(.10,.80,.68),emissive=2)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('disable_depth_test',True);pr(sc(m,1.),'OPACITY');u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
        bones=['pelvis','spine_03','neck_01','head','upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r']
        clip=u.load_asset(g['REACH']);opts=u.AnimPoseEvaluationOptions();opts.optional_skeletal_mesh=c.skeletal_mesh
        sampled={name:[] for name in bones};transform=actor.get_actor_transform()
        for frame in range(frames):
            pose=u.AnimPoseExtensions.get_anim_pose_at_time(clip,(frame/60.)%clip.sequence_length,opts)
            for bone in bones:
                p=u.AnimPoseExtensions.get_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD).translation
                p=transform.transform_location(p);sampled[bone].append((frame,(p.x,p.y,p.z),u.Rotator()))
        for bone in bones:
            a=shape('Native bone '+bone,sampled[bone][0][1],(.055,.055,.055),m,'Sphere')
            g['key_transform'](seq,a,sampled[bone])
        (g['W']/'native-bone-samples.json').write_text(json.dumps({'clip':g['REACH'],'fps':60,'worldPositions':{b:[p[1] for p in samples] for b,samples in sampled.items()},'source':'Evaluated native animation, no invented pose'}),encoding='utf8')
    elif mode=='effects':
        m=g['asset']('M_Dissolve','Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m);m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        m.set_editor_property('used_with_skeletal_mesh',True)
        p=ex(m,u.MaterialExpressionWorldPosition);progress=param(g,m,'Progress',0)
        mask=cu(m,'float n=frac(sin(dot(floor(P/5),float3(12.9898,78.233,33.719)))*43758.5453);return n-Q;',{'P':p,'Q':progress},u.CustomMaterialOutputType.CMOT_FLOAT1)
        pr(mask,'OPACITY_MASK');pr(co(m,(.08,.32,.38)),'BASE_COLOR');pr(cu(m,'return float3(1,.28,.035)*step(0,M)*step(M,.09)*4;',{'M':mask}),'EMISSIVE_COLOR')
        m.set_editor_property('opacity_mask_clip_value',0.);u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False);override(c,m)
        for i in range(c.get_num_materials()):animate_material(seq,actor,c,i,{'Progress':[(0,0.),(60,0.),(max(61,frames-60),1.),(frames-1,1.)]},frames)
    elif mode=='occlusion':
        m=mat('M_DepthTestDisabled',(.15,.36,.45),emissive=.4);m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('disable_depth_test',True);pr(sc(m,1.),'OPACITY');u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False);override(c,m)
    elif mode=='normal':
        # Same physical surface point; light moves, surface normal stays fixed.
        pos=(70,0,95);surface=shape('Sample surface',pos,(.12,1.05,1.05),mat('M_NormalPanel',(.4,.45,.48),rough=1))
        tip=(150,0,95);rod('N normal',pos,tip,1.2,mat('M_NormalArrow',(.1,.8,.68),emissive=1))
        shape('Normal arrow tip',tip,(.08,.08,.15),mat('M_NormalArrowTip',(.1,.8,.68),emissive=1),'Cone',u.Rotator(pitch=-90,yaw=0,roll=0))
        light=g['ED'].spawn_actor_from_class(u.PointLight,u.Vector(260,-5,95));light.light_component.set_editor_property('intensity',20.);light.light_component.set_editor_property('attenuation_radius',700.)
        points=[]
        for j in range(61):
            angle=-math.pi/2+j/60*math.pi;lp=(70+190*math.cos(angle),190*math.sin(angle),125);points.append((round((frames-1)*j/60),lp,u.Rotator()))
        g['key_transform'](seq,light,points)
        marker=shape('Moving light marker',points[0][1],(.10,.10,.10),mat('M_LightMarker',(1,.58,.15),emissive=5),'Sphere');g['key_transform'](seq,marker,points)
    elif mode=='water_render':
        actor.set_actor_hidden_in_game(True)
        evidence=json.loads((g['W']/'wave-compute.json').read_text('utf8'))
        tex=g['import_texture'](g['W']/'textures/compute-height-atlas.png')
        tex.set_editor_property('srgb',False);tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)
        tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS);tex.set_editor_property('filter',u.TextureFilter.TF_NEAREST)
        u.EditorAssetLibrary.save_loaded_asset(tex,False)
        m=g['asset']('M_ComputeHeightPlayback','Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m)
        m.set_editor_property('tangent_space_normal',False)
        t=ex(m,u.MaterialExpressionTextureObject);t.texture=tex
        uv=ex(m,u.MaterialExpressionTextureCoordinate);frame=param(g,m,'Frame',0)
        decode='float f=clamp(floor(F+.5),0,719);float2 tile=float2(fmod(f,32),floor(f/32));float2 pos=(tile*128+clamp(U,0,1)*127+.5)/float2(4096,2944);float2 rg=Texture2DSampleLevel(T,TSampler,pos,0).rg;float h=((rg.r*255*256+rg.g*255)/65535-.5)*'+str(evidence['range'])+';'
        pr(cu(m,decode+'return float3(0,0,h*12);',{'T':t,'U':uv,'F':frame}),'WORLD_POSITION_OFFSET')
        normal='float f=clamp(floor(F+.5),0,719);float2 tile=float2(fmod(f,32),floor(f/32));float2 q=clamp(U,0,1)*127;float2 offsets[4]={float2(-1,0),float2(1,0),float2(0,-1),float2(0,1)};float h[4];for(int k=0;k<4;k++){float2 p=(tile*128+clamp(q+offsets[k],0,127)+.5)/float2(4096,2944);float2 rg=Texture2DSampleLevel(T,TSampler,p,0).rg;h[k]=((rg.r*255*256+rg.g*255)/65535-.5)*'+str(evidence['range'])+';}return normalize(float3(-(h[1]-h[0])*12/4.7244,-(h[3]-h[2])*12/4.7244,1));'
        pr(cu(m,normal,{'T':t,'U':uv,'F':frame}),'NORMAL');pr(co(m,(.04,.18,.15)),'BASE_COLOR');pr(sc(m,.19),'ROUGHNESS');pr(sc(m,.15),'METALLIC')
        u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
        dm=u.DynamicMesh();u.GeometryScript_Primitives.append_rectangle_xy(dm,u.GeometryScriptPrimitiveOptions(),u.Transform(),300,300,127,127)
        mesh=static_mesh(g,'ComputeWaterGrid',dm,m);a=g['ED'].spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,350,65));a.static_mesh_component.set_static_mesh(mesh)
        animate_material(seq,a,a.static_mesh_component,0,{'Frame':[(0,0),(frames-1,frames-1)]},frames)
        rim=mat('M_PoolRim',(.2,.24,.22),rough=.4)
        shape('Pool base',(0,350,2),(3.4,3.4,.06),rim)
        for x in (-160,160):shape('Pool side',(x,350,46),(.16,3.4,.60),rim)
        for y in (190,510):shape('Pool end',(0,y,46),(3.4,.16,.60),rim)
        light=g['ED'].spawn_actor_from_class(u.RectLight,u.Vector(0,350,450),u.Rotator(pitch=-90,yaw=0,roll=0))
        light.light_component.set_editor_property('intensity',60.);light.light_component.set_editor_property('source_width',240.);light.light_component.set_editor_property('source_height',120.)
    elif mode=='interior':
        actor.set_actor_hidden_in_game(True)
        for scene_actor in g['ED'].get_all_level_actors():
            if scene_actor.get_actor_label() in ('Depth comparison low wall','Low wall cap'):
                scene_actor.set_actor_hidden_in_game(True)
        # Ray/box intersection inside one flat plane, implemented in the material.
        m=g['asset']('M_InteriorMapping','Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m)
        position=ex(m,u.MaterialExpressionWorldPosition);cam=ex(m,u.MaterialExpressionCameraVectorWS)
        code='''float3 ro=float3((P.y-40)/130,(150-P.z)/120,0);
float3 rd=normalize(float3(-V.y/130,V.z/120,-max(abs(V.x),.05)/130));
float3 inv=sign(rd+1e-7)/max(abs(rd),.0001);
float3 far=(sign(rd+1e-7)*float3(1,1,2)-ro)*inv;
float t=min(far.x,min(far.y,far.z));float3 h=ro+rd*t;
float3 c;
if(abs(h.z)>1.99){
  c=float3(.24,.43,.39);
  if(abs(h.x)<.62 && h.y>-.72 && h.y<.08){
    c=float3(.10,.065,.035);
    if(abs(h.x)<.55 && h.y>-.65 && h.y<.01){
      c=float3(.37,.65,.77);
      if(h.y>-.34+abs(h.x+.18)*.45)c=float3(.16,.32,.27);
      if(h.y>-.20+abs(h.x-.25)*.32)c=float3(.09,.20,.18);
    }
  }
  if(abs(h.x)<.78 && h.y>.29 && h.y<.89){
    float shelf=step(frac((h.y-.29)*5),.10);
    float book=frac((h.x+.78)*13);
    c=lerp(float3(.22,.11,.045),lerp(float3(.54,.22,.12),float3(.12,.34,.42),step(.5,book)),step(.10,book));
    c=lerp(c,float3(.09,.055,.025),shelf);
  }
}else if(abs(h.y)>.99){
  float checker=fmod(floor((h.x+1)*4)+floor((h.z+2)*4),2);
  c=h.y>0?lerp(float3(.28,.17,.075),float3(.42,.29,.14),checker):float3(.63,.59,.47);
}else c=float3(.49,.40,.25)*(1-.08*cos(h.z*12));
if(h.y>.91)c*=.40;
return c*(.75+.25*saturate((h.z+2)/2));'''
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        n=cu(m,code,{'P':position,'V':cam});pr(n,'EMISSIVE_COLOR');u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
        shape('Flat interior-mapped window',(0,40,150),(.04,2.6,2.4),m)
        rim=mat('M_InteriorWindowFrame',(.12,.07,.035),rough=.7)
        for z in (25,275):shape('Window horizontal frame',(4,40,z),(.12,2.8,.10),rim)
        for y in (-95,175):shape('Window vertical frame',(4,y,150),(.12,.10,2.6),rim)

def camera_setup(g,camera,mode):
    if mode!='depth':return
    m=g['asset']('M_LinearDepth','Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m);m.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
    n=g['expr'](m,u.MaterialExpressionSceneDepth);g['prop'](g['custom'](m,'return saturate(D/2400);',{'D':n}),'EMISSIVE_COLOR')
    u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
    cc=camera.get_cine_camera_component();pp=cc.post_process_settings;pp.weighted_blendables=u.WeightedBlendables(array=[u.WeightedBlendable(weight=1.,object=m)]);cc.post_process_settings=pp
