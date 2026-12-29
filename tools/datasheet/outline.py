#!/usr/bin/env python3
"""Draws the datasheet's board drawing from the board file: outline, mounting holes, connectors, the larger chips,
lights and the places to measure, each where its footprint stands. Run with KiCad's own Python:

    KICAD_PYTHON tools/datasheet/outline.py hw/hubcraft.kicad_pcb docs/datasheet/board-outline.svg

Dimensions are read from the board; nothing is typed in by hand but the labels' words.
"""
import sys
import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
# the outline's own corners (the bounding box of the edge layer would count the line's width in)
xs, ys = [], []
for d in board.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        for p in (d.GetStart(), d.GetEnd()):
            xs.append(mm(p.x)); ys.append(mm(p.y))
X0, Y0 = min(xs), min(ys)
W, H = round(max(xs) - X0, 2), round(max(ys) - Y0, 2)

INK, DIM, GREEN, RUST, PAPER, PANEL = '#2a241b', '#6a6050', '#176f41', '#a5451b', '#ffffff', '#f4eddc'
S = 4.2                       # drawing units per millimetre
MX, MY = 62, 50               # room round the board for dimensions and labels
out = []


def box(f):
    """The part's courtyard on the board, in board millimetres: x, y, w, h."""
    b = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    if b.GetWidth() <= 0:
        b = f.GetBoundingBox(False)
    return mm(b.GetX()) - X0, mm(b.GetY()) - Y0, mm(b.GetWidth()), mm(b.GetHeight())


def at(f):
    p = f.GetPosition()
    return mm(p.x) - X0, mm(p.y) - Y0


