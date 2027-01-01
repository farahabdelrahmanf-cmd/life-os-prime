"""CAKE OF HAPPINESS: a silly 3D short, built and rendered entirely in code.

  python film.py SHOT OUTDIR [--frames 0,40,80] [--res 1280] [--samples 24]

Each shot builds its own scene, bakes keyframes (so motion blur works), renders PNGs.
Needs: pip install bpy uharfbuzz fonttools skia-pathops. Assets folder (env ASSETS) holds arabic.ttf and photo.jpg.
"""
import bpy, math, random, sys, os, argparse, time
from math import sin, cos, pi, exp
from mathutils import Vector, Quaternion, noise

FPS = 24
ASSETS = os.environ.get("ASSETS", "assets")
# ---- the only words in the film: "cake of happiness", in reading order ------
TITLE = ["كيكة", "السعادة"]
# -----------------------------------------------------------------------------

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def ss(a, b, x):
    x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x)
def pop(t, t0, d=.5):
    """0 -> 1 with a springy overshoot"""
    x = (t - t0) / d
    if x <= 0: return 0.001
    return max(.001, 1 - exp(-6 * x) * cos(9 * x))
def V(*a): return Vector(a)
def path(keys, t):
    """Catmull-Rom through [(time, (x,y,z...)), ...]"""
    if t <= keys[0][0]: return Vector(keys[0][1])
    if t >= keys[-1][0]: return Vector(keys[-1][1])
    i = next(i for i in range(len(keys) - 1) if keys[i + 1][0] >= t)
    P = lambda j: Vector(keys[clampi(j, len(keys))][1])
    u = (t - keys[i][0]) / (keys[i + 1][0] - keys[i][0])
    a, b, c, d = P(i - 1), P(i), P(i + 1), P(i + 2)
    return .5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)
def clampi(j, n): return max(0, min(n - 1, j))

# ---------------------------------------------------------------- materials
MATS = {}
def mat(name, color, rough=.5, metal=0., emit=0., coat=0., sss=0., bump=None, color2=None, cscale=3.):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = (*color, 1); I["Roughness"].default_value = rough
    I["Metallic"].default_value = metal; I["Coat Weight"].default_value = coat
    if emit:
        I["Emission Color"].default_value = (*color, 1); I["Emission Strength"].default_value = emit
    if sss:
        I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (.3, .2, .05)
        I["Subsurface Scale"].default_value = .3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if color2:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = cscale; n.inputs["Detail"].default_value = 6
        r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .64
        r.color_ramp.elements[0].color = (*color2, 1); r.color_ramp.elements[1].color = (*color, 1)
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0])
        nt.links.new(r.outputs[0], I["Base Color"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bump[0]; n.inputs["Detail"].default_value = 5
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump[1]; bp.inputs["Distance"].default_value = .06
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], I["Normal"])
    if not name.startswith('fire'): m.cycles.emission_sampling = 'NONE'  # glow without lighting the scene: much faster
    MATS[name] = m; return m

def M(k):
    return {
        "sponge": lambda: mat("sponge", (.50, .19, .055), .6, coat=.25, bump=(9, .9), color2=(.20, .055, .014), cscale=4),
        "custard": lambda: mat("custard", (1., .69, .17), .2, coat=.5, emit=.05),
        "white": lambda: mat("white", (.95, .95, .95), .12, coat=.6),
        "black": lambda: mat("black", (.008, .008, .01), .08, coat=1),
        "lid": lambda: mat("lid", (.36, .12, .035), .5),
        "brow": lambda: mat("brow", (.05, .014, .005), .5),
        "mouth": lambda: mat("mouth", (.10, .008, .008), .4),
        "tongue": lambda: mat("tongue", (.9, .18, .2), .35),
        "porc": lambda: mat("porc", (.86, .85, .83), .12, coat=.6),
        "gold": lambda: mat("gold", (1., .62, .16), .2, metal=1, emit=.12),
        "steel": lambda: mat("steel", (.80, .84, .92), .16, metal=1),
        "red": lambda: mat("red", (.85, .025, .035), .5),
        "pink": lambda: mat("pink", (1., .08, .22), .25, coat=.5, emit=.25),
        "tw": lambda: mat("tw", (1., .95, .88), .3, coat=.4, emit=.5),
        "tfront": lambda: mat("tfront", (1., .60, .08), .3, coat=.4, emit=.45),
        "tside": lambda: mat("tside", (.55, .06, .03), .4, emit=.2),
        "star": lambda: mat("star", (1., .93, .8), 1, emit=7),
        "fire1": lambda: mat("fire1", (1., .25, .02), 1, emit=7),
        "fire2": lambda: mat("fire2", (1., .75, .3), 1, emit=16),
        "blue1": lambda: mat("blue1", (.08, .35, 1.), 1, emit=7),
        "blue2": lambda: mat("blue2", (.6, .85, 1.), 1, emit=15),
        "smoke": lambda: mat("smoke", (.95, .86, .7), .9, emit=.1),
        "biscuit": lambda: mat("biscuit", (.75, .42, .15), .7, bump=(14, .7), color2=(.5, .24, .07)),
    }[k]()

# ---------------------------------------------------------------- object helpers
ANIM = []
def obj(name, data, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), anim=False, smooth=False):
    o = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    if anim: ANIM.append(o)
    return o
def empty(name, parent=None, loc=(0, 0, 0), anim=True): return obj(name, None, parent, loc, anim=anim)
MESH = {}
def mesh(key, verts, faces, material, smooth=True):
    if key in MESH: return MESH[key]
    me = bpy.data.meshes.new(key); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if smooth: me.shade_smooth()
    me.materials.append(M(material)); MESH[key] = me; return me
def grid_faces(nu, nv, wrap=False):
    f = []
    for i in range(nu - 1):
        for j in range(nv if wrap else nv - 1):
            k = (j + 1) % nv
            f.append((i * nv + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j))
    return f
def sphere(material, key=None, nu=24, nv=40, half=False):
    key = key or f"sph_{material}_{half}"
    if key in MESH: return MESH[key]
    v = []
    for i in range(nu):
        th = lerp(.001, pi / 2 if half else pi - .001, i / (nu - 1))
        for j in range(nv):
            p = 2 * pi * j / nv; v.append((sin(th) * cos(p), sin(th) * sin(p), cos(th)))
    return mesh(key, v, [f[::-1] for f in grid_faces(nu, nv, True)], material)
