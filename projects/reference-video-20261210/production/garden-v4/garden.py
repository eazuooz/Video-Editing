"""UE scene geometry. Loaded in the v2 builder's private namespace by native.py."""
def stone_material(name,base,wood=False):
    m=asset(name,'Materials',u.Material,u.MaterialFactoryNew())
    u.MaterialEditingLibrary.delete_all_material_expressions(m)
    wp=expr(m,u.MaterialExpressionWorldPosition)
    code="""float3 q=P*float3(.15,.15,.15);
float n=frac(sin(dot(floor(q*7.),float3(17.13,311.62,23.82)))*6753.);
float m=sin(q.x+sin(q.y))*sin(q.z+q.y)*.14+sin(q.z*.27+q.x*.8)*.065;
"""
    code+=('return C*(.84+.15*sin(q.z*7.+sin(q.x*.86)+sin(q.y*2.))+.08*n);' if wood else 'return C*(.76+.44*n+m);')
    prop(custom(m,code,{'P':wp,'C':color(m,base)}),'BASE_COLOR')
    prop(scalar(m,.61 if wood else .78),'ROUGHNESS')
    u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
    return m

def clayleaves():
    m=asset('M_Autumn','Materials',u.Material,u.MaterialFactoryNew())
    u.MaterialEditingLibrary.delete_all_material_expressions(m)
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);m.set_editor_property('two_sided',True)
    a=expr(m,u.MaterialExpressionTextureSample)
    a.texture=u.load_asset(A+'/Textures/tree_small_02_leaves_alpha_2k')
    prop(a,'OPACITY_MASK')
    tex=expr(m,u.MaterialExpressionTextureSample)
    tex.texture=u.load_asset(A+'/Textures/tree_small_02_leaves_diff_2k')
    wp=expr(m,u.MaterialExpressionWorldPosition)
    prop(custom(m,'return lerp(float3(.35,.018,.012),float3(1.,.39,.035),saturate(T.g*1.9+.16*sin(P.x*.036)+.1*sin(P.y*.035)));',{'T':tex,'P':wp}),'BASE_COLOR')
    prop(color(m,(.075,.009,.002)),'EMISSIVE_COLOR')
    u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
    return m


def environment(mode):
    global granite,ink,gold,bamboo,wood,light,red,plaster,grass
    rng=random.Random(161)
    granite=stone_material('GardenStone',(.32,.355,.32))
    ink=stone_material('Slate',(.032,.067,.078))
    gold=material('WarmMetal',(.8,.43,.145),metal=.73,rough=.32)
    wood=stone_material('Chestnut',(.21,.058,.027),True)
    red=stone_material('Vermilion',(.52,.072,.021),True)
    plaster=stone_material('LimePlaster',(.86,.70,.445))
    grass=stone_material('Moss',(.096,.185,.05))
    bamboo=material('Bamboo',(.41,.47,.104),rough=.35)
    light=material('LanternGlow',(.98,.47,.14),emissive=5.)
    autumn=clayleaves()
    tree=tech.tree_asset(globals())
    def maple(x,y,h,fall):
        tr=ED.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x,y,0),u.Rotator(yaw=rng.uniform(-170,170)))
        tr.set_actor_label('Maple grove');tr.static_mesh_component.set_static_mesh(tree)
        f=h/455;tr.set_actor_scale3d(u.Vector(f*1.2,f*1.2,f))
        if fall:tr.static_mesh_component.set_material(1,autumn)
    def stone(x,y,z,r):
        shape('Garden granite',(x,y,z),(r*.023,r*.014,r*.013),granite,'Sphere',u.Rotator(roll=16,yaw=rng.uniform(-90,90)))
    shape('Moss bank',(0,350,-19),(70,74,.35),grass)
    # Staggered flagstones with inset gaps.
    for j in range(-4,20):
        for i in range(-2,3):
            x=i*102+(j%2)*31
            shape('Paving slab',(x,j*64,-6+rng.uniform(-.38,0)),(.998,.619,.115),granite)
    for sign in [-1,1]:
        for i in range(12):
            maple(sign*rng.uniform(480,870),rng.uniform(230,2100),rng.uniform(550,1180),i%3!=0)
        for i in range(20):
            y=rng.uniform(-50,1500);x=sign*rng.uniform(299,520)
            stone(x,y,6,rng.uniform(24,77))
            shape('Moss cushion',(x+17,y-20,12),(.95,.89,.47),grass,'Sphere')
    for x in (-590,-350,230,530):maple(x,1550,1100,True)
    def roof(x,y,z,width,deep):
        # Paired sloping eaves, timber fascia and curved ends.
        for side in [-1,1]:
            shape('Glazed roof pitch',(x,y+side*deep*.23,z+deep*.09),(width/100,deep*.56/100,.16),ink,rot=u.Rotator(roll=side*21))
            shape('Eave beam',(x,y+side*deep*.47,z-6),(width/100,.18,.19),wood)
            shape('Gilt eave line',(x,y+side*deep*.49,z-3),(width/100,.08,.04),gold)
            for dx in [-1,1]:
                rod('Swept roof edge',(x+dx*(width*.5-62),y+side*deep*.47,z+3),(x+dx*(width*.5+8),y+side*deep*.47,z+39),10,ink)
        rod('Roof ridge',(x-width*.52,y,z+deep*.19),(x+width*.52,y,z+deep*.19),12,ink)
    # The real distant surface used in the occlusion demonstration.
    for floor in range(3):
        w=790-floor*162;z=250+floor*300
        shape('Paper screen hall',(0,1320,z-100),(w/100,4.1,2.52),plaster)
        for x in range(-int(w/2)+65,int(w/2),126):
            shape('Lacquer pillar',(x,1106,z-100),(.24,.26,2.72),red)
            shape('Screen frame',(x+60,1107,z-83),(.88,.09,1.53),wood)
            shape('Paper window',(x+60,1101,z-83),(.72,.07,1.38),light if floor==0 else plaster)
            for dx in [45,75]:shape('Lattice',(x+dx,1094,z-83),(.036,.06,1.41),wood)
            for dz in [-39,32]:shape('Lattice',(x+60,1094,z-83+dz),(.89,.075,.038),wood)
        shape('Pavilion beam',(0,1085,z+14),(w/100+.6,.43,.42),red)
        roof(0,1280,z+65,w+203,630-floor*40)
    for j in range(5):shape('Steps',(0,950+j*30,j*6),(6.6,.37,.13),granite)
    for x in [-255,255]:
        rod('Gate pillar',(x,742,0),(x,742,439),23,red)
        for z,r,hh,m in [(31,37,62,ink),(65,30,12,gold),(370,26,12,gold),(407,30,12,ink)]:
            shape('Pillar collar',(x,742,z),(r/50,r/50,hh/100),m,'Cylinder')
    shape('Lintel',(0,742,347),(6.5,.31,.3),red)
    roof(0,742,423,775,205)
    for x in (-202,202):
        rod('Hanging chain',(x,741,316),(x,741,398),2,gold)
        shape('Festival lantern',(x,741,271),(.48,.48,.86),light,'Sphere')
        for h in (236,306):shape('Bronze fitting',(x,741,h),(.31,.31,.115),ink,'Cylinder')
    for x,y,h in [(370,70,196),(-316,330,180),(234,588,154),(-202,860,164)]:
        garden_lamp(x,y,h)
    if mode not in ('interior','water_render'):
        # Timber-framed plaster wall with tiled ridge, inset battens and stone footing.
        shape('Plaster screen',(-135,75,53),(3.86,.31,1.06),plaster)
        shape('Stone footing',(-135,75,14),(3.92,.40,.28),granite)
        for z in [27,100]:shape('Cedar rail',(-135,75,z),(3.98,.39,.11),wood)
        for x in [-326,-244,-163,-81,52]:
            shape('Cedar stile',(x,75,61),(.13,.39,1.12),wood)
            shape('Bronze stud',(x,54,88),(.056,.03,.056),gold,'Sphere')
        for side in [-1,1]:
            shape('Tiled coping',(-135,75+side*12,113),(4.1,.32,.08),ink,rot=u.Rotator(roll=side*23))
            for x in range(-336,72,14):
                rod('Round tile',(x,75,121),(x,75+side*29,109),3.9,ink)
        rod('Wall ridge',(-348,75,122),(79,75,122),6,ink)
    if mode=='water_render':basin()
    return None

