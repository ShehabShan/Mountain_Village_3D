"""Phase 1A (v5) — Primary Mountain Landform Builder (Mountain Village 3D).

Constructs ONLY the primary geological landform (zero architecture, vegetation, or props):
1. Main terraced mountain spur with continuous carved sheer cliff walls, dual waterfall recesses & rear valley saddle
2. Sharp, angular, faceted granite rock-wedge buttresses fused seamlessly into cliff walls & gorge floor
3. Multi-layered natural-slope craggy alpine mountain ranges calibrated to GEN_00 skyline + 360-deg ring
4. Deep plunging misty gorge, winding river canyon, and sculpted rolling outer valley foothills
5. Simple geological blockout shaders + smooth volumetric gorge/saddle mist + moon-key lighting
6. Calibrated CAM_Hero_GEN00_Benchmark + CAM_Review_Aerial_3Q + side-by-side GEN_00 benchmark comparison

Preserves all Phase 0 files untouched; saves versioned Phase 1A checkpoint & backup.
"""

import json
import math
import os
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Vector, noise as mnoise
from bpy_extras.object_utils import world_to_camera_view

PROJECT_ROOT = r"c:\Users\Fang Yuan\Documents\Mountain_Village_3D\Mountain_Village_Project"
REF_GEN00 = r"c:\Users\Fang Yuan\Documents\Mountain_Village_3D\GENERATED_CONCEPT_REFERENCES\GEN_00_Hero_Moonlit_Village_Panorama.png"

CHECKPOINT_OUT = os.path.join(PROJECT_ROOT, "blend", "scenes", "MV_Master_v010_Phase1A_Landform.blend")
CHECKPOINT_BAK = os.path.join(PROJECT_ROOT, "blend", "backups", "MV_Master_v010_Phase1A_Landform_backup.blend")


# ---------------------------------------------------------------------------
# Fast Deterministic Vectorized Geomorphology Noise (pure NumPy)
# ---------------------------------------------------------------------------
def _hash2(ix, iy, seed=0):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + int(seed) * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFFFF).astype(np.float64) / float(0xFFFFFF)


def value_noise_2d(x, y, seed=0):
    ix = np.floor(x).astype(np.int64)
    iy = np.floor(y).astype(np.int64)
    fx = x - ix
    fy = y - iy
    u = fx * fx * fx * (fx * (fx * 6.0 - 15.0) + 10.0)
    v = fy * fy * fy * (fy * (fy * 6.0 - 15.0) + 10.0)
    a = _hash2(ix, iy, seed)
    b = _hash2(ix + 1, iy, seed)
    c = _hash2(ix, iy + 1, seed)
    d = _hash2(ix + 1, iy + 1, seed)
    return (a * (1.0 - u) + b * u) * (1.0 - v) + (c * (1.0 - u) + d * u) * v


def fbm_2d(x, y, octaves=5, lacunarity=2.06, gain=0.5, seed=0):
    val = np.zeros_like(x, dtype=np.float64)
    amp = 0.5
    freq = 1.0
    norm = 0.0
    for o in range(octaves):
        val += amp * (value_noise_2d(x * freq, y * freq, seed + o * 31) * 2.0 - 1.0)
        norm += amp
        freq *= lacunarity
        amp *= gain
    return val / max(norm, 1e-8)


def ridged_2d(x, y, octaves=6, lacunarity=2.10, gain=0.52, sharp=1.45, seed=100):
    val = np.zeros_like(x, dtype=np.float64)
    amp = 0.55
    freq = 1.0
    norm = 0.0
    weight = np.ones_like(x, dtype=np.float64)
    for o in range(octaves):
        n = value_noise_2d(x * freq, y * freq, seed + o * 47) * 2.0 - 1.0
        r = 1.0 - np.abs(n)
        r = np.power(np.clip(r, 0.0, 1.0), sharp) * weight
        weight = np.clip(r * 1.45, 0.25, 1.0)
        val += r * amp
        norm += amp
        freq *= lacunarity
        amp *= gain
    return val / max(norm, 1e-8)


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smooth_max(a, b, k=7.5):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return a * (1.0 - h) + b * h + k * h * (1.0 - h)


def gaussian_2d(x, y, cx, cy, sx, sy, rot_deg=0.0):
    dx = x - cx
    dy = y - cy
    if rot_deg != 0.0:
        rad = math.radians(rot_deg)
        c, s = math.cos(rad), math.sin(rad)
        rx = dx * c - dy * s
        ry = dx * s + dy * c
    else:
        rx, ry = dx, dy
    return np.exp(-0.5 * ((rx / sx) ** 2 + (ry / sy) ** 2))


def thermal_erode(h, cell, steps=6, talus_deg=38.0, rate=0.18, cliff_protect=None):
    talus = math.tan(math.radians(talus_deg)) * cell
    out = h.copy()
    for _ in range(steps):
        move = np.zeros_like(out)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            nb = np.roll(out, sh, axis=ax)
            d = out - nb - talus
            d[d < 0.0] = 0.0
            if ax == 0:
                d[0 if sh == 1 else -1, :] = 0.0
            else:
                d[:, 0 if sh == 1 else -1] = 0.0
            m = d * rate * 0.25
            if cliff_protect is not None:
                m *= (1.0 - cliff_protect)
            move -= m
            move += np.roll(m, -sh, axis=ax)
        out += move
    return out


# ---------------------------------------------------------------------------
# Helpers: Collections & Grid Meshes
# ---------------------------------------------------------------------------
def ensure_collection(name, hide=False):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    elif col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    if hide:
        col.hide_viewport = True
        col.hide_render = True
    return col


