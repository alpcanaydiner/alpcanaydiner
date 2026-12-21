"""Generates the animated SVGs for the GitHub profile README."""
import sys, os
from xml.sax.saxutils import escape

OUT = sys.argv[1]
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def kt(points, total):
    """points: list of (time_s, value). Returns keyTimes, values strings."""
    pts = sorted(points, key=lambda p: p[0])
    if pts[0][0] != 0:
        pts.insert(0, (0, pts[0][1]))
    clean = []
    for t, v in pts:
        if clean and abs(clean[-1][0] - t) < 1e-6:
            clean[-1] = (t, v)
        else:
            clean.append((t, v))
    keys = ";".join(f"{t / total:.4f}" for t, _ in clean)
    vals = ";".join(str(v) for _, v in clean)
    return keys, vals


def typing_steps(text, t0, per_char, cw):
    return [(t0 + i * per_char, round(i * cw, 2)) for i in range(len(text) + 1)]


# ---------------------------------------------------------------- header
def header():
    W, H = 1200, 340
    phrases = [
        "Full-stack web geliştirici",
        "PHP ile e-ticaret sistemleri kuruyorum",
        "VitrinOS · TeklifOS · alpcan.ai",
        "Yüzüm Batı'ya, sırtım Doğu'ya dönük.",
    ]
    fs, cw = 22, 13.2
    x0, y0 = 80, 232
    type_c, hold, del_c, gap = 0.055, 2.2, 0.022, 0.35
    slots = []
    t = 0.3
    for p in phrases:
        n = len(p)
        start = t
        typed_end = start + n * type_c
        del_start = typed_end + hold
        del_end = del_start + n * del_c
        slots.append((p, start, typed_end, del_start, del_end))
        t = del_end + gap
    total = round(t, 2)

    rows = []
    for i, (p, s, te, ds, de) in enumerate(slots):
        n = len(p)
        pts = [(0, 0)] + typing_steps(p, s, type_c, cw)
        pts += [(ds + k * del_c, round((n - k) * cw, 2)) for k in range(n + 1)]
        keys, vals = kt(pts, total)
        cur_keys, cur_vals = kt([(t_, round(x0 + v + 2, 2)) for t_, v in pts], total)
        op_keys, op_vals = kt([(0, 0), (s, 1), (de + 0.01, 0)], total)
        rows.append(f'''
    <clipPath id="tc{i}"><rect x="{x0}" y="{y0 - 26}" height="36" width="0">
      <animate attributeName="width" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{keys}" values="{vals}"/></rect></clipPath>
    <g opacity="0">
      <animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{op_keys}" values="{op_vals}"/>
      <text x="{x0}" y="{y0}" clip-path="url(#tc{i})" class="sub" textLength="{round(n * cw, 1)}" lengthAdjust="spacingAndGlyphs">{escape(p)}</text>
      <rect class="cursor" y="{y0 - 19}" width="11" height="24" rx="1" x="{x0}">
        <animate attributeName="x" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{cur_keys}" values="{cur_vals}"/></rect>
    </g>''')

    # orbit ornament on the right
    cx, cy = 985, 170
    orbit = f'''
  <g transform="translate({cx} {cy})">
    <circle r="118" class="ring" stroke-dasharray="2 10"/>
    <circle r="84" class="ring"/>
    <circle r="50" class="ring" stroke-dasharray="4 6"/>
    <g class="spin slow"><circle cx="118" r="5" fill="#5EEAD4"/><circle cx="-118" r="3" fill="#A78BFA" opacity=".7"/></g>
    <g class="spin mid"><circle cy="-84" r="6" fill="#F472B6"/><circle cy="84" r="3" fill="#5EEAD4" opacity=".6"/></g>
    <g class="spin fast"><circle cx="50" r="4" fill="#FBBF24"/></g>
    <circle r="30" fill="url(#coreGrad)" class="core"/>
    <text y="7" text-anchor="middle" class="mono-mark">AA</text>
  </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Alpcan Aydıner — full-stack web geliştirici">
  <title>Alpcan Aydıner</title>
  <defs>
    <linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#5EEAD4"/><stop offset=".5" stop-color="#A78BFA"/><stop offset="1" stop-color="#F472B6"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-0.5 0;0.5 0;-0.5 0" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="coreGrad"><stop offset="0" stop-color="#A78BFA"/><stop offset="1" stop-color="#4C1D95"/></radialGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity=".04"/></pattern>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
    {"".join(r.split("</clipPath>")[0] + "</clipPath>" for r in rows)}
  </defs>
  <style>
    .name {{ font: 800 66px {SANS}; letter-spacing: -1.5px; }}
    .hello {{ font: 500 20px {MONO}; fill: #94A3B8; }}
    .sub {{ font: 500 {fs}px {MONO}; fill: #E2E8F0; }}
    .chip {{ font: 600 14px {SANS}; fill: #CBD5E1; }}
    .mono-mark {{ font: 800 20px {SANS}; fill: #fff; letter-spacing: 1px; }}
    .cursor {{ fill: #5EEAD4; animation: blink 1s steps(1) infinite; }}
    .ring {{ fill: none; stroke: #ffffff; stroke-opacity: .14; }}
    .spin {{ animation: spin linear infinite; transform-origin: 0 0; }}
    .slow {{ animation-duration: 24s; }} .mid {{ animation-duration: 14s; animation-direction: reverse; }} .fast {{ animation-duration: 8s; }}
    .core {{ animation: pulse 3s ease-in-out infinite; transform-origin: 0 0; }}
    .blob {{ animation: drift 18s ease-in-out infinite alternate; }}
    .b2 {{ animation-duration: 22s; animation-delay: -6s; }} .b3 {{ animation-duration: 26s; animation-delay: -12s; }}
    .rise {{ animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }}
    .d1 {{ animation-delay: .15s; }} .d2 {{ animation-delay: .3s; }}
    .dot {{ animation: pulse 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    @keyframes pulse {{ 50% {{ transform: scale(1.12); opacity: .85; }} }}
    @keyframes drift {{ 0% {{ transform: translate(0,0); }} 50% {{ transform: translate(120px,40px); }} 100% {{ transform: translate(-80px,-30px); }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: none; }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="#0B0F17"/>
    <g filter="url(#blur)" opacity=".55">
      <circle class="blob" cx="250" cy="60" r="160" fill="#7C3AED"/>
      <circle class="blob b2" cx="700" cy="320" r="170" fill="#0EA5E9"/>
      <circle class="blob b3" cx="1050" cy="40" r="150" fill="#DB2777"/>
    </g>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <g class="rise"><text x="{x0}" y="100" class="hello">// merhaba, ben</text></g>
    <g class="rise d1"><text x="{x0 - 3}" y="170" class="name" fill="url(#nameGrad)">Alpcan Aydıner</text></g>
    <text x="{x0 - 26}" y="{y0}" class="sub" fill="#5EEAD4" style="fill:#5EEAD4">›</text>
    <g class="rise d2" transform="translate(0 0)">
      <rect x="{x0}" y="270" width="200" height="34" rx="17" fill="#ffffff" fill-opacity=".06" stroke="#ffffff" stroke-opacity=".12"/>
      <circle class="dot" cx="{x0 + 20}" cy="287" r="5" fill="#34D399"/>
      <text x="{x0 + 34}" y="292" class="chip">Freelance · Amasya, TR</text>
      <rect x="{x0 + 212}" y="270" width="150" height="34" rx="17" fill="#ffffff" fill-opacity=".06" stroke="#ffffff" stroke-opacity=".12"/>
      <text x="{x0 + 287}" y="292" class="chip" text-anchor="middle">alpcan.net.tr ↗</text>
    </g>
    {"".join(r.split("</clipPath>")[1] for r in rows)}
    {orbit}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
</svg>'''


