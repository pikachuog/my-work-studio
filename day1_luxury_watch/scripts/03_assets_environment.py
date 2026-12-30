"""
03_assets_environment.py — Luxury Hinged Gift Box, Velvet Cushion, Honey Wood Tabletop,
High-Detail 3D Christmas Tree, Wrapped Gifts, Tabletop Festive Props, and Cozy Winter Room.
Matches ref_gift_box_turnaround.png, ref_environment_props.png, and ref_master_scene.png.
"""

import math
import pathlib
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import scene_utils as su


def _add_box_part(bm, center, size, rot_euler=(0, 0, 0)):
    m = (
        Matrix.Translation(center)
        @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
        @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    )
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def build_gift_box(watch_location=(0.0, -0.03, 0.45), watch_rotation_deg=(34.0, 0.0, 0.0), lid_open_deg=95.0):
    """Build luxury midnight-blue & champagne-gold hinged gift box + recessed navy velvet cushion."""
    cfg = su.load_config()
    pal = cfg["palette_hex"]
    col_box = su.get_or_create_collection("Gift_Box")

    m_navy = su.get_preview_mat("Mat_Box_Navy", pal["box_navy_outer"], metallic=0.05, roughness=0.52)
    m_velvet = su.get_preview_mat("Mat_Box_Velvet", pal["box_velvet_interior"], metallic=0.0, roughness=0.82)
    m_gold = su.get_preview_mat("Mat_Box_Gold_Trim", pal["champagne_gold_mid"], metallic=0.72, roughness=0.28)

    box_root = bpy.data.objects.new("GiftBox_Root", None)
    box_root.location = (0.0, 0.0, 0.0)
    su.link_to_collection(box_root, col_box)

    W, D, H_base, H_lid = 1.06, 0.98, 0.32, 0.30
    wall = 0.075

    # ------------------------------------------------------------------
    # 1. BOX BASE (4 walls + bottom floor, hollow interior well)
    # ------------------------------------------------------------------
    bm_base = bmesh.new()
    # Bottom floor
    _add_box_part(bm_base, (0, 0, 0.04), (W, D, 0.08))
    # Front (-Y) and Back (+Y) walls
    _add_box_part(bm_base, (0, -D * 0.5 + wall * 0.5, H_base * 0.5), (W, wall, H_base))
    _add_box_part(bm_base, (0,  D * 0.5 - wall * 0.5, H_base * 0.5), (W, wall, H_base))
    # Left (-X) and Right (+X) walls
    _add_box_part(bm_base, (-W * 0.5 + wall * 0.5, 0, H_base * 0.5), (wall, D - wall * 2, H_base))
    _add_box_part(bm_base, ( W * 0.5 - wall * 0.5, 0, H_base * 0.5), (wall, D - wall * 2, H_base))
    base_obj = su.make_mesh_object("GiftBox_Base", bm_base, col_box, m_navy, parent=box_root)
    su.set_smooth_with_bevel(base_obj, 0.008, 2)

    # Gold trim strips on base (bottom rim + top inner lip + front clasp plate)
    bm_btrim = bmesh.new()
    # Lower perimeter pinstripe
    _add_box_part(bm_btrim, (0, -D * 0.5 - 0.002, 0.032), (W + 0.006, 0.006, 0.012))
    _add_box_part(bm_btrim, (0,  D * 0.5 + 0.002, 0.032), (W + 0.006, 0.006, 0.012))
    _add_box_part(bm_btrim, (-W * 0.5 - 0.002, 0, 0.032), (0.006, D + 0.006, 0.012))
    _add_box_part(bm_btrim, ( W * 0.5 + 0.002, 0, 0.032), (0.006, D + 0.006, 0.012))
    # Top lip gold frame (exact mitered lengths, zero corner overshoot)
    rim_w = W - wall * 1.4
    rim_d = D - wall * 1.4
    _add_box_part(bm_btrim, (0, -rim_d * 0.5, H_base + 0.004), (rim_w + 0.016, 0.016, 0.010))
    _add_box_part(bm_btrim, (0,  rim_d * 0.5, H_base + 0.004), (rim_w + 0.016, 0.016, 0.010))
    _add_box_part(bm_btrim, (-rim_w * 0.5, 0, H_base + 0.004), (0.016, rim_d - 0.016, 0.010))
    _add_box_part(bm_btrim, ( rim_w * 0.5, 0, H_base + 0.004), (0.016, rim_d - 0.016, 0.010))
    # Front clasp push-button & escutcheon plate
    _add_box_part(bm_btrim, (0, -D * 0.5 - 0.010, H_base - 0.045), (0.16, 0.022, 0.055))
    bmesh.ops.create_cone(
        bm_btrim, cap_ends=True, cap_tris=False, segments=16,
        radius1=0.022, radius2=0.020, depth=0.026,
        matrix=Matrix.Translation((0, -D * 0.5 - 0.022, H_base - 0.045)) @ Matrix.Rotation(math.pi * 0.5, 4, "X"),
    )
    su.make_mesh_object("GiftBox_Base_GoldTrim", bm_btrim, col_box, m_gold, parent=box_root)

    # Interior velvet tray with deep recessed rectangular cushion well (matches ref_master_scene.png!)
    bm_velv = bmesh.new()
    # Recessed well floor
    _add_box_part(bm_velv, (0, 0, 0.11), (W - wall * 2.05, D - wall * 2.05, 0.08))
    # Raised velvet perimeter deck with crisp open central slot for cushion + watch bracelet
    _add_box_part(bm_velv, (-0.32, 0, 0.21), (0.27, D - wall * 2.1, 0.12))
    _add_box_part(bm_velv, ( 0.32, 0, 0.21), (0.27, D - wall * 2.1, 0.12))
    _add_box_part(bm_velv, (0, -0.35, 0.21), (0.40, 0.13, 0.12))
    _add_box_part(bm_velv, (0,  0.35, 0.21), (0.40, 0.13, 0.12))
    velv_obj = su.make_mesh_object("GiftBox_Velvet_Tray", bm_velv, col_box, m_velvet, parent=box_root)
    su.set_smooth_with_bevel(velv_obj, 0.012, 2)

    # Plump, proud navy-blue velvet watch cushion rising cleanly ABOVE the tray well
    # Fits tightly inside the structured Bezier bracelet so 3-4 blue/gold links cascade down the front!
    bm_cush = bmesh.new()
    bmesh.ops.create_uvsphere(bm_cush, u_segments=32, v_segments=22, radius=1.0)
    for v in bm_cush.verts:
        # Soft plump bolster shape
        v.co.x *= 0.142
        v.co.y *= 0.238
        v.co.z *= 0.138
    cush_rot = Euler(tuple(math.radians(a) for a in watch_rotation_deg), "XYZ")
    local_offset = Vector((0.0, 0.0, -0.175))
    cush_world_loc = Vector(watch_location) + cush_rot.to_matrix() @ local_offset
    cush_obj = su.make_mesh_object(
        "GiftBox_Velvet_Cushion", bm_cush, col_box, m_velvet,
        location=cush_world_loc, rotation=cush_rot, parent=box_root,
    )
    for poly in cush_obj.data.polygons:
        poly.use_smooth = True

    # ------------------------------------------------------------------
    # 2. HINGED LID (Pivoted cleanly at back hinge axis Y = +D/2, Z = H_base)
    # Note: In Blender right-hand rule around +X, NEGATIVE X rotation swings -Y (front) UPWARD (+Z)!
    # ------------------------------------------------------------------
    lid_pivot = bpy.data.objects.new("GiftBox_Lid_Pivot", None)
    lid_pivot.empty_display_type = "ARROWS"
    lid_pivot.empty_display_size = 0.15
    lid_pivot.location = (0.0, D * 0.5 - 0.015, H_base)
    lid_pivot.rotation_euler = (math.radians(-abs(lid_open_deg)), 0.0, 0.0)
    lid_pivot.parent = box_root
    su.link_to_collection(lid_pivot, col_box)

    # Lid coordinates are relative to lid_pivot (so front of lid is at Y = -D + 0.015, top is at Z = +H_lid)
    cy_lid = -D * 0.5 + 0.015
    bm_lid = bmesh.new()
    # Top cap
    _add_box_part(bm_lid, (0, cy_lid, H_lid - 0.03), (W, D, 0.06))
    # 4 lid side walls
    _add_box_part(bm_lid, (0, cy_lid - D * 0.5 + wall * 0.5, H_lid * 0.5), (W, wall, H_lid))
    _add_box_part(bm_lid, (0, cy_lid + D * 0.5 - wall * 0.5, H_lid * 0.5), (W, wall, H_lid))
    _add_box_part(bm_lid, (-W * 0.5 + wall * 0.5, cy_lid, H_lid * 0.5), (wall, D - wall * 2, H_lid))
    _add_box_part(bm_lid, ( W * 0.5 - wall * 0.5, cy_lid, H_lid * 0.5), (wall, D - wall * 2, H_lid))
    lid_obj = su.make_mesh_object("GiftBox_Lid", bm_lid, col_box, m_navy, parent=lid_pivot)
    su.set_smooth_with_bevel(lid_obj, 0.008, 2)

    # Interior velvet lid liner (tucked flush under top cap for full watch headroom when closed)
    bm_lvelv = bmesh.new()
    _add_box_part(bm_lvelv, (0, cy_lid, H_lid - 0.072), (W - wall * 2.1, D - wall * 2.1, 0.024))
    su.make_mesh_object("GiftBox_Lid_Velvet", bm_lvelv, col_box, m_velvet, parent=lid_pivot)

    # Lid gold trim & interior brass hinges
    bm_ltrim = bmesh.new()
    # Inner bottom lip gold frame (exact mitered lengths)
    _add_box_part(bm_ltrim, (0, cy_lid - rim_d * 0.5, 0.006), (rim_w + 0.016, 0.016, 0.010))
    _add_box_part(bm_ltrim, (0, cy_lid + rim_d * 0.5, 0.006), (rim_w + 0.016, 0.016, 0.010))
    _add_box_part(bm_ltrim, (-rim_w * 0.5, cy_lid, 0.006), (0.016, rim_d - 0.016, 0.010))
    _add_box_part(bm_ltrim, ( rim_w * 0.5, cy_lid, 0.006), (0.016, rim_d - 0.016, 0.010))
    # Outer top lid gold pinstripe
    _add_box_part(bm_ltrim, (0, cy_lid - D * 0.5 - 0.002, H_lid - 0.035), (W + 0.006, 0.006, 0.012))
    _add_box_part(bm_ltrim, (0, cy_lid + D * 0.5 + 0.002, H_lid - 0.035), (W + 0.006, 0.006, 0.012))
    # Two interior gold hinge knuckles at left and right rear corners
    for hx in (-0.36, 0.36):
        bmesh.ops.create_cone(
            bm_ltrim, cap_ends=True, cap_tris=False, segments=12,
            radius1=0.016, radius2=0.016, depth=0.14,
            matrix=Matrix.Translation((hx, -0.02, 0.0)) @ Matrix.Rotation(math.pi * 0.5, 4, "Y"),
        )
        _add_box_part(bm_ltrim, (hx, -0.04, 0.055), (0.12, 0.018, 0.09))
    su.make_mesh_object("GiftBox_Lid_GoldTrim", bm_ltrim, col_box, m_gold, parent=lid_pivot)

    return box_root, lid_pivot


