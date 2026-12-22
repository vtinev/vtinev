#!/usr/bin/env python3
"""Builds the profile README graphics (light + dark) and the stack icon block.

Edit the data below, then run:  python3 assets/build.py
"""
import base64
import json
import struct
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
README = OUT.parent / "README.md"

THEMES = {
    "dark": dict(card="#11161d", border="#2a313c", text="#e6edf3", muted="#9198a1",
                 faint="#1a2029", accent="#ff7a45", accent2="#ffb86b", glow=".16",
                 cells=["#1f252e", "#5a2e1c", "#9a4423", "#d9602e", "#ff7a45"]),
    "light": dict(card="#f8f9fb", border="#d8dee4", text="#1f2328", muted="#59636e",
                  faint="#eef1f4", accent="#c94a14", accent2="#e8873a", glow=".10",
                  cells=["#eef1f4", "#fbd3bd", "#f5a57a", "#e2703d", "#c94a14"]),
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# The wide card at the top of the grid.
HERO = dict(slug="onescan", name="OneScan Menu", tag="SaaS · live", live=True,
            link="onescan.menu",
            lines=["Restaurant SaaS in production: QR menus, ordering,",
                   "reservations, tables and staff. 16 menu designs,",
                   "any language, and a live MCP connector for Claude."],
            stack=["Next.js", "PostgreSQL", "Drizzle", "Stripe", "MCP", "next-intl"],
            qr="qr-onescan.json", shot="screens/onescan/showcase.jpg")

# Second wide card, right below the hero. Instead of another QR it shows a
# small Fivefold board in the game's own colours (hit / near / miss on navy).
GAMES = dict(slug="wordtavern", name="WordTavern", tag="games · live", live=True,
             link="wordtavern.app",
             lines=["Free multiplayer word games in the browser and as",
                    "a Discord Activity: 10 games, rooms, daily puzzles.",
                    "English and Bulgarian, with its own dictionary."],
             stack=["Next.js", "TypeScript", "WebSockets", "SQLite", "Discord SDK", "Docker"],
             board=[("CRANE", "xnxxx"), ("SHORT", "nxnnx"), ("LORDS", "xhhhh"),
                    ("WORDS", "hhhhh"), ("", "")],
             shot="screens/wordtavern/hub.jpg")

# Third wide card: open source, so it links to the repo. Its tile is a price
# history chart that steps down to a new low, like the app's own.
PRICES = dict(slug="dropkeep", name="Dropkeep", tag="open source · AGPL-3.0", live=True,
              link="github.com/vtinev/dropkeep",
              lines=["Self-hosted price, deal and property tracker. Search",
                     "many stores at once, keep price history and get",
                     "Telegram or push alerts when prices drop."],
              stack=["FastAPI", "React", "SQLite", "Playwright", "Ollama", "Docker"],
              chart=[480, 480, 470, 470, 452, 452, 446, 446, 430, 430, 412, 394],
              shot="screens/dropkeep/overview.jpg")

# Fourth wide card: the phone app. Its tile is a tiny agent list with the
# ones that need you on top, like the app's own "Needs you" tab.
PHONE = dict(slug="pocketdevdesk", name="PocketDevDesk", tag="open source · Apache-2.0", live=True,
             link="github.com/vtinev/pocketdevdesk",
             lines=["Android app to supervise coding agents on your own",
                    "machines over SSH: native chats, hold-to-approve",
                    "commands, home screen widgets and mods."],
             stack=["Flutter", "Dart", "Rust", "SSH", "Android"],
             agents=[("Add rate limiting", "needs you", "#f5b94a"),
                     ("Clean the build", "needs you", "#f5b94a"),
                     ("Upgrade guide", "working", "#4d8dff"),
                     ("Fix login crash", "done", "#3ddc84")],
             shot="screens/pocketdevdesk/hero.jpg")

# WordTavern tile colours: (fill, letter). Same in both themes, like the QR.
TILES = dict(h=("#3ddc84", "#04220f"), n=("#f5b94a", "#2a1a00"), x=("#2a3b58", "#d3e2f3"))

# The grid of small cards below it, in reading order.
PROJECTS = [
    dict(slug="local-ai-hub", name="Local AI Hub", tag="self-hosted",
         lines=["Private AI on local models: legal, marketing",
                "and coding agents, Bulgarian RAG on BgGPT."],
         stack=["Open WebUI", "Ollama", "n8n", "pgvector"]),
    dict(slug="rtr", name="RTR Engineering", tag="client · live", live=True, link=True,
         lines=["Company website for an engineering firm,",
                "with a CMS the team edits themselves."],
         stack=["React", "Strapi", "Docker", "Caddy"]),
    dict(slug="neural-trader", name="Neural Trader", tag="trading",
         lines=["Intraday and swing trading bot with backtests,",
                "local-LLM checks and a live dashboard."],
         stack=["Node.js", "SQLite", "IBKR", "Docker"]),
    dict(slug="herdr", name="Herdr Setup", tag="open source", live=True, link=True,
         lines=["Layout, themes and 10 native mods for Herdr,",
                "plus session resume and OpenCode on local LLMs."],
         stack=["JavaScript", "GPUI", "PowerShell"]),
    dict(slug="pulsepad", name="PulsePad", tag="open source", live=True, link=True,
         lines=["A game controller as a MIDI instrument: synth,",
                "sampler, FX and a looper. Desktop app + plugin."],
         stack=["Rust", "egui", "CLAP", "VST3"]),
]

# Icons from skillicons.dev, in reading order. (id, tooltip)
ICONS = [
    ("react", "React"), ("ts", "TypeScript"), ("js", "JavaScript"),
    ("angular", "Angular"), ("nextjs", "Next.js"), ("redux", "Redux"),
    ("sass", "Sass / SCSS"), ("tailwind", "Tailwind CSS"), ("nodejs", "Node.js"),
    ("java", "Java"), ("fastapi", "FastAPI"), ("graphql", "GraphQL"),
    ("postgres", "PostgreSQL"), ("mongodb", "MongoDB"), ("sqlite", "SQLite"),
    ("docker", "Docker"), ("nginx", "Nginx"), ("vite", "Vite"), ("webpack", "Webpack"),
    ("jest", "Jest"), ("vitest", "Vitest"), ("git", "Git"), ("githubactions", "GitHub Actions"),
    ("ubuntu", "Ubuntu Server"), ("cloudflare", "Cloudflare"), ("gcp", "Google Cloud"),
]

STYLE = """<style>
    .pulse { animation: pulse 2.4s ease-out infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes pulse { 0% { transform: scale(1); opacity: .55; } 80%, 100% { transform: scale(2.6); opacity: 0; } }
    .cell { animation: pop .5s ease-out both; }
    @keyframes pop { from { opacity: 0; } }
    .cursor { animation: blink 1.1s steps(1) infinite; }
    @keyframes blink { 50% { opacity: 0; } }
    @media (prefers-reduced-motion: reduce) { .pulse, .cell, .cursor { animation: none; } }
  </style>"""


def frame(w, h, t, glow_x, glow_y):
    """Card background: border plus a soft accent glow in one corner."""
    return f'''<defs>
    <radialGradient id="glow" cx="{glow_x}" cy="{glow_y}" r="0.75">
      <stop offset="0" stop-color="{t["accent"]}" stop-opacity="{t["glow"]}"/>
      <stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}"/><stop offset="1" stop-color="{t["accent2"]}"/></linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{t["card"]}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="url(#glow)" stroke="{t["border"]}"/>'''


def eyebrow(x, y, p, t):
    """Small mono label above the title, with a pulsing dot for live projects."""
    label = escape(p["tag"].upper())
    dot = (f'<circle class="pulse" cx="{x + 4}" cy="{y - 4}" r="4" fill="{t["accent"]}"/>'
           if p.get("live") else "")
    return (f'{dot}<circle cx="{x + 4}" cy="{y - 4}" r="4" fill="{t["accent"]}"/>'
            f'<text x="{x + 16}" y="{y}" font-family="{MONO}" font-size="12" letter-spacing="1.2" '
            f'fill="{t["accent"]}">{label}</text>')


def pills(x, y, items, t):
    out = []
    for s in items:
        pw = 18 + len(s) * 7.6
        out.append(
            f'<rect x="{x:.0f}" y="{y}" width="{pw:.0f}" height="26" rx="13" fill="{t["faint"]}" stroke="{t["border"]}"/>'
            f'<text x="{x + pw / 2:.0f}" y="{y + 17.5}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="12.5" fill="{t["muted"]}">{escape(s)}</text>')
        x += pw + 8
    return "".join(out)


def lines(x, y, rows, t, size=15.5, step=24):
    return "".join(
        f'<text x="{x}" y="{y + i * step}" font-family="{SANS}" font-size="{size}" fill="{t["muted"]}">{escape(r)}</text>'
        for i, r in enumerate(rows))


def arrow(x, y, t):
    """Top-right ↗ hint that the card is a link."""
    return (f'<path d="M{x} {y + 10}L{x + 10} {y}M{x + 2} {y}H{x + 10}V{y + 8}" fill="none" '
            f'stroke="{t["muted"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}">\n  {STYLE}\n  {body}\n</svg>\n')


def header(t):
    w, h = 1200, 300
    rnd = random.Random(7)
    # Contribution-graph motif on the right, fading in toward the edge.
    cols, rows, size, gap = 26, 7, 18, 5
    x0 = w - 48 - cols * (size + gap) + gap
    y0 = (h - (rows * (size + gap) - gap)) // 2
    cells = []
    for c in range(cols):
        fade = c / (cols - 1)
        for r in range(rows):
            level = 0
            if rnd.random() < 0.25 + 0.6 * fade:
                level = min(4, 1 + int(rnd.random() * 4 * (0.4 + fade)))
            cells.append(
                f'<rect class="cell" style="animation-delay:{(c * rows + r) * 0.012:.3f}s" '
                f'x="{x0 + c * (size + gap)}" y="{y0 + r * (size + gap)}" width="{size}" height="{size}" '
                f'rx="4" fill="{t["cells"][level]}" opacity="{0.25 + 0.75 * fade:.2f}"/>')
    body = f'''{frame(w, h, t, "0.95", "0.5")}
  {"".join(cells)}
  <text x="56" y="92" font-family="{MONO}" font-size="18" fill="{t["muted"]}">~ $ whoami<tspan class="cursor" fill="{t["accent"]}"> ▍</tspan></text>
  <text x="54" y="160" font-family="{SANS}" font-size="62" font-weight="700" fill="{t["text"]}" letter-spacing="-1.5">Vasil Tinev</text>
  <rect x="56" y="182" width="72" height="5" rx="2.5" fill="url(#g)"/>
  <text x="56" y="226" font-family="{SANS}" font-size="24" fill="{t["text"]}">Senior Software Engineer · Team Lead</text>
  <text x="56" y="258" font-family="{SANS}" font-size="18" fill="{t["muted"]}">React, TypeScript, micro-frontends and AI integrations</text>'''
    return svg(w, h, "Vasil Tinev, Senior Software Engineer and Team Lead", body)


def qr_tile(p, t, tx, ty, tile):
    rows = json.loads((OUT / p["qr"]).read_text())
    n, quiet, pad = len(rows), 2, 14
    cell = (tile - 2 * pad) / (n + 2 * quiet)
    # QR stays dark-on-white in both themes so phones can always scan it.
    mods = "".join(
        f'<rect x="{tx + pad + (x + quiet) * cell:.2f}" y="{ty + pad + (y + quiet) * cell:.2f}" '
        f'width="{cell + 0.05:.2f}" height="{cell + 0.05:.2f}"/>'
        for y, r in enumerate(rows) for x, v in enumerate(r) if v == "1")
    return (f'<rect x="{tx}" y="{ty}" width="{tile}" height="{tile}" rx="14" fill="#ffffff" stroke="{t["border"]}"/>\n'
            f'  <g fill="#14181f">{mods}</g>')


def board_tile(p, t, tx, ty, tile):
    """Five-letter guess board on navy; tiles pop in row by row, last row waits."""
    pad, gap = 15, 4
    size = (tile - 2 * pad - 4 * gap) / 5
    out = [f'<rect x="{tx}" y="{ty}" width="{tile}" height="{tile}" rx="14" fill="#0b1424" stroke="{t["border"]}"/>']
    for r, (word, marks) in enumerate(p["board"]):
        for c in range(5):
            x, y = tx + pad + c * (size + gap), ty + pad + r * (size + gap)
            if not word:
                out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="5" '
                           f'fill="none" stroke="#27395a" stroke-width="1.5"/>')
                continue
            fill, ink = TILES[marks[c]]
            out.append(
                f'<g class="cell" style="animation-delay:{r * 0.35 + c * 0.07:.2f}s">'
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="5" fill="{fill}"/>'
                f'<text x="{x + size / 2:.1f}" y="{y + size / 2 + 6:.1f}" text-anchor="middle" font-family="{MONO}" '
                f'font-size="17" font-weight="700" fill="{ink}">{word[c]}</text></g>')
    # Blinking caret in the empty row, like a game waiting for the next guess.
    r = len(p["board"]) - 1
    cx, cy = tx + pad + size / 2 - 1, ty + pad + r * (size + gap) + 7
    out.append(f'<rect class="cursor" x="{cx:.1f}" y="{cy:.1f}" width="2" height="{size - 14:.1f}" fill="#f5b94a"/>')
    return "\n  ".join(out)


def chart_tile(p, t, tx, ty, tile):
    """Stepped price line falling to a dashed all-time low, with the low price marked."""
    pad, top, bottom = 18, 46, 30
    vals = p["chart"]
    hi, lo = max(vals) + 10, min(vals) - 10
    x = lambda i: tx + pad + i * (tile - 2 * pad) / (len(vals) - 1)
    y = lambda v: ty + top + (hi - v) * (tile - top - bottom) / (hi - lo)
    d = f"M{x(0):.1f} {y(vals[0]):.1f}" + "".join(f"H{x(i):.1f}V{y(v):.1f}" for i, v in enumerate(vals) if i)
    ly = y(min(vals))
    return f'''<rect x="{tx}" y="{ty}" width="{tile}" height="{tile}" rx="14" fill="#101a2e" stroke="{t["border"]}"/>
  <text x="{tx + pad}" y="{ty + 30}" font-family="{MONO}" font-size="12" fill="#8fa3c4">PRICE · 28 DAYS</text>
  <line x1="{tx + pad}" x2="{tx + tile - pad}" y1="{ly:.1f}" y2="{ly:.1f}" stroke="#3ddc84" stroke-width="1.2" stroke-dasharray="4 4" opacity=".7"/>
  <path d="{d}" fill="none" stroke="#4d8dff" stroke-width="2.6" stroke-linejoin="round"/>
  <circle class="pulse" cx="{x(len(vals) - 1):.1f}" cy="{ly:.1f}" r="5" fill="#3ddc84"/>
  <circle cx="{x(len(vals) - 1):.1f}" cy="{ly:.1f}" r="5" fill="#3ddc84"/>
  <text x="{tx + tile - pad}" y="{ty + tile - 12}" text-anchor="end" font-family="{MONO}" font-size="14" font-weight="700" fill="#3ddc84">€{min(vals)} low</text>'''


def agents_tile(p, t, tx, ty, tile):
    """Agent list in the app's colours: who needs you first, a pulse on each."""
    pad = 16
    out = [f'<rect x="{tx}" y="{ty}" width="{tile}" height="{tile}" rx="14" fill="#161412" stroke="{t["border"]}"/>',
           f'<text x="{tx + pad}" y="{ty + 30}" font-family="{MONO}" font-size="12" fill="#a89f91">AGENTS · 4</text>']
    for i, (name, state, col) in enumerate(p["agents"]):
        y = ty + 46 + i * 34
        loud = state == "needs you"
        out.append(f'<rect x="{tx + 10}" y="{y}" width="{tile - 20}" height="28" rx="7" '
                   f'fill="{"#2a2216" if loud else "#1f1c19"}" stroke="{col if loud else "#2c2925"}"/>')
        dot = f'<circle cx="{tx + 22}" cy="{y + 14}" r="3.5" fill="{col}"/>'
        if loud:
            dot = f'<circle class="pulse" cx="{tx + 22}" cy="{y + 14}" r="3.5" fill="{col}"/>' + dot
        out.append(dot)
        out.append(f'<text x="{tx + 32}" y="{y + 18}" font-family="{SANS}" font-size="11.5" fill="#ece6dc">{escape(name)}</text>')
    return "\n  ".join(out)


def jpeg_size(data):
    """Width and height from a JPEG's start-of-frame marker."""
    i = 2
    while i < len(data):
        marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + length
    raise ValueError("no JPEG frame")


def shot(p, t, w, y):
    """The project's screenshot inside the same card, under its name and stack.
    Embedded as data, since GitHub does not load images an SVG links to."""
    data = (OUT / p["shot"]).read_bytes()
    iw, ih = jpeg_size(data)
    x, sw = 24, w - 48
    sh = round(sw * ih / iw)
    uri = "data:image/jpeg;base64," + base64.b64encode(data).decode()
    return sh, f'''<clipPath id="shot"><rect x="{x}" y="{y}" width="{sw}" height="{sh}" rx="12"/></clipPath>
  <image x="{x}" y="{y}" width="{sw}" height="{sh}" href="{uri}" clip-path="url(#shot)" preserveAspectRatio="xMidYMid slice"/>
  <rect x="{x + 0.5}" y="{y + 0.5}" width="{sw - 1}" height="{sh - 1}" rx="12" fill="none" stroke="{t["border"]}"/>'''


def hero(p, t):
    w, h = 900, 250
    tile = 186
    tx, ty = w - 32 - tile, (h - tile) // 2
    pic = ""
    if p.get("shot"):
        sh, pic = shot(p, t, w, 246)
        h = 246 + sh + 24
    art = (qr_tile(p, t, tx, ty, tile) if p.get("qr") else chart_tile(p, t, tx, ty, tile) if p.get("chart")
           else agents_tile(p, t, tx, ty, tile) if p.get("agents") else board_tile(p, t, tx, ty, tile))
    body = f'''{frame(w, h, t, "0.0", "0.0")}
  {eyebrow(32, 46, p, t)}
  <text x="32" y="90" font-family="{SANS}" font-size="30" font-weight="700" fill="{t["text"]}" letter-spacing="-0.5">{escape(p["name"])}</text>
  <text x="{tx - 44}" y="46" text-anchor="end" font-family="{MONO}" font-size="14" fill="{t["accent"]}">{escape(p["link"])}</text>
  {arrow(tx - 36, 34, t)}
  {lines(32, 126, p["lines"], t, size=16.5, step=25)}
  {pills(32, 196, p["stack"], t)}
  {art}
  {pic}'''
    return svg(w, h, f'{p["name"]}: {" ".join(p["lines"])}', body)


