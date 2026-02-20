from __future__ import annotations

import colorsys
import argparse
import shutil
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image


SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tiff"}


@dataclass(frozen=True)
class ImageInfo:
    path: Path
    ext: str
    width: int
    height: int
    orientation: str  # portrait | landscape | square
    temp: str # warm | cool | neutral | unknown


def get_orientation(w: int, h: int) -> str:
    if w == h:
        return "square"
    return "landscape" if w > h else "portrait"


def classify_temperature(img_path: Path) -> str:
    """
    Classify an image as warm/cool/neutral using a simple hue-based heuristic.
    Returns 'unknown' if the image can't be analyzed.
    """
    try:
        with Image.open(img_path) as img:
            img = img.convert("RGB")
            img = img.resize((64, 64))  # fast sampling
            pixels = list(get_flattened_data())
    except Exception:
        return "unknown"

    # Compute average color (simple and good enough for v0.2)
    r = sum(p[0] for p in pixels) / len(pixels)
    g = sum(p[1] for p in pixels) / len(pixels)
    b = sum(p[2] for p in pixels) / len(pixels)

    # Convert to HSV; hue in [0, 1)
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    hue_deg = h * 360.0

    # Neutral if low saturation or very dark/very bright without color
    if s < 0.18 or v < 0.10:
        return "neutral"

    # Warm: reds/oranges/yellows around 0–70, and near 360 (wrap-around)
    if hue_deg <= 70 or hue_deg >= 330:
        return "warm"

    # Cool: greens/blues/purples roughly 90–270
    if 90 <= hue_deg <= 270:
        return "cool"

    # Everything else is mixed; classify as neutral for simplicity
    return "neutral"


def scan_images(root: Path) -> Tuple[List[ImageInfo], List[Tuple[Path, str]]]:
    infos: List[ImageInfo] = []
    errors: List[Tuple[Path, str]] = []

    if not root.exists() or not root.is_dir():
        raise ValueError(f"Input path is not a folder: {root}")

    for p in root.rglob("*"):
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        if ext not in SUPPORTED_EXTS:
            continue

        try:
            with Image.open(p) as img:
                w, h = img.size

            temp = classify_temperature(p)

            infos.append(
                ImageInfo(
                    path=p,
                    ext=ext.lstrip("."),
                    width=int(w),
                    height=int(h),
                    orientation=get_orientation(int(w), int(h)),
                    temp=temp,
                )
            )
        except Exception as e:
            errors.append((p, str(e)))

    return infos, errors



def summarize(infos: List[ImageInfo]) -> Dict[str, object]:
    by_ext: Dict[str, int] = {}
    by_orientation: Dict[str, int] = {"portrait": 0, "landscape": 0, "square": 0}
    by_resolution: Dict[str, int] = {}
    by_temperature: Dict[str, int] = {"warm": 0, "cool": 0, "neutral": 0, "unknown": 0}

    for info in infos:
        by_ext[info.ext] = by_ext.get(info.ext, 0) + 1
        by_orientation[info.orientation] = by_orientation.get(info.orientation, 0) + 1
        by_temperature[info.temp] += 1

        res_key = f"{info.width}x{info.height}"
        by_resolution[res_key] = by_resolution.get(res_key, 0) + 1

    # Sort resolutions by count desc
    top_resolutions = sorted(by_resolution.items(), key=lambda x: x[1], reverse=True)[:10]

    return {
        "total_images": len(infos),
        "by_ext": dict(sorted(by_ext.items(), key=lambda x: x[1], reverse=True)),
        "by_orientation": by_orientation,
        "by_temperature": by_temperature,
        "top_resolutions": top_resolutions,
    }


