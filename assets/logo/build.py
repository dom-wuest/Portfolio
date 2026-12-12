"""Build the site logo and favicons from one geometry.

    uv run assets/logo/build.py

Dependencies come from the uv project in pyproject.toml at the repo root.

Writes:

    assets/logo.svg     navbar logo, animated, follows the colour scheme.
                        The navbar inlines it into the page, so every class
                        and keyframe is prefixed `dwl-` and its CSS is scoped
                        to `.dwl` - an inlined <style> applies to the whole page.
    assets/favicon.svg  favicon: the mark on a rounded tile, static (browsers
                        do not animate favicons), follows the browser's scheme
    assets/icon.png     512 px PNG of the light favicon, full-bleed, for the
                        apple-touch-icon and browsers without SVG favicons;
                        head.html resizes it

The mark is "the network": the DW drawn as one connected stroke whose
vertices are neurons. A signal pulse runs along the stroke and every node
lights up as the pulse reaches it. With reduced motion the logo rests.
"""

from __future__ import annotations

import math
from pathlib import Path

import resvg_py

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent

# The site's palette: theme slate for the page, the CV accent blues.
LIGHT = {"edge": "#2f6ba8", "pulse": "#7cc4f0", "node": "#f5f5f5", "tile": "#2f6ba8", "knock": "#ffffff"}
DARK = {"edge": "#8ab4f8", "pulse": "#ffffff", "node": "#262626", "tile": "#8ab4f8", "knock": "#0d1117"}


def num(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ─── geometry: the DW on a 64-unit grid ─────────────────────────────────────
# Proportions of the original logo: the W's left stroke is the D's right side,
# the W's diagonals run at 45°, the D's bowl is a chamfered corner.
S, R, WR, T, B, CH = 11.5, 29.0, 53.0, 17.0, 47.0, 7.0
PEAK = (41.0, 35.0)
CHAMFER = (R - CH, T)
# One Euler path covering every edge once: the D, then the W.
STROKE = [(R, B), (S, B), (S, T), CHAMFER, (R, T + CH), (R, B), PEAK, (WR, B), (WR, T)]
# Faint extra "weights" between nodes.
WEIGHTS = [((R, T + CH), (WR, T)), ((R, T + CH), PEAK), (PEAK, (WR, T))]
NODE_R, NODE_W, EDGE_W = 3.1, 2.0, 3.8

# Animation: the pulse travels during the first RUN of the loop, then rests.
LOOP, RUN, DASH = 4.0, 0.7, 0.1


def poly(pts) -> str:
    return "M" + " L".join(f"{num(x)} {num(y)}" for x, y in pts)


def fractions(pts) -> list[float]:
    """Arc-length position of every vertex along the polyline, 0..1."""
    lengths = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    total, acc, out = sum(lengths), 0.0, [0.0]
    for length in lengths:
        acc += length
        out.append(acc / total)
    return out


def nodes() -> dict[tuple[float, float], list[float]]:
    """Node -> percents of the loop at which the pulse head reaches it.
    The chamfer corner is a plain bend, not a node, so the D still reads as a D."""
    out: dict[tuple[float, float], list[float]] = {}
    for p, f in zip(STROKE, fractions(STROKE)):
        if p != CHAMFER:
            # dash head = -offset + DASH, offset runs DASH -> -1 over RUN
            out.setdefault(p, []).append(100 * RUN * f / (1 + DASH))
    return out


# ─── navbar logo ────────────────────────────────────────────────────────────


def flash_keyframes(name: str, flashes: list[float], c: dict) -> str:
    on, off = f"fill:{c['pulse']};stroke:{c['pulse']}", f"fill:{c['node']};stroke:{c['edge']}"
    stops = {0.0: off, 100.0: off}
    for p in flashes:
        stops[max(p - 0.5, 0.0)] = off
        stops[p] = on
        stops[min(p + 14, 100.0)] = off
    return f"@keyframes {name}{{" + "".join(f"{num(k)}%{{{v}}}" for k, v in sorted(stops.items())) + "}"


def logo_css(c: dict) -> str:
    css = (
        f".dwl-edge{{fill:none;stroke:{c['edge']};stroke-width:{EDGE_W};stroke-linejoin:round}}"
        f".dwl-weight{{fill:none;stroke:{c['edge']};stroke-opacity:.3;stroke-width:1.4}}"
        f".dwl-pulse{{fill:none;stroke:{c['pulse']};stroke-width:{EDGE_W};stroke-linecap:round;stroke-linejoin:round}}"
        f".dwl-node{{fill:{c['node']};stroke:{c['edge']};stroke-width:{NODE_W}}}"
    )
    for i, flashes in enumerate(nodes().values()):
        css += flash_keyframes(f"dwl-n{i}", flashes, c)
    return css


def logo() -> str:
    run = f"{LOOP}s linear infinite"
    motion = (
        f".dwl-pulse{{stroke-dasharray:{DASH} 1.2;stroke-dashoffset:{DASH};animation:dwl-run {run}}}"
        f"@keyframes dwl-run{{0%{{stroke-dashoffset:{DASH}}}{num(RUN * 100)}%,100%{{stroke-dashoffset:-1}}}}"
        + "".join(f".dwl-n{i}{{animation:dwl-n{i} {run}}}" for i in range(len(nodes())))
        + "@media (prefers-reduced-motion:reduce){.dwl *{animation:none!important}}"
    )
    style = logo_css(LIGHT) + f"@media (prefers-color-scheme:dark){{{logo_css(DARK)}}}" + motion
    body = "".join(f'<path class="dwl-weight" d="{poly(w)}"/>' for w in WEIGHTS)
    body += f'<path class="dwl-edge" d="{poly(STROKE)}"/>'
    body += f'<path class="dwl-pulse" pathLength="1" d="{poly(STROKE)}"/>'
    body += "".join(
        f'<circle class="dwl-node dwl-n{i}" cx="{num(x)}" cy="{num(y)}" r="{NODE_R}"/>'
        for i, (x, y) in enumerate(nodes())
    )
    # cropped to the drawing (plus room for the nodes) so it fills the navbar slot
    pad = NODE_R + NODE_W / 2 + 1.5
    x0, x1, y0, y1 = S - pad, WR + pad, T - pad, B + pad
    side = max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    vb = f"{num(cx - side / 2)} {num(cy - side / 2)} {num(side)} {num(side)}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" class="dwl" viewBox="{vb}" width="100%" height="100%" '
        f'aria-hidden="true"><style>{style}</style>{body}</svg>\n'
    )


