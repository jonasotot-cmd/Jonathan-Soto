# Byggsatsen för världarna: brus, nät, material, strödda saker, växter, stenar, moln, kamera och rendering.
# Allt skrivs i appens koordinater: x åt höger, y uppåt, z mot kameran. b3() gör om till Blenders.
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, Euler

PI = math.pi
DATA = {}  # det som appen behöver veta om bilden
HAR = os.path.dirname(os.path.abspath(__file__))
rs = np.random.default_rng(7)
def fro(n):
    global rs; rs = np.random.default_rng(n); return rs
def b3(p): p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
def lin(c):  # '#rrggbb' → linjär färg
    if not isinstance(c, str): return tuple(c)[:3]
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)
def mix(a, b, t): return a + (b - a) * t
def kl(x, a=0., b=1.): return np.clip(x, a, b)
def steg(a, b, x): t = kl((x - a) / (b - a)); return t * t * (3 - 2 * t)

# ---------- Brus ----------
def _h(i, j, k, s=0):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 912931) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffffff) / 4294967295.
def brus(x, y, z, s=0):
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
    i, j, k = [np.floor(q).astype(np.int64) for q in (x, y, z)]; f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, v, w = f(x - i), f(y - j), f(z - k)
    L = lambda a, b, t: a + (b - a) * t; H = lambda a, b, c: _h(i + a, j + b, k + c, s)
    return L(L(L(H(0, 0, 0), H(1, 0, 0), u), L(H(0, 1, 0), H(1, 1, 0), u), v), L(L(H(0, 0, 1), H(1, 0, 1), u), L(H(0, 1, 1), H(1, 1, 1), u), v), w) * 2 - 1
def fbm(x, y, z, o=4, s=0, l=2.03, g=.5):
    r = 0.; a = 1.; t = 0.
    for i in range(o): r = r + a * brus(np.asarray(x) * l ** i, np.asarray(y) * l ** i, np.asarray(z) * l ** i, s + i); t += a; a *= g
    return r / t

# ---------- Scen ----------
def ny(prov=64, brusmal=.02):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.preferences.addon_enable(module='cycles')
    except Exception: pass
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = prov; c.use_adaptive_sampling = True; c.adaptive_threshold = brusmal; c.adaptive_min_samples = 12
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 10; c.volume_bounces = 0
    c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.use_light_tree = True
    s.cycles_curves.shape = 'RIBBONS'; s.cycles_curves.subdivisions = 2
    s.view_settings.view_transform = 'Standard'
    s.render.use_persistent_data = True; s.render.film_transparent = False
    v = bpy.context.view_layer; v.use_pass_z = True; v.use_pass_mist = True; v.use_pass_diffuse_direct = True; v.use_pass_diffuse_indirect = True; v.use_pass_diffuse_color = True; v.use_pass_emit = True
    for n in ('vind', 'vatten'): a = v.aovs.add(); a.name = n; a.type = 'VALUE'
    v.lightgroups.add(name='sol')
    return s
KAM = {}
def ibild(x, y, z, marg=.1):  # syns punkten? Ger mask och avstånd
    P = np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)), -1) - KAM['p']; f = P @ KAM['f']; return (f > .3) & (np.abs(P @ KAM['r']) < f * KAM['hx'] * (1 + marg) + .3) & (np.abs(P @ KAM['u']) < f * KAM['hy'] * (1 + marg) + .5), f
def kamera(p, m, hx, hy, bredd, fokus=None, blandare=0.):
    """p, m i appens mått. hx, hy = tan av halva bildvinkeln åt sidan och uppåt."""
    s = bpy.context.scene; c = bpy.data.cameras.new('kam'); o = bpy.data.objects.new('kam', c); s.collection.objects.link(o)
    q, w = np.asarray(p, float), np.asarray(m, float); f = (w - q) / np.linalg.norm(w - q); r = np.cross(f, [0, 1., 0]); r /= np.linalg.norm(r); KAM.update(p=q, f=f, r=r, u=np.cross(r, f), hx=hx, hy=hy)
    a, b = Vector(b3(p)), Vector(b3(m)); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('-Z', 'Y')
    c.sensor_fit = 'HORIZONTAL'; c.angle_x = 2 * math.atan(hx); c.clip_start = .05; c.clip_end = 2000
    s.render.resolution_x = int(bredd); s.render.resolution_y = int(round(bredd * hy / hx)); s.render.resolution_percentage = 100; s.camera = o
    if blandare: c.dof.use_dof = True; c.dof.focus_distance = fokus or (b - a).length; c.dof.aperture_fstop = 1.; c.lens; c.dof.aperture_fstop = c.lens / 1000 / (2 * blandare)
    return o
def sol(rikt, farg='#fff1d6', styrka=4., mjuk=2.):
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = styrka; l.color = lin(farg); l.angle = math.radians(mjuk); o = bpy.data.objects.new('sol', l); bpy.context.scene.collection.objects.link(o); o.lightgroup = 'sol'; q = np.array(rikt, float); q /= np.linalg.norm(q); DATA['sol'] = [*map(lambda t: round(float(t), 4), q), farg, styrka]
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(b3(rikt)).to_track_quat('Z', 'Y'); return o
def lampa(p, farg, styrka, r=.2, m=None, form='POINT', b=1.):
    l = bpy.data.lights.new('lampa', form); l.energy = styrka; l.color = lin(farg)
    if form == 'AREA': l.size = b
    else: l.shadow_soft_size = r
    o = bpy.data.objects.new('lampa', l); o.location = b3(p); bpy.context.scene.collection.objects.link(o)
    if m is not None: o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(b3(m)) - o.location).to_track_quat('-Z', 'Y')
    return o

