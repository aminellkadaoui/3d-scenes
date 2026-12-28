"""Premium dark showroom look: polished dark concrete that softly mirrors the hero, warm oak boards, black plaster,
glossy black paint and glass, light whose edges melt. Reusable on any scene; the numbers are explained in looks/premium-dark-showroom.md

Inside Blender (5.x):
    import sys; sys.path.append("<skill>/scripts"); import premium_dark_look as look
    tx = look.textures("/folder/with/polyhaven/maps")            # optional: hangar_concrete_floor + oak_veneer_01 (CC0)
    floor.data.materials.append(look.concrete(tx))               # objects lie flat: Object coordinates, metres
    wall.data.materials.append(look.plaster(tx))                 # objects stand up
    look.boards("Oak Wall", start=(-4, 0), end=(-4, 9), height=3.3, tx=tx)
    look.light_hero(hero_objects, ceiling=3.3)                   # soft lines, on the hero only
    look.light_room(center=(0, 1), size=(7, 4), ceiling=3.3)     # wide even light: never seen as a white patch in a reflection
    look.wash_wall(start=(-4, 0), end=(-4, 9), height=3.3, into=(1, 0))
    look.glow(scene); look.color(scene)
Rooms are in metres, the floor at z = 0.
"""
import math
import os
import random

import bpy
from mathutils import Vector

WHITE, WARM = (1, .985, .965), (1, .88, .73)


# ------------------------------------------------------------------ nodes
class _Tree:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.b = next(n for n in self.t.nodes if n.type == "BSDF_PRINCIPLED")

    def n(self, kind, props=None, **ins):
        q = self.t.nodes.new("ShaderNode" + kind)
        for k, v in (props or {}).items():
            setattr(q, k, v)
        for k, v in ins.items():
            k = int(k[1:]) if k[0] == "_" and k[1:].isdigit() else k.replace("_", " ")
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, q.inputs[k])
            else:
                q.inputs[k].default_value = v
        return q

    def img(self, image, vec, data=False):
        t = self.n("TexImage", _0=vec)
        t.image = image
        image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return t.outputs[0]

    def math(self, op, a, b=0.0, clamp=False):
        return self.n("Math", {"operation": op, "use_clamp": clamp}, _0=a, _1=b).outputs[0]

    def ramp(self, v, a, b, c, d, smooth=True):
        return self.n("MapRange", {"interpolation_type": "SMOOTHSTEP" if smooth else "LINEAR"}, _0=v, _1=a, _2=b, _3=c, _4=d).outputs[0]

    def noise(self, vec, scale, detail, rough, dist=0.0):
        return self.n("TexNoise", Vector=vec, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist).outputs[0]

    def times(self, color, value):
        grey = self.n("CombineColor", _0=value, _1=value, _2=value).outputs[0]
        return self.n("Mix", {"data_type": "RGBA", "blend_type": "MULTIPLY"}, _0=1.0, _6=color, _7=grey).outputs[2]

    def to(self, socket, v):
        self.t.links.new(v, self.b.inputs[socket])

    def set(self, **k):
        for n, v in k.items():
            self.b.inputs[n.replace("_", " ")].default_value = v


def textures(folder, concrete="concrete", wood="oak"):
    """{'concrete': {'diff','rough','nor'}, 'wood': {...}} from the files of `folder`; what is missing is left out"""
    out = {"concrete": {}, "wood": {}}
    for f in sorted(os.listdir(folder)) if folder and os.path.isdir(folder) else []:
        low = f.lower()
        if not low.endswith((".jpg", ".png", ".exr")):
            continue
        kind = "concrete" if concrete in low else "wood" if wood in low else None
        part = "diff" if "diff" in low else "rough" if "rough" in low else "nor" if "nor_gl" in low else None
        if kind and part:
            out[kind][part] = bpy.data.images.load(os.path.join(folder, f), check_existing=True)
    return out


def _mean(image):
    """The mean luminance of a colour map, linear: the grey is set by `grey`, the map only brings its marks"""
    small = image.copy()
    small.scale(32, 32)
    p = list(small.pixels)
    bpy.data.images.remove(small)
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in p]
    return max(sum(.2126 * lin[i] + .7152 * lin[i + 1] + .0722 * lin[i + 2] for i in range(0, len(lin), 4)) / (len(lin) / 4), .001)


