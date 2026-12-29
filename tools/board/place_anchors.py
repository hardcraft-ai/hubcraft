# Puts the parts whose place is decided by hand on the board, draws the outline and locks them.
# Run with KiCad's own Python on a board made from the schematic (pcbcraft new), before the rest is placed:
#
#   /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
#       tools/board/place_anchors.py BOARD.kicad_pcb SCHEMATIC.json
#
# SCHEMATIC.json is what `pcbcraft schematic hubcraft.kicad_sch --json` prints: it says which parts are on which
# port sheet, in the order the port's build script added them.
#
# The board: 158 x 92 mm, six layers. The seven USB-A sockets stand upright along the front (y = 92) at 20 mm pitch, the two
# USB-C sockets upright along the rear (y = 0); all nine mouths are 13.7 mm above the board. Each port has a column 20 mm wide behind its socket, and every column is the same.
import sys, json
import pcbnew

W, H = 158.0, 92.0
X0, Y0 = 70.0, 60.0                      # where the board's corner stands on the page
PITCH = 20.0
CX = [18.0 + PITCH * i for i in range(7)]   # the middle of each socket
ROW = 80.51                              # the sockets' contact row; the body reaches from 1.5 mm behind it to 4.0 in front

# One port's column: (index in the sheet's part list, what it is, x from the socket's middle, y, turn).
# The pair from the hub comes down the lane at x = +4.2 .. +6.4, which is kept free of parts.
D = 14.0                                 # the column template was drawn for a board 78 mm deep
PORT = [
    (11, 'USB-A socket',            -3.5, ROW,       0),   # footprint origin = pin 1
    (10, 'ESD array',                0.0, 62.0 + D, 270),  # socket side down, hub side up
    (0,  'power switch',            -5.5, 44.0 + D, 270),  # IN, GND, EN up; FAULT, ILIM, OUT down
    (1,  'switch input bypass',     -5.0, 41.3 + D, 180),
    (2,  'PRTPWR series 10k',       -8.6, 43.2 + D,  90),
    (19, 'EN pull-down 100k',       -8.6, 41.2 + D,  90),
    (3,  'fault pull-up 100k',      -8.6, 46.0 + D,  90),
    (4,  'current limit 23k2',      -5.5, 47.05 + D, 270),
    (20, '100 uF',                   0.3, 45.5 + D,  90),  # + towards the shunt
    (5,  'shunt',                   -5.2, 53.4 + D, 270),  # switch side up, socket side down
    (6,  'shunt amplifier',         -2.1, 53.4 + D, 180),  # inputs towards the shunt
    (7,  'amplifier bypass',         1.2, 52.4 + D,   0),
    (8,  'filter 100R',             -2.1, 55.8 + D,   0),
    (21, 'filter 10n',               0.0, 55.8 + D,   0),
    (22, 'voltage divider top',     -8.8, 53.0 + D,  90),
    (23, 'voltage divider bottom',  -8.8, 50.9 + D,  90),
    (25, 'discharge 150R',          -8.6, 58.5 + D,  90),
    (9,  'discharge FET',           -8.2, 63.0 + D,   0),
    (24, 'FET gate pull-down',      -9.3, 66.3 + D,  90),
    (26, 'socket VBUS bypass',      -3.4, 63.6 + D,  90),
    (18, 'UART header',              8.7, 42.0 + D,   0),  # origin = pin 1, pins towards the front
    (16, 'UART TX 330R',             7.8, 39.2 + D,  90),
    (17, 'UART RX 330R',             9.6, 39.2 + D,  90),
    (13, 'green light',              9.6, 72.6 + D,  90),
    (12, 'green light 1k',           9.6, 69.4 + D, 270),
    (15, 'red light',                9.6, 75.8 + D,  90),
    (14, 'red light 1k',             9.6, 67.2 + D, 270),
]

