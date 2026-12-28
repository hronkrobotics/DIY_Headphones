"""Photo studio. Runs in the Python that has Blender (bpy):  .venv-blender/Scripts/python render/studio.py jobs.json
A job: npz, path, view [x,y,z], plus optional w, h, lens, zoom, target, colors, hide, move, samples, shadow, light, dof."""
import bpy, json, math, sys, os, numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, '..', 'cad', 'out', 'tex')
def hexc(h): h = h.lstrip('#'); return tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16)/255/12.92 for i in (0, 2, 4))
#        colour, metal, roughness, grain, extras
MATS = {'ring': ('#c8501a', 0, .5, .3, {}), 'face': ('#33363b', 0, .52, .35, {}), 'shell': ('#383b40', 0, .46, .4, {}), 'dark': ('#17181a', 0, .5, .4, {}), 'accent': ('#d9541e', 0, .45, .3, {}), 'petg': ('#26282b', 0, .4, .2, {}), 'arm': ('#26282c', 0, .5, .35, {}), 'soft': ('#1d1f22', 0, .72, .25, {}), 'clear': ('#dfe9ef', 0, .22, 0, {}),
        'steel': ('#c9ccd0', 1, .2, 0, {}), 'brushed': ('#b9bcc0', 1, .34, .1, {}), 'zinc': ('#aab0b6', 1, .4, .2, {}), 'gold': ('#c79a4b', 1, .3, .05, {}), 'black': ('#0c0c0d', 0, .35, 0, {}), 'white': ('#e9e9e6', 0, .5, 0, {}),
        'pcb': ('#0d0f12', 0, .32, 0, {}), 'pcbgreen': ('#0f5a36', 0, .35, 0, {}), 'pcbred': ('#8e1b1b', 0, .35, 0, {}), 'pcbblue': ('#123f86', 0, .35, 0, {}), 'red': ('#c22a2a', 0, .3, 0, {}), 'blue': ('#1f3fae', 0, .25, 0, {}), 'cell': ('#c9d2dc', .6, .35, .05, {}),
        'cream': ('#d9d2bd', 0, .45, 0, {}), 'green': ('#2f9e6e', 0, .3, 0, {}), 'foam': ('#1b1c1e', 0, .95, .6, {}), 'led': ('#ff7a2f', 0, .4, 0, {'glow': 6}), 'ledg': ('#4be07a', 0, .4, 0, {'glow': 5}), 'w_red': ('#cf2a20', 0, .42, 0, {}), 'w_black': ('#17181a', 0, .42, 0, {}), 'w_blue': ('#2f6be0', 0, .42, 0, {}), 'w_white': ('#efeee9', 0, .42, 0, {}), 'w_yellow': ('#eebb1c', 0, .42, 0, {}), 'w_green': ('#1f9a55', 0, .42, 0, {}), 'braid': ('#2b2d31', 0, .75, 1, {}), 'jacket': ('#5b6068', 0, .5, .1, {}), 'natural': ('#ece6d6', 0, .38, 0, {}), 'cream2': ('#86b7d6', 0, .4, 0, {}), 'skin': ('#c3c6ca', 0, .62, .1, {}), 'orange': ('#e0561c', 0, .5, .3, {}), 'cut_shell': ('#9aa1aa', 0, .7, 0, {}), 'cut_face': ('#9aa1aa', 0, .7, 0, {}), 'cut_ring': ('#f2905a', 0, .7, 0, {}), 'cut_brushed': ('#eceef0', .3, .5, 0, {}), 'cut_knit': ('#cfc8ba', 0, .95, 1, {}), 'cut_black': ('#3c3f44', 0, .7, 0, {}), 'cut_mesh': ('#3c3f44', 0, .7, 0, {}), 'cut_zinc': ('#dfe2e5', .3, .5, 0, {}), 'cut_petg': ('#767b83', 0, .7, 0, {}), 'cut_dark': ('#767b83', 0, .7, 0, {}), 'cut_foam': ('#565b63', 0, .95, .8, {}), 'bluepart': ('#2563c4', 0, .5, .3, {}), 'tool': ('#7d848d', 0, .5, .35, {}), 'tool2': ('#d9541e', 0, .48, .3, {})}