# ------------------------------------------------------------------ surfaces
def concrete(tx=None, name="Polished Concrete", grey=.165, clouds=.21, tile=3.4, base_rough=(.42, .60), mirror=(.07, .135), ior=2.0,
             tint=(.985, .99, 1), upright=False, coat=True, spec=.3, bump=.12):
    """Rough concrete under a clear poured coat. `mirror` = blur of the reflection (0 = mirror, .2 = nearly gone), `ior` = its strength"""
    T, maps = _Tree(name), (tx or {}).get("concrete", {})
    at = T.n("TexCoord").outputs["Object"]
    if upright:
        at = T.n("Mapping", Vector=at, Rotation=(math.radians(90), 0, 0)).outputs[0]
    uv = T.n("Mapping", Vector=at, Scale=(1 / tile,) * 3).outputs[0]
    wide = T.noise(T.n("Mapping", Vector=at, Scale=(1, .8, 1)).outputs[0], 1.5, 8.0, .62, .35)          # clouds of a metre
    patch = T.noise(T.n("Mapping", Vector=at, Scale=(1, .75, 1)).outputs[0], 5.6, 7.0, .62, .5)         # trowel marks of 20 cm
    v = T.math("MULTIPLY", T.ramp(wide, .30, .70, 1 - clouds, 1 + clouds), T.ramp(patch, .38, .62, 1 - clouds * .75, 1 + clouds * .75))
    if "diff" in maps:
        bw = T.n("RGBToBW", _0=T.img(maps["diff"], uv)).outputs[0]
        v = T.math("MULTIPLY", v, T.ramp(T.math("DIVIDE", bw, _mean(maps["diff"])), .35, 2.6, .72, 1.5, False))
    warm = T.n("Mix", {"data_type": "RGBA"}, _0=T.ramp(patch, .4, .65, 0, 1), _6=(*tint, 1), _7=(tint[0] * 1.02, tint[1], tint[2] * .97, 1)).outputs[2]
    T.to("Base Color", T.times(warm, T.math("MULTIPLY", v, grey)))
    T.to("Roughness", T.ramp(wide, .35, .7, *base_rough))
    if "nor" in maps:
        T.to("Normal", T.n("NormalMap", _0=bump, _1=T.img(maps["nor"], uv, True)).outputs[0])
    T.set(Specular_IOR_Level=spec)
    if coat:
        T.set(Coat_Weight=1.0, Coat_IOR=ior)
        both = T.math("ADD", T.math("MULTIPLY", wide, .6), T.math("MULTIPLY", patch, .4))
        T.to("Coat Roughness", T.ramp(both, .34, .66, *mirror))
        T.to("Coat Normal", T.n("Bump", Strength=.05, Distance=.02, Height=T.noise(at, 2.2, 2.0, .4)).outputs[0])          # a poured coat is never perfectly flat
    return T.m


def plaster(tx=None, name="Black Plaster", grey=.0085, **k):
    """A black wall that still has a surface: 8 to 10 of 255 in the picture, never 0"""
    return concrete(tx, name, grey=grey, clouds=k.pop("clouds", .20), tile=2.7, base_rough=(.55, .80), upright=k.pop("upright", True), coat=False, bump=.35, **k)


def oak(tx=None, name="Oak Boards", value=1.06, calm=.45, mean=(.40, .255, .13)):
    """`calm` pulls the grain toward one colour: strong grain at a distance looks cheap"""
    T, maps = _Tree(name), (tx or {}).get("wood", {})
    uv, ob = T.n("TexCoord").outputs["UV"], T.n("TexCoord").outputs["Object"]
    bands = T.noise(T.n("Mapping", Vector=ob, Scale=(1, 1, .06)).outputs[0], 26.0, 5.0, .6)
    if "diff" in maps:
        c = T.n("Mix", {"data_type": "RGBA"}, _0=calm, _6=T.img(maps["diff"], uv), _7=(*mean, 1)).outputs[2]
    else:
        c = T.n("RGB").outputs[0]
        c.default_value = (*mean, 1)
    c = T.n("HueSaturation", Saturation=.86, Color=c).outputs[0]
    c = T.n("Mix", {"data_type": "RGBA", "blend_type": "MULTIPLY"}, _0=1.0, _6=c, _7=(1.0, .93, .80, 1)).outputs[2]
    tone = T.n("Attribute", {"attribute_name": "tone"}).outputs["Fac"]
    T.to("Base Color", T.times(c, T.math("MULTIPLY", T.math("MULTIPLY", tone, value), T.ramp(bands, .3, .7, .88, 1.10))))
    if "rough" in maps:
        T.to("Roughness", T.ramp(T.img(maps["rough"], uv, True), 0, 1, .38, .72, False))
    else:
        T.set(Roughness=.55)
    if "nor" in maps:
        T.to("Normal", T.n("NormalMap", _0=.5, _1=T.img(maps["nor"], uv, True)).outputs[0])
    T.set(Specular_IOR_Level=.4)
    return T.m


