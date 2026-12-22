#!/usr/bin/env python3
"""
Generates the four engineering diagrams in hardware/diagrams/ as editable SVG.

    python hardware/diagrams/tools/generate_diagrams.py
    python hardware/diagrams/tools/render_png.py      # SVG -> 300 DPI PNG

Every connection drawn here is traceable to the firmware or the hardware docs:
  firmware/esp32_motor_controller/motor_controller.ino   (GPIO map, PWM, BT name)
  firmware/esp32_camera/esp32_camera.ino                  (camera pins, ports)
  hardware/components.md, hardware/pin_configuration.md, documentation/hardware_setup.md
Anything not verified there is drawn DASHED and labelled UNVERIFIED.

Canvas: 1754 x 1240 user units = A4 landscape at 150 dpi (rendered at 2x -> 300 dpi).
"""
import os
import textwrap
from xml.sax.saxutils import escape

OUT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1754, 1240
FONT = "Arial, Helvetica, 'Segoe UI', sans-serif"
DATE, REV = "2026-12-22", "1.0"

C = {
    "power": "#D32F2F",   # red    - positive power
    "gnd": "#212121",     # black  - ground
    "ctrl": "#1565C0",    # blue   - control signals
    "comm": "#2E7D32",    # green  - communication / data / wireless
    "motor": "#EF6C00",   # orange - motor outputs
    "video": "#6A1B9A",   # purple - video data flow (Fig. 4 only)
    "grey": "#757575",
    "bus": "#90A4AE",
    "ink": "#1F2933",
    "muted": "#52606D",
    "warn": "#C62828",
    "ok": "#1B5E20",
}
MARK = {C["power"]: "red", C["gnd"]: "black", C["ctrl"]: "blue", C["comm"]: "green",
        C["motor"]: "orange", C["video"]: "purple", C["grey"]: "grey", C["bus"]: "bus"}
UNVER = "14 8"   # dashed = unverified
DOT = "1 9"      # dotted (round caps) = wireless, not a wire


def esc(s):
    return escape(str(s))


class Doc:
    def __init__(self, fig, title, subtitle, fname, desc):
        self.fig, self.title, self.subtitle, self.fname, self.desc = fig, title, subtitle, fname, desc
        self.p = []

    def a(self, s):
        self.p.append(s)

    def layer(self, gid, label):
        self.a(f'<g id="{gid}" inkscape:groupmode="layer" inkscape:label="{esc(label)}">')

    def group(self, gid, title=None):
        self.a(f'<g id="{gid}">' + (f"<title>{esc(title)}</title>" if title else ""))

    def end(self):
        self.a("</g>")

    def save(self):
        path = os.path.join(OUT_DIR, self.fname + ".svg")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(self.p) + "\n")
        print("wrote", path)


# ----------------------------------------------------------------- primitives
def text(d, x, y, s, size=15, w="normal", anchor="start", fill=None, italic=False, halo=False, extra=""):
    fill = fill or C["ink"]
    st = ' font-style="italic"' if italic else ""
    hl = ' stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    if isinstance(s, (list, tuple)):
        body = "".join(
            f'<tspan font-weight="{o.get("w", w)}" fill="{o.get("fill", fill)}">{esc(t)}</tspan>' for t, o in s)
    else:
        body = esc(s)
    d.a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" '
        f'fill="{fill}"{st}{hl}{extra}>{body}</text>')


def lines(d, x, y, arr, size=15, lh=None, **kw):
    lh = lh or round(size * 1.45)
    for i, s in enumerate(arr):
        if s is None:
            continue
        if isinstance(s, dict):
            o = dict(kw)
            o.update({k: v for k, v in s.items() if k != "t"})
            text(d, x, y + i * lh, s["t"], size=o.pop("size", size), **o)
        else:
            text(d, x, y + i * lh, s, size, **kw)


def rect(d, x, y, w, h, fill="#FFFFFF", stroke=None, sw=2, rx=8, dash=None, cls="box", extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ' stroke="none"'
    da = f' stroke-dasharray="{dash}"' if dash else ""
    c = f' class="{cls}"' if cls else ""
    d.a(f'<rect{c} x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}{da}{extra}/>')


def _pathd(pts):
    """pts: (x, y) points; ('hop', x, y) inserts a semicircular bridge on a vertical run."""
    out, prev = [], None
    for p in pts:
        if p[0] == "hop":
            _, x, y = p
            r = 9
            down = prev is not None and prev[1] < y
            y1, y2 = (y - r, y + r) if down else (y + r, y - r)
            out.append(f"L{x},{y1} A{r},{r} 0 0 {1 if down else 0} {x},{y2}")
            prev = (x, y2)
            continue
        out.append(("M" if not out else "L") + f"{p[0]},{p[1]}")
        prev = p
    return " ".join(out)


def wire(d, pts, color, width=3, dash=None, start=False, end=False, cls="wire", cap=None, title=None):
    cap = cap or ("round" if dash == DOT else "butt")
    m = MARK.get(color, "black")
    attrs = (f'class="{cls}" d="{_pathd(pts)}" fill="none" stroke="{color}" stroke-width="{width}" '
             f'stroke-linejoin="round" stroke-linecap="{cap}"')
    if dash:
        attrs += f' stroke-dasharray="{dash}"'
    if start:
        attrs += f' marker-start="url(#arr-{m})"'
    if end:
        attrs += f' marker-end="url(#arr-{m})"'
    d.a(f"<path {attrs}>" + (f"<title>{esc(title)}</title>" if title else "") + "</path>")
    for p in pts:
        if p[0] == "hop":
            _, x, y = p
            d.a(f'<path d="M{x},{y - 13} L{x},{y - 9} A9,9 0 0 1 {x},{y + 9} L{x},{y + 13}" fill="none" '
                f'stroke="{color}" stroke-width="{width}"/>')


def dot(d, x, y, color=None, r=6):
    d.a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color or C["gnd"]}"/>')


def pin(d, x, y, name, side, color=None, used=True, size=15):
    """Pad on a board edge; label drawn inside the board."""
    col = color or (C["ink"] if used else "#9AA5B1")
    d.a(f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" fill="#FFFFFF" stroke="{col}" stroke-width="2"/>')
    if side == "right":
        text(d, x - 14, y + 5, name, size, "bold" if used else "normal", "end", col)
    elif side == "left":
        text(d, x + 14, y + 5, name, size, "bold" if used else "normal", "start", col)
    elif side == "bottom":
        text(d, x, y - 14, name, size, "bold" if used else "normal", "middle", col)


def ground(d, x, y):
    d.a(f'<g class="gnd-symbol"><line x1="{x}" y1="{y}" x2="{x}" y2="{y + 18}" stroke="{C["gnd"]}" stroke-width="3"/>'
        f'<line x1="{x - 16}" y1="{y + 18}" x2="{x + 16}" y2="{y + 18}" stroke="{C["gnd"]}" stroke-width="3"/>'
        f'<line x1="{x - 10}" y1="{y + 25}" x2="{x + 10}" y2="{y + 25}" stroke="{C["gnd"]}" stroke-width="3"/>'
        f'<line x1="{x - 4}" y1="{y + 32}" x2="{x + 4}" y2="{y + 32}" stroke="{C["gnd"]}" stroke-width="3"/></g>')


def motor(d, cx, cy, r, gid, title):
    d.group(gid, title)
    d.a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" stroke="{C["ink"]}" stroke-width="3"/>')
    text(d, cx, cy + 9, "M", 26, "bold", "middle")
    d.end()


def battery(d, x, y):
    """Vertical battery symbol, + lead up from (x, y), - lead down from (x, y + 48)."""
    s = C["ink"]
    d.a(f'<g class="battery-symbol">'
        f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 12}" stroke="{s}" stroke-width="2"/>'
        f'<line x1="{x - 16}" y1="{y + 12}" x2="{x + 16}" y2="{y + 12}" stroke="{s}" stroke-width="3"/>'
        f'<line x1="{x - 8}" y1="{y + 20}" x2="{x + 8}" y2="{y + 20}" stroke="{s}" stroke-width="5"/>'
        f'<line x1="{x - 16}" y1="{y + 28}" x2="{x + 16}" y2="{y + 28}" stroke="{s}" stroke-width="3"/>'
        f'<line x1="{x - 8}" y1="{y + 36}" x2="{x + 8}" y2="{y + 36}" stroke="{s}" stroke-width="5"/>'
        f'<line x1="{x}" y1="{y + 36}" x2="{x}" y2="{y + 48}" stroke="{s}" stroke-width="2"/></g>')


def bt_icon(d, x, y, color=None, s=1.0):
    c = color or C["comm"]
    k = lambda v: round(v * s, 1)
    d.a(f'<path d="M{x - k(7)},{y - k(7)} L{x + k(7)},{y + k(6)} L{x},{y + k(13)} L{x},{y - k(13)} '
        f'L{x + k(7)},{y - k(6)} L{x - k(7)},{y + k(7)}" fill="none" stroke="{c}" stroke-width="2.6" '
        f'stroke-linejoin="round" stroke-linecap="round"/>')