KNIT = {'knit': ('#1d1f22', '#6a6e75'), 'canopy': ('#17181b', '#555960')}
def nodes(m): m.use_nodes = True; t = m.node_tree; return t, next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
def image(t, f, uv, scale=1.0, data=True):
    i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(TEX, f), check_existing=True); i.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); t.links.new(uv.outputs['UV'], mp.inputs['Vector']); t.links.new(mp.outputs['Vector'], i.inputs['Vector']); return i
def material(name, over):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); t, b = nodes(m)
    if name.startswith('ghost'):                                                     # see-through plastic: clear when you look straight at it, visible at its edges
        lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; p = t.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 2.6; q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; top, low = (.5, .035) if name == 'ghost' else (.22, .012); q.inputs[1].default_value = top; q.inputs[2].default_value = low
        t.links.new(lw.outputs['Facing'], p.inputs[0]); t.links.new(p.outputs[0], q.inputs[0]); t.links.new(q.outputs[0], b.inputs['Alpha']); b.inputs['Base Color'].default_value = (*hexc(over.get(name, '#6f86a6')), 1); b.inputs['Roughness'].default_value = .35; return m
    if name in KNIT or name == 'mesh':
        uv = t.nodes.new('ShaderNodeTexCoord'); dark, light = over.get(name, KNIT.get(name, ('#1a1b1e', '#8a8e94'))); mix = t.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        mix.inputs['A'].default_value = (*hexc(dark), 1); mix.inputs['B'].default_value = (*hexc(light), 1); bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .9; bu.inputs['Distance'].default_value = .28
        if name == 'mesh':
            h, a = image(t, 'mesh_h.png', uv), image(t, 'mesh_a.png', uv); t.links.new(a.outputs['Color'], b.inputs['Alpha']); mix.inputs['Factor'].default_value = .35
        else:
            h, c = image(t, 'knit_h.png', uv), image(t, 'knit_c.png', uv); t.links.new(c.outputs['Color'], mix.inputs['Factor'])
        t.links.new(h.outputs['Color'], bu.inputs['Height']); t.links.new(bu.outputs['Normal'], b.inputs['Normal']); t.links.new(mix.outputs['Result'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .82; b.inputs['Sheen Weight'].default_value = .25; b.inputs['Sheen Roughness'].default_value = .5; return m
    col, metal, rough, grain, ex = MATS.get(name, ('#888888', 0, .5, 0, {})); col = over.get(name, col)
    b.inputs['Base Color'].default_value = (*hexc(col), 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if 'glow' in ex: b.inputs['Emission Color'].default_value = (*hexc(col), 1); b.inputs['Emission Strength'].default_value = ex['glow']
    if grain:
        tc = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3.2; no.inputs['Detail'].default_value = 5; bu = t.nodes.new('ShaderNodeBump')
        bu.inputs['Strength'].default_value = grain*.5; bu.inputs['Distance'].default_value = .05; t.links.new(tc.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m
def area(loc, target, size, power, col=(1, 1, 1), sy=None):
    d = bpy.data.lights.new('l', 'AREA'); d.energy, d.size, d.color = power, size, col
    if sy: d.shape = 'RECTANGLE'; d.size_y = sy
    o = bpy.data.objects.new('l', d); o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def build(job):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; z = np.load(job['npz']); obs = {}; over = job.get('colors', {}); lo, hi, pts = np.full(3, 1e9), np.full(3, -1e9), []
    for key in z.files:
        n, mat, q = key.split('|')
        if q != 'v' or any(n.startswith(x) for x in job.get('hide', [])) or ('only' in job and not any(n.startswith(x) for x in job['only'])): continue
        v, f, nn, uv = (z[f'{n}|{mat}|{c}'] for c in 'vfnt'); me = bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(3*len(f)); me.loops.foreach_set('vertex_index', f.ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, 3*len(f), 3, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
        me.normals_split_custom_set_from_vertices(nn.tolist())
        if len(uv): l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv[f.ravel()].ravel())
        mat = next((m for k, m in job.get('paint', {}).items() if n.startswith(k)), mat); me.materials.append(material(mat, over)); ob = bpy.data.objects.new(n, me); sc.collection.objects.link(ob); obs[f'{n}|{key.split(chr(124))[1]}'] = ob
        mv = next((m for k, m in job.get('move', {}).items() if n.startswith(k)), None)
        if mv: ob.location = mv; v = v+np.array(mv)
        if not any(n.startswith(x) for x in job.get('loose', [])): lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0)); pts.append(v[::max(1, len(v)//300)])
    if 'worn' in job:                                                                # a head, and headphones that bend (see cad/worn.py)
        k = np.load(job['worn']); me = bpy.data.meshes.new('head'); me.from_pydata(k['head|v'].tolist(), [], k['head|f'].tolist()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(k['head|n'].tolist()); me.materials.append(material('skin', over)); sc.collection.objects.link(bpy.data.objects.new('head', me))
    pts = np.vstack(pts); c, size = (lo+hi)/2, float(np.linalg.norm(hi-lo)); d = Vector(job['view']).normalized(); w, h = job.get('w', 1600), job.get('h', 1200)
    cam = bpy.data.cameras.new('cam'); cam.lens, cam.sensor_width, cam.clip_end = job.get('lens', 85), 36, 1e5; o = bpy.data.objects.new('cam', cam); q = (-d).to_track_quat('-Z', 'Y'); o.rotation_euler = q.to_euler(); r = np.array(q.to_matrix()); p = (pts-c)@r
    tx = 18/cam.lens; ty = tx*h/w; m = 1.1/job.get('zoom', 1); cc = c.copy()
    if 'target' in job: cc = np.array(job['target'], float); dist = job['dist']
    else:
        for _ in range(4):
            dist = max((np.abs(p[:, 0])*m/tx+p[:, 2]).max(), (np.abs(p[:, 1])*m/ty+p[:, 2]).max()); k = dist-p[:, 2]; sx, sy = p[:, 0]/k, p[:, 1]/k; mx, my = (sx.max()+sx.min())/2*dist, (sy.max()+sy.min())/2*dist; p[:, 0] -= mx; p[:, 1] -= my; cc = cc+r@np.array([mx, my, 0])
    o.location = Vector(cc)+d*dist; sc.collection.objects.link(o); sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = w, h
    if job.get('dof'): cam.dof.use_dof = True; cam.dof.focus_distance = dist-job.get('focus', 0); cam.dof.aperture_fstop = job['dof']; 
    sc.unit_settings.scale_length = .001
    s = 14*size
    if job.get('shadow', 1):
        g = bpy.data.meshes.new('g'); zf = job.get('floor', lo[2]-.3); g.from_pydata([(-s, -s, zf), (s, -s, zf), (s, s, zf), (-s, s, zf)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('g', g); go.is_shadow_catcher = True; sc.collection.objects.link(go)
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.86, .89, .94, 1); L = job.get('light', 1.0); bg.inputs[1].default_value = .42*L
    right = d.cross(Vector((0, 0, 1))).normalized(); u = Vector((0, 0, 1)); C = Vector(((lo+hi)/2).tolist()); R = size; k = R*R*L
    area(C+(d*.55-right*1.35+u*1.5)*R, C, R*1.2, 17*k); area(C+(-d*1.25+right*1.25+u*.9)*R, C, R*.9, 26*k, (.93, .96, 1)); area(C+(-d*1.1-right*1.4+u*.5)*R, C, R*.7, 13*k, (1, .97, .94)); area(C+(d*1.2+right*1.7+u*.25)*R, C, R*1.3, 5*k, (1, .97, .94)); area(C+u*1.9*R, C, R*1.1, 9*k)
    if job.get('front'): area(C+(d*1.7+u*.45)*R, C, R*1.5, job['front']*k)                                                     # light into an open cup
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'GPU'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for dv in pr.devices: dv.use = dv.type == 'OPTIX'
    cy.samples = job.get('samples', 160); cy.use_denoising = True; cy.denoiser = 'OPTIX'; cy.max_bounces = 8; cy.transparent_max_bounces = 64; sc.render.film_transparent = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = job.get('exposure', .35); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    return sc, obs
def pose(ob, m):
    "m: {'move': [x, y, z], 'turn': [degrees, [axis], [point]], 'shape': [file, name], 'gone': True}. shape: new places for all corners. gone: not there yet"
    ob.hide_render = m.get('gone', False)
    if 'shape' in m: z = FILES.setdefault(m['shape'][0], np.load(m['shape'][0])); ob.data.vertices.foreach_set('co', z[m['shape'][1]+'|v'].ravel()); ob.data.update(); ob.data.normals_split_custom_set_from_vertices(z[m['shape'][1]+'|n'].tolist())
    M = Matrix.Translation(m.get('move', (0, 0, 0)))
    if 'turn' in m: a, ax, at = m['turn']; at = Vector(at); M = M @ Matrix.Translation(at) @ Matrix.Rotation(math.radians(a), 4, Vector(ax)) @ Matrix.Translation(-at)
    ob.matrix_world = M
def bend(obs, k, i):
    "moves every piece to picture i of a cad/worn.py file"
    O, T, Y = k['O'][i], k['T'][i], k['Y'][i]; X = np.array([0, 1, 0]); p = float(k['press'][i])*5/21.5
    for n, ob in obs.items():
        if 'm|'+n in k: ob.matrix_world = Matrix(k['m|'+n][i].tolist())
        if 'i|'+n in k:
            j, c, m = k['i|'+n], k['c|'+n], k['n|'+n]; f = lambda w: w[:, :1]*X+w[:, 1:2]*Y[j]+w[:, 2:]*T[j]; ob.data.vertices.foreach_set('co', (O[j]+f(c)).astype('f4').ravel()); ob.data.update(); ob.data.normals_split_custom_set_from_vertices(f(m).tolist())
        if n.startswith('foam_'):
            if 'rest' not in ob: v = np.zeros(3*len(ob.data.vertices), 'f4'); ob.data.vertices.foreach_get('co', v); FOAM[n] = v.reshape(-1, 3); ob['rest'] = 1
            v = FOAM[n].copy(); q = 1 if n[5] == 'R' else -1; z = q*v[:, 0]-54.8+2.3; v[:, 0] = np.where(z < 0, q*(54.8-2.3+z*(1-p)), v[:, 0]); ob.data.vertices.foreach_set('co', v.ravel()); ob.data.update()
FOAM, FILES = {}, {}
def snap(sc, path):
    "takes the picture, then the shadow on the ground as a picture of its own, so that edges stay clean"
    g = bpy.data.objects.get('g'); sc.render.filepath = os.path.abspath(path)
    if g: g.hide_render = True
    bpy.ops.render.render(write_still=True)
    if not g: return
    g.hide_render = False; rest = [o for o in sc.collection.objects if o.type == 'MESH' and o is not g]; n = sc.cycles.samples; sc.cycles.samples = min(n, 48); sc.render.filepath = os.path.abspath(path[:-4]+'_shadow.png')
    for o in rest: o.visible_camera = False
    bpy.ops.render.render(write_still=True); sc.cycles.samples = n
    for o in rest: o.visible_camera = True
if __name__ == '__main__':
    from bpy_extras.object_utils import world_to_camera_view as seen
    for job in json.load(open(sys.argv[1], encoding='utf8')):
        sc, obs = build(job); bpy.context.view_layer.update()
        for k, q in job.get('marks', {}).items(): u = seen(sc, sc.camera, Vector(q)); print('MARK', json.dumps([job['path'], k, round(u.x, 4), round(1-u.y, 4)]))
        if 'worn' in job:
            k = dict(np.load(job['worn'])); n = len(k['O']); FOAM.clear(); sc.render.use_persistent_data = True; order = job.get('order', [0])
            for i, q in enumerate(order): bend(obs, k, q); snap(sc, job['path'] % i if '%' in job['path'] else job['path'])
        elif 'frames' in job:
            sc.render.use_persistent_data = True
            for i, fr in enumerate(job['frames']):
                for n, ob in obs.items():
                    m = next((v for k, v in fr.items() if n.startswith(k)), None)
                    if m: pose(ob, m)
                snap(sc, job['path'] % i)
        else: snap(sc, job['path'])
        print('PHOTO', job['path'])
