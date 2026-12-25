"""ASCII globe for the profile header.

Builds a land mask from Natural Earth 110m land outlines (public domain),
renders a slowly spinning globe frame by frame as ASCII characters and
returns the SVG fragment that plays the frames with CSS.

  python3 scripts/globe.py build-mask path/to/ne_110m_land.geojson   -> scripts/land_mask.b64
"""
import base64, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MASK_FILE = os.path.join(HERE, "land_mask.b64")
RES = 0.5                      # degrees per mask cell
MW, MH = int(360 / RES), int(180 / RES)


# ------------------------------------------------------------------ land mask
def build_mask(geojson_path):
    data = json.load(open(geojson_path, encoding="utf-8"))
    rings = []
    for f in data["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            rings.extend(poly)
    bits = bytearray(MW * MH)
    for i in range(MH):
        lat = 90 - (i + 0.5) * RES
        row = bytearray(MW)
        for ring in rings:
            xs = []
            for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
                if (y1 > lat) != (y2 > lat):
                    xs.append(x1 + (lat - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                j0 = max(0, int(math.ceil((a + 180) / RES - 0.5)))
                j1 = min(MW - 1, int(math.floor((b + 180) / RES - 0.5)))
                for j in range(j0, j1 + 1):
                    row[j] ^= 1
        bits[i * MW:(i + 1) * MW] = row
    packed = bytearray((len(bits) + 7) // 8)
    for k, v in enumerate(bits):
        if v:
            packed[k >> 3] |= 1 << (k & 7)
    with open(MASK_FILE, "w") as fh:
        fh.write(base64.b64encode(bytes(packed)).decode())
    print("mask written", MASK_FILE, sum(bits), "land cells")


def load_mask():
    packed = base64.b64decode(open(MASK_FILE).read())
    return lambda i, j: (packed[(i * MW + j) >> 3] >> ((i * MW + j) & 7)) & 1


# ------------------------------------------------------------------ rendering
RAMP = ".,:-=+*#%@"
TIERS = [(0.34, "g0"), (0.56, "g1"), (0.74, "g2"), (9, "g3")]
HOME = (40.65, 35.83)          # Amasya


def render(rows=44, cols=73, frames=144, tilt_deg=24, start_lon=10):
    land = load_mask()
    t = math.radians(tilt_deg)
    ct, st = math.cos(t), math.sin(t)
    L = (-0.5, 0.42, 0.76)
    n = math.sqrt(sum(c * c for c in L))
    L = tuple(c / n for c in L)
    out = []
    for f in range(frames):
        rot = start_lon - 360.0 * f / frames          # longitude facing the viewer (Earth spins eastward)
        grid = [[None] * cols for _ in range(rows)]
        for r in range(rows):
            ny = 1 - (r + 0.5) / rows * 2
            for c in range(cols):
                nx = (c + 0.5) / cols * 2 - 1
                d2 = nx * nx + ny * ny
                if d2 > 1:
                    continue
                nz = math.sqrt(1 - d2)
                y = ny * ct + nz * st
                z = -ny * st + nz * ct
                lat = math.degrees(math.asin(max(-1, min(1, y))))
                lon = math.degrees(math.atan2(nx, z)) + rot
                lon = (lon + 180) % 360 - 180
                i = min(MH - 1, int((90 - lat) / RES))
                j = min(MW - 1, int((lon + 180) / RES))
                if not land(i, j):
                    continue
                b = 0.16 + 0.74 * max(0.0, nx * L[0] + ny * L[1] + nz * L[2])
                ch = RAMP[min(len(RAMP) - 1, int(b * len(RAMP)))]
                cls = next(k for lim, k in TIERS if b < lim)
                grid[r][c] = (ch, cls)
        # home marker
        la, lo = map(math.radians, HOME)
        lo -= math.radians(rot)
        x, y, z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
        vy = y * ct - z * st
        vz = y * st + z * ct
        home = None
        if vz > 0.12:
            c = int((x + 1) / 2 * cols)
            r = int((1 - vy) / 2 * rows)
            if 0 <= r < rows and 0 <= c < cols:
                grid[r][c] = ("@", "hm")
                home = (r, c)
        out.append((rot % 360, grid, home))
    return out


def svg_fragment(cx, cy, rows=44, cols=73, lh=9.0, frames=120, period=16.0):
    cw = lh * rows / cols                       # keep the globe round
    R = rows * lh / 2
    x0, y0 = cx - R, cy - R
    dt = period / frames
    parts = []
    for k, (rot, grid, home) in enumerate(render(rows, cols, frames)):
        texts = []
        for r, row in enumerate(grid):
            cells = [i for i, v in enumerate(row) if v is not None]
            if not cells:
                continue
            y = round(y0 + (r + 0.78) * lh, 1)
            s0, s1 = cells[0], cells[-1]
            html, cur = [], None
            for c in range(s0, s1 + 1):
                v = row[c]
                if v is None:
                    html.append(" ")
                    continue
                ch, cls = v
                if cls != cur:
                    if cur is not None:
                        html.append("</tspan>")
                    html.append(f'<tspan class="{cls}">')
                    cur = cls
                html.append(ch)
            html.append("</tspan>")
            n = s1 - s0 + 1
            texts.append(f'<text x="{round(x0 + s0 * cw, 1)}" y="{y}" textLength="{round(n * cw, 1)}">{"".join(html)}</text>')
        if home:
            hr, hc = home
            lx = round(x0 + (hc + 1.6) * cw, 1)
            ly = round(y0 + (hr + 0.78) * lh, 1)
            texts.append(f'<rect x="{lx - 2}" y="{ly - 9}" width="52" height="12" rx="2" class="lb"/><text x="{lx + 1}" y="{ly}" class="hl">Amasya</text>')
        texts.append(f'<text x="{round(cx + R - 4)}" y="{round(cy + R + 18)}" class="hud" text-anchor="end">rotation {rot:6.1f}°</text>')
        delay = round(-((frames - k) % frames) * dt, 3)
        parts.append(f'<g class="fr" style="animation-delay:{delay}s">{"".join(texts)}</g>')
    css = f"""
    .fr {{ visibility: hidden; animation: fr {period}s infinite; }}
    @keyframes fr {{ 0% {{ visibility: visible; }} {100 / frames:.4f}% {{ visibility: hidden; }} 100% {{ visibility: hidden; }} }}
    .globe text {{ font: 700 {round(lh * 1.06, 1)}px ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace; }}
    .g0 {{ fill: #1E6B4E; }} .g1 {{ fill: #2FA374; }} .g2 {{ fill: #4FD1A5; }} .g3 {{ fill: #A7F3D0; }}
    .hm {{ fill: #FBBF24; }} .hl {{ font: 700 10px -apple-system,'Segoe UI',Helvetica,Arial,sans-serif !important; fill: #FBBF24; }}
    .lb {{ fill: #0B0F17; fill-opacity: .85; }}
    .hud {{ font: 500 11px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace !important; fill: #475569; }}
    """
    disc = f'''<circle cx="{cx}" cy="{cy}" r="{R + 26}" fill="url(#atmo)"/>
    <circle cx="{cx}" cy="{cy}" r="{R + 1}" fill="url(#ocean)"/>
    <circle cx="{cx}" cy="{cy}" r="{R + 1}" fill="none" stroke="#5EEAD4" stroke-opacity=".18"/>'''
    defs = f'''<radialGradient id="ocean" cx=".36" cy=".32" r=".8"><stop offset="0" stop-color="#10284A"/><stop offset=".7" stop-color="#0A1A33"/><stop offset="1" stop-color="#060E1D"/></radialGradient>
    <radialGradient id="atmo"><stop offset=".78" stop-color="#5EEAD4" stop-opacity=".16"/><stop offset="1" stop-color="#5EEAD4" stop-opacity="0"/></radialGradient>'''
    return defs, css, disc + f'<g class="globe" xml:space="preserve">{"".join(parts)}</g>'


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "build-mask":
        build_mask(sys.argv[2])
