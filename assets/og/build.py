"""Build the link preview image (OpenGraph / Twitter card) from the GitHub banner.

    uv run assets/og/build.py [path/to/dom-wuest/banner]

Reuses the banner generator from the dom-wuest profile repository - its
fonts, colours, node graph and text - so the preview stays in step with the
banner on GitHub and LinkedIn. Only the canvas changes: 1200x630, the size
link previews use, with the text re-centred and the graph filling the height.
The still frame (what reduced-motion visitors see) is rendered to

    static/og-image.png     referenced by `images` in config/_default/params.yaml

The banner repository is expected next to this one (F:/Projekte/dom-wuest);
pass its banner folder as the first argument if it lives elsewhere.
"""

from __future__ import annotations

import copy
import importlib.util
import sys
import tomllib
from pathlib import Path

import resvg_py

ROOT = Path(__file__).resolve().parents[2]
BANNER = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parents[1] / "dom-wuest" / "banner"
OUT = ROOT / "static" / "og-image.png"
THEME = "dark"  # stands out in light feeds (LinkedIn, Slack, Google)

WIDTH, HEIGHT = 1200, 630


def load_banner():
    spec = importlib.util.spec_from_file_location("banner_build", BANNER / "build.py")
    if spec is None or not (BANNER / "build.py").exists():
        sys.exit(f"error: banner generator not found in {BANNER}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def card_config(banner_cfg: dict) -> dict:
    cfg = copy.deepcopy(banner_cfg)
    cfg["canvas"].update(width=WIDTH, height=HEIGHT, corner_radius=0)
    # slightly larger type: previews are shown at roughly half size
    title, role, cta = cfg["lines"]
    title.update(size=72, y=270)
    role.update(size=28, y=340)
    cta.update(size=28, y=410, text="dom-wuest.de")
    g = cfg["graph"]
    x0, _, x1, _ = g["region"]
    g.update(region=[x0, 40, x1, HEIGHT - 40], nodes=30)
    # no frame: the preview is shown edge to edge
    for colors in cfg["themes"].values():
        colors["border"] = "none"
    return cfg


def still(svg: str) -> str:
    # resvg ignores media queries and animation: show the reduced-motion frame
    return svg.replace(
        ".still{display:none}@media (prefers-reduced-motion:reduce){.motion{display:none}.still{display:inline}}",
        ".motion{display:none}",
    )


def main() -> None:
    banner = load_banner()
    cfg = card_config(tomllib.loads((BANNER / "banner.toml").read_text(encoding="utf-8")))
    fonts = {key: banner.Font(BANNER / path) for key, path in cfg["fonts"].items()}
    lines, cycle = banner.layout_text(cfg, fonts)
    svg = banner.render(cfg, cfg["themes"][THEME], lines, cycle)
    png = bytes(resvg_py.svg_to_bytes(svg_string=still(svg), width=WIDTH, height=HEIGHT))
    OUT.write_bytes(png)
    print(f"  wrote {OUT.relative_to(ROOT).as_posix()}  ({WIDTH}x{HEIGHT}, {len(png) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