def card(p, t):
    w, h = 440, 206
    body = f'''{frame(w, h, t, "1.0", "0.0")}
  {eyebrow(28, 42, p, t)}
  {arrow(w - 40, 32, t) if p.get("link") else ""}
  <text x="28" y="78" font-family="{SANS}" font-size="22" font-weight="650" fill="{t["text"]}">{escape(p["name"])}</text>
  {lines(28, 110, p["lines"], t)}
  {pills(28, 160, p["stack"], t)}'''
    return svg(w, h, f'{p["name"]}: {" ".join(p["lines"])}', body)


def icon_block():
    """One <picture> per icon so each gets its own hover tooltip (title)."""
    tags = []
    for i, name in ICONS:
        base = f"https://skillicons.dev/icons?i={i}&theme="
        tags.append(
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}dark">'
            f'<img src="{base}light" alt="{name}" title="{name}" width="44" height="44"></picture>')
    return "<p>\n" + "\n".join(tags) + "\n</p>"


for name, t in THEMES.items():
    (OUT / f"header-{name}.svg").write_text(header(t))
    for p in (HERO, GAMES, PRICES, PHONE):
        (OUT / f"{p['slug']}-{name}.svg").write_text(hero(p, t))
    for p in PROJECTS:
        (OUT / f"{p['slug']}-{name}.svg").write_text(card(p, t))

readme = README.read_text()
new = re.sub(r"(<!-- icons:start -->).*?(<!-- icons:end -->)",
             lambda m: m.group(1) + "\n" + icon_block() + "\n" + m.group(2), readme, flags=re.S)
README.write_text(new)
print("built", len(list(OUT.glob("*.svg"))), "svgs; icons", "updated" if new != readme else "unchanged")