# ---------------------------------------------------------------- terminal
def terminal():
    W = 1200
    lh, top, x = 38, 96, 48
    fs, cw = 19, 11.4
    script = [
        ("cmd", "whoami"),
        ("out", [("Alpcan Aydıner", "#F1F5F9"), (" — freelance geliştirici & araştırmacı", "#94A3B8")]),
        ("cmd", "cat ~/stack.txt"),
        ("out", [("PHP", "#A78BFA"), (" · ", "#475569"), ("Laravel", "#F87171"),
                 (" · ", "#475569"), ("JavaScript", "#FDE047"), (" · ", "#475569"), ("MySQL/MariaDB", "#38BDF8"), (" · ", "#475569"), ("Linux", "#F1F5F9")]),
        ("cmd", "ls ~/urunler"),
        ("out", [("VitrinOS/", "#5EEAD4"), ("   ", "#fff"), ("TeklifOS/", "#5EEAD4"), ("   ", "#fff"), ("alpcan.ai/", "#5EEAD4"), ("   ", "#fff"), ("Vision3D/", "#5EEAD4")]),
        ("cmd", "echo $SU_AN"),
        ("out", [("E-ticaret projelerinde iş birliğine açığım.", "#E2E8F0")]),
    ]
    type_c = 0.07
    t = 0.6
    events = []
    for kind, data in script:
        if kind == "cmd":
            events.append((kind, data, t))
            t += len(data) * type_c + 0.35
        else:
            events.append((kind, data, t))
            t += 0.9
    final_t = t
    hold_end = final_t + 5.0
    total = round(hold_end + 0.8, 2)

    H = top + lh * (len(script) + 1) + 10
    defs, body = [], []
    for i, (kind, data, t0) in enumerate(events):
        y = top + i * lh
        if kind == "cmd":
            n = len(data)
            pts = [(0, 0)] + typing_steps(data, t0, type_c, cw)
            keys, vals = kt(pts, total)
            cx0 = x + 4 * cw
            ckeys, cvals = kt([(tt, round(cx0 + v + 1, 2)) for tt, v in pts], total)
            okeys, ovals = kt([(0, 0), (t0, 1), (t0 + n * type_c + 0.3, 0)], total)
            defs.append(f'<clipPath id="c{i}"><rect x="{cx0}" y="{y - 20}" height="28" width="0"><animate attributeName="width" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{keys}" values="{vals}"/></rect></clipPath>')
            pk, pv = kt([(0, 0), (t0 - 0.25, 1)], total)
            body.append(f'''<g opacity="0"><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{pk}" values="{pv}"/>
      <text x="{x}" y="{y}" class="t"><tspan fill="#34D399">➜</tspan><tspan fill="#5EEAD4" dx="{cw}">~</tspan></text>
      <text x="{cx0}" y="{y}" class="t" fill="#F8FAFC" clip-path="url(#c{i})" textLength="{round(n * cw, 1)}" lengthAdjust="spacingAndGlyphs">{escape(data)}</text>
      <rect y="{y - 16}" width="10" height="21" fill="#E2E8F0" opacity="0"><animate attributeName="x" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{ckeys}" values="{cvals}"/><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{okeys}" values="{ovals}"/></rect></g>''')
        else:
            spans = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in data)
            pk, pv = kt([(0, 0), (t0, 1)], total)
            body.append(f'<g opacity="0"><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{pk}" values="{pv}"/><text x="{x + 2 * cw}" y="{y}" class="t" xml:space="preserve">{spans}</text></g>')
    # final prompt
    y = top + len(events) * lh
    pk, pv = kt([(0, 0), (final_t, 1)], total)
    body.append(f'''<g opacity="0"><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{pk}" values="{pv}"/>
      <text x="{x}" y="{y}" class="t"><tspan fill="#34D399">➜</tspan><tspan fill="#5EEAD4" dx="{cw}">~</tspan></text>
      <rect x="{x + 4 * cw + 1}" y="{y - 16}" width="10" height="21" fill="#E2E8F0" class="blink"/></g>''')
    fk, fv = kt([(0, 1), (hold_end, 1), (total, 0)], total)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal: whoami — Alpcan Aydıner, freelance geliştirici. Stack: PHP, Laravel, JavaScript, MySQL/MariaDB, Linux.">
  <title>whoami</title>
  <defs>{"".join(defs)}<clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
  <style>
    .t {{ font: 500 {fs}px {MONO}; }}
    .bar {{ font: 600 14px {SANS}; fill: #64748B; }}
    .blink {{ animation: blink 1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="#0D1117"/>
    <rect width="{W}" height="48" fill="#161B22"/>
    <rect y="48" width="{W}" height="1" fill="#ffffff" fill-opacity=".06"/>
    <circle cx="28" cy="24" r="7" fill="#FF5F57"/><circle cx="52" cy="24" r="7" fill="#FEBC2E"/><circle cx="76" cy="24" r="7" fill="#28C840"/>
    <text x="{W / 2}" y="29" text-anchor="middle" class="bar">alpcan@amasya — zsh</text>
    <g>
      <animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" keyTimes="{fk}" values="{fv}"/>
      {"".join(body)}
    </g>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#ffffff" stroke-opacity=".1"/>
</svg>'''


# ---------------------------------------------------------------- project cards
def card(slug, title, lines, tags, accent, accent2, icon):
    W, H = 400, 190
    tag_svg, tx = [], 24
    for tg in tags:
        w = len(tg) * 7.4 + 22
        tag_svg.append(f'<rect x="{tx}" y="146" width="{w}" height="24" rx="12" fill="{accent}" fill-opacity=".12"/><text x="{tx + w / 2}" y="162.5" text-anchor="middle" class="tag" fill="{accent}">{escape(tg)}</text>')
        tx += w + 8
    desc = "".join(f'<text x="24" y="{102 + i * 22}" class="desc">{escape(l)}</text>' for i, l in enumerate(lines))
    return slug, f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}: {escape(' '.join(lines))}">
  <title>{escape(title)}</title>
  <defs>
    <linearGradient id="edge" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="{H}">
      <stop offset="0" stop-color="{accent}"/><stop offset=".35" stop-color="{accent}" stop-opacity="0"/><stop offset=".65" stop-color="{accent2}" stop-opacity="0"/><stop offset="1" stop-color="{accent2}"/>
      <animateTransform attributeName="gradientTransform" type="rotate" from="0 {W / 2} {H / 2}" to="360 {W / 2} {H / 2}" dur="6s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="glow" cx="0" cy="0" r="1"><stop offset="0" stop-color="{accent}" stop-opacity=".22"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
  </defs>
  <style>
    .title {{ font: 700 24px {SANS}; fill: #F8FAFC; }}
    .desc {{ font: 400 15px {SANS}; fill: #94A3B8; }}
    .tag {{ font: 600 12px {MONO}; }}
    .float {{ animation: float 4s ease-in-out infinite; }}
    @keyframes float {{ 50% {{ transform: translateY(-4px); }} }}
  </style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="#0D1117"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#glow)" transform="scale(1)"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="url(#edge)" stroke-width="2"/>
  <g class="float"><rect x="24" y="26" width="44" height="44" rx="12" fill="{accent}" fill-opacity=".14"/>{icon(46, 48, accent)}</g>
  <text x="82" y="57" class="title">{escape(title)}</text>
  {desc}
  {"".join(tag_svg)}
</svg>'''


def icon_shop(cx, cy, c):
    return f'<g fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M{cx-11} {cy-7}h22l-2.5 12h-17z"/><path d="M{cx-6} {cy-7}l2-6M{cx+6} {cy-7}l-2-6"/><circle cx="{cx-6}" cy="{cy+10}" r="1.6"/><circle cx="{cx+6}" cy="{cy+10}" r="1.6"/></g>'


def icon_doc(cx, cy, c):
    return f'<g fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M{cx-9} {cy-12}h12l6 6v18h-18z"/><path d="M{cx+3} {cy-12}v6h6M{cx-5} {cy+1}h10M{cx-5} {cy+6}h7"/></g>'


def icon_spark(cx, cy, c):
    return f'<g fill="{c}"><path d="M{cx-3} {cy-12}l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/><circle cx="{cx+9}" cy="{cy-9}" r="2.2"/><circle cx="{cx+8}" cy="{cy+9}" r="1.6"/></g>'


cards = [
    card("card-vitrinos", "VitrinOS", ["Temalanabilir e-ticaret altyapısı:", "endüstri, mobilya, hırdavat vitrinleri."],
         ["PHP 8", "MySQL", "JS"], "#5EEAD4", "#A78BFA", icon_shop),
    card("card-teklifos", "TeklifOS", ["Hızlı teklif ve proforma sistemi;", "dakikalar içinde PDF teklif."],
         ["PHP", "MySQL", "PDF"], "#FBBF24", "#F472B6", icon_doc),
    card("card-alpcanai", "alpcan.ai", ["Türkçe prompt kütüphanesi ve", "yapay zekâ deneyleri."],
         ["AI", "Prompt", "Web"], "#A78BFA", "#38BDF8", icon_spark),
]


# ---------------------------------------------------------------- footer wave
def footer():
    W, H = 1200, 140

    def wave(amp, y, length):
        d = f"M0 {y}"
        for k in range(0, 2 * W + length, length):
            d += f" q{length / 4} {-amp} {length / 2} 0 t{length / 2} 0"
        return d + f" V{H} H0 Z"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Görüşmek üzere">
  <defs><linearGradient id="wg" x1="0" x2="1"><stop offset="0" stop-color="#5EEAD4"/><stop offset=".5" stop-color="#A78BFA"/><stop offset="1" stop-color="#F472B6"/></linearGradient></defs>
  <style>
    .w {{ animation: slide linear infinite; }}
    .w1 {{ animation-duration: 14s; }} .w2 {{ animation-duration: 9s; animation-direction: reverse; }} .w3 {{ animation-duration: 20s; }}
    @keyframes slide {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-400px); }} }}
    .bye {{ font: 600 16px {MONO}; fill: #94A3B8; }}
  </style>
  <path class="w w1" d="{wave(18, 70, 400)}" fill="url(#wg)" opacity=".25"/>
  <path class="w w2" d="{wave(14, 88, 400)}" fill="url(#wg)" opacity=".35"/>
  <path class="w w3" d="{wave(10, 104, 400)}" fill="url(#wg)" opacity=".6"/>
</svg>'''


files = {"header.svg": header(), "terminal.svg": terminal(), "footer.svg": footer()}
for slug, svg in cards:
    files[slug + ".svg"] = svg
for name, svg in files.items():
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(name, len(svg))
