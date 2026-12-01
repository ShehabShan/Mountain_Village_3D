"""Phase 0 — Clean Initial Blender 5.3 Project Checkpoint Setup.

Establishes:
- Metric real-world units (1.0 m)
- AgX color management (16:9 1920x1080 matching GEN_00 aspect ratio)
- Memory-safe EEVEE interactive defaults + pre-configured Cycles CPU + OIDN settings
- Studio Master Collection Hierarchy (zero terrain or village meshes in Phase 0)
- World-origin & human-scale (1.75 m) non-renderable guide empties
- Hero benchmark camera (CAM_Hero_GEN00_Benchmark) with GEN_00 reference overlay attached
- Clean save + versioned backup + scene_audit.py verification
"""

import json
import math
import os
import sys
import bpy

PROJECT_ROOT = r"c:\Users\Fang Yuan\Documents\Mountain_Village_3D\Mountain_Village_Project"
REF_GEN00 = r"c:\Users\Fang Yuan\Documents\Mountain_Village_3D\GENERATED_CONCEPT_REFERENCES\GEN_00_Hero_Moonlit_Village_Panorama.png"
MASTER_BLEND = os.path.join(PROJECT_ROOT, "blend", "scenes", "MV_Master_v000_Phase0_Init.blend")
BACKUP_BLEND = os.path.join(PROJECT_ROOT, "blend", "backups", "MV_Master_v000_Phase0_Init_backup.blend")
AUDIT_JSON = os.path.join(PROJECT_ROOT, "qa", "phase0_scene_audit.json")
SKILLS_DIR = r"c:\Users\Fang Yuan\Documents\Mountain_Village_3D\.agents\skills"

COLLECTIONS = [
    ("00_Ref_Scale", False),
    ("01_Terrain_Hero", False),
    ("02_Terrain_Mountains", False),
    ("03_Water_Features", False),
    ("04_Arch_Hero_Landmarks", False),
    ("05_Arch_Village_Districts", False),
    ("06_Vegetation_Nature", False),
    ("07_Props_Dressing", False),
    ("08_Lighting_Atmosphere", False),
    ("09_Cameras", False),
    ("99_Source_Assets_Hidden", True),
]