def rect(x, y, w, h, fill, stroke=INK, sw=0.9, rx=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    out.append(f'<rect x="{MX + x * S:.1f}" y="{MY + y * S:.1f}" width="{w * S:.1f}" height="{h * S:.1f}" rx="{rx}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def text(x, y, s, size=10.5, fill=INK, anchor='middle', weight='400', dx=0, dy=0):
    out.append(f'<text x="{MX + x * S + dx:.1f}" y="{MY + y * S + dy:.1f}" font-size="{size}" fill="{fill}" '
               f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def line(x1, y1, x2, y2, stroke=DIM, sw=0.7, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


parts = {f.GetReference(): f for f in board.GetFootprints()}
# the board
rect(0, 0, W, H, PAPER, INK, 1.4, 2)

# mounting holes
holes = sorted((at(f) for r, f in parts.items() if r.startswith('H') and r[1:].isdigit()))
for x, y in holes:
    out.append(f'<circle cx="{MX + x * S:.1f}" cy="{MY + y * S:.1f}" r="{1.6 * S:.1f}" fill="{PAPER}" stroke="{INK}" stroke-width="0.9"/>')
    out.append(f'<circle cx="{MX + x * S:.1f}" cy="{MY + y * S:.1f}" r="{3.2 * S:.1f}" fill="none" stroke="{DIM}" stroke-width="0.5" stroke-dasharray="2 2"/>')

# chips, by value
for ref, f in sorted(parts.items()):
    v = f.GetValue()
    name = {'STM32G0B1VET6': 'controller', 'USB2517': '7-port hub', 'USB2514B': '4-port hub', 'TPS56637': '5 V', 'CH224A': 'PD'}.get(v)
    if name:
        x, y, w, h = box(f)
        rect(x, y, w, h, PANEL, DIM, 0.7)
        if w > 12:
            text(x + w / 2, y + h / 2, name, 9.5, DIM, dy=3.4)
        else:
            text(x + w / 2, y + h, name, 9, DIM, dy=11)

# sockets and headers
ports, dbg = [], []
for ref, f in sorted(parts.items(), key=lambda kv: at(kv[1])[0]):
    v = f.GetValue()
    x, y, w, h = box(f)
    if v == 'USB-A':
        ports.append((ref, f)); rect(x, y, w, h, '#e3f1e8', GREEN, 1.1)
    elif v == 'UART':
        dbg.append((ref, f)); rect(x, y, w, h, PAPER, RUST, 0.9, 1, '3 2')
    elif v.startswith('USB-C'):
        rect(x, y, w, h, '#e3f1e8', GREEN, 1.1)
        text(x + w / 2, 0, f'{ref} · {v}', 10.5, GREEN, weight='600', dy=-9)
    elif v in ('Logic A', 'Logic B'):
        px, py = at(f)
        cx, cy = x + w / 2, y + h / 2
        hw, hh = (2.7, 5.2) if h > w else (5.2, 2.7)      # the header itself; its courtyard holds the printed texts too
        rect(cx - hw, cy - hh, 2 * hw, 2 * hh, PAPER, RUST, 0.9, 1, '3 2')
        text(cx, cy + hh, f'{ref} · {v}', 9.5, RUST, dy=12)
    elif v == 'SWD':
        rect(x, y, w, h, PANEL, INK, 0.8); text(x + w / 2, y + h / 2, ref, 9.5, INK, dy=3.4)
    elif v == 'RESET':
        rect(x, y, w, h, PANEL, INK, 0.8); text(x + w / 2, y + h / 2, ref, 9.5, INK, dy=3.4)
    elif v == 'CONSOLE':
        rect(x, y, w, h, PAPER, RUST, 0.9, 1, '3 2'); text(x + w, y + h / 2, f'{ref} · console', 9.5, RUST, 'start', dx=5, dy=3.4)
for i, (ref, f) in enumerate(ports):
    x, y, w, h = box(f)
    text(x + w / 2, y + h / 2, f'{i + 1}', 17, GREEN, weight='700', dy=6)
    text(x + w / 2, H, f'{ref}', 9.5, GREEN, dy=24 if y + h > H else 12)
for i, (ref, f) in enumerate(dbg):
    x, y, w, h = box(f)
    text(x + w / 2, y, ref, 9, RUST, dy=-4)

# lights: a dot each
for ref, f in parts.items():
    v = f.GetValue()
    if ref.startswith('D') and v in ('green', 'red', 'blue'):
        x, y = at(f)
        col = {'green': '#1f9d5c', 'red': '#c0392b', 'blue': '#2f6fb3'}[v]
        out.append(f'<circle cx="{MX + x * S:.1f}" cy="{MY + y * S:.1f}" r="3" fill="{col}"/>')
        if v == 'blue':
            text(x, y, f'{ref} · status', 9, DIM, 'start', dx=6, dy=3.2)

# test loops
for ref, f in sorted(parts.items()):
    if ref.startswith('TP'):
        x, y = at(f)
        out.append(f'<circle cx="{MX + x * S:.1f}" cy="{MY + y * S:.1f}" r="4.4" fill="{PAPER}" stroke="{RUST}" stroke-width="0.9" stroke-dasharray="3 2"/>')
        text(x, y, ref, 8.5, RUST, 'middle', dy=-7) if ref == 'TP7' else text(x, y, ref, 8.5, RUST, 'start', dx=6.5, dy=3)

# dimensions
ax, ay = MX, MY
bx, by = MX + W * S, MY + H * S
yd = by + 56
line(ax, by + 6, ax, yd + 5); line(bx, by + 6, bx, yd + 5); line(ax, yd, bx, yd, INK)
out.append(f'<text x="{(ax + bx) / 2:.1f}" y="{yd - 5:.1f}" font-size="11.5" fill="{INK}" text-anchor="middle" font-weight="600">{W:g} mm</text>')
xd = ax - 38
line(ax - 6, ay, xd - 5, ay); line(ax - 6, by, xd - 5, by); line(xd, ay, xd, by, INK)
out.append(f'<text transform="translate({xd - 6:.1f} {(ay + by) / 2:.1f}) rotate(-90)" font-size="11.5" fill="{INK}" text-anchor="middle" font-weight="600">{H:g} mm</text>')
# port pitch and first port
if len(ports) > 1:
    xs = [at(f)[0] for _, f in ports]
    pitch = round(xs[1] - xs[0], 2)
    yy = MY + (box(ports[0][1])[1] - 5) * S
    for i in (0, 1):
        line(MX + xs[i] * S, yy - 5, MX + xs[i] * S, yy + 12)
    line(MX + xs[0] * S, yy, MX + xs[1] * S, yy, INK)
    out.append(f'<text x="{MX + (xs[0] + xs[1]) / 2 * S:.1f}" y="{yy - 5:.1f}" font-size="10.5" fill="{INK}" text-anchor="middle">{pitch:g} mm</text>')
    line(ax, yy, MX + xs[0] * S, yy, INK)
    out.append(f'<text x="{MX + xs[0] / 2 * S:.1f}" y="{yy - 5:.1f}" font-size="10.5" fill="{INK}" text-anchor="middle">{xs[0]:g}</text>')
text(W / 2, 0, 'rear edge', 9.5, DIM, dy=-26)
text(W / 2, H, 'front edge: ports 1 to 7', 9.5, DIM, dy=78)

VW, VH = MX * 2 + W * S, MY + H * S + 90
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW:.0f} {VH:.0f}" font-family="Helvetica, Arial, sans-serif">\n'
       + '\n'.join(out) + '\n</svg>\n')
open(sys.argv[2], 'w').write(svg)
print(f'{sys.argv[2]}: board {W:g} x {H:g} mm, {len(ports)} ports, {len(dbg)} debug headers, '
      f'{len(holes)} holes, the first {holes[0][0]:g} x {holes[0][1]:g} mm from the corner')
