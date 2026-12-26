"""
scene_utils.py — Shared Blender 4.5 LTS utility functions for Day 1: The Luxury Mechanical Watch.
"""

import json
import math
import pathlib
import bpy
import bmesh
from mathutils import Vector, Matrix

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_config():
    with open(PROJECT_ROOT / "project_config.json", "r", encoding="utf-8") as f:
        return json.load(f)


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], alpha)


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def get_preview_mat(name, hex_color, metallic=0.0, roughness=0.45, alpha=1.0, emission_strength=0.0):
    """Lightweight placeholder material for Stage 2 geometry previews (upgraded to full cel shaders in Stage 3)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        rgba = hex_to_rgba(hex_color, 1.0)
        bsdf.inputs["Base Color"].default_value = rgba
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = metallic
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = roughness
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if emission_strength > 0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = rgba
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 0.99:
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
    return mat


def assign_mat(obj, mat):
    if obj.data is None:
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


def make_mesh_object(name, bm, col, mat=None, location=(0, 0, 0), rotation=(0, 0, 0), parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    link_to_collection(obj, col)
    if mat is not None:
        assign_mat(obj, mat)
    if parent is not None:
        obj.parent = parent
    return obj


def set_smooth_with_bevel(obj, bevel_width=0.002, segments=2):
    if bevel_width > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel_width
        mod.segments = segments
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(32)
    for poly in obj.data.polygons:
        poly.use_smooth = True


def create_toothed_gear_bm(
    teeth=32,
    pitch_radius=0.045,
    thickness=0.008,
    spokes=5,
    hub_radius=0.012,
    rim_width=0.008,
    tooth_depth=0.005,
    bore_radius=0.004,
):
    """Build a genuine 3D spoked gear with individual trapezoidal teeth, recessed web, and central hub."""
    bm = bmesh.new()
    r_root = pitch_radius - tooth_depth * 0.55
    r_tip = pitch_radius + tooth_depth * 0.45
    r_inner_rim = max(hub_radius + 0.003, r_root - rim_width)
    half_t = thickness * 0.5

    # 1. Outer toothed ring (4 vertices per tooth)
    n_pts = teeth * 4
    ring_outer_top = []
    ring_outer_bot = []
    ring_inner_top = []
    ring_inner_bot = []

    step = 2.0 * math.pi / teeth
    for i in range(teeth):
        a0 = i * step
        # 4 profile angles per tooth: root_start, tip_start, tip_end, root_end
        angs = [
            (a0 + step * 0.00, r_root),
            (a0 + step * 0.18, r_tip),
            (a0 + step * 0.48, r_tip),
            (a0 + step * 0.66, r_root),
        ]
        for ang, rad in angs:
            cx, cy = math.cos(ang), math.sin(ang)
            ring_outer_top.append(bm.verts.new((cx * rad, cy * rad, half_t)))
            ring_outer_bot.append(bm.verts.new((cx * rad, cy * rad, -half_t)))
            ring_inner_top.append(bm.verts.new((cx * r_inner_rim, cy * r_inner_rim, half_t)))
            ring_inner_bot.append(bm.verts.new((cx * r_inner_rim, cy * r_inner_rim, -half_t)))

    for i in range(n_pts):
        j = (i + 1) % n_pts
        bm.faces.new((ring_outer_bot[i], ring_outer_bot[j], ring_outer_top[j], ring_outer_top[i]))
        bm.faces.new((ring_inner_top[i], ring_inner_top[j], ring_outer_top[j], ring_outer_top[i]))
        bm.faces.new((ring_outer_bot[i], ring_outer_bot[j], ring_inner_bot[j], ring_inner_bot[i]))
        bm.faces.new((ring_inner_top[i], ring_inner_bot[i], ring_inner_bot[j], ring_inner_top[j]))

    # 2. Central hub ring (hollow bore)
    hub_segs = 24
    ht_out, hb_out, ht_in, hb_in = [], [], [], []
    hub_h = half_t * 1.35
    for i in range(hub_segs):
        ang = 2.0 * math.pi * i / hub_segs
        cx, cy = math.cos(ang), math.sin(ang)
        ht_out.append(bm.verts.new((cx * hub_radius, cy * hub_radius, hub_h)))
        hb_out.append(bm.verts.new((cx * hub_radius, cy * hub_radius, -hub_h)))
        ht_in.append(bm.verts.new((cx * bore_radius, cy * bore_radius, hub_h)))
        hb_in.append(bm.verts.new((cx * bore_radius, cy * bore_radius, -hub_h)))

    for i in range(hub_segs):
        j = (i + 1) % hub_segs
        bm.faces.new((hb_out[i], hb_out[j], ht_out[j], ht_out[i]))
        bm.faces.new((ht_in[i], ht_in[j], ht_out[j], ht_out[i]))
        bm.faces.new((hb_out[i], hb_out[j], hb_in[j], hb_in[i]))
        bm.faces.new((ht_in[i], hb_in[i], hb_in[j], ht_in[j]))

    # 3. Radial spokes connecting hub to inner rim
    if spokes > 0 and r_inner_rim > hub_radius + 0.002:
        spoke_len = r_inner_rim - hub_radius + 0.004
        spoke_mid = (r_inner_rim + hub_radius) * 0.5
        spoke_w = max(0.003, min(0.007, pitch_radius * 0.13))
        spoke_h = thickness * 0.72
        for s in range(spokes):
            ang = 2.0 * math.pi * s / spokes
            mat_rot = Matrix.Rotation(ang, 4, "Z")
            mat_loc = Matrix.Translation((spoke_mid, 0.0, 0.0))
            mat_scl = Matrix.Diagonal((spoke_len, spoke_w, spoke_h, 1.0))
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_rot @ mat_loc @ mat_scl)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def create_spiral_ribbon_bm(
    turns=5.5,
    r_inner=0.012,
    r_outer=0.056,
    ribbon_width=0.0022,
    ribbon_height=0.011,
    steps_per_turn=36,
):
    """Build a 3D Archimedean spiral spring ribbon (for mainspring or hairspring)."""
    bm = bmesh.new()
    total_steps = int(turns * steps_per_turn)
    half_w = ribbon_width * 0.5
    half_h = ribbon_height * 0.5

    prev_ring = None
    for i in range(total_steps + 1):
        t = i / total_steps
        ang = t * turns * 2.0 * math.pi
        r = r_inner + (r_outer - r_inner) * t
        cx, cy = math.cos(ang), math.sin(ang)

        v0 = bm.verts.new(((r - half_w) * cx, (r - half_w) * cy, -half_h))
        v1 = bm.verts.new(((r + half_w) * cx, (r + half_w) * cy, -half_h))
        v2 = bm.verts.new(((r + half_w) * cx, (r + half_w) * cy, half_h))
        v3 = bm.verts.new(((r - half_w) * cx, (r - half_w) * cy, half_h))
        ring = (v0, v1, v2, v3)

        if prev_ring is not None:
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new((prev_ring[k], prev_ring[kn], ring[kn], ring[k]))
        else:
            bm.faces.new((v3, v2, v1, v0))
        prev_ring = ring

    if prev_ring is not None:
        bm.faces.new(prev_ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm
