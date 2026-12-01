# Master Build Brief — Mountain Village 3D

**Project Root:** `c:\Users\Fang Yuan\Documents\Mountain_Village_3D\Mountain_Village_Project\`  
**Blender Version:** Blender `5.3.0` (Python `3.13.13`)  
**Visual Authority:** Exclusively `GENERATED_CONCEPT_REFERENCES/GEN_00`–`GEN_13`  
**Permanent Visual Benchmark:** `GEN_00_Hero_Moonlit_Village_Panorama.png`

---

## 1. Vision & Core Artistic Objectives

Build a **genuine, fully modeled, explorable 3D mountain village** that achieves—and aims to surpass—the cinematic beauty of `GEN_00` from aerial vistas while rewarding close-up, human-scale (`1.65 m` eye-level) exploration through its bridges, entrance gate, lantern-lit market street, cliffside stairways, open courtyard, and summit grand hall.

### Non-Negotiable Quality Standards
1. **True 3D Craftsmanship:** No flat facades, cardboard backdrops, or unmodeled backsides. Every building, eave underside, balcony, stair, bridge arch, and cliff retaining wall is solid, grounded 3D geometry.
2. **Organic Cliff & Mountain Integration:** Architecture anchors into steep craggy rock faces via stepped ashlar plinths, battered stone retaining walls, and braced cliff stilts—never floating or awkwardly clipping terrain.
3. **Disciplined `GEN_00` Identity with `GEN_01`–`GEN_13` Richness:** Preserve `GEN_00`'s dramatic moonlit indigo-and-amber palette, sweeping blue-slate upturned roofs, misty gorge depth, and dual waterfalls while integrating the richer architectural diversity, stone arch bridge, covered gorge bridge, watchtowers, blossom accents, bamboo groves, and lived-in street props from `GEN_01`–`GEN_13`.
4. **Permanent `GEN_00` Benchmark Gate:** Every phase ends with a documented visual comparison from `CAM_Hero_GEN00_Benchmark` (plus ground-level camera checks) evaluated against `GEN_00` on silhouette, architectural beauty, mountain integration, lighting/color harmony, atmosphere, and visual richness.

---

## 2. Spatial Master Plan & Real-World Scale (Metric: `1 unit = 1 m`)

All assets adhere to real-world architectural metrics (`blender-scene-setup` & `blender-environment-kits`):
- **Human eye height:** `1.65 m` (`1.75 m` reference guide)
- **Standard doorway:** `1.2 m × 2.2 m` (hero hall portals `2.4–3.2 m` wide)
- **Floor-to-floor story height:** `3.2–3.6 m` (residential/market), `4.2–5.0 m` (Grand Hall ground tier)
- **Modular snap grid:** `0.5 m` base grid (`2.0 m` / `3.0 m` / `4.0 m` structural timber bays)
- **Stair geometry:** `0.18 m` rise × `0.30 m` tread

### Vertical & District Topology (Synthesizing `GEN_00` + `GEN_01`–`GEN_13`)

| Zone / District | Approx. Elevation (Z) | Footprint & Role | Primary Reference Anchors |
|---|---|---|---|
| **0. Lower Valley River & Gorge Floor** | `0 m – 6 m` | Winding reflective mountain river, mossy boulders, waterfall plunge pools, dense valley mist pocket | `GEN_00`, `01`, `02`, `06`, `08`, `13` |
| **1. River Approach & Stone Arch Bridge** | `6 m – 14 m` | Humpbacked single-arch stone bridge spanning the river, flanked by sculptural blossom tree, cliff pines, and stone lanterns | `GEN_01`, `02`, `04`, `06`, `07`, `13` |
| **2. Main Entrance Gate & Outer Bastion** | `14 m – 20 m` | Grand 3-bay tiered timber & masonry gatehouse, banners, stepped stone approach, cliff-edge masonry bastion segments & Tapered Stone-Base Watchtowers | `GEN_02`, `03`, `04`, `05`, `06`, `11` |
| **3. Market Street & Craft Alley** | `18 m – 26 m` | Intimate curving flagstone street (`5–7 m` wide) lined with 2-story timber shopfronts, wooden stalls, carts, barrels, wall & hanging lanterns, framing an uphill landmark vista | `GEN_01`, `02`, `04`, `06`, `07`, `11` |
| **4. Foreground Overlook Veranda & Waterfall Promenade** | `24 m – 32 m` | Iconic `GEN_00` foreground-right 2-story dark timber gallery, heavy balustrade, pedestal post-lanterns & hanging lanterns; descends/connects directly onto the **Cliffside Stone Viaduct** spanning the **Two Hero Waterfalls** | `GEN_00`, `09`, `12`, `13` |
| **5. Mid-Level Open Courtyard & Cliff Pavilions** | `30 m – 38 m` | Broad flagstone gathering/training courtyard with circular inlaid paving (`GEN_10`), wooden banner/weapon posts, covered stone well (`GEN_01`/`08`), hexagonal cliff viewing pavilions (`GEN_00`/`07`), and upper **Covered Timber Gorge Bridge** (`GEN_03`) | `GEN_00`, `03`, `04`, `05`, `08`, `10` |
| **6. Stepped Residential Terraces (East & West Arcs)** | `26 m – 54 m` | Curving amphitheater tiers of 1–2 story courtyard homes (mixing dark timber and restrained aged-plaster variants), L-wing manors, cliff-cantilevered stilt lodges, stone-plinth shoulder tower, bamboo & blossom pockets | `GEN_00`, `03`, `05`, `07`, `08`, `10`, `11`, `12` |
| **7. Upper Crest & Grand Summit Hall** | `54 m – 64 m` | Monumental broad balustraded grand stone staircase climbing to the crowning **3-Tiered Grand Summit Hall** on a dressed stone plinth with flanking wing pavilions | `GEN_00`, `01`, `05`, `08`, `13` |
| **8. Surrounding Alpine Karst Mountain Ring** | `60 m – 340 m` | Multi-layered jagged spire ridges (`400 m – 2,200 m` radius) enclosing the horizon, carrying upper alpine cascades and mist layers so no void horizon ever shows | `GEN_00`, `03`, `06`, `10`, `13` |

---

## 3. Hardware-Aware Technical Strategy & Resource Budgets

### Measured Host Hardware Constraints (Audited in Phase 0)
- **Blender:** `5.3.0` (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`), Python `3.13.13`
- **CPU:** AMD Ryzen 5 5600G (6 cores / 12 threads)
- **System RAM:** `7.4 GB` usable total (`~1.3 GB` free under active desktop load)
- **GPU:** AMD Radeon Vega integrated graphics (`512 MB` dedicated VRAM; **not supported for Cycles GPU/HIP**)
- **Cycles Backend:** **CPU only** (`AMD Ryzen 5 5600G`)
- **Disk Free:** `41.8 GB` on `C:`
- **External MCP Libraries/Generators:** Disabled (`polyhaven`, `sketchfab`, `polypizza`, 3D generators all `off`) → **100% bespoke native Blender geometry, Geometry Nodes & shaders.**

### Engineering Decisions Driven by This Hardware
1. **Strict Memory Ceiling (`< 2.5–3.5 GB` Blender peak RAM):**
   - Build assets in **separate modular `.blend` files** under `blend/assets/` and **link** collections into `MV_Master_v###.blend` (or use strict shared-mesh instancing). Never bloat the master scene with uninstanced duplicated meshes.
   - **Zero realized scatter explosions:** All trees, bamboo, grass/ferns, boulders, roof drip-tiles, balustrade bays, and lanterns remain **pure instances** (Collection Instances / Alt+D / Geometry Nodes `Instance on Points`).
   - **Viewport Throttling:** Every dense Geometry Nodes scatter tree uses an `Is Viewport` switch (`15–25%` viewport density, `100%` render density) so live editing stays smooth on 512 MB VRAM.
2. **Smart Mid-Poly Architectural Detail (High Visual Fidelity, Lean Geometry):**
   - **Roof construction:** Modeled sweeping roof shells with physical **fluted tile ribs**, genuine 3D **round eave-end drip-tile caps**, thick curved **ridge beams & upturned horns**, and **exposed underside rafters/brackets**—delivering razor-sharp close-up and aerial silhouettes at ~5% of the triangle cost of individual single-tile meshes.
   - **Triangle Budgets (Unique Source Meshes):**
     - Hero Terrain (`300 m × 300 m`): `60k – 100k tris`
     - Background Mountain Ring (`2.2 km`): `30k – 50k tris`
     - Grand Summit Hall (unique source): `45k – 80k tris`
     - Main Gate / Bridges / Watchtower / Veranda (each): `15k – 35k tris`
     - Modular Village House Archetypes (7 variants, each): `8k – 20k tris`
     - Tree / Blossom / Bamboo Variants (each): `3k – 12k tris` (alpha-card leaf/needle clusters for crisp silhouettes and low RAM)
     - Props & Lanterns (each): `0.4k – 4k tris`
     - Total unique mesh data budget: `< 550k tris` (instanced cleanly to rich village density with minimal memory overhead).