# ---------- Material: ett litet språk för noder ----------
class Nod:
    """n = Nod('namn'); n('BsdfPrincipled', {'Base Color': ...}) ger nodens första utgång. Värden kan vara tal, färger eller andra noders utgångar."""
    def __init__(s, namn='m', varld=False):
        if varld: s.m = bpy.data.worlds.new(namn); bpy.context.scene.world = s.m
        else: s.m = bpy.data.materials.new(namn)
        s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.varld = varld
    def __call__(s, typ, inn=None, ut=0, **prop):
        o = s.t.nodes.new('ShaderNode' + typ)
        for k, v in prop.items(): setattr(o, k, v)
        for k, v in (inn or {}).items(): s.satt(o, k, v)
        return o.outputs[ut] if ut is not None else o
    def satt(s, o, k, v):
        q = o.inputs[k]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, q)
        elif isinstance(v, str): q.default_value = (*lin(v), 1)
        elif isinstance(v, (tuple, list, np.ndarray)): v = [float(x) for x in v]; q.default_value = v + [1.] if len(v) == 3 and len(q.default_value) == 4 else v
        else: q.default_value = float(v) if not isinstance(q.default_value, int) else int(v)
    def m2(s, op, a, b=0., c=None, kl=False): return s('Math', {0: a, 1: b, **({2: c} if c is not None else {})}, operation=op, use_clamp=kl)
    def plus(s, a, b): return s.m2('ADD', a, b)
    def minus(s, a, b): return s.m2('SUBTRACT', a, b)
    def ggr(s, a, b): return s.m2('MULTIPLY', a, b)
    def karta(s, x, a, b, c=0., d=1., typ='SMOOTHSTEP'): return s('MapRange', {'Value': x, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, interpolation_type=typ)
    def bland(s, t, a, b, typ='MIX'):
        o = s.t.nodes.new('ShaderNodeMix'); o.data_type = 'RGBA'; o.blend_type = typ; o.clamp_factor = True
        s.satt(o, 0, t); s.satt(o, 6, a); s.satt(o, 7, b); return o.outputs[2]
    def ramp(s, x, *l, typ='LINEAR'):
        o = s.t.nodes.new('ShaderNodeValToRGB'); o.color_ramp.interpolation = typ; e = o.color_ramp.elements
        while len(e) < len(l): e.new(.5)
        for q, (p, c) in zip(e, l): q.position = p
        for q, (p, c) in zip(sorted(e, key=lambda q: q.position), sorted(l, key=lambda z: z[0])): q.color = (*lin(c), 1)
        s.satt(o, 0, x); return o.outputs[0]
    def pos(s): return s('NewGeometry', ut=0)
    def norm(s): return s('NewGeometry', ut=1)
    def obj(s): return s('TexCoord', ut=3)
    def xyz(s, v): o = s('SeparateXYZ', {0: v}, ut=None); return o.outputs[0], o.outputs[1], o.outputs[2]
    def brus(s, v, sk=5., det=4., r=.5, forv=0., ut=0): return s('TexNoise', {'Vector': v, 'Scale': sk, 'Detail': det, 'Roughness': r, 'Distortion': forv}, ut=ut)
    def skala(s, v, k): return s('VectorMath', {0: v, 1: k if isinstance(k, (tuple, list)) else (k, k, k)}, operation='MULTIPLY')
    def attr(s, namn, typ='GEOMETRY', ut=0): return s('Attribute', attribute_name=namn, attribute_type=typ, ut=ut)  # ut 0 färg, 2 tal
    def slump(s): return s('ObjectInfo', ut=5)
    def bula(s, h, k=.3, d=.05, n=None): return s('Bump', {'Height': h, 'Strength': k, 'Distance': d, **({'Normal': n} if n is not None else {})})
    def ut(s, bsdf, vind=None, vatten=None, h=None):
        o = s.t.nodes.new('ShaderNodeOutput' + ('World' if s.varld else 'Material')); s.t.links.new(bsdf, o.inputs[0])
        if h is not None: s.t.links.new(h, o.inputs[2]); s.m.displacement_method = 'BOTH'
        for n, v in (('vind', vind), ('vatten', vatten)):
            if v is not None: a = s.t.nodes.new('ShaderNodeOutputAOV'); a.aov_name = n; s.satt(a, 1, v)
        return s.m
    def pbr(s, c, r=.6, **k):
        e = {'sss': 'Subsurface Weight', 'sssr': 'Subsurface Radius', 'ssss': 'Subsurface Scale', 'met': 'Metallic', 'spec': 'Specular IOR Level', 'trans': 'Transmission Weight', 'ior': 'IOR', 'lack': 'Coat Weight', 'lackr': 'Coat Roughness', 'ludd': 'Sheen Weight', 'luddr': 'Sheen Roughness', 'luddc': 'Sheen Tint', 'em': 'Emission Color', 'ems': 'Emission Strength', 'n': 'Normal', 'alfa': 'Alpha'}
        return s('BsdfPrincipled', {'Base Color': c, 'Roughness': r, **{e[q]: v for q, v in k.items()}})
_mk = {}
def enkel(c, r=.6, namn=None, **k):  # enkelt material med färg och lite liv i ytan
    id = (str(c), r, str(sorted(k.items(), key=lambda q: q[0])))
    if id in _mk and _mk[id].users >= 0:
        try: _mk[id].name; return _mk[id]
        except ReferenceError: pass
    vind = k.pop('vind', None); bul = k.pop('bul', None); fl = k.pop('flack', .12); n = Nod(namn or 'enkel'); p = n.obj(); b = n.brus(p, k.pop('fs', 3.), 4); col = n.bland(n.karta(b, .3, .7), tuple(x * (1 - fl) for x in lin(c)), tuple(min(1, x * (1 + fl)) for x in lin(c)))
    if bul: k['n'] = n.bula(n.brus(p, bul[0], 5), bul[1], bul[2] if len(bul) > 2 else .03)
    m = n.ut(n.pbr(col, r, **k), vind=vind); _mk[id] = m; return m

# ---------- Nät ----------
def lagg(o, sam=None): (sam or bpy.context.scene.collection).objects.link(o); return o
def nat(namn, V, F, mat=None, slat=True, attr=None, sam=None, lank=True):
    """V i appens mått (n,3), F (m,3|4) moturs utifrån sett."""
    me = bpy.data.meshes.new(namn); V = b3(V).astype(np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(F), slat))
    for n, v in (attr or {}).items():
        v = np.asarray(v, np.float32)
        if v.ndim == 1: a = me.attributes.new(n, 'FLOAT', 'POINT'); a.data.foreach_set('value', v)
        elif v.shape[1] == 3 and n.startswith('v'): a = me.attributes.new(n, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', v.ravel())
        else: a = me.attributes.new(n, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([v, np.ones((len(v), 1), np.float32)], 1).ravel() if v.shape[1] == 3 else v.ravel())
    me.update(calc_edges=True)
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(namn, me); return lagg(o, sam) if lank else o
def rutnat(xs, zs, h, mat, namn='mark', attr=None):
    X, Z = np.meshgrid(xs, zs); Y = h(X, Z); a, b = X.shape; i = np.arange(a * b).reshape(a, b)
    F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    return nat(namn, np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat, attr={k: np.asarray(f(X, Z, Y)).reshape(-1, *np.asarray(f(X, Z, Y)).shape[2:]) for k, f in (attr or {}).items()})
def tatare(a, b, n, mitt=0., k=.55):  # tätare rutor nära mitten
    t = np.linspace(-1, 1, n); t = np.sign(t) * (np.abs(t) * k + (1 - k) * np.abs(t) ** 3); return np.where(t < 0, mitt + (mitt - a) * t, mitt + (b - mitt) * t)
def rotm(rx=0, ry=0, rz=0): return np.array(Euler((rx, ry, rz), 'XYZ').to_matrix())
def sla(l):  # slår ihop [(V, F, attr?)] till ett nät
    V, F, n = [], [], 0; A = {}
    for q in l:
        v, f = np.asarray(q[0]), np.asarray(q[1]); V.append(v); F.append(f + n); n += len(v)
        for k, x in (q[2] if len(q) > 2 else {}).items(): x = np.asarray(x, float); A.setdefault(k, []).append(np.full(len(v), float(x)) if x.ndim == 0 else x if len(x) == len(v) else np.broadcast_to(x, (len(v), len(x))))
    if len({f.shape[1] for f in F}) > 1: F = [f if f.shape[1] == 3 else np.concatenate([f[:, :3], f[:, [0, 2, 3]]]) for f in F]
    return np.concatenate(V), np.concatenate(F), {k: np.concatenate(x) for k, x in A.items()}
def flytta(q, p=(0, 0, 0), s=1., r=(0, 0, 0)): return ((np.asarray(q[0]) * s) @ rotm(*r).T + np.asarray(p, float), *q[1:])
def klot(n=3):
    import bmesh
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1); b.verts.ensure_lookup_table(); V = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); return V[:, [0, 2, 1]] * [1, 1, -1], F
def svarv(prof, n=32, r_=None):  # [(radie, höjd)] snurras runt y-axeln
    prof = np.asarray(prof, float); a = np.arange(n) / n * 2 * PI; R = prof[:, 0][:, None] * (1 if r_ is None else r_(a, prof[:, 1][:, None])); V = np.stack([R * np.cos(a), np.repeat(prof[:, 1][:, None], n, 1), R * np.sin(a)], -1).reshape(-1, 3)
    i = np.arange(len(prof) * n).reshape(len(prof), n); j = np.roll(i, -1, 1); return V, np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)
