"""Build the Qure-style JSON icon packs (SVG and PNG) from the published directories."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://raw.githubusercontent.com/aaANDkk/Qure_Style_SVG/main/"

PACKS = {
    "svg": {
        "dir": Path("icon") / "svg",
        "suffix": ".svg",
        "output": ROOT / "Other" / "Qure-Style-SVG.json",
        "name": "Qure-Style-SVG",
        "description": "Qure 风格 SVG 图标集，包含通用图标、矩形旗帜、方形旗帜与圆形旗帜。作者：aaANDkk。",
        "label": "SVG",
    },
    "png": {
        "dir": Path("icon") / "png",
        "suffix": ".png",
        "output": ROOT / "Other" / "Qure-Style-SVG-PNG.json",
        "name": "Qure-Style-SVG-PNG",
        "description": "Qure 风格 PNG 图标集（288 × 288，透明底），包含通用图标、矩形旗帜、方形旗帜与圆形旗帜。作者：aaANDkk。",
        "label": "PNG",
    },
}


def sort_key(path):
    return (path.name.casefold(), path.name)


def grouped_files(root, suffix):
    """Return the four icon groups in canonical manifest order."""
    common = sorted((root / "common").glob("*" + suffix), key=sort_key)
    flags = list((root / "flag").glob("*" + suffix))
    rectangular = sorted(
        (p for p in flags if not p.name.startswith(("Circle_", "Square_"))),
        key=sort_key,
    )
    square = sorted((p for p in flags if p.name.startswith("Square_")), key=sort_key)
    circle = sorted((p for p in flags if p.name.startswith("Circle_")), key=sort_key)
    return (common, rectangular, square, circle)


def build_pack(kind):
    spec = PACKS[kind]
    root = ROOT / spec["dir"]
    groups = grouped_files(root, spec["suffix"])

    icons = []
    names = set()
    for label, files in zip(("common", "flag", "square flag", "circle flag"), groups):
        if not files:
            raise ValueError(f"No {spec['label']} icons found in {label}")
        for path in files:
            key = path.stem.casefold()
            if key in names:
                raise ValueError(f"Duplicate icon name: {path.name}")
            names.add(key)
            icons.append(
                {
                    "name": path.name,
                    "url": BASE_URL + quote(path.relative_to(ROOT).as_posix(), safe="/"),
                }
            )

    return names, {
        "name": spec["name"],
        "icon": "https://avatars.githubusercontent.com/u/149130188?v=4",
        "description": spec["description"],
        "icons": icons,
    }


def render(pack):
    return json.dumps(pack, ensure_ascii=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check without writing")
    args = parser.parse_args()

    results = {}
    for kind in ("svg", "png"):
        names, pack = build_pack(kind)
        results[kind] = (names, pack, render(pack))

    svg_names, png_names = results["svg"][0], results["png"][0]
    missing_png = sorted(svg_names - png_names)
    orphan_png = sorted(png_names - svg_names)
    if missing_png or orphan_png:
        detail = []
        if missing_png:
            detail.append(f"{len(missing_png)} SVG icons have no PNG (e.g. {missing_png[0]})")
        if orphan_png:
            detail.append(f"{len(orphan_png)} PNG files have no SVG (e.g. {orphan_png[0]})")
        parser.exit(1, "SVG/PNG sets are out of sync: " + "; ".join(detail) + "\n")

    stale = []
    for kind, (_, pack, expected) in results.items():
        output = PACKS[kind]["output"]
        if args.check:
            if not output.exists() or output.read_text(encoding="utf-8") != expected:
                stale.append(str(output.relative_to(ROOT)))
            continue
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(expected)
        print(f"Generated {output.relative_to(ROOT)}: {len(pack['icons'])} {PACKS[kind]['label']} icons.")

    if args.check:
        if stale:
            parser.exit(1, "Icon pack is out of date: " + ", ".join(stale) + "\nRun scripts/build_icon_pack.py\n")
        counts = ", ".join(
            f"{len(pack['icons'])} {PACKS[kind]['label']}" for kind, (_, pack, _) in results.items()
        )
        print(f"OK: {counts}; icon packs are up to date.")


if __name__ == "__main__":
    main()