def clear_collection_objects(col_names):
    for cname in col_names:
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        for ob in list(col.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


def build_grid_mesh(name, xs, ys, zs, col, mat=None, store_env_attrs=True):
    ny, nx = zs.shape
    verts = np.column_stack((xs.ravel(), ys.ravel(), zs.ravel())).astype(np.float32)

    jj, ii = np.meshgrid(np.arange(ny - 1, dtype=np.int32), np.arange(nx - 1, dtype=np.int32), indexing="ij")
    v0 = (jj * nx + ii).ravel()
    v1 = v0 + 1
    v2 = v0 + nx + 1
    v3 = v0 + nx
    loops = np.empty(v0.size * 4, dtype=np.int32)
    loops[0::4] = v0
    loops[1::4] = v1
    loops[2::4] = v2
    loops[3::4] = v3

    n_polys = v0.size
    loop_starts = np.arange(0, n_polys * 4, 4, dtype=np.int32)
    loop_totals = np.full(n_polys, 4, dtype=np.int32)

    me = bpy.data.meshes.new(name + "_Mesh")
    me.vertices.add(verts.shape[0])
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(loops.size)
    me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(n_polys)
    me.polygons.foreach_set("loop_start", loop_starts)
    me.polygons.foreach_set("loop_total", loop_totals)
    me.polygons.foreach_set("use_smooth", np.ones(n_polys, dtype=bool))
    me.update(calc_edges=True)

    uv_layer = me.uv_layers.new(name="UVMap")
    u_min, u_max = float(xs.min()), float(xs.max())
    v_min, v_max = float(ys.min()), float(ys.max())
    uv_pts = np.column_stack((
        (xs.ravel() - u_min) / max(u_max - u_min, 1e-6),
        (ys.ravel() - v_min) / max(v_max - v_min, 1e-6),
    )).astype(np.float32)
    uv_layer.data.foreach_set("uv", uv_pts[loops].ravel())

    if store_env_attrs:
        cell_x = max(abs(float(xs[0, 1] - xs[0, 0])), 1e-3)
        cell_y = max(abs(float(ys[1, 0] - ys[0, 0])), 1e-3)
        gy, gx = np.gradient(zs, cell_y, cell_x)
        slope_norm = (np.degrees(np.arctan(np.hypot(gx, gy))) / 90.0).astype(np.float32)
        z_min, z_max = float(zs.min()), float(zs.max())
        height_norm = ((zs - z_min) / max(z_max - z_min, 1e-6)).astype(np.float32)

        a_slope = me.attributes.new("ENV_Slope", "FLOAT", "POINT")
        a_slope.data.foreach_set("value", slope_norm.ravel())
        a_height = me.attributes.new("ENV_Height", "FLOAT", "POINT")
        a_height.data.foreach_set("value", height_norm.ravel())

    if mat is not None:
        me.materials.append(mat)

    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# 1. Clean Blockout Materials (GEN_00 Brooding Indigo Crags + Deep Valley Mist)
# ---------------------------------------------------------------------------
def _add_mist_fade(nt, base_col_sock, bsdf, dist_start=380.0, dist_end=1750.0,
                   gorge_top=22.0, gorge_bot=1.0, gorge_max=0.66, dist_max=0.74, emit_strength=0.38):
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    cam_data = nt.nodes.new("ShaderNodeCameraData")
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])

    mp_w = nt.nodes.new("ShaderNodeMapping")
    mp_w.inputs["Scale"].default_value = (0.0085, 0.0085, 0.024)
    nt.links.new(geom.outputs["Position"], mp_w.inputs["Vector"])
    nz_w = nt.nodes.new("ShaderNodeTexNoise")
    nz_w.inputs["Scale"].default_value = 1.6
    nz_w.inputs["Detail"].default_value = 5.0
    nt.links.new(mp_w.outputs["Vector"], nz_w.inputs["Vector"])

    z_jit = nt.nodes.new("ShaderNodeMath")
    z_jit.operation = "MULTIPLY_ADD"
    z_jit.inputs[1].default_value = 16.0
    nt.links.new(nz_w.outputs["Fac"], z_jit.inputs[0])
    nt.links.new(sep_p.outputs["Z"], z_jit.inputs[2])

    gorge_m = nt.nodes.new("ShaderNodeMapRange")
    gorge_m.clamp = True
    gorge_m.inputs["From Min"].default_value = gorge_top
    gorge_m.inputs["From Max"].default_value = gorge_bot
    gorge_m.inputs["To Max"].default_value = gorge_max
    nt.links.new(z_jit.outputs["Value"], gorge_m.inputs["Value"])

    dist_m = nt.nodes.new("ShaderNodeMapRange")
    dist_m.clamp = True
    dist_m.inputs["From Min"].default_value = dist_start
    dist_m.inputs["From Max"].default_value = dist_end
    dist_m.inputs["To Max"].default_value = dist_max
    nt.links.new(cam_data.outputs["View Z Depth"], dist_m.inputs["Value"])

    comb = nt.nodes.new("ShaderNodeMath")
    comb.operation = "MAXIMUM"
    nt.links.new(gorge_m.outputs["Result"], comb.inputs[0])
    nt.links.new(dist_m.outputs["Result"], comb.inputs[1])

    mist_rgb = (0.18, 0.28, 0.47, 1.0)
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[7].default_value = mist_rgb
    nt.links.new(comb.outputs["Value"], mix_col.inputs[0])
    nt.links.new(base_col_sock, mix_col.inputs[6])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Emission Color"].default_value = (0.21, 0.33, 0.56, 1.0)
    em_mul = nt.nodes.new("ShaderNodeMath")
    em_mul.operation = "MULTIPLY"
    em_mul.inputs[1].default_value = emit_strength
    nt.links.new(comb.outputs["Value"], em_mul.inputs[0])
    nt.links.new(em_mul.outputs["Value"], bsdf.inputs["Emission Strength"])