def print_summary(summary: Dict[str, object], errors: List[Tuple[Path, str]]) -> None:
    print("\nArtVault Summary")
    print("=" * 50)
    print(f"Total images: {summary['total_images']}")

    print("\nBy extension:")
    for ext, count in summary["by_ext"].items():  # type: ignore
        print(f"  {ext:<6} {count}")

    print("\nBy orientation:")
    orient = summary["by_orientation"]  # type: ignore
    print(f"  portrait : {orient.get('portrait', 0)}")
    print(f"  landscape: {orient.get('landscape', 0)}")
    print(f"  square   : {orient.get('square', 0)}")

    print("\nTop resolutions:")
    for res, count in summary["top_resolutions"]:  # type: ignore
        print(f"  {res:<12} {count}")

    if errors:
        print("\nWarnings:")
        print(f"  Failed to read {len(errors)} file(s). Showing first 5:")
        for p, msg in errors[:5]:
            print(f"  - {p.name}: {msg}")


def write_json_report(
    summary: Dict[str, object],
    errors: List[Tuple[Path, str]],
    out_path: Path,
) -> None:
    report = {
        "summary": summary,
        "errors": {
            "count": len(errors),
            "files": [str(p.name) for p, _ in errors[:10]],
        },
    }

    with out_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)


def safe_copy(src: Path, dst: Path, *, dry_run: bool = False) -> None:
    if dry_run:
        print(f"DRY RUN: {src} -> {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    
    
def uniquify_path(target: Path, *, dry_run: bool = False) -> Path:
    if dry_run:
        return target
        
    if not target.exists():
        return target
        
    stem = target.stem
    suffix = target.suffix
    i = 2
    while True:
        candidate = target.with_name(f"{stem} ({i}){suffix}")
        if not candidate.exists():
            return candidate
        i += 1


def sort_by_temperature(infos: List[ImageInfo], out_dir: Path, *, dry_run: bool = False) -> None:
    for info in infos:
        temp_folder = out_dir / "by_temperature" / info.temp
        target = temp_folder / info.path.name
        
        #uniquify targeting and filenaming method
        target = uniquify_path(target)
        
        safe_copy(info.path, target, dry_run=dry_run)


def sort_by_resolution(infos: List[ImageInfo], out_dir: Path, *, dry_run: bool = False) -> None:
    for info in infos:
        res_folder = out_dir / "by_resolution" / f"{info.width}x{info.height}"
        target = res_folder / info.path.name
        
        #uniquify targeting and filenaming method
        target = uniquify_path(target)
        
        safe_copy(info.path, target, dry_run=dry_run)


def sort_by_extension(infos: List[ImageInfo], out_dir: Path, *, dry_run: bool = False) -> None:
    for info in infos:
        ext_folder = out_dir / "by_extension" / info.ext
        target = ext_folder / info.path.name

        # uniquify targeting and filenaming method
        target = uniquify_path(target)
        
        safe_copy(info.path, target, dry_run=dry_run)


def main() -> None:
    parser = argparse.ArgumentParser(description="ArtVault: scan and sort art assets.")
    parser.add_argument("input_folder", type=str, help="Folder to scan recursively.")
    parser.add_argument("--sort", action="store_true", help="Copy files into sorted subfolders.")
    parser.add_argument("--dry-run", action="store_true", help="Preview sort result without writing any files.")
    args = parser.parse_args()

    root = Path(args.input_folder).expanduser().resolve()
        
    try:
        infos, errors = scan_images(root)
    except ValueError as e:
            print(f"\nError: {e}")
            print("Tip: Provide a valid folder path. Example:")
            print(' py main.py "C:\\Users\\You\\Pictures" ')
            return
            
    summary = summarize(infos)
    print_summary(summary, errors)
    
    report_path = Path.cwd() / "report.json"
    write_json_report(summary, errors, report_path)
    print(f"JSON report written to: {report_path.resolve()}")


    if args.sort:
        out_dir = Path.cwd() / "sorted"
        sort_by_resolution(infos, out_dir, dry_run=args.dry_run)
        sort_by_extension(infos, out_dir, dry_run=args.dry_run)
        sort_by_temperature(infos, out_dir, dry_run=args.dry_run)
        
        if args.dry_run:
            print(f"\nDRY RUN: Only simulated result! No folders were copied.") 
            print(f"\nSort result would be applied to: {out_dir.resolve()}")
        else:
            print(f"\nSUCCESS: Sorted copy created at: {out_dir.resolve()}")

if __name__ == "__main__":
    main()