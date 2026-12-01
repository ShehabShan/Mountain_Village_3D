# GitHub Visual Review Workflow

This workflow lets ChatGPT inspect milestone renders through the GitHub connector without consuming the user's ChatGPT attachment-upload quota.

## Files

- `scripts/export_review_images.py` — exports compressed JPEG copies from full-resolution PNGs, using Pillow if installed or Blender's built-in `bpy` image API otherwise.
- `renders/review/REVIEW_INDEX.md` — generated cumulative index of the review images.
- `renders/review/review_manifest.json` — generated machine-readable record of source/output paths, dimensions, file sizes and milestone names.

## Install once

Copy `export_review_images.py` into:

`Mountain_Village_Project/scripts/export_review_images.py`

Keep the original high-resolution renders. Do not replace them with JPEGs.

## Run after each phase or sub-phase

Run from Blender's bundled Python (works without Pillow):

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts\export_review_images.py -- --milestone "Phase 1A" renders\benchmarks\phase1a_vs_gen00_comparison.png renders\phase_01a_landform\phase1a_hero_benchmark.png renders\phase_01a_landform\phase1a_aerial_3q.png renders\phase_01a_landform\phase1a_blender_viewport.png
```

For later milestones, replace `--milestone` and supply the important render paths from that milestone. Include:

1. GEN_00 side-by-side comparison plate.
2. Hero benchmark render.
3. Elevated three-quarter / overview render.
4. Blender viewport or topology screenshot.
5. Any close-up needed to judge a specific asset or defect.

The exporter creates review JPEGs under `renders/review/`, tries progressively smaller dimensions and JPEG quality settings, and targets a maximum of 450 KB per image. It verifies that each JPEG can be reopened, preserves the original renders, and updates the index and manifest.

## From Blender MCP

The agent may also load the script into the live Blender Python session and call its public function:

```python
from pathlib import Path
script_path = Path(r"C:\Users\Fang Yuan\Documents\Mountain_Village_3D\Mountain_Village_Project\scripts\export_review_images.py")
namespace = {"__file__": str(script_path), "__name__": "review_export"}
exec(compile(script_path.read_text(encoding="utf-8"), str(script_path), "exec"), namespace)
namespace["export_review_images"](
    [
        "renders/benchmarks/phase1a_vs_gen00_comparison.png",
        "renders/phase_01a_landform/phase1a_hero_benchmark.png",
        "renders/phase_01a_landform/phase1a_aerial_3q.png",
        "renders/phase_01a_landform/phase1a_blender_viewport.png",
    ],
    "Phase 1A",
)
```

The paths above are relative to `Mountain_Village_Project/`.

## GitHub commit rule

After generating and verifying the review images, commit and push these together with the milestone report and QA data:

- `scripts/export_review_images.py` (once, on installation)
- `renders/review/*.jpg`
- `renders/review/REVIEW_INDEX.md`
- `renders/review/review_manifest.json`
- the original full-resolution renders, Blender checkpoint(s), scripts, docs and QA files as usual

Do not commit only the review JPEGs while omitting the original deliverables.

## ChatGPT review

After the repository update is pushed, ask ChatGPT to review the latest repository update. ChatGPT can use the GitHub connector's base64 file retrieval to retrieve the small JPEGs directly. The original full-resolution renders remain available in GitHub for archival purposes.