def lathe(key, prof, material, n=96):
    v = [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), z) for r, z in prof for j in range(n)]
    return mesh(key, v, grid_faces(len(prof), n, True), material)
def capsule(material, length, rad):
    """capsule from origin down -Z"""
    prof = [(rad * sin(a) + 1e-4, rad * cos(a)) for a in [i * pi / 16 for i in range(9)]]
    prof += [(rad * cos(a) + 1e-4, -length - rad * sin(a)) for a in [i * pi / 16 for i in range(9)]]
    return lathe(f"cap_{material}_{length}_{rad}", prof, material, 24)
def torus(key, R, r, material, arc=(0, 2 * pi), n=96, m=14, flat=1.):
    full = abs(arc[1] - arc[0] - 2 * pi) < 1e-6; v = []
    for i in range(n + 1):
        a = lerp(arc[0], arc[1], i / n)
        rr = r if full else r * math.sqrt(max(.02, 1 - (2 * i / n - 1) ** 6))
        for j in range(m):
            b = 2 * pi * j / m; v.append(((R + rr * cos(b)) * cos(a), (R + rr * cos(b)) * sin(a), rr * flat * sin(b)))
    return mesh(key, v, grid_faces(n + 1, m, True), material)

def word(body, size, parent=None, rot=(0, 0, 0), extrude=.12, front="tfront"):
    """Arabic word as 3D letters: HarfBuzz joins the letters, pathops merges the overlaps, Blender extrudes"""
    import uharfbuzz as hb, pathops
    from fontTools.ttLib import TTFont
    from fontTools.pens.transformPen import TransformPen
    fn = f"{ASSETS}/arabic.ttf"; tt = TTFont(fn); gs = tt.getGlyphSet(); order = tt.getGlyphOrder(); upm = tt["head"].unitsPerEm
    f = hb.Font(hb.Face(hb.Blob.from_file_path(fn))); buf = hb.Buffer(); buf.add_str(body); buf.guess_segment_properties(); hb.shape(f, buf)
    pa = pathops.Path(); x = 0
    for g, q in zip(buf.glyph_infos, buf.glyph_positions):
        gs[order[g.codepoint]].draw(TransformPen(pa.getPen(glyphSet=gs), (1, 0, 0, 1, x + q.x_offset, q.y_offset))); x += q.x_advance
    pa.simplify(fix_winding=True); k = size / upm; polys = []; cur = []
    for v, pts in pa.segments:
        if v == "moveTo": cur = [pts[0]]; polys.append(cur)
        elif v == "lineTo": cur.append(pts[0])
        elif v == "curveTo":
            a = cur[-1]; cur += [tuple((1-u)**3*a[i] + 3*(1-u)**2*u*pts[0][i] + 3*(1-u)*u*u*pts[1][i] + u**3*pts[2][i] for i in (0, 1)) for u in [n / 8 for n in range(1, 9)]]
        elif v == "qCurveTo":
            for n, c in enumerate(pts[:-1]):
                e = pts[-1] if n == len(pts) - 2 else tuple((c[i] + pts[n + 1][i]) / 2 for i in (0, 1)); a = cur[-1]
                cur += [tuple((1-u)**2*a[i] + 2*(1-u)*u*c[i] + u*u*e[i] for i in (0, 1)) for u in [m / 7 for m in range(1, 8)]]
    xs = [q[0] for c in polys for q in c]; mid = (min(xs) + max(xs)) / 2
    c = bpy.data.curves.new("txt", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = extrude * size; c.bevel_depth = .014 * size; c.bevel_resolution = 2
    for pl in polys:
        pl = [q for n, q in enumerate(pl) if math.dist(q, pl[n - 1]) > .5]
        sp = c.splines.new("POLY"); sp.points.add(len(pl) - 1); sp.use_cyclic_u = True
        for q, pt in zip(pl, sp.points): pt.co = ((q[0] - mid) * k, q[1] * k, 0, 1)
    tmp = obj("tmp", c); dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp)
    me.materials.clear(); me.materials.append(M(front)); me.materials.append(M("tside"))
    for p in me.polygons: p.material_index = 0 if p.normal.z > .5 else 1
    return obj("word", me, parent, rot=rot, anim=True)
def title(size, gap=.2, **kw):
    """both words with their x centres, laid out right to left and centred"""
    ws = [word(w, size, **kw) for w in TITLE]; d = [o.dimensions.x for o in ws]; gap *= size; W = sum(d) + gap * (len(d) - 1); x = W / 2; xs = []
    for w in d: xs.append(x - w / 2); x -= w + gap
    return ws, xs, W

# ---------------------------------------------------------------- the star
def prad(d, lump=.07):
    d = d.normalized(); p = 3.6
    r = 1 / ((abs(d.x) / 1.08) ** p + (abs(d.y) / .88) ** p + (abs(d.z) / .86) ** p) ** (1 / p)
    return r + lump * noise.noise(d * 2.1 + V(3, 1, 7)) + lump * .5 * noise.noise(d * 6) + lump * .28 * noise.noise(d * 17)

def body_mesh():
    if "body" in MESH: return MESH["body"]
    nu, nv, v = 130, 220, []
    for i in range(nu):
        th = lerp(.001, pi - .001, i / (nu - 1))
        for j in range(nv):
            p = 2 * pi * j / nv; d = V(sin(th) * cos(p), sin(th) * sin(p), cos(th)); v.append(d * prad(d))
    return mesh("body", v, [f[::-1] for f in grid_faces(nu, nv, True)], "sponge")

def cap_mesh():
    """custard: a thick coat with drips, kept clear of the face (-Y)"""
    if "cap" in MESH: return MESH["cap"]
    nu, nv, v = 60, 240, []
    for i in range(nu):
        s = i / (nu - 1)
        for j in range(nv):
            p = 2 * pi * j / nv
            front = exp(-((math.atan2(sin(p + pi / 2), cos(p + pi / 2))) / .75) ** 2)
            edge = 1.15 + .22 * sin(3 * p + 1) + .30 * max(0, sin(7 * p + .6)) ** 2 + .22 * max(0, sin(11 * p)) ** 3
            edge = lerp(edge, .70 + .05 * sin(9 * p), front)
            th = .001 + edge * min(s, 1); d = V(sin(th) * cos(p), sin(th) * sin(p), cos(th))
            thick = .105 * max(0, 1 - s ** 7) ** .5 + .05 * s ** 5 * (1 - s ** 9)
            v.append(d * (prad(d, .03) + thick - .03 * (s ** 12)))
    return mesh("cap", v, [f[::-1] for f in grid_faces(nu, nv, True)], "custard")