def build_blockout_materials():
    mats = {}

    # A. Hero Mountain Spur & Sheer Carved Cliffs
    m_hero = bpy.data.materials.get("M_Blockout_HeroTerrain") or bpy.data.materials.new("M_Blockout_HeroTerrain")
    nt = m_hero.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.48
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    # Stratified rock fracture + vertical cliff fluting pattern
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.055, 0.055, 0.18)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    nz_strata = nt.nodes.new("ShaderNodeTexNoise")
    nz_strata.inputs["Scale"].default_value = 1.9
    nz_strata.inputs["Detail"].default_value = 8.0
    nz_strata.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp.outputs["Vector"], nz_strata.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 0.18
    nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])

    add_n = nt.nodes.new("ShaderNodeMath")
    add_n.operation = "MULTIPLY_ADD"
    add_n.inputs[1].default_value = 0.13
    nt.links.new(nz_strata.outputs["Fac"], add_n.inputs[0])
    nt.links.new(sep_n.outputs["Z"], add_n.inputs[2])

    flat_mask = nt.nodes.new("ShaderNodeMapRange")
    flat_mask.clamp = True
    flat_mask.inputs["From Min"].default_value = 0.77
    flat_mask.inputs["From Max"].default_value = 0.91
    nt.links.new(add_n.outputs["Value"], flat_mask.inputs["Value"])

    # Deep craggy moonlit limestone
    rock_col = nt.nodes.new("ShaderNodeMix")
    rock_col.data_type = "RGBA"
    rock_col.inputs[6].default_value = (0.020, 0.032, 0.056, 1.0)
    rock_col.inputs[7].default_value = (0.115, 0.148, 0.205, 1.0)
    nt.links.new(nz_strata.outputs["Fac"], rock_col.inputs[0])

    # Deep emerald-indigo pine-moss terraced shelves
    terrace_col = nt.nodes.new("ShaderNodeMix")
    terrace_col.data_type = "RGBA"
    terrace_col.inputs[6].default_value = (0.014, 0.040, 0.044, 1.0)
    terrace_col.inputs[7].default_value = (0.036, 0.072, 0.066, 1.0)
    nt.links.new(nz_strata.outputs["Fac"], terrace_col.inputs[0])

    base_col = nt.nodes.new("ShaderNodeMix")
    base_col.data_type = "RGBA"
    nt.links.new(flat_mask.outputs["Result"], base_col.inputs[0])
    nt.links.new(rock_col.outputs[2], base_col.inputs[6])
    nt.links.new(terrace_col.outputs[2], base_col.inputs[7])

    _add_mist_fade(
        nt, base_col.outputs[2], bsdf,
        dist_start=260.0, dist_end=1550.0, gorge_top=22.0, gorge_bot=1.0,
        gorge_max=0.70, dist_max=0.62, emit_strength=0.40
    )
    bsdf.inputs["Roughness"].default_value = 0.80

    mix_b = nt.nodes.new("ShaderNodeMath")
    mix_b.operation = "MULTIPLY_ADD"
    mix_b.inputs[1].default_value = 0.45
    nt.links.new(vor.outputs["Distance"], mix_b.inputs[0])
    nt.links.new(nz_strata.outputs["Fac"], mix_b.inputs[2])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.78
    bump.inputs["Distance"].default_value = 0.60
    nt.links.new(mix_b.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["hero"] = m_hero

    # B. Angular Cliff Rock Wedge Material (seamless material fusion with hero cliffs!)
    m_crag = m_hero.copy()
    m_crag.name = "M_Blockout_CliffRock"
    mats["crag"] = m_crag

    # C. Brooding Indigo Karst-Alpine Mountain Material
    m_mtn = bpy.data.materials.get("M_Blockout_AlpineMountain") or bpy.data.materials.new("M_Blockout_AlpineMountain")
    nt = m_mtn.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.024, 0.024, 0.048)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.4
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.72
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])

    steep = nt.nodes.new("ShaderNodeMapRange")
    steep.clamp = True
    steep.inputs["From Min"].default_value = 0.80
    steep.inputs["From Max"].default_value = 0.42
    nt.links.new(sep_n.outputs["Z"], steep.inputs["Value"])

    mtn_base = nt.nodes.new("ShaderNodeMix")
    mtn_base.data_type = "RGBA"
    mtn_base.inputs[6].default_value = (0.010, 0.024, 0.048, 1.0)
    mtn_base.inputs[7].default_value = (0.068, 0.095, 0.148, 1.0)
    nt.links.new(steep.outputs["Result"], mtn_base.inputs[0])

    _add_mist_fade(
        nt, mtn_base.outputs[2], bsdf,
        dist_start=620.0, dist_end=1750.0, gorge_top=110.0, gorge_bot=24.0,
        gorge_max=0.66, dist_max=0.74, emit_strength=0.38
    )
    bsdf.inputs["Roughness"].default_value = 0.88

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.78
    bmp.inputs["Distance"].default_value = 2.8
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["mountain"] = m_mtn

    # D. Lower Valley & Outer Foothill Basin Material (matches alpine valley rock & mist!)
    m_gorge = bpy.data.materials.get("M_Blockout_ValleyBasin") or bpy.data.materials.new("M_Blockout_ValleyBasin")
    nt = m_gorge.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    nz_g = nt.nodes.new("ShaderNodeTexNoise")
    nz_g.inputs["Scale"].default_value = 0.012
    nz_g.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], nz_g.inputs["Vector"])

    val_col = nt.nodes.new("ShaderNodeMix")
    val_col.data_type = "RGBA"
    val_col.inputs[6].default_value = (0.022, 0.042, 0.075, 1.0)
    val_col.inputs[7].default_value = (0.058, 0.088, 0.142, 1.0)
    nt.links.new(nz_g.outputs["Fac"], val_col.inputs[0])

    _add_mist_fade(
        nt, val_col.outputs[2], bsdf,
        dist_start=320.0, dist_end=1500.0, gorge_top=28.0, gorge_bot=-4.0,
        gorge_max=0.72, dist_max=0.78, emit_strength=0.36
    )
    bsdf.inputs["Roughness"].default_value = 0.90
    mats["gorge"] = m_gorge

    # E. Smooth EEVEE Volumetric Mist (feathered smoothly to 0 at all 6 box faces!)
    m_vol = bpy.data.materials.get("M_Blockout_GorgeMistVolume") or bpy.data.materials.new("M_Blockout_GorgeMistVolume")
    nt = m_vol.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.58, 0.72, 0.94, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.38
    vol.inputs["Emission Color"].default_value = (0.23, 0.35, 0.60, 1.0)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    def box_fade(sock, lo=0.0, lo_in=0.18, hi_in=0.82, hi=1.0):
        r1 = nt.nodes.new("ShaderNodeMapRange")
        r1.clamp = True
        r1.inputs["From Min"].default_value = lo
        r1.inputs["From Max"].default_value = lo_in
        nt.links.new(sock, r1.inputs["Value"])
        r2 = nt.nodes.new("ShaderNodeMapRange")
        r2.clamp = True
        r2.inputs["From Min"].default_value = hi
        r2.inputs["From Max"].default_value = hi_in
        nt.links.new(sock, r2.inputs["Value"])
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY"
        nt.links.new(r1.outputs["Result"], m.inputs[0])
        nt.links.new(r2.outputs["Result"], m.inputs[1])
        return m.outputs["Value"]

    fx = box_fade(sep.outputs["X"], 0.0, 0.16, 0.84, 1.0)
    fy = box_fade(sep.outputs["Y"], 0.0, 0.16, 0.84, 1.0)
    fz = box_fade(sep.outputs["Z"], 0.0, 0.08, 0.42, 0.98)

    mxy = nt.nodes.new("ShaderNodeMath")
    mxy.operation = "MULTIPLY"
    nt.links.new(fx, mxy.inputs[0])
    nt.links.new(fy, mxy.inputs[1])
    mxyz = nt.nodes.new("ShaderNodeMath")
    mxyz.operation = "MULTIPLY"
    nt.links.new(mxy.outputs["Value"], mxyz.inputs[0])
    nt.links.new(fz, mxyz.inputs[1])

    nz_v = nt.nodes.new("ShaderNodeTexNoise")
    nz_v.inputs["Scale"].default_value = 4.2
    nz_v.inputs["Detail"].default_value = 5.0
    nz_v.inputs["Roughness"].default_value = 0.60
    nt.links.new(tc.outputs["Generated"], nz_v.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange")
    n_map.clamp = True
    n_map.inputs["From Min"].default_value = 0.34
    n_map.inputs["From Max"].default_value = 0.72
    nt.links.new(nz_v.outputs["Fac"], n_map.inputs["Value"])

    dens1 = nt.nodes.new("ShaderNodeMath")
    dens1.operation = "MULTIPLY"
    nt.links.new(mxyz.outputs["Value"], dens1.inputs[0])
    nt.links.new(n_map.outputs["Result"], dens1.inputs[1])

    dens_fin = nt.nodes.new("ShaderNodeMath")
    dens_fin.operation = "MULTIPLY"
    dens_fin.inputs[1].default_value = 0.015
    nt.links.new(dens1.outputs["Value"], dens_fin.inputs[0])
    nt.links.new(dens_fin.outputs["Value"], vol.inputs["Density"])

    em_fin = nt.nodes.new("ShaderNodeMath")
    em_fin.operation = "MULTIPLY"
    em_fin.inputs[1].default_value = 0.0085
    nt.links.new(dens1.outputs["Value"], em_fin.inputs[0])
    nt.links.new(em_fin.outputs["Value"], vol.inputs["Emission Strength"])

    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    mats["mist_vol"] = m_vol

    return mats


# ---------------------------------------------------------------------------
# 2. Hero Mountain Spur, Continuous Jagged Cliff Face & Deep Plunging Gorge
# ---------------------------------------------------------------------------
def build_hero_village_spur(col_hero, mat_hero):
    res = 321  # 204,800 tris over 440 x 440 m -> crisp ~1.37 m resolution!
    x_lin = np.linspace(-220.0, 220.0, res)
    y_lin = np.linspace(-195.0, 245.0, res)
    X, Y = np.meshgrid(x_lin, y_lin)

    wx = fbm_2d(X * 0.015, Y * 0.015, octaves=3, seed=11) * 11.0
    wy = fbm_2d(X * 0.015 + 37.0, Y * 0.015 - 19.0, octaves=3, seed=23) * 11.0
    Xw = X + wx * 0.50
    Yw = Y + wy * 0.50

    # --- A. Continuous Jagged Cliff Escarpment Rim ---
    # Bold projecting rocky headlands & recesses naturally carved along the cliff edge!
    cliff_y = (
        -30.0
        + 0.0014 * np.square(Xw + 22.0)
        + 28.0 * smoothstep(-76.0, -148.0, Xw)   # western cliff nose plunges into wide misty left valley!
        - 8.0 * smoothstep(20.0, 86.0, Xw)
        + fbm_2d(X * 0.042, Y * 0.042, octaves=4, seed=55) * 7.8
        + (ridged_2d(X * 0.068, Y * 0.068, octaves=4, sharp=1.65, seed=61) - 0.45) * 6.5
    )
    d_cliff = Y - cliff_y
    # Steep craggy cliff face (~74 deg!) with slight rocky talus apron at base
    spur_mask = smoothstep(-5.8, 6.2, d_cliff)

    # --- B. Deep Plunging Gorge & Winding Lower River Floor (Z ≈ -3..+5 m) ---
    river_y = -66.0 - 0.28 * (X + 20.0) + 12.0 * np.sin((X + 35.0) * 0.025)
    river_cut = 1.0 - smoothstep(10.0, 32.0, np.abs(Y - river_y))
    gorge_z = (
        3.5
        - 6.5 * river_cut
        + fbm_2d(X * 0.024, Y * 0.024, octaves=4, seed=71) * 3.5
        + ridged_2d(X * 0.050, Y * 0.050, octaves=3, sharp=1.6, seed=81) * 4.5 * (1.0 - river_cut)
    )

    # --- C. Village Amphitheater Spur (Rim 37 m -> Grand Hall 61 m -> Crest 74 m -> Rear Misty Saddle 24 m!) ---
    rear_saddle_drop = smoothstep(106.0, 208.0, Yw)
    west_drop = smoothstep(-90.0, -158.0, Xw)
    east_drop = smoothstep(132.0, 198.0, Xw)

    front_climb = 37.0 + 0.30 * np.clip(d_cliff, 0.0, 118.0)
    east_rise = 18.0 * smoothstep(24.0, 122.0, Xw) * smoothstep(-24.0, 82.0, Yw) * (1.0 - 0.70 * rear_saddle_drop)
    hill_sculpt = (
        fbm_2d(X * 0.014, Y * 0.014, octaves=4, seed=101) * 3.4
        + (ridged_2d(X * 0.026, Y * 0.026, octaves=4, sharp=1.45, seed=202) - 0.48) * 3.2
    )
    spur_z = front_climb + east_rise + hill_sculpt * smoothstep(6.0, 32.0, d_cliff)

    saddle_z = 22.0 + fbm_2d(X * 0.016, Y * 0.016, octaves=3, seed=311) * 8.0
    spur_z = spur_z * (1.0 - 0.88 * rear_saddle_drop) + saddle_z * (0.88 * rear_saddle_drop)

    # Natural terraced village shelves
    village_zone = gaussian_2d(X, Y, -6.0, 20.0, 106.0, 68.0, rot_deg=10.0) * spur_mask * (1.0 - rear_saddle_drop)
    step_h = 5.0
    ph = spur_z / step_h
    terraced = (np.floor(ph) + smoothstep(0.16, 0.84, ph - np.floor(ph))) * step_h
    spur_z = spur_z * (1.0 - 0.50 * village_zone) + terraced * (0.50 * village_zone)

    # Key natural buildable shelves
    # 1. Grand Summit Hall Crown Plateau (X ≈ -10, Y ≈ +42, Z ≈ 61 m)
    hall_flat = smoothstep(0.35, 0.76, gaussian_2d(X, Y, -10.0, 42.0, 24.0, 15.0, rot_deg=10.0))
    spur_z = spur_z * (1.0 - hall_flat) + 61.0 * hall_flat

    # 2. Central Stairway & Courtyard Bench (X ≈ -6, Y ≈ +4, Z ≈ 46 m)
    mid_flat = smoothstep(0.36, 0.78, gaussian_2d(X, Y, -6.0, 4.0, 22.0, 14.0, rot_deg=8.0))
    spur_z = spur_z * (1.0 - 0.72 * mid_flat) + 46.0 * (0.72 * mid_flat)

    # 3. Left Western Cliff Spur Terrace (X ≈ -70, Y ≈ -4, Z ≈ 40 m)
    west_env = gaussian_2d(X, Y, -70.0, -4.0, 30.0, 18.0, rot_deg=-8.0)
    spur_z = spur_z * (1.0 - 0.45 * west_env) + 40.0 * (0.45 * west_env)

    Z_main = gorge_z * (1.0 - spur_mask) + spur_z * spur_mask

    # --- D. Organic Foreground Right Overlook Cliff Spur (frames lower-right corner cleanly in GEN_00!) ---
    fg_wx = X + fbm_2d(X * 0.032, Y * 0.032, octaves=3, seed=611) * 11.0
    fg_wy = Y + fbm_2d(X * 0.032 + 23.0, Y * 0.032 - 17.0, octaves=3, seed=623) * 11.0
    fg_lobe1 = gaussian_2d(fg_wx, fg_wy, 68.0, -88.0, 25.0, 24.0, rot_deg=-26.0)
    fg_lobe2 = gaussian_2d(fg_wx, fg_wy, 86.0, -56.0, 28.0, 28.0, rot_deg=-18.0)
    fg_mask = smoothstep(0.26, 0.62, np.maximum(fg_lobe1, fg_lobe2))
    fg_top = (
        36.5
        + 0.14 * np.clip(X - 52.0, 0.0, 68.0)
        + 0.06 * np.clip(Y + 100.0, 0.0, 75.0)
        + fbm_2d(X * 0.034, Y * 0.034, octaves=3, seed=619) * 2.4
    )
    Z_fg = gorge_z * (1.0 - fg_mask) + fg_top * fg_mask
    Z = smooth_max(Z_main, Z_fg, k=6.5)

    # Organic far-west and far-east tapers into valley floor
    Z = Z * (1.0 - 0.86 * west_drop) + (gorge_z - 1.5) * (0.86 * west_drop)
    Z = Z * (1.0 - 0.78 * east_drop) + (gorge_z + 1.0) * (0.78 * east_drop)

    # --- E. Dual Signature Waterfall Cliff Chutes (GEN_00 Focal Points!) ---
    # Chute 1: Primary Hero Waterfall Recess (X ≈ -12, Y ≈ -31 -> projects dead-on at U ≈ 0.43, V ≈ 0.35!)
    ch1_wall = gaussian_2d(X, Y, -12.0, -31.0, 7.2, 14.5, rot_deg=-8.0)
    ch1_pool = gaussian_2d(X, Y, -14.0, -49.0, 12.5, 11.0)
    Z -= 26.5 * ch1_wall * smoothstep(2.0, 40.0, Z)
    Z -= 6.5 * ch1_pool

    # Chute 2: Near Foreground Waterfall Chasm (X ≈ +32, Y ≈ -64 -> projects cleanly at U ≈ 0.63, V ≈ 0.18!)
    ch2_wall = gaussian_2d(X, Y, 32.0, -64.0, 7.8, 17.0, rot_deg=22.0)
    ch2_pool = gaussian_2d(X, Y, 25.0, -84.0, 13.5, 12.5)
    Z -= 28.0 * ch2_wall * smoothstep(2.0, 40.0, Z)
    Z -= 6.5 * ch2_pool

    # --- F. Crisp Stratified Karst Cliff Carving (deep vertical ribs & fractured horizontal ledges!) ---
    cell = float(x_lin[1] - x_lin[0])
    gy, gx = np.gradient(Z, cell)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
    cliff_zone = smoothstep(26.0, 50.0, slope_deg)
    crag_carve = (
        (ridged_2d(X * 0.095, Y * 0.095, octaves=5, sharp=1.75, seed=409) - 0.45) * 7.2
        + (ridged_2d(X * 0.19, Y * 0.19, octaves=3, sharp=1.55, seed=431) - 0.45) * 2.6
        + np.sin(Z * 0.44 + fbm_2d(X * 0.055, Y * 0.055, octaves=2, seed=505) * 3.0) * 1.15
    )
    Z += crag_carve * cliff_zone

    protect = np.clip(cliff_zone + hall_flat + mid_flat, 0.0, 1.0)
    Z = thermal_erode(Z, cell, steps=6, talus_deg=36.0, rate=0.18, cliff_protect=protect)

    # Smooth outer perimeter taper below outer valley floor
    edge_x = smoothstep(178.0, 218.0, np.abs(X))
    edge_yf = smoothstep(-156.0, -194.0, Y)
    edge_yb = smoothstep(206.0, 244.0, Y)
    border = np.clip(edge_x + edge_yf + edge_yb, 0.0, 1.0)
    Z = Z * (1.0 - border) + (-9.0) * border

    ob = build_grid_mesh("SM_Terrain_VillageSpur", X, Y, Z, col_hero, mat=mat_hero, store_env_attrs=True)
    return ob, (x_lin, y_lin, Z)


# ---------------------------------------------------------------------------
# 3. Sharp Angular Granite Rock-Wedge Formations (ZERO Bulbous Potatoes!)
# ---------------------------------------------------------------------------
def create_angular_granite_slab(name, seed, sx=18.0, sy=16.0, sz=22.0, mat=None):
    """Build a sharp, angular, wedged granite cliff outcrop from a low-subdiv faceted rock shell.

    Uses sharp planar rock cleavage cuts + angled stratified wedge geometry (triangular/slanted crag nose
    sloping back into the cliff wall) so formations read as authentic fractured bedrock rather than blobs!
    """
    rng = np.random.default_rng(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)  # 1,280 crisp tris

    off = Vector((float(rng.uniform(-40, 40)), float(rng.uniform(-40, 40)), float(rng.uniform(-40, 40))))

    # Aggressive planar cleavage cuts to sculpt razor-crisp angular granite rock faces!
    planes = []
    for _ in range(11):
        n = Vector((float(rng.normal()), float(rng.normal()), float(rng.uniform(-0.4, 0.85)))).normalized()
        d = float(rng.uniform(0.46, 0.78))
        planes.append((n, d))

    for v in bm.verts:
        p = v.co.copy()
        # Wedge profile: tapers cleanly toward front-top crag edge (-y, +z) and broadens into rear-base (+y, -z)
        # so it seats like a sharp fractured rock buttress emerging out of the cliff face!
        if p.z > 0.0:
            wedge = max(0.32, 1.0 - 0.58 * p.z)
            p.x *= wedge
            p.y = p.y * wedge + 0.35 * p.z  # leans back INTO the cliff!
        else:
            flare = 1.0 + (-p.z) * 0.45
            p.x *= flare
            p.y *= flare

        # Hard angular cleavage cuts (real granite dihedral edges!)
        for n, d in planes:
            dot = p.dot(n)
            if dot > d:
                p -= n * (dot - d) * 0.90

        # Sharp ridged 3D rock ledges
        q = Vector((p.x * 2.4, p.y * 2.4, p.z * 1.6)) + off
        r1 = 1.0 - abs(mnoise.noise(q))
        r2 = mnoise.fractal(Vector((p.x * 1.4, p.y * 1.4, p.z * 3.8)) + off * 1.5, 0.85, 2.1, 3)
        p += p.normalized() * (r1 * 0.16 + r2 * 0.10)

        v.co = Vector((p.x * sx * 0.5, p.y * sy * 0.5, p.z * sz * 0.5))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()

    # Crisp angular rock shading (sharp edges > 32 deg so granite facets catch moonlight sharply!)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), dtype=bool))
    bm2 = bmesh.new()
    bm2.from_mesh(me)
    sh_idx = [e.index for e in bm2.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(32.0)]
    bm2.free()
    sh_attr = me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    sh_vals = np.zeros(len(me.edges), dtype=bool)
    if sh_idx:
        sh_vals[sh_idx] = True
    sh_attr.data.foreach_set("value", sh_vals)
    me.update()

    if mat is not None:
        me.materials.append(mat)
    return me


def build_fused_cliff_rocks(col_hero, col_src, mat_crag):
    specs = [
        ("SM_CliffSlab_Src_A", 117, 22.0, 20.0, 26.0),
        ("SM_CliffSlab_Src_B", 229, 26.0, 22.0, 22.0),
        ("SM_CliffSlab_Src_C", 347, 18.0, 18.0, 28.0),
        ("SM_CliffSlab_Src_D", 463, 28.0, 24.0, 18.0),
        ("SM_CliffSlab_Src_E", 571, 16.0, 16.0, 16.0),
    ]
    meshes = []
    for name, sd, sx, sy, sz in specs:
        me = create_angular_granite_slab(name, sd, sx, sy, sz, mat=mat_crag)
        src = bpy.data.objects.new(name, me)
        col_src.objects.link(src)
        meshes.append(me)

    # Tucked DEEPLY into the lower-mid cliff toes, waterfall flanks & gorge floor as sharp angular bedrock spurs!
    # Never protruding above the cliff rim!
    # (x, y, z_center, yaw_deg, pitch_deg, roll_deg, sx, sy, sz, idx)
    placements = [
        # --- Primary Waterfall Flanking Angular Cliff Spurs (tightly fused INTO cliff face!) ---
        (-26.0, -25.0, 15.0,  14.0, 10.0, -5.0, 1.15, 1.05, 1.12, 0),
        (-39.0, -22.0, 14.5, -20.0,  8.0,  6.0, 1.20, 1.08, 1.05, 1),
        (  0.0, -27.5, 15.0,  18.0,  9.0,  4.0, 1.08, 1.02, 1.10, 2),
        ( 13.0, -32.5, 14.0, -16.0,  7.0, -6.0, 1.15, 1.05, 1.02, 0),

        # --- Western Cliff Base & Craggy Spur Ribs ---
        (-54.0, -19.0, 15.0,  12.0,  8.0, -4.0, 1.24, 1.10, 1.08, 3),
        (-69.0, -15.0, 14.5, -24.0,  9.0,  5.0, 1.18, 1.08, 1.08, 0),
        (-84.0,  -9.0, 13.5,  26.0,  8.0, -5.0, 1.25, 1.10, 1.02, 1),
        (-98.0,  -1.0, 11.5, -15.0,  7.0,  4.0, 1.22, 1.08, 0.95, 3),

        # --- Near Foreground Waterfall Chasm & Right Overlook Cliff Toe ---
        ( 22.0, -45.0, 14.0,  28.0,  9.0, -5.0, 1.04, 0.98, 1.02, 2),
        ( 46.0, -57.0, 14.5, -28.0,  8.0,  5.0, 1.14, 1.05, 1.04, 0),
        ( 51.0, -73.0, 14.5, -16.0,  9.0, -4.0, 1.18, 1.08, 1.02, 1),
        ( 58.0, -89.0, 14.0,  20.0,  7.0,  6.0, 1.22, 1.08, 0.98, 3),

        # --- Low Broad Bedrock Talus Reefs at Cliff Toes (no isolated round eggs!) ---
        (-28.0, -42.0,  1.0,  42.0,  4.0,  8.0, 1.45, 1.25, 0.48, 4),
        ( -2.0, -44.0,  0.5, -36.0,  4.0, -7.0, 1.40, 1.20, 0.45, 4),
        (-60.0, -34.0,  1.5,  55.0,  4.0,  6.0, 1.50, 1.30, 0.52, 3),
        ( 28.0, -76.0,  1.0, -28.0,  4.0, -6.0, 1.42, 1.22, 0.46, 4),
    ]

    created = []
    for i, (x, y, zc, yaw, pit, rol, sx, sy, sz, idx) in enumerate(placements, start=1):
        me = meshes[idx]
        ob = bpy.data.objects.new(f"SM_CliffRock_{i:02d}", me)
        ob.location = (x, y, zc)
        ob.rotation_euler = (math.radians(pit), math.radians(rol), math.radians(yaw))
        ob.scale = (sx, sy, sz)
        col_hero.objects.link(ob)
        created.append(ob)

    return created


# ---------------------------------------------------------------------------
# 4. Rugged Craggy Alpine Mountain Ranges (GEN_00 Skyline!) + Sculpted Foothills
# ---------------------------------------------------------------------------
def build_alpine_mountain_range(name, col, mat, center_xy, length, depth, rot_deg,
                                profile_knots, base_z=-24.0, res_u=140, res_v=80, seed=10,
                                crag_amp=0.28):
    u_lin = np.linspace(-length * 0.5, length * 0.5, res_u)
    v_lin = np.linspace(-depth * 0.5, depth * 0.5, res_v)
    U, V = np.meshgrid(u_lin, v_lin)
    un = U / (length * 0.5)

    ku = np.array([k[0] for k in profile_knots], dtype=np.float64)
    kh = np.array([k[1] for k in profile_knots], dtype=np.float64)
    kw = np.array([k[2] for k in profile_knots], dtype=np.float64)
    crest_h = np.interp(un, ku, kh)
    ridge_w = np.interp(un, ku, kw) * (depth * 0.5)

    spine_v = (
        fbm_2d(U * 0.004 + seed, np.zeros_like(U) + seed * 0.25, octaves=3, seed=seed + 5) * (depth * 0.20)
        + np.sin(un * math.pi * 2.3 + seed) * (depth * 0.07)
    )
    dv = np.abs(V - spine_v)

    warp_u = fbm_2d(U * 0.0065 + seed, V * 0.0065 - seed, octaves=3, seed=seed + 17) * (length * 0.075)
    warp_v = fbm_2d(U * 0.0065 - seed, V * 0.0065 + seed, octaves=3, seed=seed + 29) * (depth * 0.095)
    Uw = U + warp_u
    Vw = V + warp_v

    dn = dv / np.maximum(ridge_w, 42.0)
    freq_base = 0.011 * (860.0 / max(length, 320.0))
    spurs = ridged_2d(Uw * freq_base + seed, Vw * (freq_base * 0.85), octaves=6, sharp=1.38, seed=seed + 41)
    crags = fbm_2d(Uw * (freq_base * 3.4) - seed, Vw * (freq_base * 3.4), octaves=5, seed=seed + 77)
    sub_ridges = ridged_2d(Uw * (freq_base * 2.2) + seed, Vw * (freq_base * 2.2), octaves=4, sharp=1.32, seed=seed + 111)
    broad_var = fbm_2d(Uw * (freq_base * 0.55), Vw * (freq_base * 0.55), octaves=4, seed=seed + 93)

    eff_dn = dn / (0.86 + 0.42 * spurs)
    ridge_shape = np.power(np.clip(1.0 / (1.0 + 1.48 * eff_dn * eff_dn), 0.0, 1.0), 1.25)

    mod = 0.84 + crag_amp * spurs + (crag_amp * 0.34) * sub_ridges + 0.14 * crags + 0.11 * broad_var
    H = crest_h * ridge_shape * mod

    edge_u = 1.0 - smoothstep(0.80, 0.99, np.abs(un))
    edge_v = 1.0 - smoothstep(0.68, 0.99, np.abs(V) / (depth * 0.5))
    Z = base_z + np.maximum(H, 0.0) * edge_u * edge_v

    rad = math.radians(rot_deg)
    c, s = math.cos(rad), math.sin(rad)
    WX = center_xy[0] + U * c - V * s
    WY = center_xy[1] + U * s + V * c

    return build_grid_mesh(name, WX, WY, Z, col, mat=mat, store_env_attrs=True)


def build_alpine_skyline_and_ring(col_mtn, mat_mtn, mat_gorge):
    objs = []

    # Pulled back ~30 m along foreground-right cliff overlook & panned slightly leftward so:
    # - Far-left misty western spires frame U ≈ 0.00..0.12
    # - Deep swirling misty gorge opens generously across bottom-left U ≈ 0.00..0.46, V ≈ 0.00..0.34
    # - Entire village spur sweeps diagonally across U ≈ 0.08..0.88, V ≈ 0.32..0.72
    # - Primary waterfall chute lands at U ≈ 0.43, V ≈ 0.35; near waterfall at U ≈ 0.63, V ≈ 0.18
    # - Foreground right overlook terrace anchors lower-right U ≈ 0.72..1.00, V ≈ 0.00..0.32!
    cam_pos = Vector((66.0, -138.0, 56.0))
    cam_target = Vector((-24.0, 14.0, 42.0))
    fwd = (cam_target - cam_pos)
    fwd.z = 0.0
    fwd.normalize()
    right = Vector((fwd.y, -fwd.x, 0.0)).normalized()
    yaw_align = math.degrees(math.atan2(right.y, right.x))

    def cam_xy(dist_fwd, off_right):
        p = cam_pos + fwd * dist_fwd + right * off_right
        return (p.x, p.y)

    # --- LAYER 1: Near-Mid Brooding Craggy Alpine Spine (D = 580 m) ---
    objs.append(build_alpine_mountain_range(
        "SM_Alpine_L1_NearSpine", col_mtn, mat_mtn,
        center_xy=cam_xy(580.0, 48.0),
        length=1040.0, depth=480.0, rot_deg=yaw_align - 3.0,
        profile_knots=[
            (-1.00,   0.0, 0.38),
            (-0.74,  38.0, 0.42),  # wide serene open sky notch beneath & right of the Moon!
            (-0.56,  92.0, 0.48),
            (-0.40, 162.0, 0.56),  # BOLD CRAGGY LEFT SENTINEL PEAK (U ≈ 0.23..0.28, cleanly right of Moon!)
            (-0.26, 140.0, 0.54),  # rugged mountain saddle
            (-0.10, 174.0, 0.56),  # mid-left granite shoulder
            ( 0.05, 192.0, 0.58),  # flanking crag ridge
            ( 0.17, 214.0, 0.60),  # HERO CENTER-UPPER CROWN MASSIF (U ≈ 0.54, V ≈ 0.94!)
            ( 0.34, 186.0, 0.56),  # eastern cleft saddle
            ( 0.56, 240.0, 0.60),  # rising upper-right mountain ridge
            ( 0.84, 285.0, 0.62),  # sweeps majestically off top-right frame!
            ( 1.00,  75.0, 0.44),
        ],
        base_z=-20.0, res_u=144, res_v=80, seed=21, crag_amp=0.26,
    ))

    # --- LAYER 2: Mid-Far Misty Overlapping Alpine Range (D = 960 m) ---
    # Frames far-left edge (U ≈ 0.00..0.10, V ≈ 0.58..0.72) then drops cleanly into Moon Sky Notch (U ≈ 0.12..0.20)!
    objs.append(build_alpine_mountain_range(
        "SM_Alpine_L2_MidFar_MistyRange", col_mtn, mat_mtn,
        center_xy=cam_xy(960.0, -165.0),
        length=1840.0, depth=600.0, rot_deg=yaw_align + 3.0,
        profile_knots=[
            (-1.00,   0.0, 0.38),
            (-0.84, 248.0, 0.54),  # Far-left misty jagged crags framing left edge (U ≈ 0.01..0.09, V ≈ 0.70!)
            (-0.69, 205.0, 0.50),  # Secondary misty far-left spire
            (-0.48,  82.0, 0.46),  # SERENE OPEN MOON SKY NOTCH (U ≈ 0.12..0.20, V ≈ 0.54!)
            (-0.30, 128.0, 0.50),
            (-0.08, 202.0, 0.55),  # Layered misty ridge behind Left Sentinel
            ( 0.18, 246.0, 0.57),  # Misty shoulder behind center-left
            ( 0.44, 276.0, 0.58),  # Distant massif behind Center Crown
            ( 0.74, 342.0, 0.60),
            ( 1.00,  80.0, 0.44),
        ],
        base_z=-24.0, res_u=140, res_v=66, seed=87, crag_amp=0.25,
    ))

    # --- LAYER 3: Distant Horizon Ethereal Mountain Silhouettes (D = 1,500 m) ---
    objs.append(build_alpine_mountain_range(
        "SM_Alpine_L3_FarHorizon_Range", col_mtn, mat_mtn,
        center_xy=cam_xy(1500.0, -270.0),
        length=2450.0, depth=660.0, rot_deg=yaw_align - 2.0,
        profile_knots=[
            (-1.00,   0.0, 0.38),
            (-0.78, 255.0, 0.52),
            (-0.48, 140.0, 0.48),
            (-0.18, 220.0, 0.54),
            ( 0.22, 295.0, 0.56),
            ( 0.64, 380.0, 0.58),
            ( 1.00,  80.0, 0.44),
        ],
        base_z=-28.0, res_u=104, res_v=44, seed=131, crag_amp=0.22,
    ))

    # --- 360-DEGREE ENCIRCLING SIDE & REAR VALLEY RANGES (for Aerial 3/4 & Ground Exploration) ---
    ring_specs = [
        ("SM_Alpine_Ring_West", cam_xy(180.0, -640.0), 1020.0, 560.0, yaw_align + 68.0,
         [(-1.0, 0, 0.38), (-0.55, 170, 0.54), (-0.05, 205, 0.56), (0.50, 175, 0.54), (1.0, 0, 0.38)], 163),
        ("SM_Alpine_Ring_East", cam_xy(170.0, 620.0), 1040.0, 560.0, yaw_align - 64.0,
         [(-1.0, 0, 0.38), (-0.50, 210, 0.55), (0.08, 255, 0.58), (0.55, 200, 0.54), (1.0, 0, 0.38)], 191),
        ("SM_Alpine_Ring_South", cam_xy(-700.0, -40.0), 1820.0, 620.0, yaw_align + 180.0,
         [(-1.0, 0, 0.38), (-0.65, 190, 0.54), (-0.18, 155, 0.52), (0.28, 205, 0.56), (0.72, 180, 0.54), (1.0, 0, 0.38)], 227),
    ]
    for nm, cxy, ln, dp, rdeg, knots, sd in ring_specs:
        objs.append(build_alpine_mountain_range(nm, col_mtn, mat_mtn, cxy, ln, dp, rdeg, knots,
                                                base_z=-26.0, res_u=76, res_v=42, seed=sd, crag_amp=0.24))

    # --- SCULPTED ROLLING OUTER VALLEY FOOTHILLS & RIVER CANYON BASIN (eliminates flat plain in Aerial 3/4!) ---
    res_b = 73
    bx = np.linspace(-1950.0, 1950.0, res_b)
    by = np.linspace(-1950.0, 1950.0, res_b)
    BX, BY = np.meshgrid(bx, by)
    rad_dist = np.hypot(BX, BY)
    foothill_mask = smoothstep(235.0, 520.0, rad_dist)
    # Keep a low winding valley river canyon open to the south-west (-X, -Y)
    valley_ch = 1.0 - 0.72 * gaussian_2d(BX, BY, -320.0, -260.0, 260.0, 520.0, rot_deg=35.0)
    foothills = (
        ridged_2d(BX * 0.0032, BY * 0.0032, octaves=4, sharp=1.35, seed=251) * 58.0
        + fbm_2d(BX * 0.0065, BY * 0.0065, octaves=3, seed=269) * 18.0
    ) * foothill_mask * valley_ch
    BZ = -10.0 + foothills - 16.0 * (1.0 - smoothstep(165.0, 255.0, rad_dist))
    objs.append(build_grid_mesh("SM_Valley_OuterBasin", BX, BY, BZ, col_mtn, mat=mat_gorge, store_env_attrs=False))

    return objs, (cam_pos, cam_target, fwd, right)


# ---------------------------------------------------------------------------
# 5. Blockout Cameras, Moonlit Sky, Rim Key & Volumetric Mist
# ---------------------------------------------------------------------------
def build_blockout_lighting_and_cameras(col_lgt, col_cam, mats, cam_basis):
    cam_pos, cam_target, fwd, right = cam_basis

    cam_obj = bpy.data.objects.get("CAM_Hero_GEN00_Benchmark")
    if cam_obj is None:
        cd = bpy.data.cameras.new("CAM_Hero_GEN00_Benchmark_Data")
        cam_obj = bpy.data.objects.new("CAM_Hero_GEN00_Benchmark", cd)
        col_cam.objects.link(cam_obj)
    cam_data = cam_obj.data
    cam_data.lens = 30.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.25
    cam_data.clip_end = 5000.0
    cam_obj.location = cam_pos
    cam_obj.rotation_euler = (cam_target - cam_pos).normalized().to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj

    if os.path.exists(REF_GEN00):
        img = bpy.data.images.get("REF_GEN_00_Hero_Benchmark") or bpy.data.images.load(REF_GEN00, check_existing=True)
        img.name = "REF_GEN_00_Hero_Benchmark"
        cam_data.show_background_images = True
        if len(cam_data.background_images) == 0:
            bg_img = cam_data.background_images.new()
            bg_img.image = img
            bg_img.alpha = 0.28
            bg_img.display_depth = "FRONT"
            bg_img.frame_method = "FIT"
            bg_img.show_background_image = False

    cam3q = bpy.data.objects.get("CAM_Review_Aerial_3Q")
    if cam3q is None:
        cd3q = bpy.data.cameras.new("CAM_Review_Aerial_3Q_Data")
        cam3q = bpy.data.objects.new("CAM_Review_Aerial_3Q", cd3q)
        col_cam.objects.link(cam3q)
    cam3q.data.lens = 28.0
    cam3q.data.clip_start = 0.5
    cam3q.data.clip_end = 5000.0
    cam3q.location = Vector((-198.0, -238.0, 158.0))
    cam3q.rotation_euler = (Vector((-4.0, 14.0, 36.0)) - cam3q.location).normalized().to_track_quat("-Z", "Y").to_euler()

    # Moonlit Indigo Sky Dome matching GEN_00
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("W_MountainVillage_Base")
        bpy.context.scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    w_out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.10

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    ramp_sky = nt.nodes.new("ShaderNodeValToRGB")
    elts = ramp_sky.color_ramp.elements
    elts[0].position = 0.0
    elts[0].color = (0.19, 0.30, 0.50, 1.0)
    elts[1].position = 0.16
    elts[1].color = (0.045, 0.100, 0.240, 1.0)
    e2 = ramp_sky.color_ramp.elements.new(0.42)
    e2.color = (0.012, 0.028, 0.088, 1.0)
    nt.links.new(sep.outputs["Z"], ramp_sky.inputs["Fac"])

    mp_cld = nt.nodes.new("ShaderNodeMapping")
    mp_cld.inputs["Scale"].default_value = (1.1, 1.1, 3.4)
    nt.links.new(tc.outputs["Generated"], mp_cld.inputs["Vector"])
    nz_cld = nt.nodes.new("ShaderNodeTexNoise")
    nz_cld.inputs["Scale"].default_value = 4.0
    nz_cld.inputs["Detail"].default_value = 7.0
    nz_cld.inputs["Roughness"].default_value = 0.58
    nt.links.new(mp_cld.outputs["Vector"], nz_cld.inputs["Vector"])

    cld_mask = nt.nodes.new("ShaderNodeMapRange")
    cld_mask.clamp = True
    cld_mask.inputs["From Min"].default_value = 0.49
    cld_mask.inputs["From Max"].default_value = 0.74
    cld_mask.inputs["To Max"].default_value = 0.46
    nt.links.new(nz_cld.outputs["Fac"], cld_mask.inputs["Value"])

    horiz_mask = nt.nodes.new("ShaderNodeMapRange")
    horiz_mask.clamp = True
    horiz_mask.inputs["From Min"].default_value = 0.01
    horiz_mask.inputs["From Max"].default_value = 0.12
    nt.links.new(sep.outputs["Z"], horiz_mask.inputs["Value"])

    cld_fin = nt.nodes.new("ShaderNodeMath")
    cld_fin.operation = "MULTIPLY"
    nt.links.new(cld_mask.outputs["Result"], cld_fin.inputs[0])
    nt.links.new(horiz_mask.outputs["Result"], cld_fin.inputs[1])

    mix_sky = nt.nodes.new("ShaderNodeMix")
    mix_sky.data_type = "RGBA"
    mix_sky.inputs[7].default_value = (0.44, 0.56, 0.78, 1.0)
    nt.links.new(cld_fin.outputs["Value"], mix_sky.inputs[0])
    nt.links.new(ramp_sky.outputs["Color"], mix_sky.inputs[6])
    nt.links.new(mix_sky.outputs[2], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], w_out.inputs["Surface"])

    # Moon Key & Soft Fill
    sun_data = bpy.data.lights.new("LGT_Blockout_MoonKey_Data", type="SUN")
    sun_data.energy = 3.5
    sun_data.color = (0.74, 0.86, 1.0)
    sun_data.angle = math.radians(1.5)
    sun_obj = bpy.data.objects.new("LGT_Blockout_MoonKey", sun_data)
    sun_dir = (right * 0.66 - fwd * 0.38 + Vector((0.0, 0.0, -0.60))).normalized()
    sun_obj.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()
    sun_obj.location = (0.0, 0.0, 200.0)
    col_lgt.objects.link(sun_obj)

    fill_data = bpy.data.lights.new("LGT_Blockout_SkyFill_Data", type="SUN")
    fill_data.energy = 0.52
    fill_data.color = (0.38, 0.54, 0.88)
    fill_data.use_shadow = False
    fill_obj = bpy.data.objects.new("LGT_Blockout_SkyFill", fill_data)
    fill_dir = (-right * 0.35 + fwd * 0.65 + Vector((0.0, 0.0, -0.65))).normalized()
    fill_obj.rotation_euler = fill_dir.to_track_quat("-Z", "Y").to_euler()
    fill_obj.location = (0.0, 0.0, 140.0)
    col_lgt.objects.link(fill_obj)

    # Visual Moon Anchor Sphere at exact GEN_00 position (U=0.16, V=0.89)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=42.0)
    me_moon = bpy.data.meshes.new("REF_Blockout_MoonDisc_Mesh")
    bm.to_mesh(me_moon)
    bm.free()
    me_moon.polygons.foreach_set("use_smooth", np.ones(len(me_moon.polygons), dtype=bool))
    m_moon = bpy.data.materials.get("M_Blockout_MoonDisc") or bpy.data.materials.new("M_Blockout_MoonDisc")
    nt_m = m_moon.node_tree
    nt_m.nodes.clear()
    mo = nt_m.nodes.new("ShaderNodeOutputMaterial")
    em = nt_m.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.90, 0.95, 1.0, 1.0)
    em.inputs["Strength"].default_value = 4.6
    nt_m.links.new(em.outputs["Emission"], mo.inputs["Surface"])
    me_moon.materials.append(m_moon)

    bpy.context.view_layer.update()
    frame = cam_data.view_frame(scene=bpy.context.scene)
    tr, br, bl, tl = frame[0], frame[1], frame[2], frame[3]
    u_m, v_m = 0.16, 0.89
    local_dir = bl.lerp(br, u_m).lerp(tl.lerp(tr, u_m), v_m).normalized()
    world_dir = (cam_obj.matrix_world.to_3x3() @ local_dir).normalized()
    moon_ob = bpy.data.objects.new("REF_Blockout_MoonDisc", me_moon)
    moon_ob.location = cam_pos + world_dir * 2200.0
    moon_ob.visible_shadow = False
    col_lgt.objects.link(moon_ob)

    # Smooth Volumetric Mist Boxes (deep gorge + rear mountain saddle)
    bm_v = bmesh.new()
    bmesh.ops.create_cube(bm_v, size=1.0)
    me_v = bpy.data.meshes.new("FX_Blockout_GorgeMistVol_Mesh")
    bm_v.to_mesh(me_v)
    bm_v.free()
    me_v.materials.append(mats["mist_vol"])

    vol1 = bpy.data.objects.new("FX_Blockout_GorgeMistVol", me_v)
    vol1.location = (-54.0, -76.0, 14.0)
    vol1.scale = (440.0, 260.0, 48.0)
    vol1.display_type = "WIRE"
    col_lgt.objects.link(vol1)

    vol2 = bpy.data.objects.new("FX_Blockout_RearSaddleMistVol", me_v)
    vol2.location = (-20.0, 210.0, 56.0)
    vol2.scale = (820.0, 290.0, 95.0)
    vol2.display_type = "WIRE"
    col_lgt.objects.link(vol2)

    return cam_obj, cam3q


