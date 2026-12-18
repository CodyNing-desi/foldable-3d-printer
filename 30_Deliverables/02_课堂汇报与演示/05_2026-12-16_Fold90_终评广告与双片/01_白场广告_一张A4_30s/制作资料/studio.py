"""《一张 A4》 | 以毫米为单位的独立白场。见 README.md 的重制命令。"""
import sys
import hashlib
import json
import time
from pathlib import Path
from math import radians, sin, cos
import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from screw import lock_delta
ROOT = next(p for p in HERE.parents if (p / 'HANDOFF.md').is_file())
SRC = HERE.parents[1] / '02_故事广告_下次叫我_R4D_60s' / 'Fold90_R41_广告拼装.blend'
CAD = ROOT / '20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/06_限位开关_12XYZ_V2免支撑快装座'
work, mode, *frames = sys.argv[sys.argv.index('--')+1:]
work = Path(work).resolve()
work.mkdir(parents=True, exist_ok=True)
assert ROOT not in work.parents and work != ROOT
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(SRC) == '75f46c167574051cb42749c706c00f17eec99058fef44c085b68603f99e79fdd'
bpy.ops.wm.open_mainfile(filepath=str(SRC), load_ui=False, use_scripts=False)
sc = bpy.data.scenes['R4.1_Upright']
bpy.context.window.scene = sc
O = {int(k) if k.isdigit() else k:o for o in sc.objects for k in [o['source_key']]}
assert len(O)==215 and len(bpy.data.scenes['R4.1_Folded'].objects)==202
I = Matrix.Identity(4)
T = Matrix.Translation
def R(deg, axis='X'):
    return Matrix.Rotation(radians(deg), 4, axis)

# 复用合装脚本的四组逆排版矩阵，直接替换旧网格，不叠两层。
import importlib.util
spec = importlib.util.spec_from_file_location('mounts', CAD/'scripts'/'verify_r41_full_integration_blender.py')
mounts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mounts)
source = {SRC.name:sha(SRC), 'placement_script_lf':hashlib.sha256(Path(spec.origin).read_bytes().replace(b'\r\n',b'\n')).hexdigest()}
for k, name, inv in [(53,'12X',mounts.inv_12x), (54,'12Y',mounts.inv_12y),
                     (55,'12Z左',mounts.inv_12zl), (56,'12Z右',mounts.inv_12zr)]:
    path, = CAD.glob(name+'_V2_*.stl')
    source[path.name] = sha(path)
    tri = inv(mounts.read_stl_tris(path))
    pts, ids = np.unique(tri.reshape(-1,3), axis=0, return_inverse=True)
    mesh = bpy.data.meshes.new(name+'_V2')
    mesh.from_pydata(pts.tolist(), [], ids.reshape(-1,3).tolist())
    mesh.update()
    O[k].data = mesh
    O[k].name = name+'_V2'
    O[k].matrix_world = I
for k in [4,5,6,7]:
    O[k].matrix_world = T((-.95 if k<6 else .95,0,0)) @ O[k].matrix_world
bpy.context.view_layer.update()
orig = {i:o.matrix_world.copy() for i,o in O.items()}
TOOL = {i for i,o in O.items() if o.get('module')}
assert len(TOOL)==11 and '06B' in TOOL and 52 not in TOOL
TABS = {213,214}
G = {0,1,4,5,6,7,9,10,28,29,32,33,40,41,47,48,49,50,52,53,55,56,
     59,60,65,66,73,74,*range(78,89),110,111,130,131}
D = {42,43,61,62,69,70,*range(107,155),187,188}-G
BED = {77,51,11,12,64,72,92,93,94,95}
FLOOR = -1.
def vertices(o, mat):
    v = np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',v)
    m = np.array(mat)
    return v.reshape(-1,3) @ m[:3,:3].T + m[:3,3]

v0 = {k:vertices(o,orig[k]) for k,o in O.items()}
def ease(t,a,b):
    u = max(0,min(1,(t-a)/(b-a)))
    return u*u*u*(10+u*(-15+6*u))