class Pudding:
    def __init__(s, parent=None, loc=(0, 0, 0), cape=False, flame=None):
        s.root = empty("pud", parent, loc); s.h = h = empty("hub", s.root, (0, 0, .86))
        obj("body", body_mesh(), h); obj("cap", cap_mesh(), h)
        s.eyes, s.lids, s.brows, s.arms = [], [], [], []
        for sx in (-1, 1):
            c = (sx * .33, -.80, .17)
            obj("eye", sphere("white"), h, c, scale=.29)
            e = empty("look", h, c); obj("pupil", sphere("black"), e, (0, -.20, 0), scale=(.15, .105, .15))
            obj("glint", sphere("star"), e, (.055, -.300, .065), scale=.028)
            s.eyes.append(e)
            s.lids.append(obj("lid", sphere("lid", half=True), h, c, scale=.308, anim=True))
            s.brows.append(obj("brow", sphere("brow"), h, scale=(.20, .06, .055), anim=True))
            a = empty("arm", h, (sx * 1.0, -.1, -.1)); obj("armm", capsule("custard", .5, .085), a)
            obj("hand", sphere("custard"), a, (0, 0, -.62), scale=.17); s.arms.append(a)
        s.smile = obj("smile", torus("smile", .25, .035, "mouth", (pi * 1.12, pi * 1.88), 40), h, (0, -.94, -.12), (pi / 2, 0, 0), anim=True)
        s.mo = obj("mouth", sphere("mouth"), h, (0, -.90, -.38), anim=True)
        obj("tongue", sphere("tongue"), s.mo, (0, -.42, -.5), scale=(.62, .62, .4))
        s.grin = obj("grin", sphere("mouth", half=True), h, (0, -.90, -.16), (pi, 0, 0), anim=True)
        obj("gt", sphere("tongue"), s.grin, (0, .55, .62), scale=(.55, .5, .32))
        s.gl = empty("glasses", h)
        for sx in (-1, 1):
            obj("lens", sphere("black"), s.gl, (sx * .36, -1.13, .17), (0, 0, sx * .18), scale=(.35, .07, .27))
            obj("templ", capsule("black", .9, .035), s.gl, (sx * .68, -1.05, .24), (pi / 2, 0, 0))
        obj("bridge", capsule("black", .3, .04), s.gl, (-.15, -1.14, .24), (0, -pi / 2, 0))
        s.cape = None
        if cape:
            nu, nv = 40, 16; me_v = []
            for i in range(nu):
                for j in range(nv):
                    u, w = i / (nu - 1), 2 * j / (nv - 1) - 1
                    me_v.append((w * (.62 + .45 * u), .72 + 2.5 * u, .72 - .12 * w * w - .35 * u))
            o = s.cape = obj("cape", mesh("cape" + str(id(s)), me_v, grid_faces(nu, nv), "red"), h)
            o.shape_key_add(name="b")
            for nm, fn in (("s", sin), ("c", cos)):
                k = o.shape_key_add(name=nm); k.slider_min = -1; k.slider_max = 1
                for i in range(nu):
                    for j in range(nv):
                        u, w = i / (nu - 1), 2 * j / (nv - 1) - 1; q = i * nv + j
                        k.data[q].co = Vector(me_v[q]) + V(.10 * u * fn(6 * u + 1), 0, .33 * u ** .8 * fn(8 * u + .9 * w))
            sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = .035
        s.fl = None
        if flame: s.fl = Flame(s.h, *flame)
        s.pose(0)
    def pose(s, t, look=(0, 0), lid=0., brow=0., open=0., grin=0., smile=1., glass=None, arms=(.35, .35), armf=(0, 0), squash=1., wide=1.):
        """lid 0 open..1 shut; brow -1 worried..+1 fierce; glass None or height offset"""
        blink = exp(-((t % 2.7 - 1.9) / .06) ** 2); l = max(lid, blink)
        for i, sx in enumerate((-1, 1)):
            s.eyes[i].rotation_euler = (look[1], 0, look[0])
            s.lids[i].rotation_euler = (lerp(-1.15, pi / 2 + .1, l), 0, 0)
            b = s.brows[i]; z = .57 - .10 * brow + .05 * (wide - 1)
            b.location = (sx * .35, -1.0, z)
            b.rotation_euler = (0, -sx * .45 * brow, 0)
            s.arms[i].rotation_euler = (armf[i], -sx * arms[i], 0)
        s.smile.scale = (smile, smile, smile) if smile > .05 else (.001,) * 3
        s.mo.scale = (.23 * open + .001, .10 * min(1, open * 3) + .001, .25 * open + .001)
        s.grin.scale = (.33 * grin + .001, .13 * min(1, grin * 3) + .001, .36 * grin + .001)
        s.gl.scale = (.001,) * 3 if glass is None else (1,) * 3; s.gl.location = (0, 0, glass or 0)
        w = 1 / math.sqrt(squash); s.root.scale = (w, w, squash)
        if s.cape:
            k = s.cape.data.shape_keys.key_blocks; k["s"].value = cos(11 * t); k["c"].value = -sin(11 * t)

class Flame:
    def __init__(s, parent, loc, rot, size, kind="fire"):
        prof = [(.02, .1), (.5, 0), (.62, -.35), (.5, -.9), (.27, -1.6), (.02, -2.5)]
        s.o = obj("fl", lathe("flo" + kind, prof, kind + "1", 24), parent, loc, rot, anim=True)
        s.i = obj("fl2", lathe("fli" + kind, prof, kind + "2", 24), s.o, (0, 0, .08), scale=(.62, .62, .62)); s.size = size; s.seed = random.random() * 9
        # soft edges on the outer flame
        m = M(kind + "1")
        if not m.get("soft"):
            m["soft"] = 1; nt = m.node_tree; out = nt.nodes["Material Output"]; b = nt.nodes["Principled BSDF"]
            lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = .35; mr.inputs[4].default_value = 1
            nt.links.new(lw.outputs["Facing"], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0])
            nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    def pose(s, t, k=1.):
        j = .85 + .18 * sin(t * 57 + s.seed) + .1 * sin(t * 91 + s.seed * 3); z = s.size * max(k, .001)
        s.o.scale = (z, z, z * j)