3. **Procedural-First PBR Material Library:**
   - Author 14–18 shared procedural/layered PBR materials (`M_RoofTile_SlateBlue`, `M_Wood_DarkCedar`, `M_Wood_CarvedTrim`, `M_Plaster_AgedParchment`, `M_Stone_Ashlar`, `M_Stone_Flagstone`, `M_Cliff_MountainRock`, `M_Lantern_PaperGlow`, `M_Metal_DarkBronze`, `M_Water_River`, `M_Water_Waterfall`, `M_Foliage_Pine`, `M_Foliage_Broadleaf`, `M_Foliage_Blossom`, `M_Foliage_Bamboo`, `M_Cloth_Banner`).
   - Procedural multi-scale noise + curvature/slope/height masking costs near-zero VRAM compared to stacks of 4K image textures, never pixelates on close-ups, and makes seasonal/weather overrides effortless. Keep any baked/emblem/height masks compact (`1024²` or `2048²` PNG).
4. **Dual-Engine Rendering Strategy:**
   - **Interactive Look-Dev & WIP Reviews (`BLENDER_EEVEE`):** Conservative shadow pool (`256 MB`), `taa_render_samples = 32`, `volumetric_tile_size = 4`, fast real-time inspection on Vega iGPU.
   - **Final Hero & Benchmark Renders (`CYCLES` CPU):** 12 threads, `use_adaptive_sampling = True` (`0.02–0.025`), `OPENIMAGEDENOISE` (`RGB_ALBEDO_NORMAL`), `use_light_tree = True`, `sample_clamp_indirect = 8.0`, targeted volumetric mist boxes + Mist pass in 5.3 Compositor (`ENV_Grade` bloom & atmospheric haze) instead of expensive full-world homogeneous volumes.
5. **MCP & Checkpoint Hygiene:**
   - Issue all live Blender MCP tool calls **sequentially** (never concurrently) to prevent socket contention.
   - Save versioned checkpoints (`MV_Master_v###_PhaseX_<Stage>.blend`) + copy backups to `blend/backups/` before and after every major milestone.

---

## 4. Blender Agent Skills Integration Plan

| Skill | Scripts Used | Production Role |
|---|---|---|
| `blender-core` | `env_report.py`, `run_in_blender.py` | Session inspection, Blender 5.3 API compliance, headless batch runs |
| `blender-scene-setup` | `scene_audit.py` | Unit/scale hygiene, collection layout, naming (`SM_`, `M_`, `T_`, `CAM_`), orphan & path cleanup |
| `blender-environment-kits` | `terrain.py`, `scatter.py`, `kit_check.py` | Mountain/hillside terrain generation, slope/height attribute masks, Poisson biome scatter, modular kit grid checks |
| `blender-hardsurface-modeling` | `apply_stack.py` | Non-destructive mid-poly architecture stacks (Mirror, Bevel, Weighted Normal, Smooth by Angle) |
| `blender-geometry-nodes` | `gn_builder.py` | Procedural roof eave/rafter arrays, cliff rock & forest scatter, lantern chains, mist/blossom petal cards |
| `blender-pbr-materials` & `blender-texturing` | `build_pbr_material.py`, `smart_material.py`, `decal.py` | Calibrated PBR values, curvature edge wear, cavity grime, moss/dust layering, z-fight-safe details |
| `blender-time-of-day` & `blender-weather-fx` | `scene_mood.py`, `surface_weather.py`, `precipitation.py` | `GEN_00` Moonlit Night sky/moon/fog setup, Sunrise/Morning presets, optional wet/rain/snow polish |
| `blender-lighting-lookdev` & `blender-rendering` | `turntable.py`, `render_batch.py` | Asset look-dev verification, 5.3 Compositor bloom/grade, multi-camera batch stills |
| `blender-game-optimization` & `blender-asset-qa` | `mesh_stats.py`, `qa_check.py`, `review_shots.py` | Mandatory QA gate on every hero asset and district (z-fighting, floating parts, normals, non-manifold, scale, tris/memory) |

