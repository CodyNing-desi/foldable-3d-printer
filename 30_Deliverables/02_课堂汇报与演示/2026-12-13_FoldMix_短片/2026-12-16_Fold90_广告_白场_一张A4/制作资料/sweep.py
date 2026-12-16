"""逐帧筛查运动件。blender -b --disable-autoexec -P sweep.py -- WORK gate
读渲染脚本的同一份姿态与网格。只检查相对运动组，未检查组内装配或帧间扫掠。
"""
import sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import defaultdict

args = sys.argv[sys.argv.index('--')+1:]
assert args[1]=='gate'
script = Path(__file__).resolve().with_name('studio.py')
sys.path.insert(0, str(script.parent))
sys.dont_write_bytecode = True
import json
import numpy as np
import bpy
from studio import O, TOOL, BED, TABS, G, D, I, v0, pose, transform, vertices, work, sc

# 对照源文件自带的静态收纳场景。排除四个已更换的限位座，
# 为左右 Z 开关及拨杆补偿指定的内移量。
ref = bpy.data.scenes['R4.1_Folded']
bpy.context.window.scene = ref
other = {int(k) if k.isdigit() else k:o for o in ref.objects for k in [o['source_key']]}
assert set(other)==set(O)-TOOL-TABS
end = pose(582)
errors = []
for k,o in other.items():
    if k in (53,54,55,56):
        continue
    points = vertices(o, o.matrix_world)
    if k in (4,5,6,7):
        points[:,0] += (-.95 if k<6 else .95)
    diff = points-transform(v0[k],end[k])
    errors.append(float(np.linalg.norm(diff,axis=1).max()))
bpy.context.window.scene = sc
assert len(errors)==198 and max(errors)<.001


groups = [TOOL, BED, {213}, {214}, {68}, {76}, G, D]
groups.append(set(O) - set.union(*groups))
keys = [i for group in groups for i in sorted(group, key=str)]
index = {i:j for j,i in enumerate(keys)}
assert len(keys)==len(O)==len(index)
faces = {i:[tuple(p.vertices) for p in O[i].data.polygons] for i in keys}
cache = {}
box = np.array([[v0[i].min(0), v0[i].max(0)] for i in keys])
mid = box.mean(1)
radius = (box[:,1]-box[:,0]) * .5
ix = [np.array([index[i] for i in group]) for group in groups]
checks = {}
unexpected = []

# 起始配合接触面、源模型内部的压齿片与带、导轨和滑块。
contacts = {(213,209),(213,210),(214,211),(214,212),('06B',52),(40,42),(41,43)}
inherited = {(11,89),(61,67),(62,67),(69,75),(70,75)}

def tree(i, m):
    if i not in cache or cache[i][0] != m:
        cache[i] = (m.copy(), BVHTree.FromPolygons(transform(v0[i],m).tolist(), faces[i]))
    return cache[i][1]

def screen(name,start,stop,moving):
    details = defaultdict(list)
    tested = 0
    for f in range(start, stop+1):
        d = pose(f)
        lo,hi = np.zeros_like(mid),np.zeros_like(mid)
        for group in ix:
            m = np.array(d[keys[group[0]]])
            centers = mid[group] @ m[:3,:3].T + m[:3,3]
            ext = radius[group] @ np.abs(m[:3,:3]).T
            lo[group] = centers-ext
            hi[group] = centers+ext
        for active in moving:
            others = np.concatenate([g for i,g in enumerate(ix) if i not in moving or i>active])
            cand = (np.minimum(hi[ix[active],None,:],hi[others][None,:,:])
                    - np.maximum(lo[ix[active],None,:],lo[others][None,:,:]))
            for aa,bb in zip(*np.nonzero(np.all(cand>0.001,axis=2))):
                a,b = keys[ix[active][aa]],keys[others[bb]]
                if name=='slide' and b in D:
                    continue  # 龙门与铰座共同平移
                tested += 1
                hits = tree(a,d[a]).overlap(tree(b,d[b]))
                if hits:
                    details[a,b].append(f)
                    if (a,b) in inherited or ((a,b) in contacts and d[a]==I and d[b]==I):
                        continue
                    unexpected.append([a,b,f])
    checks[name] = dict(frames=[start,stop], candidate_tests=tested,
                        hits={f'{a} x {b}':[min(fs),max(fs),len(fs)] for (a,b),fs in details.items()})
    print(name, checks[name], flush=True)

screen('tabs',203,287,[2,3])
screen('module',48,144,[0])
screen('bed',154,192,[1])
screen('release',288,331,[4,5])
screen('relock',544,582,[4,5])
screen('fold',336,462,[6])
screen('slide',475,538,[6,7])
result = dict(folded_parity_meshes=len(errors), max_vertex_deviation_mm=max(errors),
              scope='渲染修饰前的网格，仅列所检运动组与帧。未查组内、帧间、纸、地面或实物。',
              method='各轴包围盒相交 >0.001 mm 后做 BVH 表面相交筛查。hits 为首帧、末帧、帧数。',
              initial_contact_pairs=sorted(contacts,key=str), inherited_overlap_pairs=sorted(inherited),
              checks=checks, unexpected=unexpected)
(work/'sweep.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert not unexpected, unexpected[:10]