def paint(name="Gloss Black", value=.004):
    """Near black under a clear coat that is a little blurred: the soft lines slide on it"""
    T = _Tree(name)
    T.set(Base_Color=(value, value * 1.02, value * 1.06, 1), Metallic=0.0, Roughness=.42, Specular_IOR_Level=.18, Coat_Weight=1.0, Coat_Roughness=.075)
    return T.m


def black_glass(name="Black Glass"):
    T = _Tree(name)
    T.set(Base_Color=(.004, .004, .005, 1), Roughness=.085, Alpha=.93)
    return T.m


def _plain(name, color, rough):
    T = _Tree(name)
    T.set(Base_Color=(*color, 1), Roughness=rough)
    return T.m


# ------------------------------------------------------------------ the wall of boards
def boards(name, start, end, height, tx=None, step=.20, gap=.034, depth=.045, skirting=.125, side=1, collection=None, seed=4, material=None):
    """Boards from `start` to `end` (x, y), standing `depth` in front of a black panel; side=1: they face the left of the way you walk, -1: the right"""
    a, b = Vector((*start, 0)), Vector((*end, 0))
    way = (b - a).normalized()
    out = Vector((-way.y, way.x, 0)) * side
    length, rnd = (b - a).length, random.Random(seed)
    verts, faces, uvs, tones, mats = [], [], [], [], []

    def box(u0, u1, d0, d1, z0, z1, tone, mat, shift=(0, 0)):
        n = len(verts)
        for u in (u0, u1):
            for d in (d0, d1):
                for z in (z0, z1):
                    verts.append(a + way * u + out * d + Vector((0, 0, z)))
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            faces.append([n + i for i in f])
            tones.append(tone)
            mats.append(mat)
            for i in f:
                u, d, z = (u0, u1)[i >> 2], (d0, d1)[(i >> 1) & 1], (z0, z1)[i & 1]
                uvs.append(((u + d) * 1.15 + shift[0], z * .16 + shift[1]))          # the grain runs up, drawn long
    box(0, length, -.01, 0, 0, height, 1, 1)
    box(0, length, 0, depth - .008, 0, skirting, 1, 2)
    u = 0.0
    while u < length - .02:
        box(u + gap, min(u + step, length), 0, depth, skirting, height, .86 + rnd.random() * .26, 0, (rnd.random() * 3, rnd.random() * 3))
        u += step
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new()
    for i, q in enumerate(uvs):
        layer.data[i].uv = q
    me.attributes.new("tone", "FLOAT", "FACE").data.foreach_set("value", tones)
    for m in (material or oak(tx), _plain("Board Gap", (.004, .004, .004), .9), _plain("Skirting", (.008, .008, .009), .45)):
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mats)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(o)
    bevel = o.modifiers.new("Bevel", "BEVEL")
    bevel.width, bevel.segments = .004, 3
    return o


# ------------------------------------------------------------------ light
def _light(kind, name, at, to, watts, color, collection=None, **k):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = watts, color
    for q, v in k.items():
        setattr(d, q, v)
    o = bpy.data.objects.new(name, d)
    (collection or bpy.context.scene.collection).objects.link(o)
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return o


def only_on(lights, objects, name="LL Hero only"):
    """Light linking: these lights touch these objects and nothing else, not even as a reflection"""
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    for o in objects:
        if o.name not in c.objects:
            c.objects.link(o)
    for l in lights:
        l.light_linking.receiver_collection = c
    return c