def setup_phase0():
    scene = bpy.context.scene
    scene.name = "Scene_MountainVillage"

    # Only clear default startup objects if this is an unsaved default file
    if not bpy.data.filepath:
        for ob_name in ("Cube", "Light", "Camera"):
            ob = bpy.data.objects.get(ob_name)
            if ob is not None:
                bpy.data.objects.remove(ob, do_unlink=True)
        # Remove empty default "Collection" if present
        def_col = bpy.data.collections.get("Collection")
        if def_col is not None and len(def_col.objects) == 0 and len(def_col.children) == 0:
            if def_col.name in scene.collection.children:
                scene.collection.children.unlink(def_col)
            bpy.data.collections.remove(def_col)

    # 1. Units (Metric, 1 unit = 1 m)
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"

    # 2. Render Resolution & Timeline (16:9 matching GEN_00 1672x941)
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 50  # fast preview default; 100% for milestone/final renders
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 120
    scene.frame_current = 1

    # 3. Color Management (AgX + sRGB)
    scene.display_settings.display_device = "sRGB"
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError:
        pass
    # Check available looks cleanly
    valid_looks = [i.identifier for i in scene.view_settings.bl_rna.properties["look"].enum_items]
    for candidate in ("AgX - Medium High Contrast", "AgX - Base Contrast", "None"):
        try:
            scene.view_settings.look = candidate
            break
        except TypeError:
            continue
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    # 4. Render Engines: EEVEE interactive (512 MB iGPU safe) + Cycles CPU pre-configured
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass

    # Tune EEVEE conservatively for 512 MB Vega iGPU
    eevee = scene.eevee
    if hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = 32
    if hasattr(eevee, "taa_samples"):
        eevee.taa_samples = 8
    if hasattr(eevee, "volumetric_tile_size"):
        eevee.volumetric_tile_size = "4"
    if hasattr(eevee, "volumetric_end"):
        eevee.volumetric_end = 1500.0
    if hasattr(eevee, "shadow_pool_size"):
        try:
            eevee.shadow_pool_size = "256"
        except Exception:
            pass

    # Pre-configure Cycles CPU (Ryzen 5 5600G, 12 threads) for memory-safe final stills
    cyc = scene.cycles
    cyc.device = "CPU"
    cyc.use_adaptive_sampling = True
    cyc.adaptive_threshold = 0.025
    cyc.samples = 96
    cyc.use_denoising = True
    if hasattr(cyc, "denoiser"):
        try:
            cyc.denoiser = "OPENIMAGEDENOISE"
        except TypeError:
            pass
    if hasattr(cyc, "denoising_input_passes"):
        try:
            cyc.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        except TypeError:
            pass
    if hasattr(cyc, "use_light_tree"):
        cyc.use_light_tree = True
    cyc.max_bounces = 8
    cyc.diffuse_bounces = 3
    cyc.glossy_bounces = 3
    cyc.transmission_bounces = 6
    cyc.volume_bounces = 1
    cyc.transparent_max_bounces = 8
    cyc.sample_clamp_indirect = 8.0
    if hasattr(scene.render, "use_persistent_data"):
        scene.render.use_persistent_data = False  # Keep RAM low on 7.4 GB host

    # 5. Master Collection Hierarchy
    col_map = {}
    for col_name, hide_all in COLLECTIONS:
        col = bpy.data.collections.get(col_name)
        if col is None:
            col = bpy.data.collections.new(col_name)
            scene.collection.children.link(col)
        elif col.name not in scene.collection.children:
            scene.collection.children.link(col)
        if hide_all:
            col.hide_render = True
            col.hide_viewport = True
        col_map[col_name] = col

    # 6. World Setup (Clean neutral night-sky base placeholder, ready for Phase 6 lighting)
    world = bpy.data.worlds.get("W_MountainVillage_Base")
    if world is None:
        world = bpy.data.worlds.new("W_MountainVillage_Base")
    scene.world = world
    nt = world.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    if bg is not None:
        # Subtle deep slate-indigo twilight tone matching GEN_00 palette
        bg.inputs["Color"].default_value = (0.015, 0.028, 0.065, 1.0)
        bg.inputs["Strength"].default_value = 0.6

    # 7. Scale & World-Origin Calibration Guides (Empties only — zero meshes in Phase 0)
    col_ref = col_map["00_Ref_Scale"]

    origin_empty = bpy.data.objects.get("REF_WorldOrigin_Compass")
    if origin_empty is None:
        origin_empty = bpy.data.objects.new("REF_WorldOrigin_Compass", None)
        col_ref.objects.link(origin_empty)
    origin_empty.empty_display_type = "ARROWS"
    origin_empty.empty_display_size = 5.0
    origin_empty.location = (0.0, 0.0, 0.0)
    origin_empty.hide_render = True

    human_empty = bpy.data.objects.get("REF_HumanScale_1p75m")
    if human_empty is None:
        human_empty = bpy.data.objects.new("REF_HumanScale_1p75m", None)
        col_ref.objects.link(human_empty)
    human_empty.empty_display_type = "SINGLE_ARROW"
    human_empty.empty_display_size = 1.75
    human_empty.location = (2.0, 0.0, 0.0)
    human_empty.hide_render = True

    # 8. Permanent Benchmark Camera (GEN_00 Framing Anchor)
    col_cam = col_map["09_Cameras"]
    cam_data = bpy.data.cameras.get("CAM_Hero_GEN00_Benchmark_Data")
    if cam_data is None:
        cam_data = bpy.data.cameras.new("CAM_Hero_GEN00_Benchmark_Data")
    cam_data.lens = 35.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 5000.0
    cam_data.show_passepartout = True
    cam_data.passepartout_alpha = 0.75

    cam_obj = bpy.data.objects.get("CAM_Hero_GEN00_Benchmark")
    if cam_obj is None:
        cam_obj = bpy.data.objects.new("CAM_Hero_GEN00_Benchmark", cam_data)
        col_cam.objects.link(cam_obj)
    # Initial elevated 3/4 overview vantage aimed at origin (refined in Phase 1 terrain blockout)
    cam_obj.location = (65.0, -95.0, 38.0)
    cam_obj.rotation_euler = (math.radians(74.0), 0.0, math.radians(34.0))
    scene.camera = cam_obj

    # Attach GEN_00 as a toggleable camera background reference image (opacity 0.30, hidden by default)
    if os.path.exists(REF_GEN00):
        img = bpy.data.images.get("REF_GEN_00_Hero_Benchmark")
        if img is None:
            img = bpy.data.images.load(REF_GEN00, check_existing=True)
            img.name = "REF_GEN_00_Hero_Benchmark"
        cam_data.show_background_images = True
        cam_data.background_images.clear()
        bg_img = cam_data.background_images.new()
        bg_img.image = img
        bg_img.alpha = 0.25
        bg_img.display_depth = "FRONT"
        bg_img.frame_method = "FIT"
        bg_img.show_background_image = False  # Toggle True in viewport when checking alignment

    # Purge any leftover orphan startup datablocks
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    # Save master checkpoint first so relative paths resolve properly
    os.makedirs(os.path.dirname(MASTER_BLEND), exist_ok=True)
    os.makedirs(os.path.dirname(BACKUP_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER_BLEND)

    # Convert external image reference path to relative and re-save
    try:
        bpy.ops.file.make_paths_relative()
    except Exception:
        pass
    bpy.ops.wm.save_as_mainfile(filepath=MASTER_BLEND)
    bpy.ops.wm.save_as_mainfile(filepath=BACKUP_BLEND, copy=True)

    # Run scene_audit.py from blender-scene-setup
    sys.path.insert(0, os.path.join(SKILLS_DIR, "blender-scene-setup", "scripts"))
    import scene_audit
    audit = scene_audit.run()
    os.makedirs(os.path.dirname(AUDIT_JSON), exist_ok=True)
    with open(AUDIT_JSON, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2, default=str)

    result = {
        "master_blend": MASTER_BLEND,
        "master_size_bytes": os.path.getsize(MASTER_BLEND),
        "backup_blend": BACKUP_BLEND,
        "backup_size_bytes": os.path.getsize(BACKUP_BLEND),
        "collections": [c.name for c in scene.collection.children],
        "objects": [(o.name, o.type, [c.name for c in o.users_collection]) for o in bpy.data.objects],
        "view_transform": scene.view_settings.view_transform,
        "look": scene.view_settings.look,
        "valid_looks_sample": valid_looks[:8],
        "engine": scene.render.engine,
        "audit": audit,
    }
    print(json.dumps(result, indent=2, default=str))
    return result


if __name__ == "__main__":
    setup_phase0()
