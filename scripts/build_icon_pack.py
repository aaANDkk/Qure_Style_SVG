"""Build a Qure-style JSON icon pack from the published SVG directories."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "Other" / "Qure-Style-SVG.json"
BASE_URL = "https://raw.githubusercontent.com/aaANDkk/Qure_Style_SVG/main/"


def build_pack():
    icons = []
    names = set()
    common_files = sorted(
        (ROOT / "icon" / "svg" / "common").glob("*.svg"),
        key=lambda p: (p.name.casefold(), p.name),
    )
    all_flag_files = list((ROOT / "icon" / "svg" / "flag").glob("*.svg"))
    rect_flag_files = sorted(
        (p for p in all_flag_files if not p.name.startswith(("Circle_", "Square_"))),
        key=lambda p: (p.name.casefold(), p.name),
    )
    square_flag_files = sorted(
        (p for p in all_flag_files if p.name.startswith("Square_")),
        key=lambda p: (p.name.casefold(), p.name),
    )
    circle_flag_files = sorted(
        (p for p in all_flag_files if p.name.startswith("Circle_")),
        key=lambda p: (p.name.casefold(), p.name),
    )
    for label, files in (
        ("common", common_files),
        ("flag", rect_flag_files),
        ("square flag", square_flag_files),
        ("circle flag", circle_flag_files),
    ):
        if not files:
            raise ValueError(f"No SVG icons found in {label}")
        for path in files:
            if path.name.casefold() in names:
                raise ValueError(f"Duplicate icon name: {path.name}")
            names.add(path.name.casefold())
            icons.append({
                "name": path.name,
                "url": BASE_URL + quote(path.relative_to(ROOT).as_posix(), safe="/"),
            })
    return {
        "name": "Qure-Style-SVG",
        "icon": "https://avatars.githubusercontent.com/u/149130188?v=4",
        "description": "Qure 风格 SVG 图标集，包含通用图标、矩形旗帜、方形旗帜与圆形旗帜。作者：aaANDkk。",
        "icons": icons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check without writing")
    args = parser.parse_args()
    pack = build_pack()
    expected = json.dumps(pack, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != expected:
            parser.exit(1, "Icon pack is out of date. Run scripts/build_icon_pack.py\n")
        print(f"OK: {len(pack['icons'])} SVG icons; icon pack is up to date.")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(expected)
        print(f"Generated {OUTPUT.relative_to(ROOT)}: {len(pack['icons'])} SVG icons.")


if __name__ == "__main__":
    main()
