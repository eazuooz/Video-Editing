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
    prop(custom(m,'return lerp(float3(.10,.005,.15),float3(.96,.035,.32),saturate(T.g*1.9+.16*sin(P.x*.036)+.1*sin(P.y*.035)));',{'T':tex,'P':wp}),'BASE_COLOR')
    prop(color(m,(.15,.003,.045)),'EMISSIVE_COLOR')
    u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m,False)
    return m


def environment(mode):
    global granite,ink,gold,bamboo,wood,light,red,plaster,grass
    rng=random.Random(161)
    granite=stone_material('GardenStone',(.061,.11,.175))
    ink=stone_material('Slate',(.023,.035,.07))
    gold=material('WarmMetal',(.8,.43,.145),metal=.73,rough=.32)
    wood=stone_material('Chestnut',(.21,.058,.027),True)
    red=stone_material('Vermilion',(.52,.072,.021),True)
    plaster=stone_material('LimePlaster',(.86,.70,.445))
    grass=stone_material('Moss',(.022,.046,.06))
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

    cyan=material('IceLaser',(.009,.69,1.),emissive=8)
    pink=material('OrchidLaser',(1.,.009,.29),emissive=9)
    aqua=material('Glacier',(.006,.28,.41),metal=.4,rough=.22,emissive=1.2)
    wet=material('Basalt',(.046,.07,.115),metal=.47,rough=.20)
    steel=material('Gunmetal',(.091,.12,.17),metal=.84,rough=.24)
    def point(x,y,z,c,intensity,r):
        a=ED.spawn_actor_from_class(u.PointLight,u.Vector(x,y,z))
        l=a.light_component;l.set_editor_property('intensity',intensity)
        l.set_light_color(u.LinearColor(*c,1));l.set_editor_property('attenuation_radius',r)
        l.set_editor_property('cast_shadows',False)
    def arc(cx,y,cz,r,t0,t1,w,mat,n):
        for i in range(n):
            def spot(j):
                t=math.radians(t0+(t1-t0)*j/n)
                return (cx+r*math.cos(t),y,cz+r*math.sin(t))
            rod('Luminous arc',spot(i),spot(i+1),w,mat)
    # The standing portal is centred behind the player's silhouette.
    arc(-50,1060,109,222,-32,212,14,ink,50)
    arc(-50,1047,109,222,-32,212,5,cyan,50)
    arc(-50,1055,109,204,41,201,1.7,pink,35)
    arc(-50,1060,109,242,-19,73,2.5,pink,16)
    for j in range(0,185,5):
        a=math.radians(j)
        rod('Index pulse',(-50+235*math.cos(a),1046,109+235*math.sin(a)),(-50+(253 if j%30==0 else 244)*math.cos(a),1046,109+(253 if j%30==0 else 244)*math.sin(a)),1.8,cyan if j%30 else pink)
    for i in range(32):
        y=rng.uniform(1350,2900);x=rng.uniform(-1560,1560)
        maple(x,y,rng.uniform(740,1470),i%3!=0)
    for sign in (-1,1):
        for j in range(12):
            maple(sign*rng.uniform(350,760),rng.uniform(180,1380),rng.uniform(550,1040),sign>0 or j%3==0)
        for i in range(32):
            x=sign*rng.uniform(237,690);y=rng.uniform(30,1500);r=rng.uniform(32,126)
            stone(x,y,r*.17,r)
        for i in range(15):
            x=sign*rng.uniform(320,890);y=rng.uniform(430,1540);z=rng.uniform(250,690)
            rod('Crystal outcrop',(x,y,-5),(x+sign*rng.uniform(-85,110),y+60,z),rng.uniform(20,75),ink)
            rod('Crystal filament',(x,y-58,5),(x+sign*15,y,z*.95),rng.uniform(1,3),pink if sign==1 else cyan)
    for x in range(-5,6):
        stone(x*76,1390,40,100)
    # Rain-black stone path and irregular ground lights.
    for i in range(-5,18):
        for j in range(-2,3):
            shape('Obsidian path',(j*95+(i%2)*18,i*76,-5.8+rng.uniform(-.13,.12)),(.942,.752,.11),wet)
        for sign in (-1,1):
            if i%3:shape('Edge lights',(sign*205,i*76,.3),(.021,.66,.009),pink if sign==1 else cyan)
    for i in range(112):
        x=rng.uniform(-830,790);y=rng.uniform(400,1590);z=rng.uniform(30,420);r=rng.uniform(.011,.035)
        shape('Spore',(x,y,z),(r,r,r),pink if i%3 else cyan,'Sphere')
    for x,y,z,side in [(376,97,146,1),(-254,323,157,-1),(-375,620,199,-1),(242,650,89,1)]:
        # Crystals are viewed edge-on in close-up, with a floating light core.
        col=pink if side==1 else cyan
        for dx,h in [(-32,0),(31,-33),(9,32)]:
            foot=(x+dx*.22,y+dx*.3,17)
            tip=(x+dx,y+dx*.3,z+h)
            rod('Prism stem',foot,tip,6.1,steel)
            rod('Radiant tip',(tip[0]-dx*.18,tip[1],tip[2]-40),tip,6.4,col)
        for rr in (33,41):arc(x,y-18,z,rr,0 if rr==33 else 75,360 if rr==33 else 265,1.15,col,28)
        point(x,y-32,z-30,(1,.012,.24) if side==1 else (.012,.6,1),185,480)
    point(183,-110,178,(.045,.71,1),145,580)
    point(-147,26,200,(1,.024,.29),185,580)
    point(48,492,185,(.01,.53,1),265,620)
    point(-208,650,163,(1,.03,.46),310,830)
    point(-22,1130,160,(.016,.48,1),1000,1200)
    if mode not in ('interior','water_render'):
        # A continuous rock face across precisely the same depth-test pixel.
        shape('Rock wall',(-131,78,49),(3.73,.47,.99),granite)
        for i in range(9):
            x=35-i*44;h=[104,113,109,97,104,112,116,108,102][i]
            shape('Basalt rib',(x,75,h/2),(.43,.55,h/100),granite,rot=u.Rotator(yaw=rng.uniform(-5,5)))
            shape('Inlaid ridge',(x,74,h),(.43,.57,.033),steel)
            shape('Cyan vein',(x,46,h-6),(.39,.012,.024),cyan)
            if i%3==0:shape('Pink circuit',(x+12,46,46),(.014,.01,.62),pink)
            stone(x,32,5,18)
    if mode=='water_render':basin(cyan,pink,steel,wet)
    return None

def basin(cyan,pink,steel,wet):
    dm=u.DynamicMesh()
    profile=[(0,0),(16,0),(32,6),(40,34),(41,59),(38,69),(33,73),(22,73),(17,66),(16,24),(0,9)]
    u.GeometryScript_Primitives.append_revolve_polygon(dm,u.GeometryScriptPrimitiveOptions(),u.Transform(),[u.Vector2D(x,y) for x,y in profile],u.GeometryScriptRevolveOptions(),132,112)
    vessel=tech.static_mesh(globals(),'ChiselledBasin',dm,wet)
    a=ED.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,350,0));a.static_mesh_component.set_static_mesh(vessel);a.set_actor_label('Reflecting pool')
    for z,m,r in [(9,steel,151),(22,pink,167),(47,cyan,174),(51,steel,174),(63,cyan,171)]:
        shape('Pool moulding',(0,350,z),(r/50,r/50,.018 if m!=steel else .05),m,'Cylinder')
    for i in range(48):
        t=math.pi*i/24
        shape('Fine markings',(161*math.cos(t),350+161*math.sin(t),73.4),(.108 if i%6==0 else .05,.013,.009),pink if i%6==0 else cyan,rot=u.Rotator(yaw=i*7.5))