---

## 5. Phased Production Plan (Phases 1 – 7)

### Phase 1 — Macro Terrain, Alpine Ring, Watershed & Village Spatial Blockout
- **Scope:** Sculpt/generate hero terraced hillside spur + sheer cliff crags (`01_Terrain_Hero`), distant alpine karst mountain ring (`02_Terrain_Mountains`), river gorge & dual waterfall paths (`03_Water_Features`), and simple metric whitebox massing proxies for all landmarks, districts, bridges, roads, and stairs to lock scale, walking slopes, and exact `GEN_00` camera sightlines.
- **Checkpoint:** `MV_Master_v010_Phase1_Blockout.blend` (+ backup)
- **Verification Gate:** Toggle `GEN_00` camera overlay on `CAM_Hero_GEN00_Benchmark`, capture solid/clay aerial + 4 ground-level camera checks, verify human-scale walkability and mountain silhouette alignment against `GEN_00`.

### Phase 2 — Core Modular Architectural Kit & Shared PBR Material Library
- **Scope:** Build reusable 0.5 m grid-snapped modular architectural components in `blend/assets/architecture/MV_Arch_Kit.blend` (sweeping curved hip-and-gable roof modules in 3 spans, upturned corner eave sweeps, ridge horns, bracket/rafter trim bays, dark timber columns with stone bases, glowing vertical/geometric lattice wall bays, aged plaster infill wall bays, cantilevered balcony railings, stone plinths & stair flights). Author core procedural PBR material library calibrated under neutral look-dev lighting.
- **Checkpoint:** `MV_Arch_Kit_v010.blend` + `MV_Master_v020_Phase2_KitReady.blend`
- **Verification Gate:** `kit_check.py`, `qa_check.py`, and multi-angle `look` renders of kit pieces + material calibration sheet compared against `GEN_00` / `GEN_05` / `GEN_09` / `GEN_13` material swatches.

### Phase 3 — Hero Landmarks Construction
- **Scope:** Model and detail the 8 signature focal landmarks with bespoke roofs, carved medallions, bracketry, and cliff-integrated foundations:
  1. **Grand Summit Hall** (3-tiered curved roof + grand stair terrace + flanking pavilions)
  2. **Foreground Overlook Veranda & Balcony** (`GEN_00` foreground anchor)
  3. **Cliffside Stone Viaduct & Waterfall Grand Staircase**
  4. **Main 3-Bay Timber Entrance Gate**
  5. **Humpbacked Stone Arch River Bridge**
  6. **Covered Timber Gorge Bridge**
  7. **Tapered Stone-Base Watchtower**
  8. **Square & Hexagonal Cliffside Pavilions**
- **Checkpoint:** `MV_Hero_Landmarks_v010.blend` + `MV_Master_v030_Phase3_Heroes.blend`
- **Verification Gate:** `qa_check.py` (0 errors) on every landmark, close-up wireframe + material `look` shots, and `CAM_Hero_GEN00_Benchmark` silhouette comparison against `GEN_00`.