def _build_star_bm(outer_r=0.08, inner_r=0.034, thickness=0.025):
    """3D faceted 5-point Christmas star."""
    bm = bmesh.new()
    v_front = bm.verts.new((0, -thickness, 0))
    v_back = bm.verts.new((0, thickness, 0))
    ring = []
    for i in range(10):
        ang = math.pi * 0.5 + i * (math.pi / 5.0)
        r = outer_r if i % 2 == 0 else inner_r
        ring.append(bm.verts.new((math.cos(ang) * r, 0.0, math.sin(ang) * r)))
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((v_front, ring[i], ring[j]))
        bm.faces.new((v_back, ring[j], ring[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _build_pine_sprig_bm(length=0.55, seed=42):
    """Detailed 3D pine sprig branch with angled needle fronds."""
    rng = random.Random(seed)
    bm = bmesh.new()
    # Central woody stem
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=8,
        radius1=0.011, radius2=0.004, depth=length,
        matrix=Matrix.Translation((length * 0.5, 0, 0)) @ Matrix.Rotation(math.pi * 0.5, 4, "Y"),
    )
    # 3 sub-twigs + dense needle clusters
    twigs = [(0.12, 0.0, 0.0, length * 0.85), (0.18, 0.0, 0.48, length * 0.55), (0.24, 0.0, -0.45, length * 0.52)]
    for sx, sy, ang_z, tlen in twigs:
        n_pairs = 16
        for i in range(n_pairs):
            t = (i + 1) / n_pairs
            px = sx + math.cos(ang_z) * t * tlen
            py = sy + math.sin(ang_z) * t * tlen
            for side in (-1.0, 1.0):
                n_ang = ang_z + side * (0.65 + rng.uniform(-0.12, 0.12))
                n_len = 0.095 * (1.0 - 0.35 * t)
                z_tilt = rng.uniform(-0.18, 0.25)
                m = (
                    Matrix.Translation((px + math.cos(n_ang) * n_len * 0.5, py + math.sin(n_ang) * n_len * 0.5, 0.012 + z_tilt * 0.02))
                    @ Matrix.Rotation(n_ang, 4, "Z")
                    @ Matrix.Rotation(z_tilt, 4, "Y")
                    @ Matrix.Diagonal((n_len, 0.014, 0.008, 1.0))
                )
                bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _build_wrapped_gift(name, location, size, rot_z_deg, col, box_mat, ribbon_mat):
    """Wrapped Christmas gift box with crossed ribbon bands and 3D looped bow."""
    bm_box = bmesh.new()
    _add_box_part(bm_box, (0, 0, size[2] * 0.5), size)
    g_obj = su.make_mesh_object(name, bm_box, col, box_mat, location=location, rotation=(0, 0, math.radians(rot_z_deg)))
    su.set_smooth_with_bevel(g_obj, 0.008, 2)

    bm_rib = bmesh.new()
    rw = min(size[0], size[1]) * 0.16
    _add_box_part(bm_rib, (0, 0, size[2] * 0.5), (rw, size[1] + 0.012, size[2] + 0.012))
    _add_box_part(bm_rib, (0, 0, size[2] * 0.5), (size[0] + 0.012, rw, size[2] + 0.012))
    # 4 bow loops on top
    for i in range(4):
        ang = math.radians(45 + i * 90)
        lr = min(size[0], size[1]) * 0.22
        m = (
            Matrix.Translation((math.cos(ang) * lr * 0.55, math.sin(ang) * lr * 0.55, size[2] + 0.045))
            @ Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Rotation(math.radians(28), 4, "Y")
            @ Matrix.Diagonal((lr, rw * 0.85, 0.045, 1.0))
        )
        bmesh.ops.create_cube(bm_rib, size=1.0, matrix=m)
    su.make_mesh_object(name + "_Ribbon", bm_rib, col, ribbon_mat, parent=g_obj)
    return g_obj


def build_environment():
    """Build wood plank tabletop, Christmas tree, wrapped gifts, tabletop props, and cozy room."""
    cfg = su.load_config()
    pal = cfg["palette_hex"]
    col_env = su.get_or_create_collection("Christmas_Environment")

    m_wood = su.get_preview_mat("Mat_Wood_Honey", pal["wood_honey_base"], roughness=0.58)
    m_wood_dark = su.get_preview_mat("Mat_Wood_Seam", pal["wood_plank_seam"], roughness=0.75)
    m_pine = su.get_preview_mat("Mat_Pine_Evergreen", pal["pine_evergreen"], roughness=0.68)
    m_gold = su.get_preview_mat("Mat_Prop_Gold", pal["bauble_gold"], metallic=0.70, roughness=0.26)
    m_navy = su.get_preview_mat("Mat_Prop_Navy", pal["bauble_navy"], metallic=0.35, roughness=0.28)
    m_fairy = su.get_preview_mat("Mat_Fairy_Glow", pal["fairy_light_glow"], roughness=0.1, emission_strength=8.0)
    m_wall = su.get_preview_mat("Mat_Room_Wall", pal["wall_warm_cream"], roughness=0.85)
    m_window = su.get_preview_mat("Mat_Window_Glow", pal["window_winter_cool"], roughness=0.2, emission_strength=2.2)

    # ------------------------------------------------------------------
    # 1. HONEY-TONED WOODEN PLANK TABLETOP (Z = 0.0 top surface)
    # ------------------------------------------------------------------
    bm_table = bmesh.new()
    n_planks = 8
    plank_w = 0.56
    plank_len = 5.2
    plank_h = 0.14
    for i in range(n_planks):
        py = -1.75 + i * (plank_w + 0.008)
        _add_box_part(bm_table, (0.0, py, -plank_h * 0.5), (plank_len, plank_w, plank_h))
    table_obj = su.make_mesh_object("Env_Wood_Tabletop", bm_table, col_env, m_wood)
    su.set_smooth_with_bevel(table_obj, 0.012, 2)

    # Dark plank seam underlayer so gaps look crisp
    bm_seam = bmesh.new()
    _add_box_part(bm_seam, (0.0, 0.2, -plank_h * 0.55), (plank_len - 0.02, n_planks * (plank_w + 0.008), plank_h * 0.8))
    su.make_mesh_object("Env_Wood_Underlayer", bm_seam, col_env, m_wood_dark)

    # ------------------------------------------------------------------
    # 2. LUSH HIGH-DETAIL 3D EVERGREEN CHRISTMAS TREE (Matches ref_environment_props.png & ref_master_scene.png)
    # Dense, full conical silhouette with zero bare trunk gaps, layered drooping pine boughs,
    # well-proportioned midnight-blue & champagne-gold baubles, 3D stars, star topper, and draped fairy garlands!
    # ------------------------------------------------------------------
    tree_base = Vector((-0.85, 3.85, -0.95))
    tree_root = bpy.data.objects.new("Env_ChristmasTree_Root", None)
    tree_root.location = tree_base
    su.link_to_collection(tree_root, col_env)

    # Trunk + dark metal stand base (only visible right under bottom skirt)
    bm_trunk = bmesh.new()
    bmesh.ops.create_cone(
        bm_trunk, cap_ends=True, cap_tris=False, segments=12,
        radius1=0.13, radius2=0.05, depth=1.2,
        matrix=Matrix.Translation((0, 0, 0.6)),
    )
    su.make_mesh_object("Env_Tree_Trunk", bm_trunk, col_env, m_wood_dark, parent=tree_root)

    # Dense lush overlapping evergreen foliage:
    # Inner scalloped evergreen tiers fill the core volume completely (zero bare trunk gaps!),
    # surrounded by 16 overlapping tiers of rich drooping multi-frond pine boughs!
    rng = random.Random(2026)
    bm_foliage = bmesh.new()
    bauble_coords = []
    star_coords = []

    # Core overlapping scalloped pine skirts (hides trunk completely, gives rich full conifer silhouette)
    n_skirts = 10
    for s in range(n_skirts):
        sf = s / (n_skirts - 1)
        z_s = 0.72 + sf * 2.95
        r_s = 1.25 * (1.0 - 0.80 * sf)
        h_s = 0.68 * (1.0 - 0.35 * sf)
        bmesh.ops.create_cone(
            bm_foliage, cap_ends=True, cap_tris=False, segments=14,
            radius1=r_s, radius2=r_s * 0.14, depth=h_s,
            matrix=Matrix.Translation((0, 0, z_s)) @ Matrix.Rotation(s * 0.25, 4, "Z"),
        )

    # Outer lush drooping pine bough clusters (16 dense tiers)
    n_tiers = 16
    for tier in range(n_tiers):
        frac = tier / (n_tiers - 1)
        z_tier = 0.56 + frac * 3.32
        r_tier = 1.48 * (1.0 - 0.82 * frac)
        n_boughs = max(8, int(20 - tier * 0.75))
        for b in range(n_boughs):
            ang = (2.0 * math.pi * b / n_boughs) + tier * 0.41 + rng.uniform(-0.07, 0.07)
            blen = r_tier * rng.uniform(0.92, 1.08)
            droop = math.radians(22 + (1.0 - frac) * 16)
            # 3 overlapping feathered bough sprays per branch
            for fan_deg, scale_len, z_off in [(0.0, 1.0, 0.0), (-20.0, 0.84, -0.03), (20.0, 0.84, -0.03)]:
                fang = ang + math.radians(fan_deg)
                flen = blen * scale_len
                mx = math.cos(fang) * flen * 0.50
                my = math.sin(fang) * flen * 0.50
                mz = z_tier + z_off - math.sin(droop) * flen * 0.34
                m = (
                    Matrix.Translation((mx, my, mz))
                    @ Matrix.Rotation(fang, 4, "Z")
                    @ Matrix.Rotation(math.pi * 0.5 + droop, 4, "Y")
                    @ Matrix.Diagonal((0.20 * (1.0 - 0.30 * frac), 0.34 * (1.0 - 0.25 * frac), flen * 0.92, 1.0))
                )
                bmesh.ops.create_cone(bm_foliage, cap_ends=True, cap_tris=False, segments=7, radius1=0.52, radius2=0.05, depth=1.0, matrix=m)

            # Nest ornaments naturally onto the outer bough tips facing the room (-Y hemisphere)
            tip_x = math.cos(ang) * blen * 0.86
            tip_y = math.sin(ang) * blen * 0.86
            tip_z = z_tier - math.sin(droop) * blen * 0.62
            if tip_y < 0.25 and tier < n_tiers - 1:
                if (b + tier) % 4 == 0:
                    bauble_coords.append((tip_x, tip_y, tip_z - 0.04, (b + tier) % 2 == 0))
                elif (b + tier) % 7 == 2 and tier >= 3:
                    star_coords.append((tip_x * 0.92, tip_y * 0.92 - 0.04, tip_z + 0.01))

    tree_foliage = su.make_mesh_object("Env_Tree_Foliage", bm_foliage, col_env, m_pine, parent=tree_root)
    su.set_smooth_with_bevel(tree_foliage, 0.0, 1)

    # Tree Baubles (well-proportioned glossy midnight-blue & champagne-gold)
    bm_b_navy = bmesh.new()
    bm_b_gold = bmesh.new()
    for bx, by, bz, is_navy in bauble_coords:
        target_bm = bm_b_navy if is_navy else bm_b_gold
        bmesh.ops.create_uvsphere(target_bm, u_segments=16, v_segments=12, radius=0.076, matrix=Matrix.Translation((bx, by, bz)))
    obj_bn = su.make_mesh_object("Env_Tree_Baubles_Navy", bm_b_navy, col_env, m_navy, parent=tree_root)
    obj_bg = su.make_mesh_object("Env_Tree_Baubles_Gold", bm_b_gold, col_env, m_gold, parent=tree_root)
    for o in (obj_bn, obj_bg):
        for p in o.data.polygons:
            p.use_smooth = True

    # 3D Gold Stars on tree + Proud Golden Star Topper
    bm_stars = bmesh.new()
    for sx, sy, sz in star_coords:
        sb = _build_star_bm(outer_r=0.095, inner_r=0.042, thickness=0.022)
        for v in sb.verts:
            bm_stars.verts.new(v.co + Vector((sx, sy, sz)))
        bm_stars.verts.ensure_lookup_table()
        base_idx = len(bm_stars.verts) - len(sb.verts)
        sb.verts.ensure_lookup_table()
        for f in sb.faces:
            bm_stars.faces.new([bm_stars.verts[base_idx + v.index] for v in f.verts])
        sb.free()
    su.make_mesh_object("Env_Tree_Gold_Stars", bm_stars, col_env, m_gold, parent=tree_root)

    su.make_mesh_object("Env_Tree_Star_Topper", _build_star_bm(0.24, 0.10, 0.045), col_env, m_gold, location=(0, 0, 4.10), parent=tree_root)

    # Sweeping draped warm glowing fairy lights nestled cleanly along the lush cone
    bm_fairy = bmesh.new()
    n_lights = 96
    for i in range(n_lights):
        t = i / (n_lights - 1)
        ang = t * 7.5 * 2.0 * math.pi
        z_l = 0.58 + t * 3.22 + 0.05 * math.sin(ang * 4.0)
        r_l = 1.44 * (1.0 - 0.80 * t) + 0.04
        fx, fy = math.cos(ang) * r_l, math.sin(ang) * r_l
        bmesh.ops.create_uvsphere(bm_fairy, u_segments=8, v_segments=6, radius=0.022, matrix=Matrix.Translation((fx, fy, z_l)))
    su.make_mesh_object("Env_Tree_FairyLights", bm_fairy, col_env, m_fairy, parent=tree_root)

    # ------------------------------------------------------------------
    # 3. WRAPPED GIFT BOXES UNDER TREE & BESIDE TABLE
    # ------------------------------------------------------------------
    gift_specs = [
        ("Env_Gift_01", (-1.55, 2.25, -0.95), (0.52, 0.52, 0.42),  18, m_navy, m_gold),
        ("Env_Gift_02", (-0.95, 2.05, -0.95), (0.46, 0.40, 0.32), -14, m_navy, m_gold),
        ("Env_Gift_03", (-0.30, 2.20, -0.95), (0.38, 0.38, 0.36),  25, m_gold, m_navy),
        ("Env_Gift_04", (-1.90, 1.50, -0.95), (0.50, 0.48, 0.58),  -8, m_gold, m_navy),
        ("Env_Gift_05", (-1.45, 1.15, -0.95), (0.48, 0.44, 0.36),  32, m_navy, m_gold),
        ("Env_Gift_06", ( 0.35, 2.45, -0.95), (0.42, 0.42, 0.34), -22, m_navy, m_gold),
    ]
    for gname, gloc, gsz, grot, bmat, rmat in gift_specs:
        _build_wrapped_gift(gname, gloc, gsz, grot, col_env, bmat, rmat)

    # ------------------------------------------------------------------
    # 4. TABLETOP FESTIVE PROPS (Pine Sprigs, Berries, Loose Baubles, Curled Ribbon)
    # ------------------------------------------------------------------
    # Pine sprigs left and right of gift box
    su.make_mesh_object(
        "Env_Table_PineSprig_Left", _build_pine_sprig_bm(0.62, seed=11),
        col_env, m_pine, location=(-1.05, -0.18, 0.018), rotation=(0, 0, math.radians(18)),
    )
    su.make_mesh_object(
        "Env_Table_PineSprig_Right", _build_pine_sprig_bm(0.58, seed=22),
        col_env, m_pine, location=(0.98, 0.12, 0.018), rotation=(0, 0, math.radians(158)),
    )

    # Golden berries on pine sprigs
    bm_berries = bmesh.new()
    berry_pts = [
        (-0.82, -0.12, 0.032), (-0.75, -0.06, 0.035), (-0.68, -0.14, 0.030), (-0.78, -0.18, 0.028),
        ( 0.74,  0.18, 0.032), ( 0.68,  0.22, 0.035), ( 0.78,  0.24, 0.030), ( 0.64,  0.16, 0.028),
    ]
    for bx, by, bz in berry_pts:
        bmesh.ops.create_uvsphere(bm_berries, u_segments=10, v_segments=8, radius=0.022, matrix=Matrix.Translation((bx, by, bz)))
    su.make_mesh_object("Env_Table_GoldBerries", bm_berries, col_env, m_gold)

    # Loose baubles on tabletop
    loose_baubles = [
        ("Env_Table_Bauble_01", (-0.62,  0.52, 0.095), 0.095, m_navy),
        ("Env_Table_Bauble_02", ( 0.88,  0.56, 0.100), 0.100, m_navy),
        ("Env_Table_Bauble_03", ( 1.12,  0.34, 0.090), 0.090, m_gold),
        ("Env_Table_Bauble_04", ( 0.56, -0.78, 0.092), 0.092, m_navy),
    ]
    for bname, bloc, brad, bmat in loose_baubles:
        bm_lb = bmesh.new()
        bmesh.ops.create_uvsphere(bm_lb, u_segments=18, v_segments=12, radius=brad)
        obj_lb = su.make_mesh_object(bname, bm_lb, col_env, bmat, location=bloc)
        for p in obj_lb.data.polygons:
            p.use_smooth = True
        # Gold cap
        bm_cap = bmesh.new()
        bmesh.ops.create_cone(bm_cap, cap_ends=True, cap_tris=False, segments=12, radius1=brad * 0.25, radius2=brad * 0.22, depth=brad * 0.25, matrix=Matrix.Translation((0, 0, brad)))
        su.make_mesh_object(bname + "_Cap", bm_cap, col_env, m_gold, parent=obj_lb)

    # Curled Champagne-Gold Satin Ribbons on tabletop (left & right foreground, clear of box front wall at Y=-0.49)
    for rname, start_pos, mirror_x in [
        ("Env_Table_Ribbon_Left",  (-1.04, -0.86, 0.012),  1.0),
        ("Env_Table_Ribbon_Right", ( 0.98, -0.84, 0.012), -1.0),
    ]:
        bm_r = bmesh.new()
        n_seg = 36
        prev = None
        for i in range(n_seg + 1):
            t = i / n_seg
            x = start_pos[0] + mirror_x * (t * 0.72 + 0.14 * math.sin(t * 2.2 * math.pi))
            y = start_pos[1] + 0.12 * math.cos(t * 2.0 * math.pi)
            z = start_pos[2] + 0.055 * (0.5 + 0.5 * math.sin(t * 3.0 * math.pi))
            v0 = bm_r.verts.new((x, y - 0.036, z))
            v1 = bm_r.verts.new((x, y + 0.036, z + 0.008))
            if prev is not None:
                bm_r.faces.new((prev[0], prev[1], v1, v0))
            prev = (v0, v1)
        rib_obj = su.make_mesh_object(rname, bm_r, col_env, m_gold)
        mod_sol = rib_obj.modifiers.new("Solidify", "SOLIDIFY")
        mod_sol.thickness = 0.004

    # ------------------------------------------------------------------
    # 5. COZY ROOM BACKDROP + WINTER WINDOW (Left)
    # ------------------------------------------------------------------
    bm_room = bmesh.new()
    # Back wall
    _add_box_part(bm_room, (0.0, 5.2, 2.0), (14.0, 0.2, 8.0))
    # Left wall with window framing
    _add_box_part(bm_room, (-4.2, 2.0, 2.0), (0.2, 8.0, 8.0))
    # Floor under tree
    _add_box_part(bm_room, (0.0, 2.5, -1.02), (14.0, 8.0, 0.14))
    su.make_mesh_object("Env_Room_Backdrop", bm_room, col_env, m_wall)

    # Glowing winter window pane on the left wall
    bm_win = bmesh.new()
    _add_box_part(bm_win, (-4.05, 2.2, 2.2), (0.08, 2.4, 2.6))
    su.make_mesh_object("Env_Winter_Window", bm_win, col_env, m_window)

    print("[03_assets_environment] Built gift box, tabletop, Christmas tree, gifts, and festive props.")
    return box_root if "box_root" in locals() else None


if __name__ == "__main__":
    build_gift_box()
    build_environment()