def spoon_mesh():
    """lies along Y: bowl at y 0 (tip -1.1), handle to y=+4.2"""
    nu, nv, v = 90, 25, []
    for i in range(nu):
        y = lerp(-1.1, 4.2, (i / (nu - 1)) ** 1.15)
        wb = .72 * math.sqrt(max(0, 1 - (abs(y) / 1.1) ** 2.3)) if y < 1.1 else 0
        wh = (.11 + .12 * ss(2, 4.1, y)) * ss(.5, 1.1, y) * math.sqrt(max(.0, 1 - ss(4.0, 4.2, y) * .96))
        w = max(wb, wh, .012)
        depth = .36 * max(0, 1 - (y / 1.1) ** 2) if abs(y) < 1.1 else 0
        zc = .34 * sin(clamp((y - 1) / 3.2) * pi) * .8
        for j in range(nv):
            q = 2 * j / (nv - 1) - 1; v.append((q * w, y, zc - depth * (1 - q * q) + .03 * (1 - q * q) * ss(1, 1.4, y)))
    return mesh("spoon", v, grid_faces(nu, nv), "steel")
class Spoon:
    """flies toward -Y; eyes sit in the bowl, flame on the handle"""
    def __init__(s, parent=None, face=True, flame=True):
        s.root = empty("sp", parent); o = obj("spm", spoon_mesh(), s.root)
        m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .05
        s.fl = Flame(s.root, (0, 4.1, 0), (pi / 2, 0, 0), .42, "blue") if flame else None
        if face:
            for sx in (-1, 1):
                obj("se", sphere("white"), s.root, (sx * .27, -.25, .05), scale=.25)
                obj("sp", sphere("black"), s.root, (sx * .23, -.42, .15), scale=.12)
                b = obj("sb", capsule("red", .36, .055), s.root, (sx * .48, -.22, .40)); b.rotation_euler = (0, sx * 1.15, 0)
                b.rotation_euler = (0, sx * (pi / 2 - .5), 0)
    def pose(s, t, loc, rot=(0, 0, 0), k=1.):
        s.root.location = loc; s.root.rotation_euler = rot
        if s.fl: s.fl.pose(t, k)

def bowl(parent=None, lake=True):
    r = empty("bowl", parent)
    inner = [(.01, .0), (1.0, .03), (1.9, .25), (2.6, .75), (3.1, 1.5), (3.32, 2.2)]
    outer = [(3.40, 2.2), (3.2, 1.45), (2.7, .65), (2.0, .1), (1.4, -.18), (1.35, -.4), (1.2, -.4), (1.15, -.2), (.01, -.2)]
    def dense(p, n=6):
        ks = [(i, (*q, 0)) for i, q in enumerate(p)]
        return [tuple(path(ks, i / n))[:2] for i in range((len(p) - 1) * n + 1)]
    b = obj("bowl", lathe("bowl", [(max(a, .005), z * .62) for a, z in dense(inner) + dense(outer)], "porc", 128), r)
    obj("rim", torus("rim", 3.36, .065, "gold", n=160), r, (0, 0, 1.364))
    lk = None
    if lake:
        nu, nv, v = 50, 120, []
        for i in range(nu):
            for j in range(nv):
                rr = .01 + 2.93 * i / (nu - 1); a = 2 * pi * j / nv; x, y = rr * cos(a), rr * sin(a)
                v.append((x, y, .78 + .10 * noise.noise(V(x * .9, y * .9, 4)) * (1 - (i / nu) ** 4)))
        lk = obj("lake", mesh("lake", v, grid_faces(nu, nv, True), "custard"), r); lk.shape_key_add(name="b")
        for nm, fn in (("s", sin), ("c", cos)):
            k = lk.shape_key_add(name=nm); k.slider_min = -1; k.slider_max = 1
            for q, p in enumerate(v):
                R = math.hypot(p[0], p[1]); k.data[q].co = Vector(p) + V(0, 0, .035 * fn(R * 7) * clamp(1.2 - R / 2.7))
    def wave(t):
        if lk: k = lk.data.shape_keys.key_blocks; k["s"].value = cos(5 * t); k["c"].value = -sin(5 * t)
    r["x"] = 1; return r, wave

def crumb_mesh(i):
    key = f"crumb{i}"
    if key in MESH: return MESH[key]
    nu, nv, v = 26, 40, []
    for a in range(nu):
        th = lerp(.001, pi - .001, a / (nu - 1))
        for j in range(nv):
            p = 2 * pi * j / nv; d = V(sin(th) * cos(p), sin(th) * sin(p), cos(th)); o = V(i * 7, 0, 0)
            v.append(d * (1 + .5 * noise.noise(d * 1.3 + o) + .22 * noise.noise(d * 4 + o)))
    return mesh(key, v, [f[::-1] for f in grid_faces(nu, nv, True)], "sponge" if i % 3 else "biscuit")
class Field:
    """crumbs (asteroids) streaming along +Y, wrapping round"""
    def __init__(s, n, box, size=(.08, .5), hole=2., seed=1, star=0):
        R = random.Random(seed); s.it = []; s.box = box
        for i in range(n + star):
            while True:
                x, z = R.uniform(-box[0], box[0]), R.uniform(-box[2], box[2])
                if math.hypot(x, z) > hole: break
            st = i >= n; k = .03 if st else lerp(size[0], size[1], R.random() ** 2.5)
            o = obj("crumb", sphere("star", "sphstar", 6, 8) if st else crumb_mesh(i % 6), scale=k, anim=True)
            s.it.append((o, x, R.uniform(0, 2 * box[1]), z, [R.uniform(-3, 3) for _ in range(3)]))
    def pose(s, t, speed, off=(0, 0, 0)):
        L = 2 * s.box[1]
        for o, x, y, z, w in s.it:
            yy = y + speed * t; c = math.floor(yy / L)
            o.location = (x + off[0], yy - c * L - s.box[1] + off[1], z + off[2])
            o.rotation_euler = [a * t for a in w]; o["wrap"] = c

def heart_mesh():
    """puffy heart, upright in XZ, facing -Y"""
    nu, nv, v = 20, 70, []
    for i in range(nu):
        th = lerp(.001, pi - .001, i / (nu - 1))
        for j in range(nv):
            a = 2 * pi * j / nv
            x = 16 * sin(a) ** 3 / 17; z = (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a) + 2.5) / 17
            v.append((x * sin(th), -.42 * cos(th), z * sin(th)))
    return mesh("heart", v, grid_faces(nu, nv, True), "pink")