### Phase 4 — Village Districts Assembly & Ground-Level Walkability
- **Scope:** Build the 7 residential & commercial building archetypes (`Type A`–`Type G`) from the modular kit, assemble the Market Street, Stepped East/West Residential Tiers, Cliff-Stilt Lodges, Stone-Plinth Shoulder Tower, Open Training Courtyard (with circular inlaid paving), Stone Retaining Walls, and connecting flagstone paths/stairs. Ensure every single building base seats cleanly into rock/terrace masonry with zero floating gaps.
- **Checkpoint:** `MV_Master_v040_Phase4_VillageAssembled.blend`
- **Verification Gate:** `scene_audit.py`, `mesh_stats.py`, aerial overview + eye-level walkthrough captures along the full exploration path (Bridge → Gate → Market Street → Overlook → Viaduct → Courtyard → Grand Hall) + `GEN_00` visual comparison.

### Phase 5 — Nature, Waterfalls, Vegetation & Ground-Level Props
- **Scope:**
  - **Vegetation Library (`blend/assets/nature/`):** 3 mountain pine variants, 2 broadleaf mountain tree variants, 2 sculptural cherry blossom trees, 2 bamboo clump variants, 4 mossy cliff boulders, fern & grass clumps—distributed via slope/height/mask Geometry Nodes instancing with viewport throttling.
  - **Water Systems:** Reflective lower mountain river, rocky upper cascades, and dual sculpted/layered aerated cliffside waterfalls with base spray mist plumes.
  - **Prop Library (`blend/assets/props/`):** All 4 lantern families (hanging cylindrical, balustrade post-lanterns, tiered stone lanterns, wall bracket lanterns), timber balustrades, market stall canopies, wooden spoked carts, barrels & crates, covered stone well, abstract geometric banners, training posts, signboards, and bronze eave bells.
- **Checkpoint:** `MV_Master_v050_Phase5_NatureProps.blend`
- **Verification Gate:** `qa_check.py` on new assets, `mesh_stats.py` memory & instance audit, close-up prop/foliage renders, and `GEN_00` comparison verifying cliff greenery, waterfall placement, and foreground lantern richness.

### Phase 6 — Master Lighting, Atmosphere & `GEN_00` Look-Dev Calibration
- **Scope:**
  - Build the **Canonical `GEN_00` Moonlit Night** lighting & atmosphere rig: upper-left luminous moon + directional silver-blue moonlight key, cool indigo cloud sky dome, multi-layered gorge/terrace/mountain volumetric mist + Mist pass, calibrated warm `2300–2700 K` practical point/area lights + glowing shoji lattice shaders, and subtle Blender 5.3 Compositor glare/bloom & color grade.
  - Build clean secondary toggleable lighting presets: **Golden Mountain Sunrise** (`GEN_01`/`02`/`13`) and **Misty Alpine Morning** (`GEN_05`/`10`).
- **Checkpoint:** `MV_Master_v060_Phase6_LightingLookdev.blend`
- **Verification Gate:** Side-by-side rendered comparison of `CAM_Hero_GEN00_Benchmark` vs. `GEN_00` across lighting contrast, warm/cool balance, mist separation, moonlit roof rim sheen, and silhouette clarity; iterative refinement until matched/surpassed.

### Phase 7 — Final Polish, Optimization, Multi-Camera Showcase & Delivery QA
- **Scope:** Fine-tune micro-storytelling (foreground foliage framing, wet stone specular near waterfalls, subtle optional weather/seasonal showcase if desired), full orphan/path/memory hygiene audit (`scene_audit.py`, `mesh_stats.py`, `qa_check.py`), and final high-resolution renders (both EEVEE & Cycles CPU):
  - **Hero Benchmark Shot:** `CAM_Hero_GEN00_Benchmark` (with side-by-side `GEN_00` comparison sheet)
  - **Cinematic Aerial Panorama:** Elevated valley-to-summit vista
  - **Ground-Level Exploration Portfolio (6 shots):** Stone Arch Bridge Approach, Main Entrance Gate, Lantern-Lit Market Street, Foreground Overlook Promenade, Cliffside Waterfall Viaduct, Grand Summit Hall Staircase & Courtyard
  - **Secondary Lighting Showcase:** Golden Sunrise & Misty Morning hero stills
- **Checkpoint:** `MV_Master_v070_Phase7_Final.blend` (+ verified backup)