def pose(f):
    q = lambda a,b:ease(f,a,b)
    slide = -196*q(475,538)
    angle = -90*q(336,462)
    rail = T((0,slide,0))
    hinge = rail @ T((0,55,95)) @ R(angle) @ T((0,-55,-95))
    bed = T((0,-46*q(154,192),0))
    # 先向前脱离快换背板，再向右移出床轨。06B 背面向下。
    center = Vector((0,-53.68,145.75))
    travel = Vector((320*q(71,132), -104*q(48,91)+10*q(98,137),
                     18*q(60,95)-128.87*q(102,144)))
    module = T(center+travel) @ R(-90*q(86,134)) @ T(-center)
    delta = {k:hinge if k in G else rail if k in D else bed if k in BED
             else module if k in TOOL else I for k in O}
    for k,side,delay in [(213,1,0),(214,-1,17)]:
        lift = q(203+delay,226+delay)
        out = q(227+delay,258+delay)
        lower = q(247+delay,270+delay)
        delta[k] = T(((101 if side>0 else -62)*out,-222*out,26*lift-53.7*lower))
    u = max(0,min(1,(f-288)/43,(582-f)/38))
    for k in (68,76):
        delta[k] = lock_delta(k,u,slide)
    return delta

# 单台正交摄影机。瞄点以投影平面的毫米坐标给出，全程无镜头切换。
def camera(f):
    q = lambda a,b:ease(f,a,b)
    a = 12+15*q(14,210)+20*q(229,444)-40*q(453,582)
    e = 9+10*q(14,233)+3*q(300,414)-18*q(440,582)
    x = -162+26*q(22,145)+24*q(290,450)-26*q(459,582)
    y = 205-34*q(15,248)-95*q(365,478)+89*q(453,582)
    w = 1080+43*q(18,215)+37*q(295,450)-63*q(468,582)+125*(q(45,330)-q(390,483))
    basis = R(a,'Z') @ R(90-e)
    return basis @ T((x,y,12500)), w

paper = T((-447,-156,104)) @ R(7,'Z')
sheet = np.array([list(paper @ Vector((x,y,z))) for x in [-148.5,148.5]
                  for y in [-.19,.19] for z in [-105,105]])
def transform(v,m):
    a = np.array(m)
    return v @ a[:3,:3].T+a[:3,3]

def gate():
    data = {'source_sha256':source, 'unit':'mm', 'z_reference':FLOOR,
            'switch_dx':{'R':-.95,'L':.95}, 'paper_wh':[297,210], 'pivot':[0,55,95],
            'rotation_x_deg':-90,'travel_y':-196,'bed_dy':-46,'camera':'orthographic'}
    for f, key in [(0,'upright'), (462,'laid'), (582,'stowed')]:
        delta = pose(f)
        active = set(O) if f==0 else set(O)-TOOL-TABS
        if f==462:
            active -= {68,76}
        all_v = {k:transform(v0[k],delta[k]) for k in O}
        main = np.concatenate([all_v[k] for k in active])
        highest = max(active, key=lambda k:all_v[k][:,2].max())
        mat,w = camera(f)
        view = transform(main,mat.inverted())
        card = transform(sheet,mat.inverted())
        clearance = (card[sheet[:,2]>200,1].min()-view[:,1].max())*1920/w
        data[key] = dict(meshes=len(active),min=main.min(0).round(4).tolist(),
                         max=main.max(0).round(4).tolist(), height=round(main[:,2].max()-FLOOR,4),
                         top=O[highest].name, paper_over_product_px_1080p=round(clearance,2),
                         paper_top_lower_end_y_px=round(540-card[sheet[:,2]>200,1].min()*1920/w,2),
                         product_top_y_px=round(540-view[:,1].max()*1920/w,2))
        if f==582:
            data['parked_min_z'] = [round(min(all_v[k][:,2].min() for k in group),4)
                                    for group in [TOOL,TABS]]
            data['column_base_z'] = [round(all_v[k][:,2].min(),4) for k in [32,33]]
            data['pad_top_z'] = [round(all_v[k][:,2].max(),4) for k in ['padL','padR']]
            data['detent_gap_y'] = round(all_v[42][:,1].min()-all_v[45][:,1].max(),4)
            data['paper_gap_mm'] = round(209-main[:,2].max(),4)
            print('GATE', data['paper_gap_mm'], clearance, flush=True)
            assert data['paper_gap_mm']>15 and clearance>30, 'STOP: insufficient A4 clearance'
            assert abs(main[:,2].min()+1)<.001
            assert max(abs(z+1) for z in data['parked_min_z'])<.005
            assert data['column_base_z']==data['pad_top_z']==[100,100]
    return data
report = gate()