def soft_line(name, x, y, z, length, watts, turn=0.0, widths=(.10, .17, .25, .35, .48), shares=(.15, .21, .22, .21, .21), collection=None):
    """A line of light whose edge melts: five area lights, one inside the other"""
    out = []
    for k, (w, p) in enumerate(zip(widths, shares)):
        o = _light("AREA", name if k == 0 else f"{name} soft {k}", (x, y, z - .004 * k), (x, y, 0), watts * p, WHITE, collection,
                   shape="ELLIPSE" if k else "RECTANGLE", size=w, size_y=length + .25 * k)
        o.rotation_euler = (0, 0, turn)
        out.append(o)
    return out


def _bounds(objects):
    p = [o.matrix_world @ Vector(c) for o in objects if o.type == "MESH" for c in o.bound_box]
    return [min(v[i] for v in p) for i in range(3)], [max(v[i] for v in p) for i in range(3)]


def light_hero(objects, ceiling, watts=27, spacing=1.05, turn=0.0, collection=None):
    """Three soft lines over the hero, seen in it and nowhere else. Slide them until they fall where the reference has them"""
    lo, hi = _bounds(objects)
    x, y, width, length = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[0] - lo[0], hi[1] - lo[1]
    k = max(width, length) / 4.6                                                                  # the numbers were set on a 4.6 m car
    f = max(k, .15)
    lines = []
    for i, (dx, w) in enumerate(((-.5, 1.0), (.5, .93), (-1.45, .52))):
        lines += soft_line(f"Soft Line {i + 1}", x + dx * width * spacing, y + .1 * length, ceiling - .06, length * 1.13, watts * w * f, turn,
                           widths=tuple(v * f for v in (.10, .17, .25, .35, .48)), collection=collection)
    only_on(lines, [o for o in objects if o.type == "MESH"])
    return lines


def light_room(center, size, ceiling, watts=300, name="Room Soft Box", collection=None):
    """The even light of the room, brighter behind the hero than in front of it. Hidden from every reflection"""
    o = _light("AREA", name, (center[0], center[1], ceiling - .05), (center[0], center[1], 0), watts, WHITE, collection, shape="RECTANGLE", size=size[0], size_y=size[1])
    o.rotation_euler = (0, 0, 0)
    o.visible_glossy = False                                                                      # Cycles
    o.data.specular_factor = 0                                                                    # EEVEE
    return o


def wash_wall(start, end, height, into, first=31, last=7, every=1.75, collection=None):
    """Warm light down a wall, strongest at `end` (far from the eye), `into` = the direction from the wall to the room"""
    a, b, n = Vector((*start, 0)), Vector((*end, 0)), Vector((*into, 0)).normalized()
    length = (b - a).length
    count = max(1, int((length - .9) / every) + 1)
    out = []
    for i in range(count):
        p = b + (a - b).normalized() * (.9 + i * every)
        watts = max(last, first * .74 ** i)
        out.append(_light("SPOT", f"Wall Washer {i + 1}", p + n * 1.25 + Vector((0, 0, height - .1)), p + Vector((0, 0, height * .41)), watts, WARM, collection,
                          spot_size=math.radians(98), spot_blend=1, shadow_soft_size=.12))
    return out


# ------------------------------------------------------------------ finish
def glow(scene, strength=.35, threshold=.9, size=.45):
    """A little light around what shines. Adjustable in the Compositor"""
    g = bpy.data.node_groups.new("Soft Glow", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers, glare, out = (g.nodes.new(k) for k in ("CompositorNodeRLayers", "CompositorNodeGlare", "NodeGroupOutput"))
    layers.scene = scene
    for k, v in (("Type", "Bloom"), ("Threshold", threshold), ("Smoothness", .6), ("Strength", strength), ("Size", size)):
        if k in glare.inputs:
            glare.inputs[k].default_value = v
    g.links.new(layers.outputs[0], glare.inputs[0])
    g.links.new(glare.outputs[0], out.inputs[0])
    scene.compositing_node_group = g
    return g


def color(scene, world=(.0009, .0010, .0011)):
    scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure = "AgX", "AgX - Medium High Contrast", 0
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Dark")
    scene.world.use_nodes = True
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (*world, 1)