def ror(P, R, n=10, tak=True):  # rör genom punkter med radie
    P = np.asarray(P, float); R = np.broadcast_to(np.asarray(R, float), (len(P),)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; u = np.array([0, 1., 0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0]); V = []
    for p, t, r in zip(P, T, R): u = u - t * (u @ t); u /= np.linalg.norm(u) + 1e-9; w = np.cross(t, u); a = np.arange(n) / n * 2 * PI; V.append(p + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    V = np.concatenate(V); i = np.arange(len(P) * n).reshape(len(P), n); j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    if tak: k = len(V); V = np.concatenate([V, [P[0]], [P[-1]]]); a = np.arange(n); F = np.concatenate([F, np.stack([np.full(n, k), (a + 1) % n, a, a], -1), np.stack([np.full(n, k + 1), i[-1][a], i[-1][(a + 1) % n], i[-1][(a + 1) % n]], -1)]);
    return V, F
def kurva(P, n=40):  # mjuk kurva genom punkter (Catmull–Rom)
    P = np.asarray(P, float); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); t = np.linspace(0, len(P) - 1 - 1e-6, n); i = t.astype(int); u = (t - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)
def lada(p, h, mat, fas=.03, r=(0, 0, 0), namn='lada', sam=None, seg=2, lank=True):  # rundad låda: mitt, halva mått
    import bmesh
    b = bmesh.new(); bmesh.ops.create_cube(b, size=2); bmesh.ops.scale(b, vec=(h[0], h[2], h[1]), verts=b.verts)
    if fas: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(fas, min(h) * .95), segments=seg, profile=.6, affect='EDGES')
    me = bpy.data.meshes.new(namn); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update()
    try: me.set_sharp_from_angle(angle=.7)
    except Exception: pass
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(namn, me); o.location = b3(p); o.rotation_mode = 'XYZ'; M = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); o.rotation_euler = (M @ Euler(r, 'XYZ').to_matrix() @ M.transposed()).to_euler(); return lagg(o, sam) if lank else o
def kub(p, h, r=(0, 0, 0)):
    V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * h; F = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); return V @ rotm(*r).T + np.asarray(p, float), F
def satt(o, p=(0, 0, 0), s=1., ry=0., rx=0., rz=0.):
    M = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); o.location = b3(p); o.scale = (s,) * 3 if np.isscalar(s) else (s[0], s[2], s[1]); o.rotation_mode = 'XYZ'; o.rotation_euler = (M @ (Euler((0, ry, 0)).to_matrix() @ Euler((rx, 0, rz)).to_matrix()) @ M.transposed()).to_euler(); return o
def grupp(namn, objekt, p=(0, 0, 0), s=1., ry=0.):  # samlar delar under ett tomt objekt så att hela saken kan flyttas
    e = bpy.data.objects.new(namn, None); lagg(e); satt(e, p, s, ry)
    for o in objekt: o.parent = e
    return e
def underdela(o, n=1, enkel_=False): m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; m.subdivision_type = 'SIMPLE' if enkel_ else 'CATMULL_CLARK'; return o