# ---------------------------------------------------------------------------
# Main Runner
# ---------------------------------------------------------------------------
def run():
    col_hero = ensure_collection("01_Terrain_Hero")
    col_mtn = ensure_collection("02_Terrain_Mountains")
    col_lgt = ensure_collection("08_Lighting_Atmosphere")
    col_cam = ensure_collection("09_Cameras")
    col_src = ensure_collection("99_Source_Assets_Hidden", hide=True)

    clear_collection_objects(["01_Terrain_Hero", "02_Terrain_Mountains", "08_Lighting_Atmosphere", "99_Source_Assets_Hidden"])

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.volumetric_tile_size = "4"
    scene.eevee.volumetric_end = 1500.0
    scene.eevee.taa_render_samples = 32
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 75

    mats = build_blockout_materials()
    spur_ob, grid_data = build_hero_village_spur(col_hero, mats["hero"])
    crags = build_fused_cliff_rocks(col_hero, col_src, mats["crag"])
    mtn_objs, cam_basis = build_alpine_skyline_and_ring(col_mtn, mats["mountain"], mats["gorge"])
    cam_hero, cam_3q = build_blockout_lighting_and_cameras(col_lgt, col_cam, mats, cam_basis)

    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.context.view_layer.update()

    def proj(pt):
        co = world_to_camera_view(scene, cam_hero, Vector(pt))
        return [round(co.x, 3), round(co.y, 3), round(co.z, 1)]

    telemetry = {
        "grand_hall_plateau": proj((-10.0, 42.0, 61.0)),
        "main_waterfall_lip": proj((-12.0, -31.0, 37.0)),
        "near_waterfall_lip": proj((32.0, -64.0, 36.5)),
        "west_cliff_nose": proj((-84.0, -10.0, 37.5)),
        "foreground_overlook": proj((64.0, -90.0, 38.0)),
        "moon_disc": proj(bpy.data.objects["REF_Blockout_MoonDisc"].location),
    }

    os.makedirs(os.path.dirname(CHECKPOINT_OUT), exist_ok=True)
    os.makedirs(os.path.dirname(CHECKPOINT_BAK), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=CHECKPOINT_OUT)
    try:
        bpy.ops.file.make_paths_relative()
    except Exception:
        pass
    bpy.ops.wm.save_as_mainfile(filepath=CHECKPOINT_OUT)
    bpy.ops.wm.save_as_mainfile(filepath=CHECKPOINT_BAK, copy=True)

    unique_meshes = set()
    unique_tris = 0
    total_eval_tris = 0
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            t = sum(len(p.vertices) - 2 for p in ob.data.polygons)
            total_eval_tris += t
            if ob.data.name not in unique_meshes:
                unique_meshes.add(ob.data.name)
                unique_tris += t

    summary = {
        "checkpoint": CHECKPOINT_OUT,
        "checkpoint_mb": round(os.path.getsize(CHECKPOINT_OUT) / (1024 * 1024), 2),
        "objects_total": len(bpy.data.objects),
        "meshes_unique": len(unique_meshes),
        "unique_tris": unique_tris,
        "total_scene_tris": total_eval_tris,
        "hero_spur_dims": [round(d, 1) for d in spur_ob.dimensions],
        "cliff_rocks_count": len(crags),
        "alpine_ranges_count": len(mtn_objs),
        "cam_projections_uv_dist": telemetry,
        "stats": scene.statistics(bpy.context.view_layer),
    }
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    run()
