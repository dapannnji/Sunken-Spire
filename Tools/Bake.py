"""Build UE assets for the procedural meshes. Set SPIRE_REBAKE=1 after editing."""
import os, unreal as u
lib=u.EditorAssetLibrary
ed=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/Art'
if not lib.does_directory_exist(dest):lib.make_directory(dest)
def tex(name,linear,kind=None,ext='tga'):
    path=dest+'/'+name
    if not lib.does_asset_exist(path) or os.getenv('SPIRE_TEXTURES')=='1':
        u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.Texture 0')
        job=u.AssetImportTask()
        job.set_editor_property('factory',u.TextureFactory())
        for k,v in dict(filename=os.path.join(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()),'Tools',name+'.'+ext),automated=True,destination_path=dest,replace_existing=True,save=True).items():
            job.set_editor_property(k,v)
        tools.import_asset_tasks([job])
    obj=lib.load_asset(path)
    assert obj,name
    obj.set_editor_property('srgb',not linear)
    if kind=='normal':
        obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
        lib.save_loaded_asset(obj)
        return obj
    if linear:obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    lib.save_loaded_asset(obj)
    return obj

def build(name,sky=False):
    path=dest+'/'+name
    if lib.does_asset_exist(path):
        if not set(os.getenv('SPIRE_REBAKE','').split(',')).intersection(('1',name)):return
        m=lib.load_asset(path)
        ed.delete_all_material_expressions(m)
    else:m=tools.create_asset(name,dest,u.Material,u.MaterialFactoryNew())
    m.set_editor_property('two_sided',True)
    def node(typ,x,y,**params):
        v=ed.create_material_expression(m,getattr(u,'MaterialExpression'+typ),x,y)
        for k,value in params.items():v.set_editor_property(k,value)
        return v
    def output(v,prop):
        assert ed.connect_material_property(v,'',getattr(u.MaterialProperty,'MP_'+prop)),prop
    def custom(prop,y,code,**mapping):
        pins=[]
        for key in mapping:
            p=u.CustomInput()
            p.set_editor_property('input_name',key)
            pins.append(p)
        expr=node('Custom',-450,y,description=prop,inputs=pins,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1 if prop in ['METALLIC','ROUGHNESS','OPACITY'] else u.CustomMaterialOutputType.CMOT_FLOAT3)
        for pin,value in mapping.items():
            if type(value) is tuple:v,channel=value
            else:v,channel=value,''
            assert ed.connect_material_expressions(v,channel,expr,pin),pin
        output(expr,prop)
    if name=='M_Motes':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
        tint=node('VertexColor',-1090,-360)
        uv=node('TextureCoordinate',-1130,100,coordinate_index=0)
        custom('EMISSIVE_COLOR',-300,'return Hue.rgb*5.2;',Hue=tint)
        custom('OPACITY',100,'float2 xy=Coord*2-1;float r=dot(xy,xy);float a=saturate(1-r);return LightPower*(.19*a*a*a+.81*exp2(-15*r)*a);',Coord=uv,LightPower=(tint,'A'))
    elif name=='M_Cascade':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        uv=node('TextureCoordinate',-1310,240,coordinate_index=0)
        moment=node('Time',-1250,120)
        grain=node('TextureObject',-1300,-400,texture=tex('T_Patina',True),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        custom('EMISSIVE_COLOR',-380,"""
float2 p=float2(Coord.x*.27,Coord.y*.057+Moment*.52);
float n=Texture2DSample(Grain,GrainSampler,p).r;
float streak=sin(17*Coord.x+sin(5*p.y)+n*2);
float mist=1-smoothstep(-1.9,.7,Coord.y);
return lerp(float3(.047,.255,.34),float3(.55,1.08,1.14),saturate(n+.16*streak+.34*mist));
""",Coord=uv,Moment=moment,Grain=grain)
        custom('OPACITY',50,'return (1-smoothstep(2.55,3.84,abs(Coord.x)))*(.48+.135*sin(15*Coord.x+sin(Coord.y+Moment*7))+.22*(1-smoothstep(-1,3,Coord.y)));',Coord=uv,Moment=moment)
    elif name=='M_Omen':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        power=node('ScalarParameter',-1010,175,parameter_name='Presence',default_value=0.)
        col=node('VertexColor',-1250,-240)
        custom('EMISSIVE_COLOR',-330,'return Tone.rgb*.046+step(.81,Tone.r)*float3(6,1.39,.184);',Tone=col)
        custom('OPACITY',70,'return Strength*(.87+.13*step(.81,Tone.r));',Strength=power,Tone=col)
    elif name=='M_Sounder':
        uv=node('TextureCoordinate',-1350,350,coordinate_index=0)
        travel=node('ScalarParameter',-1240,550,parameter_name='Travel',default_value=0.)
        col=node('VertexColor',-1300,-190)
        norm=node('PixelNormalWS',-1210,-770)
        gaze=node('CameraVectorWS',-1410,-590)
        custom('WORLD_POSITION_OFFSET',410,"""
float tail=smoothstep(6.,39.,-Coord.x);
float fin=smoothstep(6.,19.,abs(Coord.y));
float pulse=Travel*.262+Coord.x*.126;
float lift=sin(pulse)*(.28+tail*3.1)+fin*3.55*sin(Travel*.159+Coord.x*.084);
return float3(58*tail*cos(pulse),0,100*lift);
""",Coord=uv,Travel=travel)
        custom('BASE_COLOR',-90,'return Tone.rgb*.71;',Tone=col)
        custom('ROUGHNESS',130,'return .276+.075*sin(Coord.x*2.1+Coord.y);',Coord=uv)
        custom('EMISSIVE_COLOR',-510,"""
float rim=pow(1-saturate(abs(dot(normalize(SurfaceN),Eye))),2.9);
float wave=.68+.31*cos(Coord.x*.75+Travel*.45);
float filaments=pow(saturate(.5+.5*cos(6*Coord.x+1.36*Coord.y)),9);
return Tone.rgb*(.11+Glow*Glow*wave*4.6)+float3(.035,.39,.55)*(rim*(.35+.45*wave)+.045*filaments);
""",Tone=col,Glow=(col,'A'),Eye=gaze,SurfaceN=norm,Travel=travel,Coord=uv)
    elif name in ('M_Tide','M_TidalStone'):
        coord=node('TextureCoordinate',-1580,0,coordinate_index=0)
        moment=node('Time',-1560,-690)
        eye=node('CameraVectorWS',-1560,-530)
        skybox=node('TextureObject',-1560,-930,texture=tex('T_Zenith',False))
        data=tex('T_Patina',True)
        masks=u.MaterialSamplerType.SAMPLERTYPE_MASKS
        if name=='M_Tide':
            m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
            travel,speed,dawn,channel=[node('ScalarParameter',-1270,150+i*135,parameter_name=k,default_value=0.) for i,k in enumerate(('Travel','Speed','Dawn','Channel'))]
            abyss,sunset,swim=[node('ScalarParameter',-1690,600+i*136,parameter_name=k,default_value=0.) for i,k in enumerate(('Abyss','Embers','Swimmer'))]
            micro=node('TextureObject',-1600,340,texture=data,sampler_type=masks)
            custom('WORLD_POSITION_OFFSET',500,"""
float2 q=Coord+float2(Travel,0);
float r=length(float2((q.x-272)*1.29,(q.y-(Travel-224)*1.05)*.67));
float wake=Swim*exp2(-.085*abs(r-15))*sin(1.29*r-Travel*1.68);
return float3(0,0,29*wake+5.5*sin(dot(q,float2(.53,.73))-Moment*1.47)+3.6*sin(dot(q,float2(-.91,.38))-Moment*1.75));
""",Coord=coord,Travel=travel,Moment=moment,Swim=swim)
            custom('EMISSIVE_COLOR',-380,"""
float2 q=Coord+float2(Travel,0);
float2 uv=q*float2(.074,.135);
float3 a=Texture2DSample(Micro,MicroSampler,uv+float2(.017,-.043)*Moment).rgb;
float3 b=Texture2DSample(Micro,MicroSampler,uv.yx*2.19+float2(.034,.013)*Moment).rgb;
float2 slope=.055*float2(.53,.73)*cos(dot(q,float2(.53,.73))-Moment*1.47)
            +.036*float2(-.91,.38)*cos(dot(q,float2(-.91,.38))-Moment*1.75);
slope+=float2(.068,.048)*sin(q*float2(2.25,3.18)+q.yx*1.22+Moment*float2(2.45,-2.77));
slope+=(a.gb+b.bg-1)*.48;
float3 n=normalize(float3(-slope,1));
float3 r=reflect(-Gaze,n);
float f=pow(1-saturate(dot(n,Gaze)),4);
float2 lookup=.5+float2(atan2(r.y,r.x)*.159155,-asin(clamp(r.z,-1,1))*.31831);
float3 sky=Texture2DSampleLevel(Stars,StarsSampler,lookup,3).rgb;
float3 water=lerp(float3(.004,.038,.071),float3(.009,.26,.285),saturate(.42+2*slope.y+.74*(a.r-b.r)));
float3 light=lerp(float3(.62,.87,1),float3(1,.57,.22),Dawn);
water+=sky*light*(.35+1.35*f)*(1-.66*Channel);
water+=float3(.028,.114,.175)*f;
float glint=saturate(dot(r,normalize(float3(1,.13,.61))));
water+=float3(1,.63,.27)*(pow(glint,98)*1.52+pow(glint,510)*5.7);
// Intersect reflected rays with the two lines of illuminated channel piers.
float along=q.x+r.x*max(0,14-sign(r.y)*q.y)/max(abs(r.y),.12);
float strip=abs(frac((along-9)/15+.5)-.5);
float shimmer=exp2(-strip*26)*Channel*(.25+a.r)*smoothstep(.09,.44,abs(r.y));
water+=lerp(float3(.035,.81,1.12),float3(1,.49,.12),step(0,q.y))*shimmer;
float aft=13-Coord.x;
float flank=abs(q.y)-8.45;
float w=flank-.19*max(aft,0)+(a.r+b.r-1)*1.7+.16*sin(q.x*4+Moment*2.4);
float fan=exp2(-abs(w)*1.9)+.48*exp2(-abs(w-1.45)*2.7);
float foam=fan*smoothstep(-1,2,aft)*(1-smoothstep(12,42,aft));
foam+=.94*exp2(-abs(flank)*3.1)*smoothstep(-1,1,aft)*(1-smoothstep(13,18,aft));
foam+=.38*(1-smoothstep(7,9,abs(q.y)))*smoothstep(12,14,aft)*(1-smoothstep(14,29,aft));
water*=lerp(float3(1,1,1),float3(.18,.24,.44),Abyss);
water=lerp(water,water*float3(1.16,.68,.61)+float3(.119,.044,.014),Embers);
float2 offset=float2(q.x-272,q.y-(Travel-224)*1.05+7);
float d=length(offset*float2(1.28,.44));
float presence=Channel*smoothstep(190,212,Travel)*(1-smoothstep(266,300,Travel));
water*=1-.91*presence*(1-smoothstep(9.,18.,d));
float swell=presence*exp2(-abs(d-13-.13*(Travel-228))*.38)*pow(saturate(.51+.46*sin(d*1.4-Travel+a.r*8)),3);
float2 lip=float2(min(abs(q.x-91),abs(q.x-173)),abs(q.y)-12.3);
float splash=Channel*(1-smoothstep(2.9,5.5,abs(lip.x)))*exp2(-abs(lip.y)*1.35);
float3 churn=float3(.27,.89,1.)*(.46*swell+1.08*splash)*(.25+a.r);
return water+churn+float3(.41,1.12,1.25)*Speed*foam*saturate((a.r+b.r-.6)*1.55);
""",Coord=coord,Travel=travel,Speed=speed,Channel=channel,Dawn=dawn,Moment=moment,Gaze=eye,Stars=skybox,Micro=micro,Abyss=abyss,Embers=sunset)
        else:
            col=node('VertexColor',-1450,630)
            finish=node('TextureCoordinate',-1470,840,coordinate_index=1)
            norm=node('PixelNormalWS',-1560,-310)
            macro=node('TextureCoordinate',-1850,420,u_tiling=.173,v_tiling=.173)
            grain=node('TextureSample',-1150,30,texture=data,sampler_type=masks)
            vein=node('TextureSample',-1150,370,texture=data,sampler_type=masks)
            assert ed.connect_material_expressions(macro,'',vein,'UVs')
            custom('BASE_COLOR',-140,"""
float stone=1-smoothstep(.2,.48,Finish.x);
float strata=MacroTex.r+.18*(Fine.r-.5);
float glaze=smoothstep(.48,.63,strata);
float seam=1-smoothstep(.001,.017,abs(strata-.45));
float3 bed=lerp(float3(.56,.63,.72),float3(.21,.31,.42),glaze);
return Pigment.rgb*(.69+.61*Fine.r)*lerp(float3(1,1,1),bed+seam*.11,stone);
""",Pigment=col,Fine=grain,MacroTex=vein,Finish=finish)
            custom('ROUGHNESS',130,'return clamp(Finish.y+.28*(Fine.r-.5)-.33*smoothstep(.48,.63,MacroTex.r)*(1-step(.3,Finish.x)),.19,.82);',Finish=finish,Fine=grain,MacroTex=vein)
            custom('METALLIC',290,'return Finish.x;',Finish=finish)
            custom('NORMAL',480,'return normalize(float3((Fine.gb-.5)*.84+(MacroTex.gb-.5)*.24,1));',Fine=grain,MacroTex=vein)
            custom('EMISSIVE_COLOR',-610,"""
float3 n=normalize(SurfaceN);
float3 r=reflect(-Gaze,n);
float f=pow(1-saturate(abs(dot(n,Gaze))),4);
float2 lookup=.5+float2(atan2(r.y,r.x)*.159155,-asin(clamp(r.z,-1,1))*.31831);
float3 sky=Texture2DSampleLevel(Stars,StarsSampler,lookup,4).rgb;
float wet=smoothstep(.47,.62,MacroTex.r)*saturate(n.z)*(1-step(.3,Finish.x));
float3 env=(sky+.045)*(wet*(.18+.51*f)+.085*f);
float3 gold=Pigment.rgb*Finish.x*(.27+sky*.57+.55*pow(saturate(1-abs(r.z-.31)),12));
float2 p=Coord*6.4+MacroTex.gb*2;
float caustic=abs(sin(p.x+sin(p.y*.88+Moment*.66))+sin(p.y+sin(p.x*.84-Moment*.53)));
float3 pool=float3(.012,.11,.13)*pow(saturate(1-caustic),6)*(.11+.58*wet)*(1-Finish.x);
return env+gold+pool+Pigment.rgb*(Glow*Glow*3.7+.079)+float3(.035,.075,.11)*f;
""",Pigment=col,Finish=finish,MacroTex=vein,Glow=(col,'A'),SurfaceN=norm,Gaze=eye,Stars=skybox,Coord=coord,Moment=moment)
    elif name=='M_Veil':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
        uv=node('TextureCoordinate',-1120,260,coordinate_index=0)
        hue=node('VertexColor',-1050,-280)
        moment=node('Time',-1000,450)
        depth=node('PixelDepth',-1200,70)
        custom('EMISSIVE_COLOR',-290,"""
float3 warm=lerp(float3(1.,.27,.11),float3(1.,.698,.382),saturate(Pigment.g*1.57));
return lerp(warm,float3(.348,.768,1.),step(.48,Pigment.b))*1.42;
""",Pigment=hue)
        custom('OPACITY',140,"""
float t=Coord.y;
float x=Coord.x+.003*sin(Moment*.52+t);
float falloff=pow(saturate(4*x*(1-x)),2);
float shafts=.75+.21*sin(x*29+sin(x*7+Moment*.3))+.13*sin(x*81+Moment*.19);
return .098*falloff*shafts*smoothstep(0,.084,t)*(1-smoothstep(.21,1,t))*smoothstep(118,420,DistanceCM);
""",Coord=uv,Moment=moment,DistanceCM=depth)
    elif name=='M_Abbey':
        uv=node('TextureCoordinate',-1590,-200,coordinate_index=0)
        finish=node('TextureCoordinate',-1420,310,coordinate_index=1)
        info=node('TextureCoordinate',-1600,720,coordinate_index=2)
        moment=node('Time',-1620,-915)
        col=node('VertexColor',-1440,-530)
        eye=node('CameraVectorWS',-1320,-1110)
        norm=node('PixelNormalWS',-1640,-1270)
        data=tex('T_Patina',True)
        mask=u.MaterialSamplerType.SAMPLERTYPE_MASKS
        fine=node('TextureSample',-1170,-55,texture=data,sampler_type=mask)
        macro=node('TextureCoordinate',-1650,45,u_tiling=.236,v_tiling=.236)
        vein=node('TextureSample',-1150,616,texture=data,sampler_type=mask)
        assert ed.connect_material_expressions(macro,'',vein,'UVs')
        # Dry limestone, oxidised bronze and glassy pools share one tileable texture.
        micro=node('TextureCoordinate',-1540,947,u_tiling=3.87,v_tiling=3.87)
        grit=node('TextureSample',-1140,926,texture=data,sampler_type=mask)
        assert ed.connect_material_expressions(micro,'',grit,'UVs')
        custom('BASE_COLOR',-330,"""
float tile=1-smoothstep(.12,.32,abs(Details.y-.5));
float metal=smoothstep(.55,.78,Finish.x);
float plant=step(.88,Details.y);
float pores=smoothstep(.387,.57,Band.r+.16*(Fine.r-.5));
float damp=1-smoothstep(-1.,3.4,Details.x);
float stain=saturate(.38*damp*(1-tile)+.52*(1-pores));
float wet=smoothstep(.474,.588,Band.r+.14*(Fine.r-.5));
float vein=1-smoothstep(.002,.012+fwidth(Band.r),abs(Band.r+.08*Fine.r-.497));
float3 dry=Tone.rgb*(.44+.74*Fine.r+.24*Grain.r);
float3 rock=dry*lerp(float3(1.07,1.0,.96),float3(.21,.49,.52),stain);
float ox=smoothstep(.486,.649,Band.r+.21*(Fine.r-.5)+.15*(Grain.r-.5)+.055*damp);
float3 ore=lerp(dry*float3(1.05,.98,.83),float3(.021,.129,.132)+.18*dry,ox*.76);
float3 floorStone=dry*lerp(float3(.98,.91,.83),float3(.19,.33,.41),wet);
float3 stone=lerp(rock,floorStone,tile)+float3(.041,.039,.033)*vein*(.41+.59*pores);
return lerp(lerp(stone,ore,metal),dry*1.32,plant);
""",Tone=col,Fine=fine,Band=vein,Grain=grit,Finish=finish,Details=info)
        custom('ROUGHNESS',30,"""
float wet=smoothstep(.474,.588,Band.r+.14*(Fine.r-.5));
float metal=smoothstep(.55,.78,Finish.x);
float base=Finish.y+.295*(.5-Fine.r)+.14*(.5-Grain.r);
return clamp(base+lerp(-.21,.164,metal)*wet,.125,.88);
""",Finish=finish,Fine=fine,Band=vein,Grain=grit)
        custom('METALLIC',172,'return Finish.x*(1-.52*smoothstep(.51,.661,Band.r+.18*(Fine.r-.5)));',Finish=finish,Fine=fine,Band=vein)
        custom('NORMAL',394,"""
float wet=smoothstep(.474,.588,Band.r+.14*(Fine.r-.5));
float2 grad=(Fine.gb-.5)*1.03+(Band.gb-.5)*.39+(Grain.gb-.5)*.6;
return normalize(float3(grad*(.48+Finish.y)*(1-.52*wet),1));
""",Fine=fine,Band=vein,Grain=grit,Finish=finish)
        custom('WORLD_POSITION_OFFSET',699,"""
float leaf=step(.89,Details.y)*smoothstep(.08,1,Details.x);
float wave=sin(Moment*1.21+Details.x*1.7+Coord.y*2);
return leaf*float3(2.76*wave,1.62*wave,.51*wave);
""",Details=info,Moment=moment,Coord=uv)
        custom('EMISSIVE_COLOR',-819,"""
float3 n=normalize(SurfaceN);
float3 r=reflect(-Gaze,n);
float f=pow(1-saturate(abs(dot(n,Gaze))),3.6);
float tile=1-smoothstep(.12,.32,abs(Details.y-.5));
float metal=smoothstep(.58,.79,Finish.x);
float plant=step(.88,Details.y);
float2 p=Coord/.28;
float2 u=p*1.45+Band.gb*1.65;
float2 w=u+float2(.91*sin(u.y+.53*Moment),.83*sin(.77*u.x-.44*Moment));
float braid=abs(sin(w.x)+sin(w.y)+.36*cos(w.x*.54+w.y*1.21-Moment*.49));
float caustic=pow(saturate(1-1.67*braid),4);
float3 sky=lerp(float3(.033,.066,.12),float3(.39,.65,.79),saturate(r.z*.91+.27));
float3 band=float3(.75,.421,.201)*pow(saturate(1-abs(r.z-.33)),15);
float gloss=smoothstep(.474,.588,Band.r+.14*(Fine.r-.5));
float edge=smoothstep(7.4,11.5,abs(p.x));
float beam=p.x+.44*p.y+cos(p.y*.82)*.34;
float shaft=exp2(-.114*beam*beam);
float window=pow(saturate(.5+.5*cos(p.y*1.0472+p.x*.48)),3);
float exposure=.34+.66*saturate(dot(Tone.rgb,float3(2.1,3.9,1.7)));
float3 ripple=float3(.028,.212,.227)*caustic*(.09+.48*tile+.21*step(.11,Details.x));
float3 env=(sky+band)*lerp(float3(.032,.045,.063),Tone.rgb,metal)*(.48+.61*metal)*(1-.55*metal*gloss);
float3 reflected=tile*(sky+band)*(.009+.201*gloss)*(.33+f)*(1-.82*edge);
float3 sunlight=tile*(.011+.131*shaft+.082*window)*float3(.34,.81,1.)*(.51+Band.r);
float3 scatter=Tone.rgb*(.075+.116*max(n.z,0)+.21*plant)+float3(.021,.053,.077)*f;
return env+exposure*(reflected+sunlight+ripple)+scatter+Tone.rgb*Glow*Glow*3.28;
""",SurfaceN=norm,Gaze=eye,Tone=col,Glow=(col,'A'),Coord=uv,Details=info,Finish=finish,Band=vein,Fine=fine,Moment=moment)
    elif name=='M_Umbra':
        # Spherical, view-relative corona. Keep the silhouette circular at steep angles.
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        tint=node('VertexColor',-1050,-490)
        eye=node('CameraVectorWS',-1050,-280)
        norm=node('PixelNormalWS',-1050,-130)
        moment=node('Time',-1050,60)
        custom('EMISSIVE_COLOR',-270,"""
float3 n=normalize(SurfaceN);
float3 side=normalize(cross(float3(0.0001,0,1),Gaze));
float3 up=cross(Gaze,side);
float2 p=float2(dot(side,n),dot(up,n));
float r=length(p);
float theta=atan2(p.y,p.x+.00001);
float spin=theta+Moment*.41-3.8*r;
float turbulence=sin(5*spin+sin(9*theta-Moment*1.19))*.5+
                 sin(13*spin+Moment*1.8+sin(7*theta))*0.29+
                 sin(27*theta-Moment*2.3+5*r)*.14;
float radius=.48+.018*sin(Moment*2.4)+.022*turbulence;
float x=r-radius;
float inner=exp2(-abs(x)*145);
float outer=exp2(-abs(x-.024)*25);
float disc=smoothstep(-.015,.011,x)*(1-smoothstep(.75,.99,r));
float folds=sin(61*r+5*turbulence+sin(11*spin+Moment*2.5));
float streams=pow(saturate(.5+.5*folds),5);
float3 hue=pow(saturate(Hue.rgb),float3(1.28,1.28,1.28));
float3 hot=lerp(float3(1,.35,.087),float3(1,.87,.41),step(.21,hue.g));
hot=lerp(hot,float3(.58,.98,1),step(.68,hue.b));
float3 ember=hue*(.21+.31*saturate(.5+turbulence)+.39*streams);
float limb=exp2(-abs(r-.92)*86)+.47*exp2(-abs(r-.967)*128);
float halo=exp2(-abs(x-.14)*6);
float3 base=float3(.003,.007,.018)+hue*.058*(.5+.5*sin(r*30+spin*3));
float3 fire=disc*(ember+hot*streams*halo*.48)+hot*inner*6.2+hue*(2.87*outer+limb*2.4);
float flare=exp2(-abs(p.y)*97-abs(p.x)*3);
float glyph=exp2(-abs(abs(p.x)+.69*abs(p.y)-.104)*168);
return base+fire+hot*(.29*flare+glyph*.87)+hue*exp2(-r*19)*2.1;
""",SurfaceN=norm,Gaze=eye,Hue=tint,Moment=moment)
    elif name=='M_Regalia':
        # Alpha reserves 1 for lit enamel. Lower values store baked sky visibility.
        col=node('VertexColor',-1530,-220)
        finish=node('TextureCoordinate',-1280,420,coordinate_index=1)
        eye=node('CameraVectorWS',-1210,-920)
        norm=node('PixelNormalWS',-1210,-740)
        pulse=node('ScalarParameter',-1260,-1120,parameter_name='Pulse',default_value=0.)
        skybox=node('TextureObject',-1430,-510,texture=tex('T_Zenith',False))
        mask=u.MaterialSamplerType.SAMPLERTYPE_MASKS
        data=tex('T_Patina',True)
        fine=node('TextureSample',-1100,45,texture=data,sampler_type=mask)
        broad=node('TextureSample',-1110,710,texture=data,sampler_type=mask)
        macro=node('TextureCoordinate',-1550,740,u_tiling=.233,v_tiling=.233)
        assert ed.connect_material_expressions(macro,'',broad,'UVs')
        custom('BASE_COLOR',-180,"""
float ao=saturate(Shade*1.225);
float metal=smoothstep(.6,.8,Finish.x);
float wear=saturate((.41-Fine.r)*5+.76*(.56-Broad.r));
float oxide=metal*wear*(1-ao*.83);
float3 pigment=lerp(Tone.rgb,float3(.027,.145,.135),oxide*.79);
return pigment*(.62+.42*Fine.r+.19*Broad.r)*(.19+.81*ao);
""",Tone=col,Fine=fine,Broad=broad,Finish=finish,Shade=(col,'A'))
        custom('METALLIC',70,'return Finish.x;',Finish=finish)
        custom('ROUGHNESS',240,'return clamp(Finish.y+.31*(.5-Fine.r)+.13*(Broad.r-.48)+.16*(1-saturate(Shade*1.225)),.185,.69);',Finish=finish,Fine=fine,Broad=broad,Shade=(col,'A'))
        custom('NORMAL',470,'return normalize(float3((Fine.gb-.5)*.54+(Broad.gb-.5)*.24,1));',Fine=fine,Broad=broad)
        custom('EMISSIVE_COLOR',-680,"""
float3 n=normalize(SurfaceN);
float3 r=reflect(-Gaze,n);
float ao=saturate(Shade*1.225);
float rim=pow(1-saturate(abs(dot(n,Gaze))),3.3);
float2 uv=.5+float2(atan2(r.y,r.x+.00001)*.159155,-asin(clamp(r.z,-1,1))*.31831);
float3 sky=Texture2DSampleLevel(Stars,StarsSampler,uv,3.8).rgb;
float gold=smoothstep(.62,.82,Finish.x);
float satin=pow(saturate(dot(r,normalize(float3(.29,-.77,.58)))),12);
float key=pow(saturate(1-abs(r.z-.29-.19*r.y)),19);
float3 spec=lerp(float3(.084,.127,.18),Tone.rgb,Finish.x);
float3 reflection=sky*.68+float3(.49,.78,1)*satin+float3(1,.72,.42)*(.71*key);
float3 env=spec*reflection*(1-Finish.y)*(.56+.52*Fine.r);
float3 edge=lerp(float3(.145,.44,.61),float3(.94,.56,.205),gold);
float3 glaze=Tone.rgb*float3(.052,.079,.12)+env+edge*rim*(.39+.31*saturate(n.z));
float3 source=Tone.rgb*step(.93,Shade)*2.75;
return glaze*(.12+.88*ao)+source+Flare*(float3(1,.44,.16)*(.33+.62*rim)+Tone.rgb*.43);
""",SurfaceN=norm,Gaze=eye,Tone=col,Shade=(col,'A'),Fine=fine,Finish=finish,Stars=skybox,Flare=pulse)
    elif name=='M_Boss':
        base=node('TextureSample',-1300,-260,texture=tex('T_Boss_D',False),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        nrm=node('TextureSample',-1300,80,texture=tex('T_Boss_N',True,'normal'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        pack=node('TextureSample',-1300,420,texture=tex('T_Boss_M',True),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        emi=node('TextureSample',-1300,760,texture=tex('T_Boss_E',False),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        uv=node('TextureCoordinate',-1560,-60,coordinate_index=0)
        for t in (base,nrm,pack,emi):
            assert ed.connect_material_expressions(uv,'',t,'UVs')
        gaze=node('CameraVectorWS',-1300,1050)
        surfn=node('PixelNormalWS',-1300,1220)
        custom('BASE_COLOR',-300,'return Base.rgb*(0.95+0.55*Pack.r);',Base=base,Pack=pack)
        custom('ROUGHNESS',0,'return clamp(Pack.g*0.85,0.22,0.85);',Pack=pack)
        custom('METALLIC',160,'return Pack.b*0.6;',Pack=pack)
        custom('NORMAL',360,'return normalize(float3((Nrm.rg*2.0-1.0)*0.45,1.0));',Nrm=nrm)
        custom('EMISSIVE_COLOR',-620,"""
float3 n=normalize(SurfaceN);
float3 r=reflect(-Gaze,n);
float edge=pow(1-saturate(abs(dot(n,Gaze))),3.2);
float3 sky=lerp(float3(.034,.055,.098),float3(.29,.52,.72),saturate(r.z*1.6+.14));
float3 band=float3(1.,.68,.32)*pow(saturate(1-abs(r.z-.28)),14);
float3 reflectance=lerp(float3(.04,.04,.04),Base.rgb,.3);
float3 ambient=Base.rgb*float3(.115,.155,.19)*(.67+.33*n.z);
float3 rim=float3(.16,.30,.38)*edge;
return ambient+(sky+band)*reflectance*.5+rim+Emi.rgb*3.5;
""",SurfaceN=surfn,Gaze=gaze,Base=base,Emi=emi)
    elif sky:
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        skytex=node('TextureSample',-960,0,texture=tex('T_Zenith',False))
        uv=node('TextureCoordinate',-1140,440,coordinate_index=0)
        day=node('ScalarParameter',-1140,240,parameter_name='Dawn',default_value=0.)
        depth=node('ScalarParameter',-1140,580,parameter_name='Abyss',default_value=0.)
        eclipse=node('ScalarParameter',-1140,860,parameter_name='Eclipse',default_value=0.)
        sun=node('ScalarParameter',-1140,720,parameter_name='Embers',default_value=0.)
        custom('EMISSIVE_COLOR',0,"""
float3 old=SkyTint.rgb*(1.24+2.2*pow(saturate(SkyTint.r),5));
float2 ang=(Coord-.5)*float2(6.2831853,-3.1415926);
float d=acos(clamp(sin(ang.y)*sin(.71)+cos(ang.y)*cos(.71)*cos(ang.x-.13),-1,1));
float3 warm=old*float3(1.3,.84,.66)+float3(.47,.175,.067)*exp(-abs(ang.y)*2.);
float3 star=float3(1.,.53,.21)*(5.*(1.-smoothstep(.225,.25,d))+1.9*exp(-d*3.9));
float3 night=old*float3(.037,.136,.29)+float3(.026,.109,.154)*exp(-abs(ang.y)*3.);
float3 horizon=lerp(lerp(old,night,Abyss),warm+star*.52,Embers*.82);
float theta=acos(clamp(sin(ang.y)*sin(.647)+cos(ang.y)*cos(.647)*cos(ang.x),-.99999,.99999));
float arc=abs(theta-.248);
float3 rays=float3(1.0,.48,.126)*(exp(-arc*12.)*.9+exp(-arc*94.)*4.7+exp(-arc*480.)*12.);
float3 nebula=horizon*float3(.59,.62,.86)+float3(.17,.059,.12)*exp(-theta*2.);
float3 total=lerp(float3(.003,.005,.013),nebula,smoothstep(.24,.251,theta))+rays*(1.-.92*Abyss);
return lerp(lerp(horizon,total,Eclipse),warm+star,Sunrise);
""",SkyTint=skytex,Coord=uv,Sunrise=day,Abyss=depth,Embers=sun,Eclipse=eclipse)
    else:
        grain=node('TextureSample',-1400,310,texture=tex('T_Patina',True),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        col=node('VertexColor',-1320,-320)
        finish=node('TextureCoordinate',-1110,130,coordinate_index=1)
        eye=node('CameraVectorWS',-1100,-680)
        norm=node('PixelNormalWS',-1050,-530)
        pulse=node('ScalarParameter',-1050,-880,parameter_name='Pulse',default_value=0.)
        custom('BASE_COLOR',-260,'return Pigment.rgb*(0.64+0.65*Grain.r);',Pigment=col,Grain=grain)
        custom('ROUGHNESS',90,'return clamp(Finish.y+0.36*(Grain.r-0.5),0.18,0.93);',Finish=finish,Grain=grain)
        custom('METALLIC',280,'return Finish.x;',Finish=finish)
        custom('NORMAL',500,'return normalize(float3((Grain.gb-0.5)*(0.38+Finish.y*0.93),1.0));',Grain=grain,Finish=finish)
        custom('EMISSIVE_COLOR',-780,"""
float3 n=normalize(SurfaceN);
float3 r=reflect(-Gaze,n);
float edge=pow(1-saturate(abs(dot(n,Gaze))),3.5);
float3 sky=lerp(float3(.034,.055,.098),float3(.29,.52,.72),saturate(r.z*1.6+.14));
float3 band=float3(1.,.68,.32)*pow(saturate(1-abs(r.z-.28)),14);
float3 reflectance=lerp(.046.xxx,Pigment.rgb,Finish.x);
float3 env=(sky+band)*reflectance*(1.-Finish.y)*(.52+.47*Grain.r);
float3 rim=float3(.12,.24,.31)*edge*(1.14-Finish.y);
float3 ambient=Pigment.rgb*float3(.115,.155,.19)*(.67+.33*n.z);
return ambient+env+rim+Pigment.rgb*(Glow*Glow*3.7)+Flare*float3(1.6,.74,.21);
""".replace(".046.xxx","float3(.046,.046,.046)"),SurfaceN=norm,Gaze=eye,Pigment=col,Finish=finish,Grain=grain,Glow=(col,'A'),Flare=pulse)
    ed.recompile_material(m)
    if not lib.save_loaded_asset(m):raise RuntimeError('Material save failed')
build('M_Astral')
build('M_Daybreak',True)
build('M_Motes')
build('M_TidalStone')
build('M_Tide')
build('M_Regalia')
build('M_Umbra')
build('M_Abbey')
build('M_Veil')
build('M_Boss')
build('M_Sounder')
build('M_Cascade')
build('M_Omen')
u.log('SPIRE_MATERIAL_READY')