# The parts of the rear half that the rest gathers round.
FIXED = {
    # Mounting holes, M3, in two rows. The upright sockets press a plug's force straight onto the board, so there is a
    # hole in front of every USB-A socket and one on each side of the USB-C ones. Nothing stands or runs on the outer
    # layers under a screw head of 6 mm. Right of J2 the nearest free place is 20 mm away, past the fallback switch.
    'H1': (4.0, 3.5, 0), 'H2': (W - 4.0, 3.5, 0), 'H3': (4.0, 88.4, 0), 'H4': (W - 4.0, 88.4, 0),
    **{f'H{5 + i}': (x, 88.4, 0) for i, x in enumerate(CX)},
    'H12': (32.2, 3.5, 0), 'H13': (53.0, 3.5, 0), 'H14': (100.0, 3.5, 0), 'H15': (132.6, 3.5, 0),
    # The seven-port hub's ports 1 to 5 leave its left side and run to sockets 1 to 5 nested, none crossing another;
    # its top side carries, from the left, the crystal, the upstream pair (straight back to its socket), the pair to
    # the four-port hub (over to the right) and port 6 (round the right side to socket 6). The four-port hub feeds
    # socket 7. So the pairs form a wall from the rear edge to the sockets; what crosses it does so on the back.
    'U7': (113.0, 22.0, 0),
    'U8': (136.0, 22.0, 0),
    'J2': (112.3, 4.55, 0),       # USB-C upstream, straight behind the hub chip's upstream pins; 15 V and 5 V pass between its legs
    'U9': (77.0, 18.0, 0),        # controller, near the middle of the seven columns it serves
    'J4': (72.0, 3.5, 90),        # console header along the rear edge
    'J1': (42.0, 4.55, 0),        # USB-C power: the supply takes the rear left
    'J3': (12.0, 14.0, 0),        # SWD
    'SW1': (12.0, 25.0, 0),       # reset
    'U3': (112.0, 11.6, 270),     # upstream protection, right behind its socket
    'U5': (122.0, 9.0, 0),        # the switch that feeds the rail from the upstream cable, by that socket
    # The 5 V converter, laid out by hand round its chip: the input capacitors stand above it across its input
    # and ground strips (the smallest nearest), the coil below it under the switching strip, and the output
    # capacitors in a row after the coil, on the way to the rail shunt. The current so runs in one line from the
    # coil to the shunt, and the loop that carries the switching current is a few millimetres long.
    'U2': (28.0, 24.0, 0),
    'C2': (28.37, 21.2, 180),     # 100 n right at the strips: input to the right, ground to the left
    'C3': (28.37, 19.1, 180),     # 10 u
    'C4': (28.37, 16.6, 180),     # 10 u
    'C5': (30.85, 26.175, 270),   # bootstrap, beside the switching strip, its land level with the chip's pin
    'L1': (31.4, 31.3, 0),        # coil: switching side straight below the strip
    'C6': (37.6, 32.775, 270),    # output capacitors: the 5 V lands in line with the coil's, ground below
    'C7': (40.1, 32.775, 270),
    'C8': (42.6, 32.775, 270),
    'R12': (24.6, 20.5, 180),     # mode
    'R10': (22.8, 21.6, 0),       # enable divider, beside the enable pin
    'R11': (22.8, 22.7, 180),
    'R8': (22.8, 23.75, 180),     # feedback divider, beside the feedback pin
    'R7': (22.8, 24.9, 0),
    'R9': (22.8, 26.0, 0),        # feed-forward
    'C9': (20.8, 26.0, 0),
    'RS1': (47.9, 32.1, 0),       # rail shunt: the converter's side to the left, the rail to the right
    'U4': (47.9, 28.1, 270),      # its amplifier, the two inputs facing the gap between the shunt's lands
    'C10': (47.6, 25.6, 0),       # amplifier bypass
    'R90': (50.7, 29.2, 0),       # amplifier output filter
    'C11': (52.9, 29.2, 0),
    'U6': (58.0, 33.0, 0),        # 3.3 V converter: input and switch pins towards the shunt
    'C14': (54.9, 32.5, 270),     # its input capacitor across pins 1 and 2
    'L2': (52.9, 36.9, 180),      # its coil
    'C13': (48.4, 36.9, 180),     # and output capacitor
    'Y2': (133.8, 15.7, 0),       # the four-port hub's crystal, left of where its pair from the other hub comes in
    # Places to measure, none of them fitted. A header with its print is 19 x 14 mm and its eight holes go through
    # every layer, so the two stand at the ends of the board, where the holes meet no copper.
    'J21': (146.14, 30.67, 90),   # logic header A (the hubs' two configuration buses), right end, by the hub chips
    'J22': (5.92, 43.86, 180),    # logic header B (PD controller's bus, converter's power good, hub reset), left end
    'TP1': (28.0, 13.75, 0),      # loop on the PD input, above the converter's input capacitors
    'TP2': (36.0, 36.75, 0),      # loop on the converter's output before the rail shunt, below its capacitors
    'TP3': (55.75, 28.5, 0),      # loop on the 5 V rail after the shunt
    'TP4': (45.25, 37.0, 0),      # loop on 3.3 V, at the regulator's output capacitor
    'TP5': (9.25, 6.0, 0), 'TP6': (150.75, 9.25, 0),      # ground loops, one near each corner, so that a scope's
    'TP7': (6.0, 82.75, 0), 'TP8': (151.0, 82.75, 0),     # ground lead is short wherever the probe is
}

