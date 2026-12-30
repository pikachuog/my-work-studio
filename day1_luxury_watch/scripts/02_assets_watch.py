"""
02_assets_watch.py — Precision Royal Oak Openworked Watch matching ref_watch_turnaround.png & ref_master_scene.png.
Key geometric features:
  - Exact 3-tier stepped SIDE profile (beveled midnight-blue octagonal bezel + crisp architectural
    champagne-gold tonneau mid-case with angled lug tips & side pin details + stepped trapezoidal gold caseback)
  - Structured, faceted Royal Oak metal link bracelet sloping cleanly at ~45 deg from the lugs
    (hugging the cushion tightly with zero ballooning + closed bottom deployant clasp)
  - Positioned proud on the plump navy velvet cushion so 3-4 articulated blue/gold bracelet links
    cascade visibly down the front of the cushion inside the open gift box (matching ref_master_scene.png)
  - Curved horological midnight-blue skeleton bridges + gold balance bridge + rubies + full animated movement
"""

import json
import math
import pathlib
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import scene_utils as su


def _append_bm(dst_bm, src_bm, offset=(0.0, 0.0, 0.0)):
    off = Vector(offset)
    src_bm.verts.ensure_lookup_table()
    vmap = [dst_bm.verts.new(v.co + off) for v in src_bm.verts]
    for f in src_bm.faces:
        try:
            dst_bm.faces.new([vmap[v.index] for v in f.verts])
        except ValueError:
            pass
    src_bm.free()