# ---------------------------------------------------------------- world, camera, lights
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); MESH.clear(); ANIM.clear(); random.seed(4)
def space(hue=0., stars=900):
    w = bpy.data.worlds.new("w"); sc = bpy.context.scene; sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.7; n.inputs["Detail"].default_value = 7; n.inputs["Distortion"].default_value = .9
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (hue, hue * 2, 1)
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = .34; e[0].color = (.006, .008, .035, 1); e[1].position = .78; e[1].color = (.95, .38, .30, 1)
    for p, c in ((.46, (.03, .025, .13, 1)), (.56, (.20, .04, .33, 1)), (.66, (.55, .10, .38, 1))):
        q = e.new(p); q.color = c
    nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs["Vector"])
    nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .6
    R = random.Random(9); vs, fs = [], []; base = [V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0), V(0, 0, 1), V(0, 0, -1)]
    tri = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    for i in range(stars):
        d = V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)).normalized() * R.uniform(85, 130); k = .06 + .26 * R.random() ** 5
        q = len(vs); vs += [d + b * k for b in base]; fs += [tuple(a + q for a in f) for f in tri]
    return obj("stars", mesh("stars", vs, fs, "star", False))
def sun(rot, e, col=(1, 1, 1), ang=.15):
    l = bpy.data.lights.new("sun", "SUN"); l.energy = e; l.color = col; l.angle = ang; return obj("sun", l, rot=rot)
def area(loc, tgt, e, size, col=(1, 1, 1), parent=None):
    l = bpy.data.lights.new("area", "AREA"); l.energy = e; l.size = size; l.color = col; o = obj("area", l, parent, loc)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V(*tgt) - V(*loc)).to_track_quat("-Z", "Y"); return o
def lights():
    sun((.85, .15, -.6), 3.2, (1, .93, .82)); sun((-1.1, .2, .5), 1.7, (.45, .6, 1.)); sun((.4, 0, .9), .8, (1, .6, .75))
CAM = {}
def camera(lens=35):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.clip_end = 400; o = obj("cam", c, anim=True); o.rotation_mode = "QUATERNION"
    bpy.context.scene.camera = o; CAM.clear(); CAM["o"] = o; CAM["q"] = None; return o
def look(loc, tgt, roll=0., shake=0., t=0.):
    o = CAM["o"]; loc = Vector(loc); tgt = Vector(tgt)
    if shake:
        loc += V(noise.noise(V(t * 9, 0, 0)), noise.noise(V(0, t * 9, 5)), noise.noise(V(3, 0, t * 9))) * shake
    q = (tgt - loc).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)
    if CAM["q"] and CAM["q"].dot(q) < 0: q.negate()
    CAM["q"] = q.copy(); o.location = loc; o.rotation_quaternion = q