def wifi_icon(d, x, y, color=None):
    c = color or C["comm"]
    d.a(f'<g class="wifi-icon"><circle cx="{x}" cy="{y}" r="3.5" fill="{c}"/>'
        + "".join(f'<path d="M{x - r * 0.75},{y - r * 0.66} A{r},{r} 0 0 1 {x + r * 0.75},{y - r * 0.66}" '
                  f'fill="none" stroke="{c}" stroke-width="2.8" stroke-linecap="round"/>' for r in (9, 16, 23))
        + "</g>")


def antenna_meander(d, x, y, w, h):
    n, step = 6, w / 6
    pts = [f"M{x},{y + h}"]
    for i in range(n):
        xx = x + i * step
        pts.append(f"L{xx},{y} L{xx + step / 2},{y} L{xx + step / 2},{y + h} L{xx + step},{y + h}")
    d.a(f'<path d="{" ".join(pts)}" fill="none" stroke="#B8860B" stroke-width="2"/>')


def phone_icon(d, x, y):
    d.a(f'<rect x="{x}" y="{y}" width="24" height="42" rx="4" fill="#FFFFFF" stroke="{C["ink"]}" stroke-width="2"/>'
        f'<rect x="{x + 4}" y="{y + 6}" width="16" height="26" fill="#C8E6C9"/>'
        f'<circle cx="{x + 12}" cy="{y + 37}" r="2" fill="{C["ink"]}"/>')


def heatsink(d, x, y, w, h):
    rect(d, x, y, w, h, "#B0BEC5", "#607D8B", 2, 3, cls=None)
    for i in range(1, int(w / 10)):
        d.a(f'<line x1="{x + i * 10}" y1="{y + 4}" x2="{x + i * 10}" y2="{y + h - 4}" stroke="#78909C" stroke-width="2"/>')


def jumper(d, x, y, removed=True, unverified=False):
    """2-pin header; cap drawn only if fitted."""
    col = C["warn"] if unverified else C["ink"]
    d.a(f'<circle cx="{x}" cy="{y}" r="4" fill="{col}"/><circle cx="{x + 14}" cy="{y}" r="4" fill="{col}"/>')
    if not removed:
        d.a(f'<rect x="{x - 7}" y="{y - 7}" width="28" height="14" rx="3" fill="none" stroke="{col}" stroke-width="2"/>')
    if unverified:
        d.a(f'<rect x="{x - 8}" y="{y - 8}" width="30" height="16" rx="3" fill="none" stroke="{col}" '
            f'stroke-width="1.6" stroke-dasharray="4 3"/>')


def screw_terminal(d, x, y, horizontal=True):
    if horizontal:   # terminal on a bottom edge
        d.a(f'<rect x="{x - 13}" y="{y - 8}" width="26" height="16" rx="2" fill="#4FC3F7" stroke="#0277BD" stroke-width="1.5"/>'
            f'<circle cx="{x}" cy="{y}" r="4" fill="#FFFFFF" stroke="#0277BD" stroke-width="1.5"/>')
    else:            # terminal on a right edge
        d.a(f'<rect x="{x - 8}" y="{y - 13}" width="16" height="26" rx="2" fill="#4FC3F7" stroke="#0277BD" stroke-width="1.5"/>'
            f'<circle cx="{x}" cy="{y}" r="4" fill="#FFFFFF" stroke="#0277BD" stroke-width="1.5"/>')


def warn_tag(d, x, y, w, h, title, body=(), size=15):
    """Hatched, dashed-border callout for unverified items."""
    rect(d, x, y, w, h, "url(#hatch)", C["warn"], 2, 6, UNVER)
    text(d, x + 14, y + 24, title, size + 1, "bold", fill=C["warn"])
    lines(d, x + 14, y + 46, list(body), 14, 20, fill=C["ink"])


def wrap(s, width_px, size):
    return textwrap.wrap(s, max(10, int(width_px / (size * 0.53))))


# ----------------------------------------------------------------- page furniture
BY, BH = 1004, 212   # bottom band (legend / notes / title block)