def _create_chamfered_octagonal_ring_bm(
    r_outer, r_inner, z_bot, z_top, chamfer_xy=0.018, chamfer_z=0.014, outer_sides=8, inner_sides=64, rot_offset=math.pi / 8.0, invert_chamfer=False
):
    """Build a crisp Royal Oak octagonal bezel (chamfer on top) or stepped exhibition caseback (chamfer on bottom)."""
    bm = bmesh.new()
    n = inner_sides
    sector = 2.0 * math.pi / outer_sides
    apothem_full = r_outer * math.cos(math.pi / outer_sides)
    apothem_cham = (r_outer - chamfer_xy) * math.cos(math.pi / outer_sides)

    rings = [[] for _ in range(5)]
    for i in range(n):
        ang = 2.0 * math.pi * i / n + rot_offset
        local_a = ((ang - rot_offset) % sector) - sector * 0.5
        inv_cos = 1.0 / max(0.25, math.cos(local_a))
        r_full = apothem_full * inv_cos
        r_cham = apothem_cham * inv_cos
        cx, cy = math.cos(ang), math.sin(ang)

        if not invert_chamfer:
            # Top bezel: vertical skirt at bottom, broad 45-deg bevel sloping up to flat top face
            rings[0].append(bm.verts.new((cx * r_full, cy * r_full, z_bot)))
            rings[1].append(bm.verts.new((cx * r_full, cy * r_full, z_top - chamfer_z)))
            rings[2].append(bm.verts.new((cx * r_cham, cy * r_cham, z_top)))
            rings[3].append(bm.verts.new((cx * r_inner, cy * r_inner, z_top)))
            rings[4].append(bm.verts.new((cx * r_inner, cy * r_inner, z_bot)))
        else:
            # Stepped bottom caseback: full width at top (against mid-case), chamfered inward toward bottom face
            rings[0].append(bm.verts.new((cx * r_cham, cy * r_cham, z_bot)))
            rings[1].append(bm.verts.new((cx * r_full, cy * r_full, z_bot + chamfer_z)))
            rings[2].append(bm.verts.new((cx * r_full, cy * r_full, z_top)))
            rings[3].append(bm.verts.new((cx * r_inner, cy * r_inner, z_top)))
            rings[4].append(bm.verts.new((cx * r_inner, cy * r_inner, z_bot)))

    for i in range(n):
        j = (i + 1) % n
        for r in range(5):
            rn = (r + 1) % 5
            bm.faces.new((rings[r][i], rings[r][j], rings[rn][j], rings[rn][i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _tonneau_outer_xy(ang):
    """Exact Royal Oak tonneau boundary hugging tight to the octagonal bezel with angular lug shoulders."""
    cx, cy = math.cos(ang), math.sin(ang)
    ax, ay = abs(cx), abs(cy)
    lo, hi = 0.10, 0.35
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        px, py = mid * ax, mid * ay
        if py > 0.264:
            inside = False
        else:
            if py <= 0.130:
                max_x = 0.206 - 0.012 * (py / 0.130) ** 2
            else:
                u = (py - 0.130) / (0.264 - 0.130)
                max_x = 0.194 * (1.0 - u) + 0.114 * u
            inside = (px <= max_x)
        if inside:
            lo = mid
        else:
            hi = mid
    return (lo * cx, lo * cy)


def _create_architectural_tonneau_case_bm(r_inner=0.148, z_bot=-0.024, z_top=0.024):
    """
    Crisp faceted Royal Oak champagne-gold mid-case matching ref_watch_turnaround.png SIDE view:
    - Flat brushed vertical side flank with crisp upper/lower bevel creases
    - Angled, downward-sloping pointed lug tips with clean architectural facets
    """
    bm = bmesh.new()
    n = 64
    rings = [[] for _ in range(6)]
    for i in range(n):
        ang = 2.0 * math.pi * i / n
        ox, oy = _tonneau_outer_xy(ang)
        ix, iy = math.cos(ang) * r_inner, math.sin(ang) * r_inner

        # Crisp angled Royal Oak lug slope past |y| > 0.175 (matches SIDE view!)
        lug_t = max(0.0, (abs(oy) - 0.172) / (0.264 - 0.172))
        droop_z = -0.026 * (lug_t ** 1.35)
        # Lug tip tapers cleanly to a crisp beveled nose
        zt = z_top + droop_z - 0.008 * lug_t
        zb = z_bot + droop_z + 0.004 * lug_t
        cham_z = 0.0065
        cham_xy = 0.968

        rings[0].append(bm.verts.new((ox * cham_xy, oy * cham_xy, zb)))
        rings[1].append(bm.verts.new((ox, oy, zb + cham_z)))
        rings[2].append(bm.verts.new((ox, oy, zt - cham_z)))
        rings[3].append(bm.verts.new((ox * cham_xy, oy * cham_xy, zt)))
        rings[4].append(bm.verts.new((ix, iy, z_top)))
        rings[5].append(bm.verts.new((ix, iy, z_bot)))

    for i in range(n):
        j = (i + 1) % n
        for r in range(6):
            rn = (r + 1) % 6
            bm.faces.new((rings[r][i], rings[r][j], rings[rn][j], rings[rn][i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_bezel_screws_bm(radius=0.168, z_pos=0.050, count=8, screw_r=0.0105, screw_h=0.0025):
    """8 flush-mounted hexagonal champagne-gold screws."""
    bm = bmesh.new()
    for i in range(count):
        ang = math.pi / 8.0 + i * (2.0 * math.pi / count)
        sx, sy = math.cos(ang) * radius, math.sin(ang) * radius
        m = Matrix.Translation((sx, sy, z_pos)) @ Matrix.Rotation(ang, 4, "Z")
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=6,
            radius1=screw_r, radius2=screw_r * 0.95, depth=screw_h, matrix=m,
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_sapphire_octagonal_bm(r_outer=0.150, z_bot=0.047, z_top=0.053):
    """Slightly proud flat beveled octagonal sapphire crystal (clearly visible in SIDE view)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=8,
        radius1=r_outer, radius2=r_outer * 0.96, depth=(z_top - z_bot),
        matrix=Matrix.Translation((0.0, 0.0, (z_bot + z_top) * 0.5)) @ Matrix.Rotation(math.pi / 8.0, 4, "Z"),
    )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_curved_arc_bm(cx, cy, radius, width, thickness, ang_start_deg, ang_end_deg, z_center=0.0, segs=20):
    bm = bmesh.new()
    r_in = max(0.004, radius - width * 0.5)
    r_out = radius + width * 0.5
    ht = thickness * 0.5
    a0, a1 = math.radians(ang_start_deg), math.radians(ang_end_deg)

    ot, ob, it, ib = [], [], [], []
    for i in range(segs + 1):
        ang = a0 + (a1 - a0) * (i / segs)
        ca, sa = math.cos(ang), math.sin(ang)
        ot.append(bm.verts.new((cx + ca * r_out, cy + sa * r_out, z_center + ht)))
        ob.append(bm.verts.new((cx + ca * r_out, cy + sa * r_out, z_center - ht)))
        it.append(bm.verts.new((cx + ca * r_in, cy + sa * r_in, z_center + ht)))
        ib.append(bm.verts.new((cx + ca * r_in, cy + sa * r_in, z_center - ht)))

    for i in range(segs):
        bm.faces.new((ob[i], ob[i + 1], ot[i + 1], ot[i]))
        bm.faces.new((it[i], it[i + 1], ot[i + 1], ot[i]))
        bm.faces.new((ob[i], ob[i + 1], ib[i + 1], ib[i]))
        bm.faces.new((it[i], ib[i], ib[i + 1], it[i + 1]))
    bm.faces.new((ob[0], ot[0], it[0], ib[0]))
    bm.faces.new((ot[-1], ob[-1], ib[-1], it[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_skeleton_bridges_bm():
    bm = bmesh.new()
    _append_bm(bm, _create_chamfered_octagonal_ring_bm(0.144, 0.128, -0.005, 0.005, 0.002, 0.002, outer_sides=48, inner_sides=48, rot_offset=0.0))
    arcs = [
        ( 0.000,  0.000, 0.088, 0.015, 0.007,  -15,  145, 0.002),
        ( 0.045,  0.045, 0.068, 0.014, 0.007,  125,  295, 0.001),
        (-0.042,  0.052, 0.056, 0.013, 0.007,  -55,  110, 0.002),
        ( 0.032, -0.048, 0.062, 0.014, 0.007,   10,  175, 0.001),
        ( 0.000,  0.000, 0.048, 0.012, 0.007, -110,   40, 0.003),
        (-0.020,  0.082, 0.058, 0.012, 0.006,  200,  340, 0.000),
    ]
    for cx, cy, rad, w, th, a0, a1, zc in arcs:
        _append_bm(bm, _create_curved_arc_bm(cx, cy, rad, w, th, a0, a1, z_center=zc, segs=22))
    for bx, by, br in [
        ( 0.000,  0.000, 0.020), (-0.052,  0.064, 0.016), ( 0.056,  0.046, 0.016),
        ( 0.046, -0.054, 0.016), (-0.018,  0.038, 0.014), ( 0.024,  0.082, 0.013),
    ]:
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=24,
            radius1=br, radius2=br * 0.90, depth=0.009,
            matrix=Matrix.Translation((bx, by, 0.002)),
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_gold_balance_bridge_bm(bal_pos=(-0.060, -0.046, 0.010)):
    bm = bmesh.new()
    bx, by, bz = bal_pos
    _append_bm(bm, _create_curved_arc_bm(bx, by, 0.058, 0.011, 0.006, 130, 290, z_center=bz, segs=20))
    _append_bm(bm, _create_curved_arc_bm(bx + 0.032, by - 0.022, 0.042, 0.010, 0.006, 115, 225, z_center=bz + 0.002, segs=16))
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=20,
        radius1=0.013, radius2=0.011, depth=0.007,
        matrix=Matrix.Translation((bx, by, bz + 0.002)),
    )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_hand_bm(length, width, tail_len, thickness=0.0028, hub_r=0.0095):
    bm = bmesh.new()
    hw = width * 0.5
    ht = thickness * 0.5
    shoulder_y = length - width * 0.9
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=hub_r, radius2=hub_r * 0.92, depth=thickness * 1.4)
    v_top = [
        bm.verts.new((-hw * 0.78, -tail_len, ht)), bm.verts.new(( hw * 0.78, -tail_len, ht)),
        bm.verts.new(( hw, shoulder_y, ht)), bm.verts.new(( 0.0, length, ht)), bm.verts.new((-hw, shoulder_y, ht)),
    ]
    v_bot = [
        bm.verts.new((-hw * 0.78, -tail_len, -ht)), bm.verts.new(( hw * 0.78, -tail_len, -ht)),
        bm.verts.new(( hw, shoulder_y, -ht)), bm.verts.new(( 0.0, length, -ht)), bm.verts.new((-hw, shoulder_y, -ht)),
    ]
    bm.faces.new(v_top)
    bm.faces.new(list(reversed(v_bot)))
    for i in range(5):
        j = (i + 1) % 5
        bm.faces.new((v_bot[i], v_bot[j], v_top[j], v_top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_escapement_wheel_bm(teeth=15, r_outer=0.034, thickness=0.0045):
    bm = bmesh.new()
    inner_r, hub_r, half_t = r_outer * 0.62, r_outer * 0.24, thickness * 0.5
    _append_bm(bm, _create_chamfered_octagonal_ring_bm(inner_r + 0.0045, inner_r, -half_t, half_t, 0.0005, 0.0005, outer_sides=36, inner_sides=36, rot_offset=0.0))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=18, radius1=hub_r, radius2=hub_r, depth=thickness * 1.35)
    for s in range(3):
        ang = s * 2.0 * math.pi / 3.0
        m = Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation(((inner_r + hub_r) * 0.5, 0, 0)) @ Matrix.Diagonal((inner_r - hub_r + 0.004, 0.0036, thickness * 0.85, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    for i in range(teeth):
        ang = i * 2.0 * math.pi / teeth
        tooth_len = r_outer - inner_r
        m = Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((inner_r + tooth_len * 0.5, 0.0018, 0.0)) @ Matrix.Rotation(math.radians(24), 4, "Z") @ Matrix.Diagonal((tooth_len, 0.0028, thickness * 0.9, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_pallet_fork_bm():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.005, radius2=0.005, depth=0.0065)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.015, 0.0, 0.0)) @ Matrix.Diagonal((0.024, 0.004, 0.004, 1.0)))
    for sign in (-1.0, 1.0):
        m_arm = Matrix.Translation((-0.007, sign * 0.013, 0.0)) @ Matrix.Rotation(sign * math.radians(-38), 4, "Z") @ Matrix.Diagonal((0.022, 0.0038, 0.004, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m_arm)
        m_tip = Matrix.Translation((-0.017, sign * 0.021, 0.0)) @ Matrix.Diagonal((0.008, 0.004, 0.005, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m_tip)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_balance_wheel_bm(r_outer=0.048, thickness=0.0055):
    bm = bmesh.new()
    r_inner, half_t = r_outer - 0.0075, thickness * 0.5
    _append_bm(bm, _create_chamfered_octagonal_ring_bm(r_outer, r_inner, -half_t, half_t, 0.001, 0.001, outer_sides=48, inner_sides=48, rot_offset=0.0))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.010, radius2=0.010, depth=thickness * 1.45)
    for s in range(4):
        ang = s * math.pi * 0.5
        m = Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation(((r_inner + 0.009) * 0.5, 0, 0)) @ Matrix.Diagonal((r_inner - 0.008, 0.0048, thickness * 0.72, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    for w in range(8):
        ang = w * math.pi * 0.25 + math.pi * 0.125
        wx, wy = math.cos(ang) * (r_outer + 0.0012), math.sin(ang) * (r_outer + 0.0012)
        m = Matrix.Translation((wx, wy, 0.0)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Diagonal((0.004, 0.004, thickness * 0.85, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _create_automatic_rotor_bm(r_outer=0.130, thickness=0.0085):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=0.028, radius2=0.028, depth=thickness * 1.15)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.013, radius2=0.013, depth=thickness * 1.35)
    segs, r_arc_in, half_t = 32, r_outer - 0.024, thickness * 0.5
    ot, ob, it, ib = [], [], [], []
    for i in range(segs + 1):
        ang = -math.pi + (math.pi * i / segs)
        cx, cy = math.cos(ang), math.sin(ang)
        ot.append(bm.verts.new((cx * r_outer, cy * r_outer, half_t)))
        ob.append(bm.verts.new((cx * r_outer, cy * r_outer, -half_t)))
        it.append(bm.verts.new((cx * r_arc_in, cy * r_arc_in, half_t * 0.82)))
        ib.append(bm.verts.new((cx * r_arc_in, cy * r_arc_in, -half_t * 0.82)))
    for i in range(segs):
        bm.faces.new((ob[i], ob[i + 1], ot[i + 1], ot[i]))
        bm.faces.new((it[i], it[i + 1], ot[i + 1], ot[i]))
        bm.faces.new((ob[i], ob[i + 1], ib[i + 1], ib[i]))
        bm.faces.new((it[i], ib[i], ib[i + 1], it[i + 1]))
    bm.faces.new((ob[0], ot[0], it[0], ib[0]))
    bm.faces.new((ot[-1], ob[-1], ib[-1], it[-1]))
    for ang_deg in (-172, -124, -56, -8):
        ang = math.radians(ang_deg)
        mid_r, strut_len = (0.025 + r_arc_in) * 0.5, r_arc_in - 0.022
        m = Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((mid_r, 0, 0)) @ Matrix.Diagonal((strut_len, 0.013, thickness * 0.72, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _bracelet_curve_point(side_sign, t):
    """
    Structured Royal Oak bracelet curve matching ref_watch_turnaround.png SIDE view & ref_master_scene.png!
    - Emerges directly from the angled lug tip (Y = side_sign * 0.256, Z = -0.032) sloping cleanly
      downward at ~45 degrees (NO wide ballooning!).
    - Wraps tightly around the plump velvet cushion (max Y ≈ ±0.282, bottom clasp Z = -0.320).
    """
    p0 = Vector((0.0, side_sign * 0.256, -0.032))
    p1 = Vector((0.0, side_sign * 0.305, -0.105))
    p2 = Vector((0.0, side_sign * 0.220, -0.318))
    p3 = Vector((0.0, 0.0,               -0.320))
    u = 1.0 - t
    pos = (u**3) * p0 + 3 * (u**2) * t * p1 + 3 * u * (t**2) * p2 + (t**3) * p3
    tan = 3 * (u**2) * (p1 - p0) + 6 * u * t * (p2 - p1) + 3 * (t**2) * (p3 - p2)
    return pos, tan


def _create_faceted_link_bm(width, length, thickness):
    """Beveled trapezoidal Royal Oak bracelet link (sleek outer chamfer, crisp edges)."""
    bm = bmesh.new()
    hw, hl, ht = width * 0.5, length * 0.5, thickness * 0.5
    cham = 0.0035
    # Bottom face (inner wrist side) slightly narrower, top face (outer side) crisp chamfered
    vb = [
        bm.verts.new((-hw, -hl, -ht)),
        bm.verts.new(( hw, -hl, -ht)),
        bm.verts.new(( hw,  hl, -ht)),
        bm.verts.new((-hw,  hl, -ht)),
    ]
    vm = [
        bm.verts.new((-hw, -hl,  ht - cham)),
        bm.verts.new(( hw, -hl,  ht - cham)),
        bm.verts.new(( hw,  hl,  ht - cham)),
        bm.verts.new((-hw,  hl,  ht - cham)),
    ]
    vt = [
        bm.verts.new((-hw + cham, -hl + cham, ht)),
        bm.verts.new(( hw - cham, -hl + cham, ht)),
        bm.verts.new(( hw - cham,  hl - cham, ht)),
        bm.verts.new((-hw + cham,  hl - cham, ht)),
    ]
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vb[i], vb[j], vm[j], vm[i]))
        bm.faces.new((vm[i], vm[j], vt[j], vt[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build_watch(watch_location=(0.0, -0.03, 0.40), watch_rotation_deg=(31.0, 0.0, 0.0)):
    """Build the precision Royal Oak watch sitting proud on the velvet cushion."""
    cfg = su.load_config()
    pal = cfg["palette_hex"]

    col_case = su.get_or_create_collection("Watch_Case")
    col_mov = su.get_or_create_collection("Watch_Movement")
    col_brac = su.get_or_create_collection("Watch_Bracelet")

    m_gold = su.get_preview_mat("Mat_Watch_Gold", pal["champagne_gold_bright"], metallic=0.72, roughness=0.25)
    m_gold_dark = su.get_preview_mat("Mat_Watch_Gold_Mid", pal["champagne_gold_mid"], metallic=0.68, roughness=0.32)
    m_blue_bezel = su.get_preview_mat("Mat_Watch_Bezel_Blue", pal["midnight_blue_bezel"], metallic=0.35, roughness=0.36)
    m_blue_brac = su.get_preview_mat("Mat_Watch_Bracelet_Blue", pal["midnight_blue_bracelet"], metallic=0.35, roughness=0.36)
    m_blue_bridge = su.get_preview_mat("Mat_Watch_Bridge_Blue", pal["midnight_blue_bridge"], metallic=0.30, roughness=0.38)
    m_silver = su.get_preview_mat("Mat_Watch_Steel_Silver", pal["steel_silver"], metallic=0.78, roughness=0.22)
    m_ruby = su.get_preview_mat("Mat_Watch_Ruby", pal["ruby_jewel"], metallic=0.1, roughness=0.14)
    m_sapphire = su.get_preview_mat("Mat_Watch_Sapphire", pal["sapphire_tint"], metallic=0.0, roughness=0.03, alpha=0.09)

    watch_root = bpy.data.objects.new("Watch_Root", None)
    watch_root.empty_display_type = "PLAIN_AXES"
    watch_root.empty_display_size = 0.15
    watch_root.location = watch_location
    watch_root.rotation_euler = tuple(math.radians(a) for a in watch_rotation_deg)
    su.link_to_collection(watch_root, col_case)

    created_parts = []

    # ------------------------------------------------------------------
    # 1. 3-TIER STEPPED ROYAL OAK CASE (Matches ref_watch_turnaround.png SIDE!)
    # ------------------------------------------------------------------
    case_main = su.make_mesh_object("Watch_Case_Main", _create_architectural_tonneau_case_bm(), col_case, m_gold, parent=watch_root)
    su.set_smooth_with_bevel(case_main, 0.0018, 2)
    created_parts.append(("Watch_Case_Main", "case"))

    # Distinct 45-deg beveled midnight-blue octagonal bezel (Z = +0.023 to +0.050)
    bezel = su.make_mesh_object(
        "Watch_Bezel_Octagonal",
        _create_chamfered_octagonal_ring_bm(0.197, 0.144, 0.023, 0.050, chamfer_xy=0.019, chamfer_z=0.015, outer_sides=8, inner_sides=64),
        col_case, m_blue_bezel, parent=watch_root,
    )
    su.set_smooth_with_bevel(bezel, 0.0015, 2)
    created_parts.append(("Watch_Bezel_Octagonal", "bezel"))

    bezel_screws = su.make_mesh_object(
        "Watch_Bezel_Screws",
        _create_bezel_screws_bm(radius=0.165, z_pos=0.050, count=8, screw_r=0.010, screw_h=0.0025),
        col_case, m_gold, parent=watch_root,
    )
    created_parts.append(("Watch_Bezel_Screws", "bezel"))

    crystal = su.make_mesh_object(
        "Watch_Sapphire_Crystal",
        _create_sapphire_octagonal_bm(r_outer=0.149, z_bot=0.047, z_top=0.053),
        col_case, m_sapphire, parent=watch_root,
    )
    created_parts.append(("Watch_Sapphire_Crystal", "crystal"))

    # Crisp hexagonal crown at 3 o'clock (+X) with raised end-cap
    bm_crown = bmesh.new()
    bmesh.ops.create_cone(
        bm_crown, cap_ends=True, cap_tris=False, segments=6,
        radius1=0.031, radius2=0.030, depth=0.028,
        matrix=Matrix.Translation((0.224, 0.0, 0.0)) @ Matrix.Rotation(math.pi * 0.5, 4, "Y"),
    )
    bmesh.ops.create_cone(
        bm_crown, cap_ends=True, cap_tris=False, segments=18,
        radius1=0.016, radius2=0.016, depth=0.016,
        matrix=Matrix.Translation((0.208, 0.0, 0.0)) @ Matrix.Rotation(math.pi * 0.5, 4, "Y"),
    )
    crown = su.make_mesh_object("Watch_Crown", bm_crown, col_case, m_gold, parent=watch_root)
    su.set_smooth_with_bevel(crown, 0.0015, 2)
    created_parts.append(("Watch_Crown", "case"))

    # Clearly stepped trapezoidal exhibition caseback (Z = -0.046 to -0.023, inverted chamfer!)
    caseback_ring = su.make_mesh_object(
        "Watch_Caseback_Ring",
        _create_chamfered_octagonal_ring_bm(0.190, 0.136, -0.046, -0.023, chamfer_xy=0.018, chamfer_z=0.014, outer_sides=8, inner_sides=64, invert_chamfer=True),
        col_case, m_gold, parent=watch_root,
    )
    su.set_smooth_with_bevel(caseback_ring, 0.0015, 2)
    created_parts.append(("Watch_Caseback_Ring", "caseback"))

    caseback_screws = su.make_mesh_object(
        "Watch_Caseback_Screws",
        _create_bezel_screws_bm(radius=0.160, z_pos=-0.046, count=8, screw_r=0.009, screw_h=0.002),
        col_case, m_gold_dark, parent=watch_root,
    )
    created_parts.append(("Watch_Caseback_Screws", "caseback"))

    caseback_glass = su.make_mesh_object(
        "Watch_Caseback_Crystal",
        _create_sapphire_octagonal_bm(r_outer=0.138, z_bot=-0.045, z_top=-0.040),
        col_case, m_sapphire, parent=watch_root,
    )
    created_parts.append(("Watch_Caseback_Crystal", "caseback"))

    # Chapter ring + 12 applied gold hour markers
    bm_chap = _create_chamfered_octagonal_ring_bm(0.145, 0.129, 0.020, 0.030, 0.002, 0.002, outer_sides=64, inner_sides=64, rot_offset=0.0)
    su.make_mesh_object("Watch_Chapter_Ring", bm_chap, col_case, m_blue_bezel, parent=watch_root)
    created_parts.append(("Watch_Chapter_Ring", "bezel"))

    bm_markers = bmesh.new()
    for h in range(12):
        ang = math.pi * 0.5 - h * (2.0 * math.pi / 12.0)
        if h == 0:
            for off in (-0.0065, 0.0065):
                m = Matrix.Translation((off, 0.134, 0.031)) @ Matrix.Diagonal((0.0048, 0.019, 0.0035, 1.0))
                bmesh.ops.create_cube(bm_markers, size=1.0, matrix=m)
        else:
            mx, my = math.cos(ang) * 0.134, math.sin(ang) * 0.134
            m = Matrix.Translation((mx, my, 0.031)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Diagonal((0.016, 0.0052, 0.0035, 1.0))
            bmesh.ops.create_cube(bm_markers, size=1.0, matrix=m)
    su.make_mesh_object("Watch_Hour_Markers", bm_markers, col_case, m_gold, parent=watch_root)
    created_parts.append(("Watch_Hour_Markers", "bezel"))

    # ------------------------------------------------------------------
    # 2. STRUCTURED FACETED METAL LINK BRACELET (Matches SIDE & ref_master_scene.png)
    # ------------------------------------------------------------------
    n_links_side = 10
    for side, side_sign in [("Top", 1.0), ("Bot", -1.0)]:
        for idx in range(n_links_side):
            t = (idx + 0.35) / n_links_side
            pos, tan = _bracelet_curve_point(side_sign, t)
            pitch_x = math.atan2(tan.z, tan.y)

            # Royal Oak taper from 0.222m at lug down to 0.152m at clasp
            link_w = 0.222 - 0.070 * t
            link_len = 0.044
            link_thick = 0.0185

            bm_link = _create_faceted_link_bm(link_w, link_len, link_thick)
            link_name = f"Watch_Bracelet_Link_{side}_{idx+1:02d}"
            link_obj = su.make_mesh_object(
                link_name, bm_link, col_brac, m_blue_brac,
                location=pos, rotation=(pitch_x, 0.0, 0.0), parent=watch_root,
            )
            created_parts.append((link_name, "bracelet"))

            if idx < n_links_side - 1:
                t_mid = (idx + 0.85) / n_links_side
                spos, stan = _bracelet_curve_point(side_sign, t_mid)
                spitch = math.atan2(stan.z, stan.y)
                stud_offset = link_w * 0.24

                bm_studs = bmesh.new()
                for sx in (-stud_offset, stud_offset):
                    bmesh.ops.create_cube(
                        bm_studs, size=1.0,
                        matrix=Matrix.Translation((sx, 0.0, 0.0)) @ Matrix.Diagonal((0.030, 0.028, link_thick * 1.06, 1.0)),
                    )
                stud_name = f"Watch_Bracelet_Studs_{side}_{idx+1:02d}"
                stud_obj = su.make_mesh_object(
                    stud_name, bm_studs, col_brac, m_gold,
                    location=spos, rotation=(spitch, 0.0, 0.0), parent=watch_root,
                )
                su.set_smooth_with_bevel(stud_obj, 0.0014, 2)
                created_parts.append((stud_name, "bracelet"))

        # Flush twin gold lug-junction studs
        lpos, ltan = _bracelet_curve_point(side_sign, 0.02)
        lpitch = math.atan2(ltan.z, ltan.y)
        bm_ls = bmesh.new()
        for sx in (-0.052, 0.052):
            bmesh.ops.create_cube(bm_ls, size=1.0, matrix=Matrix.Translation((sx, 0.0, 0.0)) @ Matrix.Diagonal((0.032, 0.030, 0.020, 1.0)))
        ls_name = f"Watch_Bracelet_LugStuds_{side}"
        ls_obj = su.make_mesh_object(ls_name, bm_ls, col_brac, m_gold, location=lpos, rotation=(lpitch, 0.0, 0.0), parent=watch_root)
        su.set_smooth_with_bevel(ls_obj, 0.0014, 2)
        created_parts.append((ls_name, "bracelet"))

    # Bottom deployant clasp closing the bracelet loop cleanly at (0, 0, -0.320)
    bm_clasp = _create_faceted_link_bm(0.152, 0.068, 0.017)
    su.make_mesh_object("Watch_Bracelet_Clasp", bm_clasp, col_brac, m_blue_brac, location=(0.0, 0.0, -0.320), rotation=(math.pi, 0.0, 0.0), parent=watch_root)
    created_parts.append(("Watch_Bracelet_Clasp", "bracelet"))

    # ------------------------------------------------------------------
    # 3. INTERNAL MECHANICAL MOVEMENT
    # ------------------------------------------------------------------
    su.make_mesh_object(
        "Watch_Hand_Hour",
        _create_hand_bm(length=0.076, width=0.0125, tail_len=0.014, thickness=0.0028, hub_r=0.011),
        col_mov, m_gold, location=(0.0, 0.0, 0.031), rotation=(0.0, 0.0, math.radians(58)), parent=watch_root,
    )
    created_parts.append(("Watch_Hand_Hour", "hands"))

    su.make_mesh_object(
        "Watch_Hand_Minute",
        _create_hand_bm(length=0.112, width=0.010, tail_len=0.018, thickness=0.0025, hub_r=0.009),
        col_mov, m_gold, location=(0.0, 0.0, 0.035), rotation=(0.0, 0.0, math.radians(-58)), parent=watch_root,
    )
    created_parts.append(("Watch_Hand_Minute", "hands"))

    su.make_mesh_object(
        "Watch_Hand_Second",
        _create_hand_bm(length=0.120, width=0.0038, tail_len=0.028, thickness=0.002, hub_r=0.007),
        col_mov, m_gold, location=(0.0, 0.0, 0.039), rotation=(0.0, 0.0, math.radians(150)), parent=watch_root,
    )
    created_parts.append(("Watch_Hand_Second", "hands"))

    bridges = su.make_mesh_object(
        "Watch_Skeleton_Bridges", _create_skeleton_bridges_bm(),
        col_mov, m_blue_bridge, location=(0.0, 0.0, 0.016), parent=watch_root,
    )
    su.set_smooth_with_bevel(bridges, 0.001, 1)
    created_parts.append(("Watch_Skeleton_Bridges", "bridges"))

    bal_bridge = su.make_mesh_object(
        "Watch_Balance_Bridge_Gold", _create_gold_balance_bridge_bm(bal_pos=(-0.060, -0.046, 0.014)),
        col_mov, m_gold, location=(0.0, 0.0, 0.0), parent=watch_root,
    )
    su.set_smooth_with_bevel(bal_bridge, 0.0008, 1)
    created_parts.append(("Watch_Balance_Bridge_Gold", "bridges"))

    bm_rubies = bmesh.new()
    for rx, ry, rz, rr in [
        ( 0.000,  0.000, 0.021, 0.0085), (-0.052,  0.064, 0.021, 0.0075), ( 0.056,  0.046, 0.021, 0.0075),
        ( 0.046, -0.054, 0.021, 0.0075), (-0.060, -0.046, 0.021, 0.0080), (-0.018,  0.038, 0.021, 0.0060),
        ( 0.024,  0.082, 0.021, 0.0060),
    ]:
        bmesh.ops.create_cone(bm_rubies, cap_ends=True, cap_tris=False, segments=20, radius1=rr, radius2=rr * 0.85, depth=0.0045, matrix=Matrix.Translation((rx, ry, rz)))
    su.make_mesh_object("Watch_Ruby_Jewels", bm_rubies, col_mov, m_ruby, parent=watch_root)
    created_parts.append(("Watch_Ruby_Jewels", "bridges"))

    for gname, teeth, pr, gx, gy, gz, gmat, spk in [
        ("Watch_Gear_Center",       44, 0.044,  0.000,  0.000,  0.006, m_gold,      5),
        ("Watch_Gear_Third",        34, 0.035, -0.060,  0.052,  0.005, m_gold,      5),
        ("Watch_Gear_Fourth",       30, 0.031,  0.056,  0.050,  0.005, m_silver,    5),
        ("Watch_Gear_Intermediate", 36, 0.037,  0.052, -0.062,  0.004, m_gold_dark, 5),
        ("Watch_Gear_Winding_A",    28, 0.029, -0.012, -0.074,  0.004, m_silver,    4),
        ("Watch_Gear_Winding_B",    26, 0.027,  0.086, -0.008,  0.003, m_silver,    4),
    ]:
        bm_g = su.create_toothed_gear_bm(teeth=teeth, pitch_radius=pr, thickness=0.005, spokes=spk, hub_radius=pr * 0.25, rim_width=pr * 0.17, tooth_depth=0.005)
        su.make_mesh_object(gname, bm_g, col_mov, gmat, location=(gx, gy, gz), parent=watch_root)
        created_parts.append((gname, "gear_train"))

    barrel_pos = (0.040, 0.050, -0.006)
    bm_barrel = su.create_toothed_gear_bm(teeth=60, pitch_radius=0.058, thickness=0.010, spokes=3, hub_radius=0.013, rim_width=0.008, tooth_depth=0.004)
    su.make_mesh_object("Watch_Mainspring_Barrel", bm_barrel, col_mov, m_gold, location=barrel_pos, parent=watch_root)
    created_parts.append(("Watch_Mainspring_Barrel", "mainspring"))

    bm_ms_coil = su.create_spiral_ribbon_bm(turns=5.2, r_inner=0.012, r_outer=0.047, ribbon_width=0.0024, ribbon_height=0.008, steps_per_turn=32)
    su.make_mesh_object("Watch_Mainspring_Coil", bm_ms_coil, col_mov, m_silver, location=barrel_pos, parent=watch_root)
    created_parts.append(("Watch_Mainspring_Coil", "mainspring"))

    su.make_mesh_object("Watch_Escapement_Wheel", _create_escapement_wheel_bm(15, 0.034, 0.0045), col_mov, m_silver, location=(0.022, -0.056, -0.008), parent=watch_root)
    created_parts.append(("Watch_Escapement_Wheel", "escapement"))
    su.make_mesh_object("Watch_Escapement_Pallet", _create_pallet_fork_bm(), col_mov, m_silver, location=(0.066, -0.056, -0.008), parent=watch_root)
    created_parts.append(("Watch_Escapement_Pallet", "escapement"))

    bal_pos = (-0.060, -0.046, -0.002)
    su.make_mesh_object("Watch_Balance_Wheel", _create_balance_wheel_bm(0.048, 0.0055), col_mov, m_gold, location=bal_pos, parent=watch_root)
    created_parts.append(("Watch_Balance_Wheel", "balance"))
    bm_hs = su.create_spiral_ribbon_bm(turns=5.5, r_inner=0.006, r_outer=0.030, ribbon_width=0.0012, ribbon_height=0.0024, steps_per_turn=28)
    su.make_mesh_object("Watch_Balance_Hairspring", bm_hs, col_mov, m_silver, location=(bal_pos[0], bal_pos[1], bal_pos[2] + 0.0045), parent=watch_root)
    created_parts.append(("Watch_Balance_Hairspring", "balance"))

    su.make_mesh_object("Watch_Automatic_Rotor", _create_automatic_rotor_bm(0.130, 0.0085), col_mov, m_gold, location=(0.0, 0.0, -0.022), parent=watch_root)
    created_parts.append(("Watch_Automatic_Rotor", "rotor"))

    # Export transform registry
    registry = {
        "watch_root": {
            "location": list(watch_root.location),
            "rotation_euler": list(watch_root.rotation_euler),
            "scale": list(watch_root.scale),
        },
        "parts": {},
    }
    for obj_name, layer in created_parts:
        obj = bpy.data.objects[obj_name]
        registry["parts"][obj_name] = {
            "layer": layer,
            "location": [round(v, 6) for v in obj.location],
            "rotation_euler": [round(v, 6) for v in obj.rotation_euler],
            "scale": [round(v, 6) for v in obj.scale],
        }

    reg_path = su.PROJECT_ROOT / "assets" / "watch_transform_registry.json"
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    with open(reg_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2)

    print(f"[02_assets_watch] Built {len(created_parts)} precision Royal Oak watch components.")
    return watch_root, registry


if __name__ == "__main__":
    build_watch()
