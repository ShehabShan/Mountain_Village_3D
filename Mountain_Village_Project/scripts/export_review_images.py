#!/usr/bin/env python3
"""Export compact GitHub review JPEGs from Blender render images.

Run from the Mountain_Village_Project directory (or anywhere):

  blender --background --python scripts/export_review_images.py -- \
    --milestone "Phase 1A" \
    renders/benchmarks/phase1a_vs_gen00_comparison.png \
    renders/phase_01a_landform/phase1a_hero_benchmark.png \
    renders/phase_01a_landform/phase1a_aerial_3q.png \
    renders/phase_01a_landform/phase1a_blender_viewport.png

If Pillow is installed, the script can also run under ordinary Python. Otherwise,
run it with Blender's bundled Python. Original renders are never modified.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    from PIL import Image as PILImage
except Exception:
    PILImage = None

try:
    import bpy  # Available when run with Blender's bundled Python.
except Exception:
    bpy = None

SCRIPT_PATH = Path(__file__).resolve()
PROJECT_ROOT = SCRIPT_PATH.parents[1]
REVIEW_DIR = PROJECT_ROOT / "renders" / "review"
MANIFEST_PATH = REVIEW_DIR / "review_manifest.json"
INDEX_PATH = REVIEW_DIR / "REVIEW_INDEX.md"
TARGET_MAX_BYTES = 450 * 1024
MAX_DIMENSIONS = (1280, 1152, 1024, 896, 768)
JPEG_QUALITIES = (82, 78, 74, 70, 66, 60)

DEFAULT_SOURCES = (
    "renders/benchmarks/phase1a_vs_gen00_comparison.png",
    "renders/phase_01a_landform/phase1a_hero_benchmark.png",
    "renders/phase_01a_landform/phase1a_aerial_3q.png",
    "renders/phase_01a_landform/phase1a_blender_viewport.png",
)


def resolve_source(value: str) -> Path:
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path.resolve()


def fit_dimensions(width: int, height: int, max_dimension: int) -> tuple[int, int]:
    scale = min(1.0, float(max_dimension) / float(max(width, height)))
    return max(1, round(width * scale)), max(1, round(height * scale))


def export_with_pillow(source: Path, output: Path) -> dict:
    best = None
    with PILImage.open(source) as original:
        original = original.convert("RGB")
        original_width, original_height = original.size
        for max_dim in MAX_DIMENSIONS:
            out_size = fit_dimensions(original_width, original_height, max_dim)
            image = original.copy()
            if image.size != out_size:
                image.thumbnail(out_size, PILImage.Resampling.LANCZOS)
            for quality in JPEG_QUALITIES:
                image.save(output, format="JPEG", quality=quality, optimize=True, progressive=True, subsampling=2)
                size_bytes = output.stat().st_size
                best = {
                    "width": image.width,
                    "height": image.height,
                    "bytes": size_bytes,
                    "quality": quality,
                    "target_met": size_bytes <= TARGET_MAX_BYTES,
                }
                if best["target_met"]:
                    return best
            image.close()
    return best or {}


def export_with_blender(source: Path, output: Path) -> dict:
    if bpy is None:
        raise RuntimeError("Neither Pillow nor Blender's bpy module is available. Run with Blender 5.3 or install Pillow.")

    scene = bpy.context.scene
    settings = scene.render.image_settings
    old_format, old_mode, old_quality = settings.file_format, settings.color_mode, settings.quality
    best = None
    try:
        settings.file_format = "JPEG"
        settings.color_mode = "RGB"
        for max_dim in MAX_DIMENSIONS:
            for quality in JPEG_QUALITIES:
                image = bpy.data.images.load(str(source), check_existing=False)
                try:
                    original_width, original_height = int(image.size[0]), int(image.size[1])
                    out_width, out_height = fit_dimensions(original_width, original_height, max_dim)
                    if (out_width, out_height) != (original_width, original_height):
                        image.scale(out_width, out_height)
                    settings.quality = quality
                    image.save_render(filepath=str(output), scene=scene)
                    size_bytes = output.stat().st_size
                    best = {
                        "width": out_width,
                        "height": out_height,
                        "bytes": size_bytes,
                        "quality": quality,
                        "target_met": size_bytes <= TARGET_MAX_BYTES,
                    }
                finally:
                    bpy.data.images.remove(image)
                if best["target_met"]:
                    return best
        return best
    finally:
        settings.file_format, settings.color_mode, settings.quality = old_format, old_mode, old_quality


def export_one(source: Path, milestone: str) -> dict:
    if not source.is_file():
        raise FileNotFoundError("Source render not found: {}".format(source))
    if REVIEW_DIR == source.parent or REVIEW_DIR in source.parents:
        raise ValueError("Refusing to convert an existing review copy: {}".format(source))

    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    output = REVIEW_DIR / (source.stem + ".jpg")
    if PILImage is not None:
        stats = export_with_pillow(source, output)
        # Validate file decode and dimensions using Pillow.
        with PILImage.open(output) as verify:
            verify.verify()
        with PILImage.open(output) as verify:
            verified_width, verified_height = verify.size
    else:
        stats = export_with_blender(source, output)
        if bpy is None:
            raise RuntimeError("Cannot verify JPEG: Blender image API is unavailable")
        check = bpy.data.images.load(str(output), check_existing=False)
        try:
            verified_width, verified_height = int(check.size[0]), int(check.size[1])
        finally:
            bpy.data.images.remove(check)

    if verified_width <= 0 or verified_height <= 0:
        raise RuntimeError("Exported JPEG could not be verified: {}".format(output))

    return {
        "milestone": milestone,
        "source": source.relative_to(PROJECT_ROOT).as_posix(),
        "output": output.relative_to(PROJECT_ROOT).as_posix(),
        **stats,
        "verified_width": verified_width,
        "verified_height": verified_height,
        "updated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def write_index(records: list[dict]) -> None:
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "updated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "target_max_bytes": TARGET_MAX_BYTES,
        "records": records,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    lines = [
        "# Visual Review Image Index",
        "",
        "Optimized JPEG copies for GitHub-based visual review. Original full-resolution renders are preserved unchanged.",
        "",
        "- Target maximum file size: {} KB".format(TARGET_MAX_BYTES // 1024),
        "- Exporter: scripts/export_review_images.py",
        "",
        "| Milestone | Review image | Original render | Dimensions | File size | Target |",
        "|---|---|---|---:|---:|---|",
    ]
    for item in sorted(records, key=lambda x: (x.get("milestone", ""), x.get("output", ""))):
        status = "PASS" if item.get("target_met") else "OVER TARGET"
        lines.append(
            "| {milestone} | `{output}` | `{source}` | {width} × {height} | {size:.0f} KB | {status} |".format(
                milestone=item.get("milestone", ""),
                output=item.get("output", ""),
                source=item.get("source", ""),
                width=item.get("verified_width", item.get("width", "")),
                height=item.get("verified_height", item.get("height", "")),
                size=item.get("bytes", 0) / 1024.0,
                status=status,
            )
        )
    lines.extend(["", "Updated: {}".format(manifest["updated_utc"]), ""])
    INDEX_PATH.write_text("\n".join(lines), encoding="utf-8")


def export_review_images(source_values: list[str] | None = None, milestone: str = "Unspecified milestone") -> list[dict]:
    """Callable directly from Blender MCP or another Python runner."""
    selected = source_values or list(DEFAULT_SOURCES)
    if MANIFEST_PATH.is_file():
        try:
            old = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            records = old.get("records", [])
        except Exception:
            records = []
    else:
        records = []
    by_output = {item.get("output"): item for item in records if item.get("output")}

    results = []
    for value in selected:
        result = export_one(resolve_source(value), milestone)
        by_output[result["output"]] = result
        results.append(result)

    write_index(list(by_output.values()))
    print(json.dumps({"milestone": milestone, "exported": results, "index": str(INDEX_PATH)}, indent=2))
    return results


def main() -> int:
    args_list = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--milestone", default="Unspecified milestone")
    parser.add_argument("sources", nargs="*", help="Paths relative to Mountain_Village_Project, or absolute paths")
    args = parser.parse_args(args_list)
    export_review_images(args.sources or None, args.milestone)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
