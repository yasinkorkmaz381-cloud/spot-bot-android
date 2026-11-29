"""Blender (bpy) ortak yardımcıları: sahne, malzeme, ışık, kamera ve render.

Renkler uygulama temasından (ui/theme/Theme.kt) alınır; böylece 3D çıktılar arayüzle aynı paleti kullanır.
Betikler hem `python3 betik.py` (pip `bpy` modülü) hem `blender -b -P betik.py` ile çalışır.
"""
from __future__ import annotations

import math
import os

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Theme.kt paleti
TEAL = "#3DD6C3"        # koyu tema primary
TEAL_DARK = "#0F766E"   # ikon arka planı / açık tema primary
GOLD = "#F2B84B"        # tertiary
RED = "#F2616D"         # error
BG = "#0D1117"          # koyu arka plan
SURFACE = "#1C222B"
TEXT = "#E6EAF0"
MUTED = "#9BA5B4"
WHITE = "#FFFFFF"


def srgb(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    """#RRGGBB → Blender'ın beklediği doğrusal RGBA."""
    h = hex_color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], alpha)


def reset(width: int, height: int, samples: int = 64, transparent: bool = True) -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    world = bpy.data.worlds.new("Dunya")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = srgb("#30363D")
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    scene.world = world
    return scene


def material(name: str, hex_color: str, metallic: float = 0.0, roughness: float = 0.35,
             emission: float = 0.0, coat: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = srgb(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission:
        bsdf.inputs["Emission Color"].default_value = srgb(hex_color)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def assign(obj: bpy.types.Object, mat: bpy.types.Material) -> bpy.types.Object:
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def smooth(obj: bpy.types.Object) -> None:
    for p in obj.data.polygons:
        p.use_smooth = True


def bevel(obj: bpy.types.Object, width: float, segments: int = 4) -> None:
    mod = obj.modifiers.new("Pah", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"


def box(name: str, loc, size, mat, bevel_w: float = 0.0) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel_w:
        bevel(obj, bevel_w)
    return assign(obj, mat)


def tube(name: str, points, radius: float, mat) -> bpy.types.Object:
    """Noktalardan geçen yuvarlak kesitli boru (grafik çizgisi)."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 6
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, xyz in zip(spline.points, points):
        p.co = (*xyz, 1.0)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)
    return obj


def sphere(name: str, loc, radius: float, mat) -> bpy.types.Object:
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, radius=radius, segments=32, ring_count=16)
    obj = bpy.context.active_object
    obj.name = name
    smooth(obj)
    return assign(obj, mat)


def arrow_head(name: str, tip, direction, size: float, mat) -> bpy.types.Object:
    """Yön vektörüne bakan koni (ok ucu); tabanı `tip - direction*size` konumunda."""
    d = Vector(direction).normalized()
    center = Vector(tip) - d * (size / 2)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=size * 0.62, depth=size, location=center)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    smooth(obj)
    return assign(obj, mat)


def area_light(name: str, loc, target, energy: float, size: float, color: str = WHITE) -> bpy.types.Object:
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.size = size
    data.color = srgb(color)[:3]
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    look_at(obj, target)
    return obj


def studio_lights(target=(0, 0, 0), scale: float = 1.0) -> None:
    s = scale
    area_light("Ana", (4 * s, -5 * s, 6 * s), target, 900 * s * s, 4 * s)
    area_light("Dolgu", (-6 * s, -3 * s, 3 * s), target, 300 * s * s, 5 * s, "#CFE9FF")
    area_light("Kenar", (0, 6 * s, 4 * s), target, 600 * s * s, 3 * s, TEAL)


def look_at(obj: bpy.types.Object, target) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("-Z", "Y")


def camera(loc, target, lens: float = 50.0, ortho_scale: float | None = None) -> bpy.types.Object:
    data = bpy.data.cameras.new("Kamera")
    if ortho_scale is not None:
        data.type = "ORTHO"
        data.ortho_scale = ortho_scale
    else:
        data.lens = lens
    obj = bpy.data.objects.new("Kamera", data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    look_at(obj, target)
    bpy.context.scene.camera = obj
    return obj


def text(name: str, body: str, loc, size: float, mat, align: str = "CENTER",
         rot=(math.radians(90), 0, 0), extrude: float = 0.0) -> bpy.types.Object:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.extrude = extrude
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    curve.materials.append(mat)
    return obj


def render(path: str) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[blender] yazıldı: {os.path.relpath(path, REPO)}")
    return path


def resize_png(src: str, dst: str, size: int) -> str:
    """Render edilmiş kare PNG'yi Blender'ın kendi görüntü API'siyle küçültür (ek bağımlılık yok)."""
    img = bpy.data.images.load(src, check_existing=False)
    img.scale(size, size)
    img.filepath_raw = dst
    img.file_format = "PNG"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    img.save()
    bpy.data.images.remove(img)
    print(f"[blender] yazıldı: {os.path.relpath(dst, REPO)} ({size}px)")
    return dst