def start(d):
    d.a('<?xml version="1.0" encoding="UTF-8"?>')
    d.a(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
        f'version="1.1" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
    d.a(f"<title>Figure {d.fig} - {esc(d.title)} (Robotics Monitoring System)</title>")
    d.a(f"<desc>{esc(d.desc)}</desc>")
    d.a("<defs>")
    for color, name in MARK.items():
        d.a(f'<marker id="arr-{name}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="4.2" markerHeight="4.2" '
            f'markerUnits="strokeWidth" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>')
    d.a('<pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<rect width="10" height="10" fill="#FFF5F5"/><line x1="0" y1="0" x2="0" y2="10" stroke="#FFD6D6" stroke-width="4"/></pattern>')
    d.a("</defs>")
    d.layer("layer-frame", "Frame & title")
    d.a(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#FFFFFF"/>')
    d.a(f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" fill="none" stroke="{C["ink"]}" stroke-width="2.5"/>')
    text(d, 40, 58, f"Figure {d.fig} — {d.title}", 30, "bold")
    text(d, 40, 90, d.subtitle, 16, fill=C["muted"])
    text(d, W - 40, 58, "ROBOTICS MONITORING SYSTEM", 16, "bold", "end", C["muted"])
    d.a(f'<line x1="24" y1="106" x2="{W - 24}" y2="106" stroke="{C["ink"]}" stroke-width="1.5"/>')
    d.end()


def legend(d, entries, x=24, w=576, cols=2):
    d.layer("layer-legend", "Legend")
    rect(d, x, BY, w, BH, "#FAFBFC", C["ink"], 1.5, 4)
    text(d, x + 16, BY + 26, "LEGEND", 16, "bold")
    colw = (w - 32) / cols
    per = -(-len(entries) // cols)
    for i, e in enumerate(entries):
        cx = x + 16 + (i // per) * colw
        cy = BY + 58 + (i % per) * 37
        kind = e.get("kind", "line")
        if kind == "line":
            wire(d, [(cx, cy), (cx + 52, cy)], e["color"], e.get("width", 3), e.get("dash"),
                 end=e.get("arrow", False), cls="legend-sample", cap=e.get("cap"))
        elif kind == "dot":
            d.a(f'<line x1="{cx}" y1="{cy}" x2="{cx + 52}" y2="{cy}" stroke="{C["gnd"]}" stroke-width="3"/>'
                f'<line x1="{cx + 26}" y1="{cy}" x2="{cx + 26}" y2="{cy + 14}" stroke="{C["gnd"]}" stroke-width="3"/>')
            dot(d, cx + 26, cy)
        elif kind == "hop":
            d.a(f'<line x1="{cx}" y1="{cy}" x2="{cx + 52}" y2="{cy}" stroke="{C["gnd"]}" stroke-width="3"/>')
            d.a(f'<path d="M{cx + 26},{cy - 15} L{cx + 26},{cy - 9} A9,9 0 0 1 {cx + 26},{cy + 9} L{cx + 26},{cy + 15}" '
                f'fill="none" stroke="{C["power"]}" stroke-width="3"/>')
        elif kind == "fill":
            rect(d, cx, cy - 11, 52, 22, e["fill"], e.get("stroke"), 1.5, 4, e.get("dash"), cls=None)
        text(d, cx + 64, cy + 5, e["label"], 14)
    d.end()


def notes(d, title, items, x=612, w=688, size=14):
    d.layer("layer-notes", "Verification notes")
    rect(d, x, BY, w, BH, "#FAFBFC", C["ink"], 1.5, 4)
    text(d, x + 16, BY + 26, title, 16, "bold")
    y = BY + 50
    for label, body, color in items:
        full = f"{label} {body}"
        ls = wrap(full, w - 32, size)
        for j, ln in enumerate(ls):
            if j == 0 and ln.startswith(label):
                text(d, x + 16, y, [(label, {"w": "bold", "fill": color}), (ln[len(label):], {})], size)
            else:
                text(d, x + 16, y, ln, size)
            y += 19
        y += 4
    if y > BY + BH:
        print(f"  !! notes overflow in fig {d.fig}: {y - BY - BH}px")
    d.end()


def title_block(d, rows, x=1312):
    w = W - 24 - x
    d.layer("layer-titleblock", "Title block")
    rect(d, x, BY, w, BH, "#FFFFFF", C["ink"], 1.5, 0)
    rh = BH / len(rows)
    for i, (k, v) in enumerate(rows):
        y = BY + i * rh
        if i:
            d.a(f'<line x1="{x}" y1="{y}" x2="{x + w}" y2="{y}" stroke="{C["ink"]}" stroke-width="1"/>')
        if k:
            text(d, x + 12, y + rh / 2 + 5, [(k + "  ", {"w": "bold", "fill": C["muted"]}), (v, {})], 14)
        else:
            text(d, x + 12, y + rh / 2 + 6, v, 16, "bold")
    d.end()


def finish(d):
    d.a("</svg>")
    d.save()


def tb_rows(fig, short, fname, source, status):
    return [(None, "ROBOTICS MONITORING SYSTEM"),
            ("DRAWING", f"Fig. {fig} — {short}"),
            ("FILE", f"{fname}.svg"),
            ("SOURCE", source),
            ("REV / DATE", f"{REV}  ·  {DATE}  ·  Sheet {fig} of 4"),
            ("STATUS", status)]


LEG_POWER = {"label": "Positive power (+)", "color": C["power"]}
LEG_GND = {"label": "Ground (GND)", "color": C["gnd"]}
LEG_CTRL = {"label": "Control signal (GPIO)", "color": C["ctrl"]}
LEG_MOTOR = {"label": "Motor output (L298N → motor)", "color": C["motor"], "width": 4}
LEG_WL = {"label": "Wireless link — NOT a wire", "color": C["comm"], "width": 4, "dash": DOT, "arrow": True}
LEG_UNV = {"label": "Dashed = UNVERIFIED", "color": C["power"], "dash": UNVER}
LEG_DOT = {"kind": "dot", "label": "Junction (connected)"}
LEG_HOP = {"kind": "hop", "label": "Crossing, no connection"}


# ============================================================ FIGURE 1
def fig1():
    d = Doc(1, "ESP32-WROOM Motor Controller Circuit",
            "ESP32-WROOM DevKit → L298N dual H-bridge → DC motors   |   GPIO source: firmware/esp32_motor_controller/motor_controller.ino",
            "motor_controller_circuit",
            "ESP32-WROOM GPIO25/26/27/18/19/23 drive L298N ENA/IN1/IN2/IN3/IN4/ENB. Channel A (OUT1/OUT2) = steering motor, "
            "Channel B (OUT3/OUT4) = drive motor(s). Motor supply, battery ground, 5V-EN jumper and ESP32 field power are UNVERIFIED.")
    start(d)

    # ---------------- boards
    d.layer("layer-components", "Components")
    # Bluetooth controller (logical endpoint)
    d.group("bt-controller", "Bluetooth controller - phone with serial RC app")
    rect(d, 230, 126, 240, 78, "#F1F8E9", C["comm"], 2, 10)
    phone_icon(d, 246, 144)
    text(d, 284, 160, "Bluetooth controller", 16, "bold")
    text(d, 284, 183, "Phone + serial RC app", 14, fill=C["muted"])
    d.end()

    # ESP32-WROOM
    d.group("esp32-wroom", "ESP32-WROOM DevKit (motor controller)")
    rect(d, 200, 260, 300, 550, "#EEF3F8", "#37474F", 2.5, 12)
    rect(d, 250, 272, 200, 90, "#CFD8DC", "#546E7A", 2, 4, cls=None)
    antenna_meander(d, 262, 278, 176, 18)
    text(d, 350, 330, "ESP32-WROOM-32", 15, "bold", "middle")
    text(d, 350, 350, "Wi-Fi + Bluetooth SoC", 14, anchor="middle", fill=C["muted"])
    text(d, 350, 392, "ESP32-WROOM DevKit", 18, "bold", "middle")
    text(d, 350, 414, "Motor controller · 3.3 V GPIO", 14, anchor="middle", fill=C["muted"])
    for y, n in [(470, "GPIO25"), (515, "GPIO26"), (560, "GPIO27"), (620, "GPIO18"), (665, "GPIO19"), (710, "GPIO23"), (770, "GND")]:
        pin(d, 500, y, n, "right")
    rect(d, 325, 800, 50, 18, "#9E9E9E", "#616161", 1.5, 2, cls=None)
    text(d, 350, 792, "USB", 14, "bold", "middle", C["muted"])
    d.end()

    # L298N
    d.group("l298n", "L298N dual H-bridge motor driver")
    rect(d, 820, 260, 320, 550, "#FFF4F1", "#8E2A1E", 2.5, 12)
    heatsink(d, 925, 276, 110, 80)
    text(d, 980, 392, "L298N", 22, "bold", "middle")
    text(d, 980, 414, "Dual H-Bridge Motor Driver", 14, anchor="middle", fill=C["muted"])
    rect(d, 828, 450, 116, 128, "#FFE3DA", None, 0, 6, cls=None)
    rect(d, 828, 600, 116, 128, "#FFE3DA", None, 0, 6, cls=None)
    text(d, 936, 525, "CH A", 14, "bold", "end", "#8E2A1E")
    text(d, 936, 675, "CH B", 14, "bold", "end", "#8E2A1E")
    for y, n in [(470, "ENA"), (515, "IN1"), (560, "IN2"), (620, "IN3"), (665, "IN4"), (710, "ENB")]:
        pin(d, 820, y, n, "left")
    jumper(d, 884, 470)
    text(d, 906, 475, "ENA jumper removed", 14, fill=C["muted"])
    jumper(d, 884, 710)
    text(d, 906, 715, "ENB jumper removed", 14, fill=C["muted"])
    for y, n in [(470, "OUT1"), (520, "OUT2"), (660, "OUT3"), (710, "OUT4")]:
        screw_terminal(d, 1140, y, horizontal=False)
        text(d, 1124, y + 5, n, 15, "bold", "end")
    text(d, 1124, 548, "Motor A", 14, anchor="end", fill=C["muted"])
    text(d, 1124, 738, "Motor B", 14, anchor="end", fill=C["muted"])
    jumper(d, 844, 767, removed=True, unverified=True)
    text(d, 872, 772, "5V-EN jumper: UNVERIFIED", 14, "bold", fill=C["warn"])
    for x, n in [(900, "+5V"), (980, "GND"), (1080, "VMS (motor +)")]:
        screw_terminal(d, x, 810)
        text(d, x, 797, n, 14, "bold", "middle")
    d.end()

    # Motors
    motor(d, 1330, 495, 48, "motor-m1", "M1 steering DC motor")
    lines(d, 1394, 478, [{"t": "M1 — Steering DC Motor", "w": "bold", "size": 17},
                         "Driven by L298N Channel A (OUT1/OUT2)", "Voltage / current rating: TBD",
                         "Lead polarity not documented"], 14, 21)
    motor(d, 1330, 685, 48, "motor-m2", "M2 drive DC motor(s)")
    lines(d, 1394, 668, [{"t": "M2 — Drive DC Motor(s)", "w": "bold", "size": 17},
                         "Driven by L298N Channel B (OUT3/OUT4)", "Motor count & rating: TBD",
                         {"t": "Parallel wiring of >1 motor: UNVERIFIED", "fill": C["warn"]}], 14, 21)

    # Motor supply
    d.group("motor-supply", "Motor power supply - UNVERIFIED")
    rect(d, 1180, 850, 390, 112, "#FFF8F8", C["power"], 2, 8, UNVER)
    battery(d, 1215, 850)
    d.a(f'<path d="M1215,898 L1215,930 L1180,930" fill="none" stroke="{C["ink"]}" stroke-width="2"/>')
    text(d, 1238, 870, "+", 16, "bold", fill=C["power"])
    text(d, 1238, 926, "−", 18, "bold")
    lines(d, 1262, 876, [{"t": "MOTOR POWER SUPPLY", "w": "bold", "size": 15},
                         "Battery type / voltage / capacity: TBD", "Must match motor & L298N ratings",
                         {"t": "UNVERIFIED – VERIFY BEFORE WIRING", "w": "bold", "fill": C["warn"]}], 14, 21)
    d.end()

    # ESP32 logic power
    d.group("esp32-power", "ESP32 logic power")
    rect(d, 200, 860, 300, 100, "#FFF8F8", C["power"], 2, 8, UNVER)
    lines(d, 214, 884, [{"t": "ESP32 LOGIC POWER", "w": "bold", "size": 15}, "USB 5 V (bench test / flashing)",
                        "On-robot (field) supply: TBD",
                        {"t": "UNVERIFIED – VERIFY BEFORE WIRING", "w": "bold", "fill": C["warn"]}], 14, 21)
    d.end()

    # Firmware box
    d.group("firmware-logic", "Firmware control logic")
    rect(d, 1200, 126, 526, 270, "#F8FAFC", "#90A4AE", 1.5, 8)
    lines(d, 1216, 154, [{"t": "FIRMWARE CONTROL LOGIC  (motor_controller.ino)", "w": "bold", "size": 15},
                         "PWM: ledcAttach(ENA / ENB, 1000 Hz, 8-bit)",
                         "Drive speed (ENB): cmd 1 → 100 · 3 → 180 · 9 → 255 (default)",
                         "Steering speed (ENA): fixed 200",
                         "IN1/IN2 = HIGH/LOW → steer left · LOW/HIGH → right",
                         "IN3/IN4 = HIGH/LOW → forward · LOW/HIGH → backward",
                         "Moves: F B L R · diagonals G I H J · S = stop all",
                         "Bluetooth Serial device name: RC_CAR",
                         {"t": "No auto-stop on Bluetooth link loss (see README)", "fill": C["warn"]}], 14, 29)
    d.end()
    d.end()  # components layer

    # ---------------- wires
    d.layer("layer-wires", "Wires")
    for y, lbl in [(470, "GPIO25 → ENA · PWM"), (515, "GPIO26 → IN1"), (560, "GPIO27 → IN2"),
                   (620, "GPIO18 → IN3"), (665, "GPIO19 → IN4"), (710, "GPIO23 → ENB · PWM")]:
        wire(d, [(506, y), (814, y)], C["ctrl"], 3, title=lbl)
        text(d, 660, y - 9, lbl, 14, "bold", "middle", C["ctrl"], halo=True)
    # GND
    wire(d, [(506, 770), (620, 770), (620, 930), (980, 930)], C["gnd"], 3, title="ESP32 GND to L298N GND")
    wire(d, [(980, 818), (980, 930)], C["gnd"], 3)
    text(d, 632, 921, "Common GND (documented, required)", 14, "bold", fill=C["gnd"])
    wire(d, [(986, 930), (1180, 930)], C["gnd"], 3, UNVER, title="Battery negative to GND - UNVERIFIED")
    text(d, 1080, 921, "Battery − (UNVERIFIED)", 14, "bold", "middle", C["warn"])
    dot(d, 980, 930)
    ground(d, 980, 936)
    # Motor supply +
    wire(d, [(1080, 818), (1080, 836), (1215, 836), (1215, 850)], C["power"], 3, UNVER, title="Motor supply + to VMS - UNVERIFIED")
    text(d, 1098, 828, "Supply + → VMS", 14, "bold", fill=C["warn"])
    # +5V note
    lines(d, 700, 852, ["+5V terminal: no verified connection.", "Role (5 V out vs. 5 V in) depends on",
                        "the 5V-EN jumper — UNVERIFIED."], 14, 19, fill=C["muted"])
    # ESP32 USB power
    wire(d, [(350, 860), (350, 822)], C["power"], 3, end=True, title="USB 5 V into ESP32 DevKit")
    text(d, 362, 848, "USB 5 V", 14, "bold", fill=C["power"])
    # motor outputs
    for y in (470, 520):
        wire(d, [(1148, y), (1289, y)], C["motor"], 4, title="L298N Channel A to steering motor")
    for y in (660, 710):
        wire(d, [(1148, y), (1289, y)], C["motor"], 4, title="L298N Channel B to drive motor(s)")
    d.end()

    # ---------------- wireless
    d.layer("layer-wireless", "Wireless links")
    wire(d, [(350, 206), (350, 266)], C["comm"], 4, DOT, end=True, title="Bluetooth Classic SPP - wireless")
    bt_icon(d, 376, 236)
    text(d, 394, 232, "Bluetooth Classic SPP — device “RC_CAR”", 15, "bold", fill=C["comm"])
    text(d, 394, 252, "wireless link — not a physical wire", 14, fill=C["comm"])
    d.end()

    legend(d, [LEG_POWER, LEG_GND, LEG_CTRL, LEG_MOTOR, LEG_WL, LEG_UNV, LEG_DOT])
    notes(d, "VERIFICATION STATUS", [
        ("VERIFIED (firmware):", "GPIO25→ENA, GPIO26→IN1, GPIO27→IN2, GPIO18→IN3, GPIO19→IN4, GPIO23→ENB — identical in "
                                 "motor_controller.ino and wifi_motor_controller.ino.", C["ok"]),
        ("DOCUMENTED:", "ESP32 GND ↔ L298N GND (mandatory); Ch A OUT1/OUT2 → steering motor; Ch B OUT3/OUT4 → drive "
                        "motor(s); ENA/ENB jumper caps removed for PWM.", C["ctrl"]),
        ("UNVERIFIED – VERIFY BEFORE WIRING:", "motor supply source & voltage → VMS, battery − → GND, 5V-EN jumper and +5V "
                                               "terminal use, ESP32 on-robot power, motor lead polarity, drive-motor count.", C["warn"]),
    ])
    title_block(d, tb_rows(1, "Motor Controller Circuit", "motor_controller_circuit",
                           "motor_controller.ino · pin_configuration.md", "GPIO verified · power specs TBD"))
    finish(d)


# ============================================================ FIGURE 2
def fig2():
    d = Doc(2, "AI Thinker ESP32-CAM Circuit",
            "Separate camera board · integrated OV2640 · 5 V power input · Wi-Fi live MJPEG stream   |   Source: firmware/esp32_camera/esp32_camera.ino",
            "esp32_camera_circuit",
            "AI Thinker ESP32-CAM powered from the ESP32-CAM-MB USB programmer (confirmed). Buck converter feed is UNVERIFIED and drawn "
            "dashed. OV2640 connects through onboard traces. Video is streamed over Wi-Fi (HTTP port 80 page, MJPEG port 81 /stream).")
    start(d)
    d.layer("layer-components", "Components")

    # Buck input supply
    d.group("buck-input", "Buck converter input supply - UNVERIFIED")
    rect(d, 60, 140, 320, 100, "#FFF8F8", C["power"], 2, 8, UNVER)
    lines(d, 76, 166, [{"t": "BUCK INPUT SUPPLY", "w": "bold", "size": 15}, "Battery / source & voltage: TBD",
                       "May be the motor battery — UNVERIFIED"], 14, 22)
    d.end()
    # Buck converter
    d.group("buck-converter", "Buck converter - UNVERIFIED")
    rect(d, 60, 330, 320, 210, "#FFF8F8", C["power"], 2, 8, UNVER)
    text(d, 130, 352, "IN+", 14, "bold", "middle")
    text(d, 200, 352, "IN−", 14, "bold", "middle")
    lines(d, 76, 384, [{"t": "BUCK CONVERTER (DC-DC step-down)", "w": "bold", "size": 15},
                       "Model / input range / current: TBD", "Set & measure 5.0 V before connecting"], 14, 22)
    text(d, 368, 460, "OUT+", 14, "bold", "end")
    text(d, 368, 510, "OUT−", 14, "bold", "end")
    # inductor glyph
    d.a('<path d="M90,500 ' + " ".join(f"a10,10 0 0 1 20,0" for _ in range(6)) + f'" fill="none" stroke="{C["muted"]}" stroke-width="2.5"/>')
    text(d, 90, 528, "L (switching regulator)", 14, fill=C["muted"])
    d.end()
    warn_tag(d, 60, 568, 440, 96, "⚠ UNVERIFIED – TEST BEFORE USE",
             ["Buck OUT+ → ESP32-CAM 5V, OUT− → GND: not yet tested.",
              "Measure 5.0 V and check for brownout resets first."])
    # MB programmer
    d.group("esp32-cam-mb", "ESP32-CAM-MB USB programmer - confirmed power source")
    rect(d, 60, 700, 380, 200, "#F3FBF4", C["ok"], 2, 8)
    lines(d, 76, 728, [{"t": "ESP32-CAM-MB USB PROGRAMMER", "w": "bold", "size": 15},
                       "USB 5 V → ESP32-CAM 5V / GND",
                       {"t": "CONFIRMED WORKING (bench & flashing)", "w": "bold", "fill": C["ok"]}], 14, 23)
    text(d, 428, 805, "GND", 14, "bold", "end")
    text(d, 428, 845, "5V", 14, "bold", "end")
    lines(d, 76, 868, ["ESP32-CAM plugs onto the MB headers;", "MB also provides USB-UART for flashing"], 14, 20, fill=C["muted"])
    d.end()

    # ESP32-CAM board
    d.group("esp32-cam", "AI Thinker ESP32-CAM board")
    rect(d, 770, 240, 40, 62, "#FFCC80", "#E65100", 1.5, 2, cls=None)
    for i in range(1, 4):
        d.a(f'<line x1="{770 + i * 10}" y1="242" x2="{770 + i * 10}" y2="300" stroke="#E65100" stroke-width="1"/>')
    rect(d, 730, 140, 120, 102, "#263238", "#000000", 2, 6, cls=None)
    d.a('<circle cx="790" cy="182" r="30" fill="#37474F" stroke="#90A4AE" stroke-width="3"/>'
        '<circle cx="790" cy="182" r="14" fill="#1A237E" stroke="#B0BEC5" stroke-width="2"/>')
    text(d, 790, 233, "OV2640", 14, "bold", "middle", "#FFFFFF")
    text(d, 718, 186, "OV2640 camera", 15, "bold", "end")
    text(d, 718, 206, "integrated · FPC ribbon", 14, anchor="end", fill=C["muted"])
    rect(d, 640, 300, 300, 580, "#EEF3F8", "#37474F", 2.5, 12)
    rect(d, 668, 318, 196, 116, "#CFD8DC", "#546E7A", 2, 4, cls=None)
    lines(d, 766, 358, [{"t": "ESP32 SoC", "w": "bold", "size": 15}, "PSRAM (detected in test log)",
                        "Wi-Fi 2.4 GHz · STA mode"], 14, 22, anchor="middle")
    antenna_meander(d, 878, 316, 48, 24)
    text(d, 790, 470, "AI Thinker ESP32-CAM", 18, "bold", "middle")
    text(d, 790, 492, "Separate board · no wire to WROOM", 14, anchor="middle", fill=C["warn"])
    text(d, 790, 514, "microSD & flash LED: not used", 14, anchor="middle", fill=C["muted"])
    text(d, 790, 612, "Used pins: 5V, GND", 14, "bold", "middle")
    text(d, 790, 632, "Unused pins shown grey", 14, anchor="middle", fill=C["muted"])
    for y, n, u in [(560, "IO4", 0), (600, "IO2", 0), (640, "IO14", 0), (680, "IO15", 0), (720, "IO13", 0),
                    (760, "IO12", 0), (800, "GND", 1), (840, "5V", 1)]:
        pin(d, 640, y, n, "left", C["power"] if n == "5V" else None, bool(u))
    for y, n in [(560, "GND"), (600, "U0T"), (640, "U0R"), (680, "VCC"), (720, "GND"), (760, "IO0"),
                 (800, "IO16"), (840, "3V3")]:
        pin(d, 940, y, n, "right", None, False)
    d.end()

    # Network endpoints
    d.group("wifi-router", "Wi-Fi router / hotspot")
    rect(d, 1090, 126, 310, 98, "#F1F8E9", C["comm"], 2, 10)
    wifi_icon(d, 1120, 182)
    lines(d, 1152, 154, [{"t": "Wi-Fi ROUTER / HOTSPOT", "w": "bold", "size": 15}, "2.4 GHz · ESP32-CAM in STA mode",
                         "DHCP IP (test: 50.0.0.40)"], 14, 22)
    d.end()
    d.group("browser", "Browser dashboard")
    rect(d, 1470, 120, 256, 150, "#F1F8E9", C["comm"], 2, 10)
    lines(d, 1486, 146, [{"t": "BROWSER / DASHBOARD", "w": "bold", "size": 15}, "Page: http://<IP>/  (port 80)",
                         "Stream: http://<IP>:81/stream", "MJPEG · 160×120 · JPEG q25", "or RC DRIVE (dashboard/)"], 14, 23)
    d.end()

    # Internal connections table
    d.group("internal-dvp", "Internal OV2640 to ESP32 connections")
    rect(d, 1030, 300, 696, 580, "#FAFBFC", "#90A4AE", 1.5, 8)
    text(d, 1048, 330, "INTERNAL OV2640 ↔ ESP32 CONNECTIONS", 16, "bold")
    text(d, 1048, 352, "Onboard traces / FPC connector — no user wiring  (esp32_camera.ino)", 14, fill=C["muted"])
    rows = [("PWDN_GPIO_NUM", "32", "Camera power-down"), ("RESET_GPIO_NUM", "−1", "Not connected (software reset)"),
            ("XCLK_GPIO_NUM", "0", "Master clock, 20 MHz"), ("SIOD_GPIO_NUM", "26", "SCCB data (SDA)"),
            ("SIOC_GPIO_NUM", "27", "SCCB clock (SCL)"), ("Y9_GPIO_NUM", "35", "Data D7"), ("Y8_GPIO_NUM", "34", "Data D6"),
            ("Y7_GPIO_NUM", "39", "Data D5"), ("Y6_GPIO_NUM", "36", "Data D4"), ("Y5_GPIO_NUM", "21", "Data D3"),
            ("Y4_GPIO_NUM", "19", "Data D2"), ("Y3_GPIO_NUM", "18", "Data D1"), ("Y2_GPIO_NUM", "5", "Data D0"),
            ("VSYNC_GPIO_NUM", "25", "Vertical sync"), ("HREF_GPIO_NUM", "23", "Horizontal reference"),
            ("PCLK_GPIO_NUM", "22", "Pixel clock")]
    text(d, 1048, 384, "Firmware macro", 14, "bold", fill=C["muted"])
    text(d, 1300, 384, "GPIO", 14, "bold", "middle", C["muted"])
    text(d, 1370, 384, "Function", 14, "bold", fill=C["muted"])
    d.a(f'<line x1="1042" y1="393" x2="1714" y2="393" stroke="#90A4AE" stroke-width="1.5"/>')
    for i, (m, g, f) in enumerate(rows):
        y = 418 + i * 28
        if i % 2 == 0:
            rect(d, 1042, y - 19, 672, 28, "#EEF2F5", None, 0, 0, cls=None)
        text(d, 1048, y, m, 14, fill=C["ink"])
        text(d, 1300, y, g, 14, "bold", "middle", C["ctrl"])
        text(d, 1370, y, f, 14)
    d.end()
    d.end()

    # ---------------- wires
    d.layer("layer-wires", "Wires")
    wire(d, [(440, 840), (634, 840)], C["power"], 3, title="MB 5V to ESP32-CAM 5V (confirmed)")
    wire(d, [(440, 800), (634, 800)], C["gnd"], 3, title="MB GND to ESP32-CAM GND (confirmed)")
    wire(d, [(130, 240), (130, 330)], C["power"], 3, UNVER, title="Supply + to buck IN+ - UNVERIFIED")
    wire(d, [(200, 240), (200, 330)], C["gnd"], 3, UNVER, title="Supply - to buck IN- - UNVERIFIED")
    wire(d, [(380, 455), (565, 455), ("hop", 565, 800), (565, 840)], C["power"], 3, UNVER,
         title="Buck OUT+ to ESP32-CAM 5V - UNVERIFIED")
    wire(d, [(380, 505), (520, 505), (520, 800)], C["gnd"], 3, UNVER, title="Buck OUT- to ESP32-CAM GND - UNVERIFIED")
    wire(d, [(500, 616), (520, 616)], C["warn"], 1.5, cls="leader")
    dot(d, 565, 840, C["power"])
    dot(d, 520, 800)
    # internal bus
    wire(d, [(882, 380), (1022, 380)], C["bus"], 7, start=True, end=True, title="Internal DVP / SCCB camera bus")
    text(d, 982, 364, "DVP", 14, "bold", "middle", C["muted"])
    d.end()

    d.layer("layer-wireless", "Wireless links")
    wifi_icon(d, 902, 296)
    wire(d, [(912, 258), (1088, 196)], C["comm"], 4, DOT, end=True, title="Wi-Fi (wireless)")
    text(d, 984, 208, "Wi-Fi", 15, "bold", "middle", C["comm"])
    wire(d, [(1402, 175), (1466, 175)], C["comm"], 4, DOT, end=True, title="HTTP / MJPEG to browser")
    text(d, 1434, 162, "MJPEG", 14, "bold", "middle", C["comm"])
    d.end()

    legend(d, [LEG_POWER, LEG_GND, LEG_WL,
               {"label": "Internal camera bus (onboard)", "color": C["bus"], "width": 7},
               LEG_UNV, LEG_DOT, LEG_HOP])
    notes(d, "VERIFICATION STATUS", [
        ("VERIFIED:", "camera GPIO map in esp32_camera.ino (onboard, no user wiring); ESP32-CAM powered through the "
                      "ESP32-CAM-MB USB programmer — confirmed working.", C["ok"]),
        ("UNVERIFIED – TEST BEFORE USE:", "buck OUT+/OUT− → ESP32-CAM 5V/GND; buck model, input source and current "
                                          "rating TBD. Use one 5 V source at a time (recommended, not tested).", C["warn"]),
        ("NOTE:", "header order follows the standard AI Thinker pinout — confirm on your board's silkscreen. Firmware: "
                  "QQVGA 160×120, JPEG q25, XCLK 20 MHz, HTTP :80, MJPEG :81/stream.", C["ctrl"]),
    ])
    title_block(d, tb_rows(2, "ESP32-CAM Circuit", "esp32_camera_circuit",
                           "esp32_camera.ino · components.md", "MB power confirmed · buck UNVERIFIED"))
    finish(d)


# ============================================================ FIGURE 3
def fig3():
    d = Doc(3, "Complete Hardware Wiring Diagram",
            "Two independent subsystems on two separate ESP32 boards — no physical wire between ESP32-WROOM and ESP32-CAM",
            "complete_hardware_wiring",
            "Subsystem A: ESP32-WROOM to L298N to DC motors, controlled over Bluetooth Classic. Subsystem B: AI Thinker ESP32-CAM "
            "streaming over Wi-Fi. Grounds are common only if one battery feeds both - UNVERIFIED.")
    start(d)
    d.layer("layer-panels", "Subsystem panels")
    rect(d, 30, 118, 970, 872, "#F7FAFE", "#B0BEC5", 1.5, 10)
    text(d, 50, 146, "SUBSYSTEM A — MOTOR CONTROL  ·  Bluetooth Classic", 17, "bold", fill=C["ctrl"])
    rect(d, 1040, 118, 684, 872, "#F6FBF6", "#B0BEC5", 1.5, 10)
    text(d, 1060, 146, "SUBSYSTEM B — VIDEO MONITORING  ·  Wi-Fi", 17, "bold", fill=C["comm"])
    text(d, 1026, 554, "NO PHYSICAL WIRE BETWEEN ESP32-WROOM AND ESP32-CAM", 15, "bold", "middle", C["muted"],
         extra=' transform="rotate(-90 1026 554)"')
    d.end()

    d.layer("layer-components", "Components")
    # --- A
    d.group("bt-controller", "Bluetooth controller")
    rect(d, 80, 164, 240, 76, "#F1F8E9", C["comm"], 2, 10)
    phone_icon(d, 94, 180)
    text(d, 130, 196, "Bluetooth controller", 15, "bold")
    text(d, 130, 218, "Phone + serial RC app", 14, fill=C["muted"])
    d.end()
    d.group("esp32-wroom", "ESP32-WROOM DevKit")
    rect(d, 80, 300, 240, 470, "#EEF3F8", "#37474F", 2.5, 12)
    rect(d, 112, 312, 176, 72, "#CFD8DC", "#546E7A", 2, 4, cls=None)
    antenna_meander(d, 124, 318, 152, 16)
    text(d, 200, 366, "ESP32-WROOM-32", 14, "bold", "middle")
    text(d, 200, 410, "ESP32-WROOM DevKit", 16, "bold", "middle")
    text(d, 200, 430, "Motor controller", 14, anchor="middle", fill=C["muted"])
    for y, n in [(470, "GPIO25"), (510, "GPIO26"), (550, "GPIO27"), (600, "GPIO18"), (640, "GPIO19"), (680, "GPIO23"), (735, "GND")]:
        pin(d, 320, y, n, "right", size=14)
    rect(d, 178, 762, 44, 14, "#9E9E9E", "#616161", 1.5, 2, cls=None)
    d.end()
    d.group("l298n", "L298N motor driver")
    rect(d, 560, 300, 240, 470, "#FFF4F1", "#8E2A1E", 2.5, 12)
    heatsink(d, 630, 314, 100, 62)
    text(d, 680, 404, "L298N", 20, "bold", "middle")
    text(d, 680, 424, "Dual H-bridge", 14, anchor="middle", fill=C["muted"])
    for y, n in [(470, "ENA"), (510, "IN1"), (550, "IN2"), (600, "IN3"), (640, "IN4"), (680, "ENB")]:
        pin(d, 560, y, n, "left", size=14)
    jumper(d, 616, 470)
    text(d, 638, 475, "jumper off", 14, fill=C["muted"])
    jumper(d, 616, 680)
    text(d, 638, 685, "jumper off", 14, fill=C["muted"])
    for y, n in [(470, "OUT1"), (520, "OUT2"), (610, "OUT3"), (660, "OUT4")]:
        screw_terminal(d, 800, y, horizontal=False)
        text(d, 786, y + 5, n, 14, "bold", "end")
    jumper(d, 580, 725, unverified=True)
    text(d, 604, 730, "5V-EN: UNVERIFIED", 14, "bold", fill=C["warn"])
    for x, n in [(610, "+5V"), (680, "GND"), (750, "VMS")]:
        screw_terminal(d, x, 770)
        text(d, x, 757, n, 14, "bold", "middle")
    d.end()
    motor(d, 892, 495, 38, "motor-m1", "M1 steering motor")
    text(d, 892, 445, "M1 Steering", 14, "bold", "middle")
    text(d, 892, 552, "Ch A · rating TBD", 14, anchor="middle", fill=C["muted"])
    motor(d, 892, 635, 38, "motor-m2", "M2 drive motor(s)")
    text(d, 892, 585, "M2 Drive (count TBD)", 14, "bold", "middle")
    text(d, 892, 692, "Ch B · rating TBD", 14, anchor="middle", fill=C["muted"])
    d.group("motor-supply", "Motor supply - UNVERIFIED")
    rect(d, 760, 820, 232, 140, "#FFF8F8", C["power"], 2, 8, UNVER)
    battery(d, 800, 840)
    d.a(f'<path d="M800,888 L800,910 L760,910" fill="none" stroke="{C["ink"]}" stroke-width="2"/>')
    lines(d, 826, 848, [{"t": "MOTOR SUPPLY", "w": "bold"}, "Battery spec: TBD",
                        {"t": "UNVERIFIED –", "w": "bold", "fill": C["warn"]},
                        {"t": "VERIFY BEFORE", "fill": C["warn"]}, {"t": "WIRING", "fill": C["warn"]}], 14, 21)
    d.end()
    d.group("esp32-power", "ESP32 logic power")
    rect(d, 80, 820, 240, 140, "#FFF8F8", C["power"], 2, 8, UNVER)
    lines(d, 94, 846, [{"t": "ESP32 LOGIC POWER", "w": "bold"}, "USB 5 V (bench / flashing)", "Field supply: TBD",
                       {"t": "UNVERIFIED", "w": "bold", "fill": C["warn"]}], 14, 24)
    d.end()

    # --- B
    d.group("wifi-router", "Wi-Fi router / hotspot")
    rect(d, 1080, 175, 260, 90, "#F1F8E9", C["comm"], 2, 10)
    wifi_icon(d, 1106, 228)
    text(d, 1136, 206, "Wi-Fi ROUTER / HOTSPOT", 14, "bold")
    text(d, 1136, 230, "2.4 GHz · STA · DHCP IP", 14, fill=C["muted"])
    d.end()
    d.group("browser", "Browser dashboard")
    rect(d, 1424, 165, 280, 112, "#F1F8E9", C["comm"], 2, 10)
    lines(d, 1440, 190, [{"t": "BROWSER DASHBOARD", "w": "bold"}, "http://<IP>/  (port 80)", "http://<IP>:81/stream",
                         "MJPEG 160×120"], 14, 22)
    d.end()
    d.group("buck-input", "Buck input supply - UNVERIFIED")
    rect(d, 1080, 300, 250, 100, "#FFF8F8", C["power"], 2, 8, UNVER)
    lines(d, 1096, 324, [{"t": "BUCK INPUT SUPPLY", "w": "bold"}, "Source / voltage: TBD",
                         "Shared with motor battery?", {"t": "UNVERIFIED", "w": "bold", "fill": C["warn"]}], 14, 21)
    d.end()
    d.group("buck-converter", "Buck converter - UNVERIFIED")
    rect(d, 1080, 440, 250, 140, "#FFF8F8", C["power"], 2, 8, UNVER)
    text(d, 1140, 462, "IN+", 14, "bold", "middle")
    text(d, 1200, 462, "IN−", 14, "bold", "middle")
    lines(d, 1096, 490, [{"t": "BUCK CONVERTER", "w": "bold"}, "Model: TBD · set 5.0 V"], 14, 22)
    text(d, 1318, 530, "OUT+", 14, "bold", "end")
    text(d, 1318, 565, "OUT−", 14, "bold", "end")
    d.end()
    warn_tag(d, 1080, 594, 290, 66, "UNVERIFIED – TEST BEFORE USE", ["buck → ESP32-CAM 5V / GND"], 14)
    d.group("esp32-cam-mb", "ESP32-CAM-MB USB programmer")
    rect(d, 1080, 672, 250, 128, "#F3FBF4", C["ok"], 2, 8)
    text(d, 1096, 696, "ESP32-CAM-MB (USB)", 14, "bold")
    text(d, 1096, 720, "USB 5 V power", 14)
    text(d, 1096, 770, "CONFIRMED WORKING", 14, "bold", fill=C["ok"])
    text(d, 1318, 705, "GND", 14, "bold", "end")
    text(d, 1318, 745, "5V", 14, "bold", "end")
    d.end()
    d.group("esp32-cam", "AI Thinker ESP32-CAM")
    rect(d, 1565, 398, 30, 34, "#FFCC80", "#E65100", 1.5, 2, cls=None)
    rect(d, 1530, 318, 100, 82, "#263238", "#000000", 2, 6, cls=None)
    d.a('<circle cx="1580" cy="350" r="22" fill="#37474F" stroke="#90A4AE" stroke-width="3"/>'
        '<circle cx="1580" cy="350" r="10" fill="#1A237E"/>')
    text(d, 1580, 392, "OV2640", 13, "bold", "middle", "#FFFFFF")
    rect(d, 1460, 430, 220, 360, "#EEF3F8", "#37474F", 2.5, 12)
    antenna_meander(d, 1474, 440, 42, 18)
    lines(d, 1570, 494, [{"t": "AI Thinker", "w": "bold", "size": 15}, {"t": "ESP32-CAM", "w": "bold", "size": 15},
                         None, "Wi-Fi STA · HTTP :80", "MJPEG :81/stream", "160×120 · JPEG q25"], 14, 21, anchor="middle")
    text(d, 1570, 650, "Other header pins unused", 14, anchor="middle", fill=C["muted"])
    pin(d, 1460, 700, "GND", "left", size=14)
    pin(d, 1460, 740, "5V", "left", C["power"], size=14)
    d.end()
    d.group("grounding-note", "Grounding note")
    rect(d, 1060, 836, 644, 136, "#FFFFFF", "#B0BEC5", 1.5, 8)
    text(d, 1076, 862, "GROUNDING", 15, "bold")
    lines(d, 1076, 886, wrap("Subsystem A and B grounds are not wired together in any verified configuration. They become "
                             "common only if one battery feeds both the L298N and the buck converter — UNVERIFIED. "
                             "No GPIO, UART or SPI link exists between the two boards.", 612, 14), 14, 20)
    d.end()
    d.end()

    # ---------------- wires
    d.layer("layer-wires", "Wires")
    for y, lbl in [(470, "GPIO25 → ENA (PWM)"), (510, "GPIO26 → IN1"), (550, "GPIO27 → IN2"),
                   (600, "GPIO18 → IN3"), (640, "GPIO19 → IN4"), (680, "GPIO23 → ENB (PWM)")]:
        wire(d, [(326, y), (554, y)], C["ctrl"], 3, title=lbl)
        text(d, 440, y - 8, lbl, 14, "bold", "middle", C["ctrl"], halo=True)
    wire(d, [(326, 735), (420, 735), (420, 900), (680, 900)], C["gnd"], 3, title="ESP32 GND to L298N GND")
    wire(d, [(680, 778), (680, 900)], C["gnd"], 3)
    text(d, 432, 892, "Common GND", 14, "bold", fill=C["gnd"])
    wire(d, [(686, 910), (760, 910)], C["gnd"], 3, UNVER, title="Battery - to GND - UNVERIFIED")
    d.a(f'<path d="M680,900 L680,910 L686,910" fill="none" stroke="{C["gnd"]}" stroke-width="3"/>')
    dot(d, 680, 900)
    ground(d, 680, 910)
    wire(d, [(750, 778), (750, 800), (800, 800), (800, 840)], C["power"], 3, UNVER, title="Supply + to VMS - UNVERIFIED")
    lines(d, 440, 800, ["+5V terminal: no verified", "connection (role depends on", "5V-EN jumper) — UNVERIFIED"],
          14, 19, fill=C["muted"])
    wire(d, [(200, 820), (200, 782)], C["power"], 3, end=True, title="USB 5 V into ESP32")
    text(d, 212, 806, "USB 5 V", 14, "bold", fill=C["power"])
    for y1, y2 in [(470, 470), (520, 520)]:
        wire(d, [(808, y1), (857, y2)], C["motor"], 4)
    for y in (610, 660):
        wire(d, [(808, y), (863, y)], C["motor"], 4)
    # camera side
    wire(d, [(1330, 740), (1454, 740)], C["power"], 3, title="MB 5V to ESP32-CAM 5V (confirmed)")
    wire(d, [(1330, 700), (1454, 700)], C["gnd"], 3, title="MB GND to ESP32-CAM GND (confirmed)")
    wire(d, [(1140, 400), (1140, 440)], C["power"], 3, UNVER)
    wire(d, [(1200, 400), (1200, 440)], C["gnd"], 3, UNVER)
    wire(d, [(1330, 525), (1420, 525), ("hop", 1420, 700), (1420, 740)], C["power"], 3, UNVER,
         title="Buck OUT+ to ESP32-CAM 5V - UNVERIFIED")
    wire(d, [(1330, 560), (1390, 560), (1390, 700)], C["gnd"], 3, UNVER, title="Buck OUT- to ESP32-CAM GND - UNVERIFIED")
    wire(d, [(1370, 627), (1390, 627)], C["warn"], 1.5, cls="leader")
    dot(d, 1420, 740, C["power"])
    dot(d, 1390, 700)
    d.end()

    d.layer("layer-wireless", "Wireless links")
    wire(d, [(200, 242), (200, 296)], C["comm"], 4, DOT, end=True, title="Bluetooth Classic SPP - wireless")
    bt_icon(d, 222, 268)
    text(d, 240, 266, "Bluetooth Classic SPP “RC_CAR”", 14, "bold", fill=C["comm"])
    text(d, 240, 286, "wireless — not a wire", 14, fill=C["comm"])
    wifi_icon(d, 1490, 420)
    wire(d, [(1486, 386), (1300, 268)], C["comm"], 4, DOT, end=True, title="Wi-Fi - wireless")
    text(d, 1378, 336, "Wi-Fi", 15, "bold", "end", C["comm"])
    wire(d, [(1342, 215), (1420, 215)], C["comm"], 4, DOT, end=True, title="Video stream to browser")
    text(d, 1381, 204, "video", 14, "bold", "middle", C["comm"])
    d.end()

    legend(d, [LEG_POWER, LEG_GND, LEG_CTRL, LEG_MOTOR, LEG_WL, LEG_UNV, LEG_DOT, LEG_HOP])
    notes(d, "SYSTEM WIRING SUMMARY", [
        ("SEPARATE BOARDS:", "ESP32-WROOM and ESP32-CAM share no wire.", C["ink"]),
        ("PATHS:", "(1) Bluetooth Classic SPP “RC_CAR”: phone app → ESP32-WROOM.  (2) Wi-Fi STA: ESP32-CAM → router → "
                   "browser (HTTP :80, MJPEG :81/stream).", C["comm"]),
        ("VERIFIED:", "GPIO 25/26/27/18/19/23 → ENA/IN1/IN2/IN3/IN4/ENB; ESP32-CAM power via ESP32-CAM-MB USB.", C["ok"]),
        ("UNVERIFIED:", "motor battery spec & wiring, buck feed to ESP32-CAM, shared ground, ESP32-WROOM field power, "
                        "L298N 5V-EN jumper.", C["warn"]),
    ])
    title_block(d, tb_rows(3, "Complete Hardware Wiring", "complete_hardware_wiring",
                           "firmware/*.ino · hardware/*.md", "Signals verified · power UNVERIFIED"))
    finish(d)


# ============================================================ FIGURE 4
def box4(d, x, y, w, h, gid, title_lines, fill, stroke, dash=None):
    d.group(gid, title_lines[0]["t"] if isinstance(title_lines[0], dict) else title_lines[0])
    rect(d, x, y, w, h, fill, stroke, 2, 10, dash)
    lines(d, x + 16, y + 28, title_lines, 14, 21)
    d.end()


def fig4():
    d = Doc(4, "System Communication Architecture",
            "Who talks to what, over which medium — control path (Bluetooth Classic) and video path (Wi-Fi) are independent",
            "system_communication_architecture",
            "Path 1: user operates a phone serial RC app, Bluetooth Classic SPP to ESP32-WROOM, GPIO to L298N, outputs to DC motors. "
            "Path 2: OV2640 to ESP32-CAM, Wi-Fi to router, HTTP/MJPEG to the browser dashboard viewed by the user.")
    start(d)
    d.layer("layer-panels", "Lanes")
    rect(d, 250, 118, 1476, 402, "#F7FAFE", "#B0BEC5", 1.5, 10)
    text(d, 270, 146, "PATH 1 — MOTOR CONTROL  ·  Bluetooth Classic  (primary firmware: motor_controller.ino)", 17, "bold",
         fill=C["ctrl"])
    rect(d, 250, 540, 1476, 450, "#F6FBF6", "#B0BEC5", 1.5, 10)
    text(d, 1706, 568, "PATH 2 — VIDEO MONITORING  ·  Wi-Fi  (esp32_camera.ino)", 17, "bold", "end", C["comm"])
    d.end()

    d.layer("layer-components", "Blocks")
    # user
    d.group("user", "User / operator")
    text(d, 127, 452, "USER /", 16, "bold", "middle")
    text(d, 127, 472, "OPERATOR", 16, "bold", "middle")
    s = C["ink"]
    d.a(f'<circle cx="127" cy="502" r="18" fill="#FFFFFF" stroke="{s}" stroke-width="3"/>'
        f'<path d="M127,520 L127,566 M101,536 L153,536 M127,566 L107,600 M127,566 L147,600" fill="none" '
        f'stroke="{s}" stroke-width="3" stroke-linecap="round"/>')
    d.end()
    W4, BH4 = 240, 116
    box4(d, 300, 196, W4, BH4, "bt-controller", [{"t": "BLUETOOTH CONTROLLER", "w": "bold"}, "Phone + serial RC app",
                                                "Sends F B L R G I H J S", "Speed 1 / 3 / 9"], "#F1F8E9", C["comm"])
    box4(d, 680, 196, W4, BH4, "esp32-wroom", [{"t": "ESP32-WROOM", "w": "bold"}, "motor_controller.ino",
                                              "BT device “RC_CAR”", "PWM 1 kHz, 8-bit"], "#EEF3F8", "#37474F")
    box4(d, 1060, 196, W4, BH4, "l298n", [{"t": "L298N", "w": "bold"}, "Dual H-bridge driver", "Ch A: steering",
                                         "Ch B: drive"], "#FFF4F1", "#8E2A1E")
    box4(d, 1440, 196, 260, BH4, "dc-motors", [{"t": "DC MOTORS", "w": "bold"}, "M1 steering (OUT1/OUT2)",
                                              "M2 drive (OUT3/OUT4)", "Ratings & count: TBD"], "#FFF8E1", C["motor"])
    box4(d, 680, 392, W4, 100, "esp32-power", [{"t": "ESP32 POWER", "w": "bold"}, "USB 5 V (bench / flashing)",
                                              {"t": "Field supply: TBD", "fill": C["warn"]}], "#FFF8F8", C["power"], UNVER)
    box4(d, 1060, 392, W4, 100, "motor-supply", [{"t": "MOTOR SUPPLY", "w": "bold"}, "Battery spec: TBD",
                                                {"t": "UNVERIFIED", "w": "bold", "fill": C["warn"]}], "#FFF8F8", C["power"], UNVER)
    # lane B
    box4(d, 300, 626, W4, 130, "web-dashboard", [{"t": "WEB DASHBOARD", "w": "bold"}, "Browser: page :80 or RC DRIVE",
                                                {"t": "Live MJPEG view — confirmed", "fill": C["ok"]},
                                                {"t": "Drive pad: Preview Mode", "fill": C["muted"]},
                                                {"t": "(HTTP only — no Bluetooth)", "fill": C["muted"]}], "#F1F8E9", C["comm"])
    box4(d, 680, 636, W4, 110, "wifi-router", [{"t": "Wi-Fi ROUTER / HOTSPOT", "w": "bold"}, "2.4 GHz LAN",
                                              "DHCP IP (test: 50.0.0.40)"], "#F1F8E9", C["comm"])
    box4(d, 1060, 636, W4, 110, "esp32-cam", [{"t": "AI THINKER ESP32-CAM", "w": "bold"}, "esp32_camera.ino · STA",
                                             "HTTP :80 · MJPEG :81/stream"], "#EEF3F8", "#37474F")
    box4(d, 1440, 636, 260, 110, "ov2640", [{"t": "OV2640 SENSOR", "w": "bold"}, "Integrated on ESP32-CAM",
                                           "QQVGA 160×120 · JPEG q25"], "#ECEFF1", "#546E7A")
    box4(d, 960, 836, 220, 116, "esp32-cam-mb", [{"t": "ESP32-CAM-MB", "w": "bold"}, "USB 5 V",
                                                {"t": "CONFIRMED", "w": "bold", "fill": C["ok"]}], "#F3FBF4", C["ok"])
    box4(d, 1200, 836, 240, 116, "buck-converter", [{"t": "BUCK CONVERTER", "w": "bold"}, "Model & input: TBD",
                                                   {"t": "UNVERIFIED –", "w": "bold", "fill": C["warn"]},
                                                   {"t": "TEST BEFORE USE", "w": "bold", "fill": C["warn"]}], "#FFF8F8", C["power"], UNVER)
    d.group("dashboard-note", "Dashboard motor-control note")
    rect(d, 300, 800, 560, 168, "#FFFFFF", "#B0BEC5", 1.5, 8)
    text(d, 316, 826, "WHY THE DASHBOARD IS NOT ON THE BLUETOOTH PATH", 14, "bold")
    lines(d, 316, 850, wrap("dashboard/js/hardware.js sends motor commands only as HTTP requests (GET /cmd?c=…, /speed?v=…). "
                            "The primary firmware listens on Bluetooth Classic, so the dashboard drive pad stays in Preview "
                            "Mode. It would work only with wifi_motor_controller.ino, which is not yet paired.", 530, 14), 14, 20)
    d.end()
    d.end()

    # ---------------- links
    d.layer("layer-links", "Links")
    # control path
    wire(d, [(542, 254), (676, 254)], C["comm"], 4, DOT, end=True, title="Bluetooth Classic SPP")
    bt_icon(d, 609, 228)
    text(d, 609, 282, "Bluetooth SPP", 14, "bold", "middle", C["comm"])
    text(d, 609, 300, "wireless", 14, anchor="middle", fill=C["comm"])
    wire(d, [(920, 254), (1056, 254)], C["ctrl"], 3, end=True, title="6 GPIO control lines")
    text(d, 988, 244, "6 GPIO wires", 14, "bold", "middle", C["ctrl"])
    text(d, 988, 278, "GPIO 25·26·27", 14, anchor="middle", fill=C["ctrl"])
    text(d, 988, 296, "GPIO 18·19·23", 14, anchor="middle", fill=C["ctrl"])
    wire(d, [(1300, 254), (1436, 254)], C["motor"], 6, end=True, title="Motor outputs")
    text(d, 1368, 242, "OUT1–OUT4", 14, "bold", "middle", C["motor"])
    wire(d, [(800, 392), (800, 316)], C["power"], 3, end=True, title="ESP32 logic power")
    text(d, 812, 360, "5 V", 14, "bold", fill=C["power"])
    wire(d, [(1180, 392), (1180, 316)], C["power"], 6, UNVER, end=True, title="Motor power flow - UNVERIFIED")
    text(d, 1194, 360, "VMS / GND", 14, "bold", fill=C["warn"])
    # user interaction
    wire(d, [(156, 530), (270, 530), (270, 254), (296, 254)], C["grey"], 2, end=True, title="User operates phone app")
    text(d, 278, 420, "operates", 14, "bold", fill=C["grey"])
    # alternate path
    wire(d, [(420, 626), (420, 340), (720, 340), (720, 316)], C["grey"], 2.5, UNVER, end=True,
         title="Alternate HTTP control - not paired")
    lines(d, 436, 372, [{"t": "Alternate path — NOT PRIMARY", "w": "bold", "fill": C["grey"]},
                        "Drive pad → HTTP /cmd (Wi-Fi)", "needs wifi_motor_controller.ino",
                        {"t": "NOT PAIRED / UNVERIFIED", "w": "bold", "fill": C["warn"]}], 14, 20)
    # video path (right to left)
    wire(d, [(1440, 691), (1304, 691)], C["video"], 6, end=True, title="Video: OV2640 to ESP32-CAM (internal DVP)")
    text(d, 1372, 679, "internal DVP", 14, "bold", "middle", C["video"])
    for x1, x2, lab in [(1060, 924, "Wi-Fi"), (680, 544, "Wi-Fi / LAN")]:
        wire(d, [(x1, 706), (x2, 706)], C["comm"], 4, DOT, title="Wi-Fi wireless link")
        wire(d, [(x1, 684), (x2 + 4, 684)], C["video"], 6, end=True, title="MJPEG video data")
        text(d, (x1 + x2) / 2, 672, "MJPEG video", 14, "bold", "middle", C["video"])
        text(d, (x1 + x2) / 2, 730, lab, 14, "bold", "middle", C["comm"])
    wire(d, [(300, 700), (127, 700), (127, 614)], C["video"], 6, end=True, title="User views live video")
    lines(d, 140, 646, ["views", "live video"], 14, 18, w="bold", fill=C["video"])
    # camera power
    wire(d, [(1070, 836), (1070, 752)], C["power"], 3, end=True, title="Camera power via MB - confirmed")
    wire(d, [(1250, 836), (1250, 752)], C["power"], 3, UNVER, end=True, title="Camera power via buck - UNVERIFIED")
    text(d, 1082, 800, "5 V", 14, "bold", fill=C["power"])
    text(d, 1262, 800, "5 V (UNVERIFIED)", 14, "bold", fill=C["warn"])
    d.end()

    legend(d, [{"label": "Control signal (GPIO wires)", "color": C["ctrl"], "arrow": True},
               {"label": "Motor power flow", "color": C["power"], "width": 6, "arrow": True},
               {"label": "Camera / logic power flow", "color": C["power"], "width": 3, "arrow": True},
               {"label": "Motor output", "color": C["motor"], "width": 6, "arrow": True},
               LEG_WL,
               {"label": "Video data flow", "color": C["video"], "width": 6, "arrow": True},
               {"label": "User interaction", "color": C["grey"], "width": 2, "arrow": True},
               {"label": "Dashed = UNVERIFIED / not paired", "color": C["grey"], "dash": UNVER}])
    notes(d, "COMMUNICATION SUMMARY", [
        ("CONTROL:", "phone app → Bluetooth SPP “RC_CAR” → ESP32-WROOM → GPIO → L298N → motors.", C["ctrl"]),
        ("VIDEO:", "OV2640 → ESP32-CAM → Wi-Fi → router → browser (MJPEG :81/stream).", C["video"]),
        ("POWER:", "ESP32-CAM-MB USB confirmed; buck UNVERIFIED – TEST BEFORE USE; motor battery TBD.", C["warn"]),
        ("DASHBOARD:", "drive pad is HTTP-only — not connected to the Bluetooth firmware.", C["muted"]),
    ])
    title_block(d, tb_rows(4, "Communication Architecture", "system_communication_architecture",
                           "firmware/*.ino · dashboard/js/hardware.js", "BT & Wi-Fi paths independent"))
    finish(d)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