def framing():
    # 只变换刚性组的凸包，投影极值与全体顶点相同。
    groups=[G,D,BED,TOOL,{68},{76},{213},{214}]
    groups.append(set(O)-set.union(*groups))
    bounds=[]
    for group in groups:
        pts=np.unique(np.concatenate([v0[k] for k in sorted(group,key=str)]),axis=0)
        bm=bmesh.new()
        for v in pts:
            bm.verts.new(v)
        hull=bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
        verts=np.array([tuple(v.co) for v in bm.verts if v.link_faces])
        bounds.append((next(iter(group)), verts))
        bm.free()
    margins=[]
    for f in range(720):
        m,w=camera(f)
        delta=pose(f)
        points=np.concatenate([sheet]+[transform(v,delta[i]) for i,v in bounds])
        view=transform(points,m.inverted())[:,:2]*(1920/w)
        a,b=view.min(0)
        c,d=view.max(0)
        margins.append([960+a,540-d,960-c,540+b,points[:,2].min()])
    a=np.array(margins)
    report.update(frames_checked=len(margins), min_LTRB_px=a.min(0)[:4].round(2).tolist(),
                  closest_frames=a.argmin(0)[:4].tolist(), min_z_all_frames=round(float(a[:,4].min()),5))
    print('MARGINS',a.min(0),a.argmin(0),flush=True)
    assert min(a.min(0)[:4])>48 and a[:,4].min()>-1.005