# ---------- Strö ut många likadana saker ----------
_sg = {}
def stro(namn, former, pos, vrid=None, skala=1., val=None, farg=None, sam=None):
    """former: lista med objekt (ej länkade). pos (n,3) i appens mått, vrid (n,) runt y eller (n,3), skala tal eller (n,) eller (n,3)."""
    pos = np.asarray(pos, float); n = len(pos)
    if not n: return None
    c = bpy.data.collections.new('form_' + namn)
    for i, o in enumerate(former): o.name = f'{namn}_{i:03d}'; c.objects.link(o)
    me = bpy.data.meshes.new(namn); me.vertices.add(n); me.vertices.foreach_set('co', b3(pos).astype(np.float32).ravel())
    v = np.zeros((n, 3));
    if vrid is not None: vrid = np.asarray(vrid, float); v = np.stack([vrid * 0, vrid * 0, vrid], -1) if vrid.ndim == 1 else np.stack([vrid[:, 0], -vrid[:, 2], vrid[:, 1]], -1)
    s = np.asarray(skala, float); s = np.full((n, 3), s) if s.ndim == 0 else np.repeat(s[:, None], 3, 1) if s.ndim == 1 else s[:, [0, 2, 1]]
    for k, x in (('vrid', v), ('skala', s)): a = me.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', x.astype(np.float32).ravel())
    a = me.attributes.new('val', 'INT', 'POINT'); a.data.foreach_set('value', (np.asarray(val) if val is not None else rs.integers(0, len(former), n)).astype(np.int32))
    if farg is not None: a = me.attributes.new('ton', 'FLOAT_COLOR', 'POINT'); f = np.asarray(farg, np.float32); a.data.foreach_set('color', np.concatenate([f, np.ones((n, 1), np.float32)], 1).ravel())
    me.update(); o = bpy.data.objects.new(namn, me); lagg(o, sam)
    g = bpy.data.node_groups.new('stro_' + namn, 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes; L = g.links
    i, u, ip, ci = N.new('NodeGroupInput'), N.new('NodeGroupOutput'), N.new('GeometryNodeInstanceOnPoints'), N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = c; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip.inputs['Pick Instance'].default_value = True
    def at(k, t): q = N.new('GeometryNodeInputNamedAttribute'); q.data_type = t; q.inputs[0].default_value = k; return next(z for z in q.outputs if z.name == 'Attribute' and z.enabled)
    L.new(i.outputs[0], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance']); L.new(at('val', 'INT'), ip.inputs['Instance Index']); L.new(at('vrid', 'FLOAT_VECTOR'), ip.inputs['Rotation']); L.new(at('skala', 'FLOAT_VECTOR'), ip.inputs['Scale']); L.new(ip.outputs[0], u.inputs[0])
    m = o.modifiers.new('stro', 'NODES'); m.node_group = g; return o
def spridd(n, x0, x1, z0, z1, ok=None, avst=0., grund=None):  # slumpade punkter (n,2) i en yta, ev. glest utspridda
    P = np.empty((0, 2))
    for _ in range(40):
        q = np.stack([rs.uniform(x0, x1, n * 3), rs.uniform(z0, z1, n * 3)], -1)
        if ok is not None: q = q[ok(q[:, 0], q[:, 1])]
        if avst:
            ut = list(P)
            for p in q:
                a = avst(p[0], p[1]) if callable(avst) else avst
                if all((p[0] - r[0]) ** 2 + (p[1] - r[1]) ** 2 > a * a for r in ut): ut.append(p)
                if len(ut) >= n: break
            P = np.array(ut).reshape(-1, 2)
        else: P = np.concatenate([P, q])
        if len(P) >= n: break
    return P[:n]

# ---------- Gräs ----------
def grasmat(rot='#2f6b1e', mitt='#5fae35', topp='#b9e066', torr=None, r=.5, vind=1., genom=.45, namn='gras'):
    n = Nod(namn); t = n('HairInfo', ut=1); k = n.attr('ton', ut=0); c = n.ramp(t, (0, rot), (.45, mitt), (1, topp)); c = n.bland(1., c, k, 'MULTIPLY'); d = n.pbr(c, r, spec=.35); g = n('BsdfTranslucent', {'Color': n.bland(1., c, '#f2ffb0', 'MULTIPLY')})
    return n.ut(n('MixShader', {0: genom, 1: d, 2: g}), vind=n.ggr(t, vind))
def gras(pos, hojd, bredd, mat, luta=.35, vindr=(1., .3), seg=4, ton=None, namn='gras', rikt=None):
    """pos (n,3), hojd (n,), bredd (n,) i appens mått. Varje strå är en böjd kurva."""
    n = len(pos); a = rs.uniform(0, 2 * PI, n) if rikt is None else rikt; l = hojd * luta * rs.uniform(.3, 1.5, n); dx = np.cos(a) * l + vindr[0] * hojd * .12; dz = np.sin(a) * l + vindr[1] * hojd * .12
    t = np.linspace(0, 1, seg + 1)[None, :]; P = np.stack([pos[:, 0:1] + dx[:, None] * t ** 2, pos[:, 1:2] + hojd[:, None] * (t - .18 * t ** 3 * luta), pos[:, 2:3] + dz[:, None] * t ** 2], -1)
    R = bredd[:, None] * .5 * np.array([[.75, 1., .92, .6, .06] if seg == 4 else np.interp(np.linspace(0, 1, seg + 1), [0, .3, .7, 1], [.8, 1, .8, .06])]).reshape(1, -1)
    c = bpy.data.hair_curves.new(namn); c.add_curves([seg + 1] * n); c.attributes['position'].data.foreach_set('vector', b3(P).astype(np.float32).ravel())
    (c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', np.broadcast_to(R, (n, seg + 1)).astype(np.float32).ravel())
    f = np.ones((n, 3)) if ton is None else np.asarray(ton); q = c.attributes.new('ton', 'FLOAT_COLOR', 'CURVE'); q.data.foreach_set('color', np.concatenate([f, np.ones((n, 1))], 1).astype(np.float32).ravel())
    c.materials.append(mat); return lagg(bpy.data.objects.new(namn, c))
def grasmatta(h, omr, tathet, hojd, bredd, mat, ok=None, luta=.35, klump=.5, ton=None, namn='gras', nara=12., marg=.06):
    """omr = (x0, x1, z0, z1), täthet per ruta vid avståndet nära, höjd (min, max). ok(x, z) → sannolikhet 0–1. Bara det som är i bild, glesare och grövre längre bort."""
    x0, x1, z0, z1 = omr; X, Z, D = [], [], []; n = int((x1 - x0) * (z1 - z0) * tathet); m = 2000000
    for _ in range(0, n, m):
        q = min(m, n); x, z = rs.uniform(x0, x1, q), rs.uniform(z0, z1, q); v, d = ibild(x, h(x, z), z, marg); p = np.minimum(1, (nara / np.maximum(d, 1)) ** 1.7); v &= rs.uniform(0, 1, q) < p; X.append(x[v]); Z.append(z[v]); D.append(p[v])
    x, z, p = np.concatenate(X), np.concatenate(Z), np.concatenate(D); k = fbm(x * .9, 3.3, z * .9, 3) * .5 + .5; s = np.ones(len(x)) if ok is None else kl(ok(x, z)); m = rs.uniform(0, 1, len(x)) < s * mix(1, .35 + k * 1.2, klump); x, z, k, s, p = x[m], z[m], k[m], s[m], p[m]; n = len(x); g = p ** -.42
    H = mix(hojd[0], hojd[1], rs.uniform(0, 1, n) ** 1.6) * mix(1, .55 + k * .95, klump) * (.4 + .6 * kl(s * 1.4)) * g ** .6; B = np.full(n, bredd) * rs.uniform(.7, 1.3, n) * g; t = ton(x, z, k, n) if ton else np.ones((n, 3)) * rs.uniform(.82, 1.15, (n, 1)); print(namn, n, flush=True)
    return gras(np.stack([x, h(x, z) - .01, z], -1), H, B, mat, luta, ton=t, namn=namn)

# ---------- Blad, buskar och träd ----------
def bladnat(P, N, stl, form=(1., .55), boj=.35, spets=True):
    """Ett blad per punkt P med riktning N. Sex trianglar, böjt längs mitten. Ger V, F, uv, vnorm."""
    n = len(P); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9); a = rs.normal(size=(n, 3)); T = np.cross(N, a); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; B = np.cross(N, T); s = np.broadcast_to(np.asarray(stl, float), (n,))[:, None]
    u = np.array([0., .25, .25, .62, .62, 1.]); v = np.array([0., -.5, .5, -.44, .44, 0.]) if spets else np.array([0., -.5, .5, -.5, .5, 0.]); z = -(u - .4) ** 2 * boj * 2 + np.abs(v) * boj * .7
    V = P[:, None] + s[:, None] * (T[:, None] * (u[None, :, None] * form[0]) + B[:, None] * (v[None, :, None] * form[1]) + N[:, None] * z[None, :, None]); f = np.array([[0, 1, 2], [1, 3, 4], [1, 4, 2], [3, 5, 4]]); F = (np.arange(n)[:, None, None] * 6 + f[None]).reshape(-1, 3)
    return V.reshape(-1, 3), F
def lovmat(farger=('#2f6f25', '#4f9a33', '#8ac44a'), r=.45, genom=.4, vind=.8, namn='lov', mjuk=.65):
    n = Nod(namn); s = n.attr('slump', ut=2); k = n.attr('djup', ut=2); c = n.ramp(s, (0, farger[0]), (.5, farger[1]), (1, farger[2])); c = n.bland(n.karta(k, 0., 1.), n.bland(1., c, '#6a7a60', 'MULTIPLY'), c); c = n.bland(.35, c, n.attr('ton', 'INSTANCER'), 'MULTIPLY') if False else c
    nn = n('VectorMath', {0: n('Mix', {0: mjuk, 4: n.norm(), 5: n('VectorTransform', {0: n.attr('vn', ut=1)}, vector_type='NORMAL', convert_from='OBJECT', convert_to='WORLD')}, data_type='VECTOR', ut=1)}, operation='NORMALIZE')
    d = n.pbr(c, r, spec=.3, n=nn); g = n('BsdfTranslucent', {'Color': n.bland(1., c, '#e8ff9a', 'MULTIPLY'), 'Normal': nn}); return n.ut(n('MixShader', {0: genom, 1: d, 2: g}), vind=vind)
def lovklump(klumpar, antal, stl, mat, namn='krona', inre=.45, form=(1., .6), hang=.25, boj=.35, sam=None, lank=False):
    """klumpar: [(x, y, z, rx, ry, rz)] ellipsoider som fylls med blad längs ytan. Blad vänder sig utåt."""
    K = np.asarray(klumpar, float); K = K if K.shape[1] > 4 else np.c_[K[:, :4], K[:, 3] * .82, K[:, 3]]; A = (K[:, 3] * K[:, 4] + K[:, 4] * K[:, 5] + K[:, 3] * K[:, 5]); i = rs.choice(len(K), antal, p=A / A.sum()); d = rs.normal(size=(antal, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); q = mix(inre, 1., rs.uniform(0, 1, antal) ** .45)
    P = K[i, :3] + d * K[i, 3:] * q[:, None] * (1 + .1 * fbm(d[:, 0] * 3 + i * 7, d[:, 1] * 3, d[:, 2] * 3, 2))[:, None]; N0 = d / K[i, 3:]; N0 /= np.linalg.norm(N0, axis=1, keepdims=True)
    inne = np.full(antal, 9.)
    for k in K: e = (P - k[:3]) / k[3:]; inne = np.minimum(inne, np.linalg.norm(e, axis=1))
    m = inne > inre * .95; P, N0, inne = P[m], N0[m], inne[m]; n = len(P); N = N0 + rs.normal(size=(n, 3)) * .55; N[:, 1] -= hang * 0; s = stl * rs.uniform(.7, 1.3, n); V, F = bladnat(P, N, s, form, boj); c = K[:, :3].mean(0); H = N0 * .75 + (P - c) / (np.abs(K[:, 3:]).max() * 1.6) * .5; H[:, 1] += .15; H /= np.linalg.norm(H, axis=1, keepdims=True)
    return nat(namn, V, F, mat, slat=False, attr={'slump': np.repeat(kl(rs.uniform(0, 1, n) * .55 + (P[:, 1] - P[:, 1].min()) / (np.ptp(P[:, 1]) + 1e-6) * .45), 6), 'djup': np.repeat(steg(inre, 1., inne), 6), 'vn': np.repeat(b3(H), 6, 0)}, sam=sam, lank=lank)
def slaihop(objekt, namn='ihop', lank=False):  # flera objekt → ett, med flera material
    import bmesh
    b = bmesh.new(); mats = []
    for o in objekt:
        me = o.data; k = len(b.verts); nf = len(b.faces); mi = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            mi.append(mats.index(m))
        t = me.copy(); t.transform(o.matrix_basis); idx = np.empty(len(t.polygons), np.int32); t.polygons.foreach_get('material_index', idx); t.polygons.foreach_set('material_index', np.array(mi or [0])[idx].astype(np.int32)); b.from_mesh(t); bpy.data.meshes.remove(t)
    me = bpy.data.meshes.new(namn); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(m)
    o2 = bpy.data.objects.new(namn, me)
    for o in objekt: bpy.data.objects.remove(o)
    return lagg(o2) if lank else o2
def barkmat(c1='#6b4a30', c2='#a57c54', sk=6., namn='bark', k=.8):
    n = Nod(namn); p = n.skala(n.obj(), (sk, sk, sk * .22)); b = n.brus(p, 1.6, 6, .62, .6); return n.ut(n.pbr(n.ramp(b, (.3, c1), (.7, c2)), .85, spec=.2, n=n.bula(b, k, .06)))
def bjorkmat():
    n = Nod('bjork'); p = n.obj(); a = n.brus(n.skala(p, (1.2, 1.2, 9.)), 1.4, 5, .6); m = n.karta(a, .56, .64); g = n.brus(p, 3., 3); return n.ut(n.pbr(n.bland(m, n.bland(g, '#f2eee4', '#d9d2c2'), '#2b2622'), .6, n=n.bula(a, .3, .02)))
def stam(p0, p1, r0, r1, boj=.15, mat=None, gren=(), rot=5, n=14, namn='stam'):  # stam med utfälld fot och grenar
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); t = np.linspace(0, 1, 12)[:, None]; P = p0 + (p1 - p0) * t + np.sin(t * PI) * np.array([[boj, 0, boj * .4]]); R = mix(r0, r1, t[:, 0] ** .8) * (1 + .75 * np.exp(-t[:, 0] * 16)); V, F = ror(P, R, n)
    a = np.arctan2(V[:, 2] - p0[2], V[:, 0] - p0[0]); hh = V[:, 1] - p0[1]; k = np.exp(-kl(hh, 0) * 2.6 / max(r0 * 3, .3)); V[:, [0, 2]] += (V[:, [0, 2]] - p0[[0, 2]]) * (k * .38 * np.maximum(0, np.cos(a * rot + 1)))[:, None]; l = [(V, F)]
    for (q0, q1, a_, b_) in gren: P = kurva([q0, mix(np.asarray(q0, float), np.asarray(q1, float), .5) + [0, -.12, 0], q1], 9); l.append(ror(P, np.linspace(a_, b_, 9), 9))
    V, F, _ = sla(l); return nat(namn, V, F, mat, lank=False)
def trad(mat_l, mat_b, h=4.2, r=1.9, blad=16000, stl=.17, namn='trad', klumpar=9, form=(1., .62), platt=.85, stamr=.24):
    sh = h * .42; K = [(0, h * .72, 0, r * .62, r * .62 * platt, r * .62)]; g = []
    for i in range(klumpar): a = i * 2.39996 + rs.uniform(-.3, .3); e = (i + .5) / klumpar; y = mix(h * .5, h * .98, e); q = r * .72 * math.sqrt(max(.06, 1 - (e * 1.25 - .32) ** 2)) * rs.uniform(.75, 1.2); s = r * rs.uniform(.30, .56); K.append((math.cos(a) * q, y, math.sin(a) * q, s, s * platt, s)); g.append(((0, mix(sh * .75, sh * 1.35, e), 0), (math.cos(a) * q * .7, y - s * .2, math.sin(a) * q * .7), stamr * .36, stamr * .12))
    return slaihop([stam((0, -.15, 0), (rs.uniform(-.15, .15), h * .8, rs.uniform(-.1, .1)), stamr, stamr * .35, rs.uniform(-.12, .12), mat_b, g), lovklump(K, blad, stl, mat_l, form=form)], namn)
def buske(mat_l, r=.6, blad=3000, stl=.1, namn='buske', form=(1., .6), klumpar=6, hojd=.85):
    K = [(0, r * .6, 0, r * .8, r * .75 * hojd, r * .8)] + [(math.cos(i * 2.4) * r * .55, r * rs.uniform(.35, .75) * hojd, math.sin(i * 2.4) * r * .55, r * rs.uniform(.38, .55), r * rs.uniform(.36, .5) * hojd, r * rs.uniform(.38, .55)) for i in range(klumpar)]; return lovklump(K, blad, stl, mat_l, namn, form=form)

# ---------- Blommor ----------
def kronmat(namn='kron', c='#ffffff', ton=True, mitt=None, r=.5):
    n = Nod(namn); q = n.attr('u', ut=2); f = n.attr('ton', 'INSTANCER') if ton else None; a = n.bland(1., c, f, 'MULTIPLY') if ton else c; a = n.bland(n.karta(q, 0., .75), mitt, a) if mitt else n.bland(n.karta(q, 0., .8), n.bland(1., a, '#b8a8c8', 'MULTIPLY'), a)
    return n.ut(n('MixShader', {0: .38, 1: n.pbr(a, r, spec=.3), 2: n('BsdfTranslucent', {'Color': a})}), vind=.8)
def kronblad(n, l, b, lyft=.3, kupa=.3, y=0., r0=.02, fas=0., vag=0.):  # n kronblad runt en mitt, varje blad 4×5 punkter
    V, F, U = [], [], []; u = np.linspace(0, 1, 6); v = np.linspace(-1, 1, 5); w = np.sin(np.minimum(u * 1.25 + .12, 1.) * PI * .5) * np.sqrt(np.maximum(0, 1 - np.maximum(0, (u - .62) / .385) ** 2)) + .02
    for i in range(n):
        a = i / n * 2 * PI + fas + rs.uniform(-.06, .06); q = lyft + rs.uniform(-.09, .09); X = r0 + u[:, None] * l * math.cos(q) + 0 * v[None]; Y = y + u[:, None] ** 1.3 * l * math.sin(q) + (v[None] ** 2) * w[:, None] * b * kupa + np.sin(v[None] * 5 + i) * vag * u[:, None]; Z = v[None] * w[:, None] * b
        k = len(V) * 30; V.append(np.stack([X * math.cos(a) - Z * math.sin(a), Y, X * math.sin(a) + Z * math.cos(a)], -1).reshape(-1, 3)); j = np.arange(30).reshape(6, 5); F.append(np.stack([j[:-1, :-1], j[:-1, 1:], j[1:, 1:], j[1:, :-1]], -1).reshape(-1, 4) + k); U.append(np.repeat(u, 5))
    return np.concatenate(V), np.concatenate(F), {'u': np.concatenate(U)}
def blomma(typ, mk, ms, mm, h=.42, namn='blomma'):
    """typ: prastkrage, vallmo, klint, smor, lupin, klot, tulpan, ros. mk kronblad, ms stjälk, mm mitt."""
    b = rs.uniform(-.05, .05); S = [ror(kurva([(0, 0, 0), (b, h * .55, b * .5), (0, h, 0)], 7), np.linspace(.013, .009, 7), 5)]
    for a in (rs.uniform(0, 6), rs.uniform(0, 6)): V, F = bladnat(np.array([[0, h * rs.uniform(.12, .4), 0]]), np.array([[math.cos(a) * .7, .75, math.sin(a) * .7]]), h * .55, (1., .22), .3); S.append((V, F))
    V, F, _ = sla([(q[0], q[1] if q[1].shape[1] == 3 else np.concatenate([q[1][:, :3], q[1][:, [0, 2, 3]]])) for q in S]); d = [nat('stjalk', V, F, ms, lank=False)]; kv, kf = klot(2); K = []
    def mitt(r, y, p=.6): d.append(nat('mitt', kv * [r, r * p, r] + [0, y, 0], kf, mm, lank=False))
    if typ == 'prastkrage': K = [kronblad(13, .115, .021, .12, .3, h), kronblad(11, .1, .02, .3, .3, h + .006, fas=.2)]; mitt(.04, h + .012)
    if typ == 'vallmo': K = [kronblad(3, .13, .1, .75, .55, h, vag=.008), kronblad(3, .12, .09, 1.0, .5, h, fas=1.05, vag=.008)]; mitt(.022, h + .03, 1.2)
    if typ == 'klint': K = [kronblad(9, .1, .024, .5, .6, h, vag=.012), kronblad(8, .065, .018, 1.05, .6, h, fas=.3, vag=.01)]; mitt(.016, h + .02, 1.4)
    if typ == 'smor': K = [kronblad(5, .068, .036, .55, .6, h)]; mitt(.016, h + .012, 1.)
    if typ == 'tulpan': K = [kronblad(3, .15, .062, 1.25, .75, h, r0=.012), kronblad(3, .145, .06, 1.12, .75, h, r0=.022, fas=1.05)]
    if typ == 'ros':
        for i, (l, w, q) in enumerate([(.05, .03, 1.5), (.075, .045, 1.3), (.095, .055, 1.02), (.11, .06, .72), (.115, .062, .4)]): K.append(kronblad(4 + i // 2, l, w, q, .5, h + .01 * (4 - i), fas=i * .7, r0=.008 + i * .005))
    if typ == 'klot':
        for i in range(5): K.append(kronblad(9, .055, .013, -.5 + i * .5, .3, h, fas=i * .37))
    if typ == 'lupin':
        for i in range(15): e = i / 14; r = mix(.062, .016, e ** 1.4); K.append(flytta(kronblad(6, r, r * .42, .55, .9, 0., r0=.012, fas=i * .5), (0, mix(h * .42, h, e), 0)))
    V, F, A = sla(K); d.append(nat('kron', V, F, mk, attr=A, lank=False)); return slaihop(d, namn)

# ---------- Stenar och moln ----------
def stenmat(c1='#7d7a86', c2='#b9b4bd', mossa='#5f8a3a', m=.6, namn='sten', sk=2.):
    n = Nod(namn); p = n.obj(); b = n.brus(p, sk, 7, .6); f = n.brus(p, sk * 9, 4, .6); c = n.bland(n.karta(f, .35, .7), n.ramp(b, (.32, c1), (.68, c2)), n.ramp(b, (.3, c2), (.75, c1)), 'MIX'); c = n.bland(.25, c, n.ramp(f, (.3, '#555555'), (.7, '#ffffff')), 'MULTIPLY')
    if mossa: x, y, z = n.xyz(n.norm()); c = n.bland(n.ggr(n.karta(n.plus(z, n.ggr(n.minus(b, .5), .9)), .62, .86), m), c, n.ramp(f, (.3, mossa), (.8, '#a6c75a')))
    return n.ut(n.pbr(c, .8, spec=.3, n=n.bula(n.plus(b, n.ggr(f, .25)), .55, .06)))
def sten(mat, stl=(1, .7, .85), kant=.35, sub=5, fr=0, namn='sten', platta=0):
    V, F = klot(sub); r = np.random.default_rng(fr + 101); D = r.normal(size=(18, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); d = r.uniform(.62, .95, 18); s = np.ones(len(V))
    for a, b in zip(D, d): q = V @ a; s = np.minimum(s, np.where(q > 1e-3, mix(1, b / np.maximum(q, 1e-3), kant * 1.9 if kant < .5 else 1), 9.)) if True else s
    s = kl(s, .45, 1.); V = V * s[:, None]; V = V * (1 + fbm(V[:, 0] * 1.7 + fr, V[:, 1] * 1.7, V[:, 2] * 1.7, 5)[:, None] * .16 + fbm(V[:, 0] * 7 + fr, V[:, 1] * 7, V[:, 2] * 7, 3)[:, None] * .025) * np.asarray(stl)
    if platta: V[:, 1] = np.maximum(V[:, 1], -platta * stl[1])
    return nat(namn, V, F, mat, lank=False)
def flatsten(mat, fr=0, r=1.05, hojd=.24, namn='flat'):  # rund flat sten att stå på
    a = np.linspace(0, 2 * PI, 97)[:-1]; ka = 1 + .045 * np.sin(a * 3 + fr) + .03 * np.sin(a * 5 + fr * 2) + .02 * np.sin(a * 9 + fr * 3); pr = [(.001, 1.), (.3, 1.), (.6, 1.), (.82, .99), (.91, .95), (.965, .84), (1., .62), (1.005, .3), (.99, 0.), (.98, -.4)]
    V, F = svarv(pr, 96); q = np.tile(ka, len(pr)); w = np.repeat([p[0] for p in pr], 96); V[:, [0, 2]] *= (1 + (q - 1) * w)[:, None] * r; V[:, 1] = V[:, 1] * hojd + .016 * fbm(V[:, 0] * 3 + fr * 5, 0, V[:, 2] * 3, 3) * (V[:, 1] > .5); return nat(namn, V, F, mat, lank=False)
def falt_nat(f, lo, hi, cell, mat=None, namn='falt', attr=None, lank=True, mjuk=0):
    """Avståndsfält f(x, y, z) → nät"""
    from skimage.measure import marching_cubes
    ax = [np.arange(a, b + cell, cell) for a, b in zip(lo, hi)]; X, Y, Z = np.meshgrid(*ax, indexing='ij'); D = f(X, Y, Z); V, F, _, _ = marching_cubes(D.astype(np.float32), 0., spacing=(cell,) * 3); V = V + np.asarray(lo); return nat(namn, V, F[:, ::-1] if False else F, mat, attr={k: g(V[:, 0], V[:, 1], V[:, 2]) for k, g in (attr or {}).items()}, lank=lank)
def smin(l, k):  # mjuk union av flera avstånd
    d = l[0]
    for e in l[1:]: h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k * .25
    return d
def molnmat(c='#ffffff', glod=.12, skugg='#b9cdf0'):
    n = Nod('moln'); d = n.pbr(c, 1., spec=0., sss=.0); return n.ut(n('AddShader', {0: n('MixShader', {0: .35, 1: d, 2: n('BsdfTranslucent', {'Color': c})}), 1: n('Emission', {'Color': skugg, 'Strength': glod})}))
def moln(mat, bredd=6., fr=0, cell=None, namn='moln', platt=.55, topp=1.):
    r = np.random.default_rng(fr + 55); n = 13; K = []
    for i in range(n): u = (i + .5) / n * 2 - 1; q = (1 - abs(u) ** 1.8) * .30 + .07; K.append((u * .8 + r.uniform(-.05, .05), r.uniform(0, .5) * q * topp, r.uniform(-.14, .14), q * r.uniform(.62, 1.05)))
    for i in range(12): u = r.uniform(-.5, .5); q = (1 - abs(u) * 1.4) * .22 + .05; K.append((u, q * r.uniform(.8, 1.7) * topp, r.uniform(-.16, .16), q * r.uniform(.6, 1.)))
    cell = cell or .02
    def f(X, Y, Z):
        d = smin([np.sqrt((X - a) ** 2 + (Y - b) ** 2 + (Z - c) ** 2) - q for a, b, c, q in K], .07); w = 1 - np.abs(fbm(X * 9 + fr, Y * 9, Z * 9, 2)); d = d - w * .035 - (1 - np.abs(brus(X * 21 + fr, Y * 21, Z * 21))) * .012 + .03; return np.maximum(d, -(Y + .1) - .02 * brus(X * 8, 1., Z * 8)) if platt else d
    o = falt_nat(f, (-1.2, -.2, -.6), (1.2, .85, .6), cell, mat, namn, lank=False); o.data.transform(Matrix.Scale(bredd / 2, 4)); return o

# ---------- Himmel ----------
def himmel(topp, mitt, horisont, mark='#7a9a5a', sol_=None, solfarg='#fff0c8', solk=1., styrka=1., ljus=None):
    """Färgad himmel. ljus = (färg uppifrån, färg från sidan, styrka) när ljuset ska skilja sig från det man ser."""
    n = Nod('himmel', varld=True); g = n('TexCoord', ut=0); x, y, z = n.xyz(g); c = n.ramp(n.karta(z, -.25, 1., 0., 1., 'LINEAR'), (0., mark), (.17, mark), (.2, horisont), (.32, mitt), (.62, topp), (1., topp), typ='EASE')
    if sol_ is not None: v = Vector(b3(sol_)).normalized(); d = n('VectorMath', {0: g, 1: tuple(v)}, operation='DOT_PRODUCT', ut=1); d = n.m2('MAXIMUM', d, 0.); c = n.bland(1., c, n.bland(kl(1.), '#000000', n('VectorMath', {0: solfarg if not isinstance(solfarg, str) else lin(solfarg), 3: n.ggr(n.plus(n.ggr(n.m2('POWER', d, 9.), .22), n.ggr(n.m2('POWER', d, 90.), .5)), solk)}, operation='SCALE')), 'ADD')
    b = n('Background', {'Color': c, 'Strength': styrka})
    if ljus: b2 = n('Background', {'Color': n.ramp(n.karta(z, -.2, 1., 0., 1., 'LINEAR'), (0., mark), (.16, mark), (.2, ljus[1]), (1., ljus[0])), 'Strength': ljus[2]}); b = n('MixShader', {0: n('LightPath', ut=0), 1: b2, 2: b})
    return n.ut(b)

# ---------- Vägar, stopp och skärmlägen ----------
class Vag:
    """Avstånd till en slingrande väg. P = punkter (x, z), bredd = halva bredden (tal eller lista)."""
    def __init__(s, P, bredd=.6, n=500, brus_=.12):
        from scipy.spatial import cKDTree
        s.P = kurva([(a, 0, b) for a, b in P], n); s.T = cKDTree(s.P[:, [0, 2]]); s.B = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(bredd))), np.atleast_1d(bredd)) if np.ndim(bredd) else np.full(n, bredd); s.b = brus_
    def __call__(s, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); d, i = s.T.query(np.stack([x.ravel(), z.ravel()], -1)); d = (d - s.B[i]).reshape(x.shape); return d + (s.b * fbm(x * 2.2, 3, z * 2.2, 3) if s.b else 0)
def pa(u, v, h, th, tv):
    """Markpunkten under skärmläget (u, v), −1..1, när halva bildvinkeln är th åt sidan och tv uppåt."""
    d = KAM['f'] + KAM['r'] * u * th + KAM['u'] * v * tv; t = np.linspace(2, 160, 6000); P = KAM['p'] + t[:, None] * d; under = P[:, 1] <= h(P[:, 0], P[:, 2]); i = int(np.argmax(under)) if under.any() else len(t) - 1; return np.array([P[i, 0], float(h(P[i, 0], P[i, 2])), P[i, 2]])
# Kartans sex stopp och boet, i skärmlägen för en iPad (liggande och stående)
LAGE = {False: dict(th=.503, tv=.315, st=[(-.66, -.60), (-.17, -.70), (.33, -.62), (.66, -.17), (.19, -.07), (-.30, .07)], bo=(.05, .29), in_=(-1.35, -.70)),
        True: dict(th=.30, tv=.40, st=[(-.50, -.58), (.06, -.62), (.56, -.40), (.10, -.21), (-.48, -.08), (.04, .08)], bo=(.52, .23), in_=(-1.5, -.72))}
def lagen(h, hog, over=None, topp=.26):
    DATA['topp'] = topp; hojdnat(h)
    L = dict(LAGE[hog], **(over or {})); p = [pa(u, v, h, L['th'], L['tv']) for u, v in L['st']]; bo = pa(*L['bo'], h, L['th'], L['tv']); i = pa(*L['in_'], h, L['th'], L['tv']); d0 = np.linalg.norm(p[0] - KAM['p']); s = [float(kl((np.linalg.norm(q - KAM['p']) / d0) ** .55, .9, 1.7)) for q in [*p, bo]]
    DATA.update(stopp=[[*map(lambda t: round(float(t), 3), q), round(k, 3)] for q, k in zip(p, s)], bo=[*map(lambda t: round(float(t), 3), bo), round(s[-1], 3)]); return p, s[:-1], bo, s[-1], [(q[0], q[2]) for q in [i, *p, bo]]
def pastig(vag, h, n=120):  # vägen som punkter för appen
    i = np.linspace(0, len(vag.P) - 1, n).astype(int); P = vag.P[i]; DATA['stig'] = [[round(float(a), 3), round(float(h(a, b)), 3), round(float(b), 3)] for a, _, b in P]
def hojdnat(h, x0=-15, x1=15, z0=-26, z1=9, n=(46, 54)):  # markens höjd för appen
    import base64
    X, Z = np.meshgrid(np.linspace(x0, x1, n[0]), np.linspace(z0, z1, n[1])); Y = h(X, Z); a, b = float(Y.min()), float(Y.max()) + 1e-6; DATA['hojd'] = dict(x0=x0, x1=x1, z0=z0, z1=z1, nx=n[0], nz=n[1], y0=round(a, 4), y1=round(b, 4), d=base64.b64encode(np.round((Y - a) / (b - a) * 65535).astype('<u2').tobytes()).decode())
def fri(x, z, p, r, k=.4):  # 0 nära punkterna, 1 utanför
    x, z = np.asarray(x, float), np.asarray(z, float); m = np.ones(np.broadcast(x, z).shape)
    for q, a in zip(p, np.broadcast_to(r, (len(p),))): m = np.minimum(m, steg(a, a + k, np.hypot(x - q[0], z - q[-1])))
    return m

def markdjup(h, nx, ny):  # markens djup i ett rutnät över bilden (0 = ingen mark)
    u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(1, -1, ny)); d = KAM['f'] + KAM['r'] * (u * KAM['hx'])[..., None] + KAM['u'] * (v * KAM['hy'])[..., None]; t = np.geomspace(2.5, 230, 170); f = lambda q: KAM['p'][1] + q * d[..., 1] - h(KAM['p'][0] + q * d[..., 0], KAM['p'][2] + q * d[..., 2]); a = np.zeros(u.shape); b = np.zeros(u.shape); klar = np.zeros(u.shape, bool); fo = t[0]
    for q in t[1:]: m = ~klar & (f(np.full(u.shape, q)) <= 0); a[m] = fo; b[m] = q; klar |= m; fo = q
    for _ in range(9): c = (a + b) / 2; m = f(c) <= 0; b = np.where(m, c, b); a = np.where(m, a, c)
    return np.where(klar, (a + b) / 2, 0)
def rundljus(ut, p=(0, 1.3, 0), bredd=96, prov=160):  # ljuset runt scenen, för figurerna
    s = bpy.context.scene; c = bpy.data.cameras.new('pano'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_start = .05; c.clip_end = 2000; o = bpy.data.objects.new('pano', c); s.collection.objects.link(o); o.location = b3(p); o.rotation_euler = (PI / 2, 0, 0); g = s.camera; r = s.render; q = (r.resolution_x, r.resolution_y, s.cycles.samples); s.camera = o; r.resolution_x, r.resolution_y, s.cycles.samples = bredd, bredd // 2, prov
    rendera(ut); s.camera = g; r.resolution_x, r.resolution_y, s.cycles.samples = q

# ---------- Rendera ----------
def rendera(ut, prov=None):
    s = bpy.context.scene; t = time.time()
    if prov: s.cycles.samples = prov
    i = s.render.image_settings
    try: i.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '16'; i.exr_codec = 'ZIP'; i.use_exr_interleave = True; s.render.filepath = ut; bpy.ops.render.render(write_still=True); print(f'RITAD {os.path.basename(ut)} {s.render.resolution_x}x{s.render.resolution_y} {time.time() - t:.0f} s', flush=True)
