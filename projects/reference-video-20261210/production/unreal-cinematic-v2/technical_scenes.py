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
                section.add_scalar_parameter_key(parameter,u.FrameNumber(f),value,'','',u.MovieSceneKeyInterpolation.LINEAR)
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
                uv=ex(m,u.MaterialExpressionTextureCoordinate);pr(cu(m,'float2 q=frac(U*12);float line=step(q.x,.04)+step(q.y,.04);return lerp(float3(U.x,U.y,.18),float3(.04,.04,.04),saturate(line));',{'U':uv}),'BASE_COLOR')
            pr(sc(m,.7),'ROUGHNESS');u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
            mesh=static_mesh(g,'MC_Reference_'+mode,dm,m)
        a=g['ED'].spawn_actor_from_class(u.StaticMeshActor,actor.get_actor_location(),actor.get_actor_rotation());a.set_actor_label('Real character geometry '+mode);a.static_mesh_component.set_static_mesh(mesh)
        override(a.static_mesh_component,m)
    elif mode=='skinning':
        m=mat('M_BoneMarkers',(.10,.80,.68),emissive=2)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('disable_depth_test',True);pr(sc(m,1.),'OPACITY');u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
        for bone in ['pelvis','spine_03','neck_01','head','upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r']:
            a=shape('Native bone '+bone,(0,0,0),(.05,.05,.05),m,'Sphere')
            a.attach_to_component(c,bone,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.KEEP_WORLD,False)
    elif mode=='effects':
        m=g['asset']('M_Dissolve','Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m);m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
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
        shape('Normal arrow tip',tip,(.08,.08,.15),mat('M_NormalArrowTip',(.1,.8,.68),emissive=1),'Cone',u.Rotator(pitch=90,yaw=0,roll=0))
        light=g['ED'].spawn_actor_from_class(u.PointLight,u.Vector(260,-5,95));light.light_component.set_editor_property('intensity',8000.);light.light_component.set_editor_property('attenuation_radius',700.)
        points=[]
        for j in range(61):
            angle=-math.pi/2+j/60*math.pi;lp=(70+190*math.cos(angle),190*math.sin(angle),125);points.append((round((frames-1)*j/60),lp,u.Rotator()))
        g['key_transform'](seq,light,points)
        marker=shape('Moving light marker',points[0][1],(.10,.10,.10),mat('M_LightMarker',(1,.58,.15),emissive=5),'Sphere');g['key_transform'](seq,marker,points)
    elif mode=='interior':
        # Ray/box intersection inside one flat plane, implemented in the material.
        m=g['asset']('M_InteriorMapping','Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m)
        uv=ex(m,u.MaterialExpressionTextureCoordinate);cam=ex(m,u.MaterialExpressionCameraVectorWS)
        code='float3 ro=float3((U-.5)*2,0);float3 rd=normalize(float3(V.y,-V.z,-max(abs(V.x),.05)));float3 inv=1.0/rd;float3 far=(sign(rd)*float3(1,1,2)-ro)*inv;float t=min(far.x,min(far.y,far.z));float3 h=ro+rd*t;float3 c=abs(h.z)>1.99?float3(.12,.32,.38):(abs(h.y)>.99?float3(.28,.16,.065):float3(.42,.28,.12));float shelf=step(abs(h.y+.35),.025);return c*(.6+.4*frac((h.x+1)*4))+shelf*.25;'
        n=cu(m,code,{'U':uv,'V':cam});pr(n,'BASE_COLOR');pr(cu(m,'return C*.5;',{'C':n}),'EMISSIVE_COLOR');u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
        shape('Flat interior-mapped window',(0,40,150),(.04,2.6,2.4),m)

def camera_setup(g,camera,mode):
    if mode!='depth':return
    m=g['asset']('M_LinearDepth','Materials',u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m);m.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
    n=g['expr'](m,u.MaterialExpressionSceneDepth);g['prop'](g['custom'](m,'return saturate(D/2400);',{'D':n}),'EMISSIVE_COLOR')
    u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
    cc=camera.get_cine_camera_component();pp=cc.post_process_settings;pp.weighted_blendables=u.WeightedBlendables(array=[u.WeightedBlendable(weight=1.,object=m)]);cc.post_process_settings=pp