def mat(name,v,rough=.44,metal=0,grain=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    rgb=v if isinstance(v,tuple) else (v,v,v)
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if grain:
        n=tree.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value=4.5
        n.inputs['Detail'].default_value=2.
        b=tree.nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value=.23
        b.inputs['Distance'].default_value=grain
        tc=tree.nodes.new('ShaderNodeTexCoord')
        tree.links.new(tc.outputs['Object'],n.inputs['Vector'])
        tree.links.new(n.outputs['Fac'],b.inputs['Height'])
        tree.links.new(b.outputs[0],bs.inputs['Normal'])
    return m

def link(n,d):
    o=bpy.data.objects.new(n,d)
    sc.collection.objects.link(o)
    return o

def studio():
    sc.render.engine='CYCLES'
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.get_devices()
    for dev in pref.devices:
        dev.use=dev.type=='OPTIX'
    assert any(d.use for d in pref.devices)
    c=sc.cycles
    c.device='GPU'
    c.max_bounces=4
    c.diffuse_bounces=2
    c.glossy_bounces=2
    c.sample_clamp_indirect=3.
    c.use_denoising=True
    c.denoiser='OPTIX'
    c.seed=71
    c.use_animated_seed=False
    c.use_adaptive_sampling=True
    c.samples={'test':12,'cover':48,'film':20}[mode]
    sc.render.use_persistent_data=True
    sc.render.film_transparent=False
    sc.render.fps=24
    sc.render.use_sequencer=False
    sc.render.use_border=False
    sc.render.use_freestyle=False
    sc.render.use_motion_blur=False
    sc.render.resolution_percentage=100
    sc.render.resolution_x, sc.render.resolution_y = {'test':(960,540),'cover':(3840,2160),'film':(1920,1080)}[mode]
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.compression=10
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - High Contrast'
    sc.view_settings.exposure=0.
    sc.world=bpy.data.worlds.new('White')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value=(1,1,1,1)
    bg.inputs['Strength'].default_value=.38
    lens=link('Parallel',bpy.data.cameras.new('Studio'))
    sc.camera=lens
    lens.data.type='ORTHO'
    lens.data.clip_end=50000
    def light(name, xyz, aim, size, energy):
        d=bpy.data.lights.new(name,'AREA')
        o=link(name,d)
        o.location=xyz
        o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
        d.shape='RECTANGLE'
        d.size,d.size_y=size
        d.energy=energy*1e6
    light('North',(-590,-410,940),(-150,0,70),(920,670),9.0)
    light('Ribbon',(80,550,780),(0,0,135),(1200,270),7.5)
    light('Edge',(720,-165,420),(20,0,150),(220,760),2.7)
    light('Book',(-730,95,390),(-40,0,195),(200,760),2.3)
    light('Soft return',(40,-700,330),(-180,0,140),(790,520),1.45)
    light('Paper wash',(-657,-337,306),(-510,-160,157),(190,290),.48)
    petg=mat('PETG',.03,.43,.08,.042)
    extrusion=mat('Anodised',.041,.29,.68,.013)
    black=mat('Charcoal',.016,.34,.24,.023)
    steel=mat('Steel',.37,.28,.80,.012)
    iron=mat('Iron',.14,.28,.78,.019)
    signal=mat('20C',(.94,.074,.0005),.34,.04,.022)
    deck=mat('Build plate',.095,.48,.58,.035)
    for i,o in O.items():
        m=petg
        if i in {17,18,19,28,29,30,31,32,33,34,35}:m=extrusion
        if i in {59,63,66,67,71,74,75,81,85,68,76,127,107,187,188,*range(108,127),*range(128,155)}:m=steel
        if i in {68,76,45,46,60,64,72,65,73,84,88,'padL','padR'}:m=iron
        if i in {80,83,87,91,78,89,9,11,51,'06B',52}:m=black
        if i in TABS:m=signal
        if i==77:m=deck
        if i in TOOL and i!='06B':
            m=steel if o.name.startswith(('Silver','Steel','Nickel')) or i in ('nozzle','hex','neck') else black
        # 深色原件同色处理；片中文字只在落版出现。
        o.data=o.data.copy()
        for slot in o.material_slots:
            slot.link='DATA'
        o.data.materials.clear()
        o.data.materials.append(m)
        if m in (extrusion,signal) or i in (53,54,55,56):
            mod=o.modifiers.new('Edge break','BEVEL')
            mod.limit_method='ANGLE'
            mod.width=.26 if m in (petg,black,signal,extrusion) else .12
            mod.segments=3
            mod.harden_normals=True
    bpy.ops.mesh.primitive_cube_add(size=1)
    page=bpy.context.object
    page.name='A4'
    page.dimensions=(297,.38,210)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    page.matrix_world=paper
    page.data.materials.append(mat('Cotton',.76,.82,0,.035))
    bevel=page.modifiers.new('Edge','BEVEL')
    bevel.width=.06
    bevel.segments=3
    bpy.ops.mesh.primitive_plane_add(size=60000,location=(0,0,FLOOR))
    ground=bpy.context.object
    floor=mat('Seamless',.82,.78,0)
    bs=floor.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=(1,1,1,1)
    bs.inputs['Emission Strength'].default_value=0.
    tree=floor.node_tree
    ao=tree.nodes.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value=155
    ao.samples=20 if mode=='film' else 32
    shadow=tree.nodes.new('ShaderNodeMath')
    shadow.operation='POWER'
    shadow.inputs[1].default_value=2.7
    tree.links.new(ao.outputs['AO'],shadow.inputs[0])
    multiplier=tree.nodes.new('ShaderNodeMath')
    multiplier.operation='MULTIPLY'
    multiplier.inputs[1].default_value=2.7
    tc=tree.nodes.new('ShaderNodeTexCoord')
    axes=tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(tc.outputs['Window'],axes.inputs[0])
    fade=tree.nodes.new('ShaderNodeMapRange')
    fade.inputs['To Min'].default_value=2.
    fade.inputs['To Max'].default_value=3.65
    tree.links.new(axes.outputs[1],fade.inputs['Value'])
    tree.links.new(fade.outputs[0],multiplier.inputs[1])
    tree.links.new(shadow.outputs[0],multiplier.inputs[0])
    emit=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(multiplier.outputs[0],emit.inputs['Strength'])
    path=tree.nodes.new('ShaderNodeLightPath')
    mix=tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(path.outputs[0],mix.inputs[0])
    tree.links.new(bs.outputs[0],mix.inputs[1])
    tree.links.new(emit.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
    ground.data.materials.append(floor)

def render(f):
    filepath=work/mode/('%04d.png'%f)
    if mode=='film' and filepath.exists():
        return
    begin=time.monotonic()
    delta=pose(f)
    for k,o in O.items():
        o.matrix_world=delta[k] @ orig[k]
    sc.camera.matrix_world,sc.camera.data.ortho_scale=camera(f)
    sc.render.filepath=str(filepath)
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print('DONE',f, round(time.monotonic()-begin,3),flush=True)

if mode in ('gate','film','cover'):
    framing()
    (work/'geometry.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=float)+'\n',encoding='utf-8')
if mode!='gate':
    studio()
    if mode=='film':
        for f in (range(14,583) if not frames else map(int,frames)):
            render(f)
    elif mode=='cover':
        render(582)
    else:
        for f in map(int,frames):
            render(f)