# ---------------------------------------------------------------- shots: each returns (seconds, pose(t))
def s1():  # the real photo
    space(.3); camera(35); lights()
    card = empty("card"); w = mesh("card", [(x * 1.25, y, z * 1.45 - .18) for y in (-.03, .03) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
        [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "white", False); obj("c", w, card)
    me = bpy.data.meshes.new("ph"); me.from_pydata([(-1.12, -.04, -1.12), (1.12, -.04, -1.12), (1.12, -.04, 1.12), (-1.12, -.04, 1.12)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    m = bpy.data.materials.new("photo"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.abspath(f"{ASSETS}/photo.jpg"))
    nt.links.new(im.outputs[0], b.inputs["Base Color"]); nt.links.new(im.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .55
    me.materials.append(m); obj("photo", me, card)
    ws, xs, _ = title(.2, parent=CAM["o"]); f = Field(26, (7, 9, 5), (.06, .3), 2.6, 3)
    def pose(t):
        k = ss(0, 1.3, t); out = ss(3.3, 4.0, t)
        card.location = (0, lerp(26, 0, 1 - (1 - k) ** 2) - 5.6 * out ** 2, .42 - .15 * out); card.rotation_euler = (.06 * sin(t * 1.5), .05 * sin(t * 1.2), (1 - k) * 4 * pi + .18 * sin(t * 1.3))
        for i, o in enumerate(ws): o.location = (xs[i], -.285, -1.2); o.scale = ((pop(t, 1.15 + .2 * i),) * 3 if out < .05 else (max(.001, 1 - out * 3),) * 3)
        f.pose(t, -2); look((.3 * sin(t * .6), -6.2, .2), (0, 0, .1))
    return 4.0, pose

def s2():  # fly to the bowl planet
    space(0); camera(28); lights(); b, wave = bowl(); p = Pudding(b, (0, .3, .55))
    R = random.Random(2); cr = []
    for i in range(70):
        a = R.uniform(0, 2 * pi); r = R.uniform(5.2, 7.4); o = obj("ring", crumb_mesh(i % 6), scale=lerp(.06, .26, R.random() ** 2), anim=True); cr.append((o, a, r, R.uniform(-.25, .25), R.uniform(-2, 2)))
    pl = obj("moon", sphere("custard"), None, (-19, 30, 9), scale=6); obj("pr", torus("pring", 1.75, .28, "biscuit", flat=.08), pl, rot=(.45, .3, 0))
    def pose(t):
        wave(t); b.rotation_euler = (0, 0, .25 * sin(t * .5)); p.pose(t, lid=1, smile=.7, squash=1 + .035 * sin(t * 3))
        for o, a, r, z, w in cr:
            q = a + t * .35; o.location = (r * cos(q), r * sin(q), 1.6 + z + .9 * cos(q)); o.rotation_euler = (w * t, t, w)
        look(path([(0, (26, -46, 19)), (1.8, (13, -24, 7)), (3.4, (-8, -12.5, 3.4)), (4.8, (-5.5, -9, 6.2)), (6, (0, -7.6, 4.6))], t), path([(0, (0, 0, 2)), (3.4, (0, 0, 1.4)), (6, (0, 0, 1.6))], t), roll=.22 * sin(t * 1.05))
    return 6.0, pose

def s3():  # skim the custard, wake the pudding
    space(.1); camera(26); lights(); b, wave = bowl(); p = Pudding(b, (0, .75, .55))
    R = random.Random(5)
    drops = [(obj("d", sphere("custard"), scale=.07, anim=True), R.uniform(0, 2 * pi), R.uniform(.8, 1.7), R.uniform(2.4, 4), R.uniform(.05, .11)) for _ in range(26)]
    def pose(t):
        wave(t); w = t - 2.9; awake = w > 0
        sq = 1 + .05 * sin(t * 3.2) if not awake else 1 + .38 * exp(-3.2 * w) * sin(w * 17)
        p.pose(t if not awake else .5, lid=1 if not awake else 0, smile=.7 if not awake else 0, open=0 if not awake else .95 * pop(w, 0, .3), brow=0 if not awake else -1, squash=sq,
               arms=(.35, .35) if not awake else (2.4 + .25 * sin(t * 30), 2.4 - .25 * sin(t * 30)), look=(0, 0) if w < .8 else (.55 * sin((w - .8) * 6), 0), wide=1 if not awake else 2)
        p.root.location.z = .55 + (max(0, 2.6 * w - 6.5 * w * w) if awake else 0)
        for o, a, v, vz, k in drops:
            u = w - .42; z = .8 + vz * u - 4.5 * u * u
            on = u > 0 and z > .7; o.scale = (k if on else .001,) * 3; o.location = (cos(a) * (.9 + v * max(u, 0)), .75 + sin(a) * (.9 + v * max(u, 0)), z if on else .2)
        look(path([(0, (1.6, -6.5, 3.4)), (1.1, (1.5, -2.9, 1.9)), (2.2, (.5, -2.6, 1.28)), (2.8, (0, -2.7, 1.5)), (3.2, (0, -5.0, 2.5)), (5, (0, -5.4, 2.6))], t), path([(0, (0, .5, 1.2)), (2.5, (0, .7, 1.45)), (3.2, (0, .7, 2.05)), (5, (0, .7, 2.1))], t), roll=.16 * sin(t * 1.4) * (1 - ss(2, 2.8, t)), shake=.25 * exp(-3 * w) if awake else 0, t=t)
    return 5.0, pose

def s4():  # spoon squadron
    space(.55); camera(26); lights(); f = Field(75, (12, 26, 7), (.08, .75), 3.3, 7, star=40)
    sp = [Spoon() for _ in range(5)]; off = [(0, 0, 0), (-2.9, 3.6, .5), (2.9, 3.6, .3), (-5.6, 7.6, 1.5), (5.6, 7.6, 1.1)]
    def pose(t):
        f.pose(t, 11)
        for i, s in enumerate(sp):
            x, y, z = off[i]; u = t - .12 * i; a = ss(0, 2.0, u); g = max(0, u - 3.0 - .1 * i)
            yy = lerp(36, 3.5 + y, 1 - (1 - a) ** 2) - 15 * g ** 2 * 1.5 - 1.2 * max(0, u - 1.7)
            s.pose(t, (x + .2 * sin(t * 2 + i), yy, z + .25 * sin(t * 2.6 + i * 2) + 3.4 * g), (.85 - .85 * ss(0, .8, g), .22 * sin(t * 2.2 + i) + (1 - a) * 5 * (1 if i % 2 else -1), 0))
        look(path([(0, (-5, -7.5, -1.5)), (2, (-1.2, -6, .8)), (3.2, (0, -6, .9)), (4.6, (.4, -6, .2))], t), path([(0, (0, 20, 1)), (2, (0, 2, .5)), (4.6, (0, 3, .8))], t), roll=-.25 * (1 - ss(0, 2, t)) + .05 * sin(t), shake=.12 + .5 * ss(3, 4, t), t=t)
    return 4.6, pose

def s5():  # cool pudding
    space(.1); camera(40); lights(); b, wave = bowl(); p = Pudding(b, (0, .3, .55))
    area((3, -5, 5), (0, 0, 1.5), 70, 2, (1, .85, .7))
    def pose(t):
        wave(t); d = t - 1.7; drop = None if t < 1.15 else 3.2 * max(0, 1 - (t - 1.15) / .55) ** 1 if d < 0 else .10 * exp(-7 * d) * abs(sin(d * 16)); cool = d > 0
        nod = .0 if t < 3.2 else .10 * sin((t - 3.2) * 9) * exp(-(t - 3.2))
        p.pose(t if cool else .4, look=(.45 * sin(t * 9) if t < .8 else 0, -.35 * ss(1.0, 1.2, t) * (not cool)), brow=-1 if t < 1.0 else 1. if cool else -.3, open=.5 if t < 1 else .0, smile=0 if t < 1 else 1.15 if cool else .8, glass=drop,
               squash=1 + .04 * sin(t * 28) * (t < .9) - (.22 * exp(-5 * d) * cos(d * 15) if cool else 0), arms=(.35, .35) if t < 2.1 else (lerp(.35, 1.0, ss(2.1, 2.4, t)),) * 2, armf=(0, 0))
        p.root.rotation_euler = (nod, 0, .12 * sin(max(0, d) * 2.2) if cool else 0)
        look(path([(0, (-1.2, -7.2, 2.3)), (1.7, (0, -6.4, 2.1)), (1.95, (0, -5.3, 1.95)), (4.2, (.9, -4.8, 1.9))], t), (0, .2, 1.62), roll=.0 + .08 * ss(1.7, 2, t), shake=.35 * exp(-6 * d) if cool else 0, t=t)
    return 4.2, pose

def s6():  # lift-off
    space(.1); camera(24); lights(); b, wave = bowl(); p = Pudding(None, (0, 0, .6), cape=True, flame=((0, 0, -.75), (0, 0, 0), .75))
    R = random.Random(3); sm = [(obj("sm", sphere("smoke" if i % 2 else "custard"), anim=True), R.uniform(0, 2 * pi), R.uniform(.8, 2.6), R.uniform(0, .5), R.uniform(.25, .6)) for i in range(60)]
    def pose(t):
        wave(t); u = max(0, t - .9); z = .6 + 9 * u * u + .8 * u; sq = lerp(1, .62, ss(.1, .75, t)) if u == 0 else 1 + .35 * exp(-2 * u)
        p.pose(.5, brow=1, smile=1.15, glass=0, squash=sq + (.03 * sin(t * 50) if u == 0 else 0), arms=(.5, .5) if u == 0 else (.5, 2.9)); p.fl.pose(t, ss(.65, .95, t) * min(1.3, .15 + .33 * z))
        p.root.location = (0, 0, z); p.root.rotation_euler = (-.35 * ss(.1, .8, u), 0, 2 * pi * ss(.15, 1.5, u))
        p.cape.rotation_euler = (-1.05, 0, 0); p.cape.location = (0, .55, .75)
        for o, a, v, d, k in sm:
            q = t - .8 - d; on = q > 0; r = .8 + v * 2.2 * (1 - exp(-2 * q)) if on else 0; o.location = (r * cos(a), r * sin(a), 1.15 + .9 * math.sqrt(max(q, 0)) * (.6 + .5 * v)); g = k * (1 - exp(-6 * q)) * (1 - ss(.7, 1.6, q)) if on else 0; o.scale = (max(g, .001),) * 3
        look(path([(0, (2.2, -7.5, 3.0)), (.9, (1.8, -6.8, 2.6)), (1.9, (3.4, -7.5, 4.4)), (3, (4.2, -8, 7.2))], t), (0, 0, min(lerp(1.5, z + .9, ss(.9, 1.3, t)), 40)), shake=.10 + .45 * ss(.6, 1, t) * (1 - ss(1.8, 2.8, t)), t=t)
    return 2.8, pose

def s7():  # the chase
    space(.8); camera(28); lights(); p = Pudding(None, cape=True, flame=((0, .75, -.25), (pi / 2, 0, 0), .55)); f = Field(110, (15, 34, 10), (.08, 1.0), 4.0, 11, star=60)
    sp = [Spoon() for _ in range(4)]
    pl = obj("planet", sphere("custard"), anim=True); obj("pr", torus("pring", 1.7, .3, "biscuit", flat=.08), pl, rot=(.5, .35, 0))
    for i in range(14):
        d = V(sin(i * 2.4) * cos(i), cos(i * 2.4) * cos(i), sin(i)).normalized(); obj("pc", crumb_mesh(i % 6), pl, d * .96, scale=.035 + .02 * (i % 4))
    def pose(t):
        f.pose(t, 17)
        roll = 2 * pi * ss(3.0, 4.0, t); x = 1.3 * sin(t * 1.7); z = .7 * sin(t * 2.3)
        p.pose(t, brow=1, smile=1.15 if t < 5.7 else 0, grin=0 if t < 5.7 else 1, glass=0, arms=(2.7, .5), armf=(.5, 0)); p.fl.pose(t)
        p.root.location = (x, 0, z - .8); p.root.rotation_euler = (-.08, roll - .35 * cos(t * 1.7), .3 * cos(t * 1.7))
        hit = t - 5.5
        for i, s in enumerate(sp):
            sx = (-1, 1, -1, 1)[i]; back = (5.5, 6.5, 10.5, 11.5)[i]
            loc = V(x * .8 + sx * (2.2 + .3 * i) + .4 * sin(t * 3 + i), lerp(back + 14, back - .9 * sin(t * 1.5 + i), ss(0, 1.2, t)), z * .7 + .3 * sin(t * 2.7 + 2 * i)); rot = V(.35, .3 * sin(t * 2.5 + i), 0)
            if i < 2:
                k = ss(4.9, 5.5, t); loc.x = lerp(loc.x, x * .4 + sx * .75, k); loc.y = lerp(loc.y, 5, k)
                if hit > 0: loc += V(sx * 7 * hit, 9 * hit, 3.5 * hit); rot = V(.35 + 9 * hit, sx * 7 * hit, sx * 5 * hit)
            s.pose(t, loc, rot, 1 if hit < 0 or i > 1 else .001)
        pl.location = (-15.5, -38 + 15 * t, 1.5); pl.scale = (8.5,) * 3; pl.rotation_euler = (0, 0, t * .25)
        look(path([(0, (0, -9, .6)), (1.2, (1.2, -6, .8)), (2.4, (6.3, -3.2, 1.4)), (3.5, (6.8, .6, .5)), (4.6, (2.8, -5.6, 1.6)), (5.4, (0, -7.2, 1.1)), (7, (0, -6.8, 1.2))], t),
             path([(0, (0, 3, 0)), (1.5, (.4, .5, .1)), (3, (x * .6, 1.4, .1)), (5.3, (x * .4, .8, .4)), (7, (x * .4, 1, .4))], t), roll=.22 * sin(t * 1.3), shake=.13 + (.6 * exp(-4 * hit) if hit > 0 else 0), t=t)
    return 6.8, pose

def s8():  # finale
    space(.35); camera(30); lights(); area((0, -12, 6), (0, 0, 1), 900, 6, (1, .9, .8))
    big, xs, W = title(4.3, rot=(pi / 2, 0, 0), extrude=.13); fit = min(1, 10.6 / W); xs = [x * fit for x in xs]
    hero = Pudding(None, cape=True, flame=((0, .75, -.25), (pi / 2, 0, 0), .5)); minis = [Pudding(None) for _ in range(6)]
    R = random.Random(8); hearts = [(obj("h", heart_mesh(), anim=True), R.uniform(-9.5, 9.5), R.uniform(1.5, 7), R.uniform(0, 1), R.uniform(.22, .5)) for _ in range(30)]
    cols = ["custard", "pink", "white", "blue2", "red", "gold"]; conf = []
    for i in range(170):
        k = cols[i % 6]; m = mesh("cf" + k, [(-1, 0, -.6), (1, 0, -.6), (1, 0, .6), (-1, 0, .6)], [(0, 1, 2, 3)], k, False)
        conf.append((obj("cf", m, anim=True), R.uniform(-7.5, 7.5), R.uniform(-4, 2.5), R.uniform(3, 9), R.uniform(-6, 6), R.uniform(0, 6)))
    def pose(t):
        L = t - 2.35
        for i, o in enumerate(big):
            k = pop(t, .45 + .5 * i, .6); hop = .28 * max(0, sin(t * 7.8 - i * .7)) * ss(3.2, 3.8, t); thud = -.35 * exp(-5 * L) * cos(L * 16) * exp(-abs(xs[i]) * .35) if L > 0 else 0
            o.location = (xs[i], 0, .2 + hop + thud); o.scale = (k * fit,) * 3; o.rotation_euler = (pi / 2, .06 * sin(t * 3.9 + i), (1 - min(k, 1)) * 2)
        top = 2.0
        a = path([(0, (-16, 14, 6)), (1.0, (-6, 3, 3.6)), (1.7, (4.4, -2.5, 3.6)), (2.35, (0, 0, top))], t)
        bounce = abs(sin(L * 7.8 / 2)) * .9 * (1 if L > .55 else 0) if L > 0 else 0
        hero.pose(t if t > 4 else .5, brow=.2, smile=0 if L > 0 else 1.1, grin=.95 + .1 * sin(t * 7.8) if L > 0 else 0, glass=0 if t < 2.9 else None if t > 3.5 else (t - 2.9) * 9, squash=1 - .42 * exp(-5 * L) * cos(L * 14) + .05 * sin(t * 7.8) if L > 0 else 1, arms=(2.3 + .5 * sin(t * 7.8), 2.3 - .5 * sin(t * 7.8)) if L > 0 else (2.7, .5))
        hero.root.location = a + V(0, 0, bounce); hero.root.rotation_euler = (0, 0 if L > 0 else -2 * pi * ss(.9, 1.9, t), .25 * sin(t * 3.9) if L > 0 else .5 * (1 - ss(1.5, 2.3, t)))
        hero.fl.pose(t, 1 - ss(2.1, 2.4, t)); hero.cape.rotation_euler = (-.9 * ss(2.2, 2.6, t), 0, 0)
        for i, m in enumerate(minis):
            sx = -1 if i < 3 else 1; j = i % 3; q = t - 2.7 - .15 * j; h = abs(sin(t * 3.9 + j * .5)) * .55; k = .6 * pop(q, 0, .5)
            m.pose(t + i * .4, smile=0, grin=.9 + .15 * sin(t * 7.8 + i), brow=-.2, arms=(2.2 + .5 * sin(t * 7.8 + i), 2.2 + .5 * sin(t * 7.8 + i)), squash=1 + .12 * sin(t * 7.8 + j))
            m.root.scale = [max(.001, v * k) for v in m.root.scale]; m.root.location = (sx * (1.0 + 2.0 * (2 - j)), -.6 - .2 * j, -2.75 + h + .25 * j); m.root.rotation_euler = (0, .12 * sin(t * 3.9), -sx * .25 + .3 * sin(t * 3.9 + j))
        for o, x, y, ph, k in hearts:
            u = ((t - 2.3) * .22 + ph) % 1; on = ss(2.3, 3.2, t); o.location = (x + .5 * sin(t * 2 + ph * 20), y, -6 + 13 * u); o.scale = (max(.001, k * on * sin(u * pi) ** .5),) * 3; o.rotation_euler = (0, .2 * sin(t * 3 + ph * 9), .6 * sin(t * 2 + ph * 30))
        for o, x, y, vz, w, ph in conf:
            u = max(0, L - .02); o.scale = ((.085,) * 3 if L > 0 else (.001,) * 3); drag = 1 - exp(-1.5 * u)
            o.location = (x * drag * 1.15 + .25 * sin(u * 3 + ph), y * drag, .5 + vz * drag * .85 - 1.05 * u + .1 * sin(u * 5 + ph)); o.rotation_euler = (w * u, ph + w * .7 * u, w * u * .5)
        look(path([(0, (-9, -9, -3)), (1.3, (-4, -13, -.5)), (2.4, (0, -14.5, .9)), (4.5, (2.4, -14.3, 1.6)), (6.3, (-1.6, -14.3, .8)), (7.6, (0, -14.8, .7))], t), path([(0, (-3, 0, 0)), (2.4, (0, 0, .6)), (7.6, (0, 0, .65))], t), roll=-.18 * (1 - ss(0, 2.2, t)), shake=.5 * exp(-5 * L) if L > 0 else 0, t=t)
    return 7.6, pose

def s9():  # the sad / delicious truth
    space(.1); camera(32); lights(); b, _ = bowl(lake=False); R = random.Random(12)
    for i in range(38):
        a, r = R.uniform(0, 2 * pi), 2.2 * math.sqrt(R.random()); z = .03 + .22 * (r / 1.9) ** 2.4
        obj("cr", crumb_mesh(i % 6), b, (r * cos(a), r * sin(a), z + .03), scale=R.uniform(.03, .11))
    for x, y, k in ((-.9, .2, .5), (.5, .9, .36), (-.2, -.9, .3), (1.3, -.5, .25), (-1.5, -.7, .2)): obj("sm", sphere("custard"), b, (x, y, .05 + .05 * math.hypot(x, y) ** 2), scale=(k, k * .75, .05))
    sp = Spoon(b, flame=False); gl = []
    g = empty("gl", b)
    for sx in (-1, 1): obj("lens", sphere("black"), g, (sx * .36, 0, 0), scale=(.35, .07, .27)); obj("tm", capsule("black", .8, .035), g, (sx * .68, .05, .07), (pi / 2, 0, 0))
    obj("br", capsule("black", .3, .04), g, (-.15, 0, .07), (0, -pi / 2, 0)); g.location = (-.55, -.55, .34); g.rotation_euler = (-.35, .12, .35); g.scale = (1.05,) * 3
    def pose(t):
        sp.pose(t, (1.35, .55, .95 + .06 * max(0, sin(t * 5))), (.42, .28, -2.5 + pi + .03 * sin(t * 5)))
        look(path([(0, (1.5, -6.5, 8.6)), (4, (-.6, -6.1, 7.2))], t), (0, -.05, .75), roll=.05 * sin(t))
    return 4.0, pose

SHOTS = dict(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6, s7=s7, s8=s8, s9=s9)

def bake(dur, pose):
    n = round(dur * FPS); wraps = {}
    for f in range(n + 1):
        pose(f / FPS)
        for o in ANIM:
            # something that jumped (wrapped round) must not smear across the frame
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
            if "wrap" in o:
                if wraps.get(o.name, o["wrap"]) != o["wrap"]:
                    for h, q in ((True, f - 1), (True, f), (False, f + 1)): o.hide_render = h; o.keyframe_insert("hide_render", frame=q)
                elif f == 0: o.hide_render = False; o.keyframe_insert("hide_render", frame=0)
                wraps[o.name] = o["wrap"]
        for m in bpy.data.shape_keys:
            for k in m.key_blocks[1:]: k.keyframe_insert("value", frame=f)
    return n

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("shot"); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--res", type=int, default=1280); ap.add_argument("--samples", type=int, default=24)
    A = ap.parse_args(); reset(); dur, pose = SHOTS[A.shot](); n = bake(dur, pose)
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = A.samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .06
    c.use_light_tree = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_prefilter = "FAST"; c.denoising_quality = 'BALANCED'; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transparent_max_bounces = 6
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    r.use_persistent_data = True; r.resolution_x = A.res; r.resolution_y = A.res * 9 // 16; r.fps = FPS; r.use_motion_blur = True; r.motion_blur_shutter = .45
    sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = 0
    r.image_settings.file_format = "PNG"; os.makedirs(A.out, exist_ok=True)
    for f in ([int(x) for x in A.frames.split(",")] if A.frames else range(n)):
        fn = os.path.abspath(f"{A.out}/{A.shot}_{f:04d}.png")
        if os.path.exists(fn) and not A.frames: continue
        sc.frame_set(f); r.filepath = fn; t0 = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {A.shot} {f} {time.time() - t0:.1f}s', flush=True)