# Strips of the front kept free of parts, for the USB pairs. Tracks may run there; the placer keeps footprints out.
KEEP = {
    # The pairs keep five track widths from each other (see usb_pairs.py), which is what makes these strips so wide.
    'usb-bus':     (21.0, 41.0, 107.5, 51.2),    # ports 1 to 5 side by side, along the heads of the port columns
    'usb-funnel':  (98.2, 21.4, 107.9, 41.0),    # from the seven-port hub's left side down to the bus,
    'usb-fan':     (101.6, 17.55, 107.9, 21.4),   # its upper end, right of C32
    'usb-fan-p1':  (98.2, 17.0, 101.6, 19.1),    # and port 1 passing over C32
    'usb-up':      (111.2, 14.0, 112.8, 17.0),   # upstream: straight back from the hub chip to its socket
    'usb-top':     (111.2, 13.7, 131.0, 14.6),   # to the four-port hub, to the right,
    'usb-top-p6':  (111.2, 15.75, 122.0, 17.0),  # and to port 6; C34 and C35 stand between the two
    'usb-hub4':    (130.0, 12.2, 138.2, 13.5),   # over the four-port hub's crystal
    'usb-hub4-in': (136.0, 13.5, 137.6, 18.1),   # and down into its pins
    'usb-p6':      (121.9, 17.0, 124.7, 51.5),   # port 6 down between the two hub chips
    'usb-p7':      (129.2, 19.0, 132.0, 47.3),   # port 7 down from the four-port hub's left side
    'usb-p7-bus':  (129.2, 44.5, 144.6, 47.3),   # and along to its column
}

def drop_strips(board_path):
    """Take the strips of an earlier run out of the file, as text: removing a zone through pcbnew's Python
    leaves its other calls unusable in the same run. The planes of the inner layers go too: they were drawn
    to the outline as it was, and `pcbcraft planes` draws them again to the new one (run it after this)."""
    s = open(board_path, encoding='utf-8').read()
    out, i = [], 0
    while True:
        j = s.find('\n\t(zone', i)
        if j < 0: break
        depth, k = 0, j + 1
        while True:
            c = s[k]
            if c == '"':
                k += 1
                while s[k] != '"': k += 2 if s[k] == '\\' else 1
            elif c == '(': depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0: break
            k += 1
        block = s[j:k + 1]
        out.append(s[i:j])
        plane = '(layer "In' in block                 # a plane on any inner layer
        if '(name "usb-' not in block and not plane: out.append(block)
        i = k + 1
    out.append(s[i:])
    open(board_path, 'w', encoding='utf-8').write(''.join(out))


def main(board_path, sch_json):
    drop_strips(board_path)
    b = pcbnew.LoadBoard(board_path)
    sheets = {}
    for sh in json.load(open(sch_json))['sheets']:
        names = sh.get('names') or []
        if names:
            sheets[names[-1]] = [y['ref'] for y in sh['symbols'] if not y.get('power') and not y['ref'].startswith('#')]
    def put(ref, x, y, rot):
        fp = b.FindFootprintByReference(ref)
        if fp is None: raise SystemExit('no footprint ' + ref)
        fp.SetLocked(False)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y)))
        fp.SetLocked(True)
    n = 0
    for i, cx in enumerate(CX):
        refs = sheets['port%d' % (i + 1)]
        assert len(refs) == 27, refs
        for idx, what, dx, y, rot in PORT:
            put(refs[idx], cx + dx, y, rot); n += 1
    for ref, (x, y, rot) in FIXED.items():
        put(ref, x, y, rot); n += 1
    for name, (x0, y0, x1, y1) in KEEP.items():
        z = pcbnew.ZONE(b)
        z.SetIsRuleArea(True); z.SetZoneName(name); z.SetLayer(pcbnew.F_Cu)
        z.SetDoNotAllowFootprints(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowZoneFills(False)
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            z.AppendCorner(pcbnew.VECTOR2I(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y)), -1)
        b.Add(z)
    for d in list(b.GetDrawings()):                   # one outline: the rectangle
        if d.GetLayer() == pcbnew.Edge_Cuts: b.Remove(d)
    r = pcbnew.PCB_SHAPE(b)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(X0), pcbnew.FromMM(Y0)))
    r.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(X0 + W), pcbnew.FromMM(Y0 + H)))
    r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(pcbnew.FromMM(0.1))
    b.Add(r)
    pcbnew.SaveBoard(board_path, b)
    print('placed and locked', n, 'parts; outline', W, 'x', H, 'mm at', X0, Y0)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