def garden_lamp(x,y,h):
    for z,r,t,m in [(9,35,18,ink),(24,28,12,granite),(h*.48,13,h-48,granite),(h-37,34,15,ink),(h-25,31,9,gold),(h+26,36,8,ink),(h+36,29,13,granite),(h+47,20,11,ink)]:
        shape('Octagonal garden lantern',(x,y,z),(r/50,r/50,t/100),m,'Cylinder')
    shape('Light behind paper',(x,y,h),(.43,.43,.5),light)
    for dx in [-21,21]:
        for dy in [-21,21]:rod('Lamp frame',(x+dx,y+dy,h-26),(x+dx,y+dy,h+27),3,wood)
    shape('Stone finial',(x,y,h+62),(.21,.21,.24),gold,'Sphere')
    lamp=ED.spawn_actor_from_class(u.PointLight,u.Vector(x,y-30,h));lamp.light_component.set_editor_property('intensity',34.);lamp.light_component.set_light_color(u.LinearColor(1,.5,.2,1));lamp.light_component.set_editor_property('attenuation_radius',310.)

def basin():
    # Revolved stone vessel around a radial mesh. The water is allowed to dip at the centre.
    dm=u.DynamicMesh()
    profile=[(0,0),(16,0),(32,6),(40,34),(41,59),(38,69),(33,73),(22,73),(17,66),(16,24),(0,9)]
    u.GeometryScript_Primitives.append_revolve_polygon(dm,u.GeometryScriptPrimitiveOptions(),u.Transform(),[u.Vector2D(x,y) for x,y in profile],u.GeometryScriptRevolveOptions(),132,112)
    vessel=tech.static_mesh(globals(),'ChiselledBasin',dm,granite)
    a=ED.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,350,0));a.static_mesh_component.set_static_mesh(vessel);a.set_actor_label('Carved stone water basin')
    for z,m,r in [(9,ink,151),(22,ink,167),(47,gold,174),(51,ink,174)]:
        shape('Basin moulding',(0,350,z),(r/50,r/50,.034),m,'Cylinder')
    for x in [-37,38]:
        rod('Bamboo support',(x,539,0),(x,539,146),10,bamboo)
        for z in [32,82,124]:rod('Joint',(x,539,z),(x,539,z+5),11,wood)
    rod('Bamboo crosspiece',(-69,538,112),(69,538,112),9,bamboo)
    rod('Bamboo inlet',(0,600,145),(0,448,115),11,bamboo)
    rod('Hollow end',(0,448,115),(0,446,114.6),8,ink)