# ─── favicon ────────────────────────────────────────────────────────────────


def favicon_body(c: dict, rounded: bool = True) -> str:
    rx = ' rx="14"' if rounded else ""
    return (
        f'<rect width="64" height="64"{rx} fill="{c["tile"]}"/>'
        f'<path d="{poly(STROKE)}" fill="none" stroke="{c["knock"]}" stroke-width="5.5" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        + "".join(f'<circle cx="{num(x)}" cy="{num(y)}" r="4.2" fill="{c["knock"]}"/>' for x, y in nodes())
    )


def favicon() -> str:
    """Both themes in one file, picked by the browser's colour scheme."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
        "<style>.d{display:none}@media (prefers-color-scheme:dark){.l{display:none}.d{display:inline}}</style>"
        f'<g class="l">{favicon_body(LIGHT)}</g><g class="d">{favicon_body(DARK)}</g></svg>\n'
    )


def icon_png(size: int = 512) -> bytes:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="{size}" height="{size}">'
        f"{favicon_body(LIGHT, rounded=False)}</svg>"
    )
    return bytes(resvg_py.svg_to_bytes(svg_string=svg))


def main() -> None:
    outputs = {
        ASSETS / "logo.svg": logo().encode(),
        ASSETS / "favicon.svg": favicon().encode(),
        ASSETS / "icon.png": icon_png(),
    }
    for path, data in outputs.items():
        path.write_bytes(data)
        print(f"  wrote {path.relative_to(ASSETS.parent).as_posix():20} {len(data) / 1024:5.1f} KB")


if __name__ == "__main__":
    main()
