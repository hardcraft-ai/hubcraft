# Puts the parts whose place is decided by hand on the board, draws the outline and locks them.
# Run with KiCad's own Python on a board made from the schematic (pcbcraft new), before the rest is placed:
#
#   /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
#       tools/board/place_anchors.py BOARD.kicad_pcb SCHEMATIC.json
#
# SCHEMATIC.json is what `pcbcraft schematic hubcraft.kicad_sch --json` prints: it says which parts are on which
# port sheet, in the order the port's build script added them.
#
# The board: 156 x 88 mm. Front edge (y = 88) carries the seven USB-A sockets at 20 mm pitch, rear edge (y = 0) the
# two USB-C sockets. Each port has a column 20 mm wide behind its socket, and every column is the same.
import sys, json
import pcbnew

W, H = 156.0, 88.0
X0, Y0 = 70.0, 60.0                      # where the board's corner stands on the page
PITCH = 20.0
CX = [16.0 + PITCH * i for i in range(7)]   # the middle of each socket
OVERHANG = 1.5                           # how far the socket's mouth stands over the front edge
ROW = H + OVERHANG - 12.99               # the socket's contact row (its mouth is 12.99 mm in front of it)

# One port's column: (index in the sheet's part list, what it is, x from the socket's middle, y, turn).
# The pair from the hub comes down the lane at x = +4.2 .. +6.4, which is kept free of parts.
D = 10.0                                 # the column template was drawn for a board 78 mm deep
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
    (13, 'green light',             10.0, 72.6 + D,  90),
    (12, 'green light 1k',          10.0, 69.4 + D, 270),
    (15, 'red light',               10.0, 75.8 + D,  90),
    (14, 'red light 1k',            10.0, 67.2 + D, 270),
]

# The parts of the rear half that the rest gathers round.
FIXED = {
    'H1': (4.0, 4.0, 0), 'H2': (W - 4.0, 4.0, 0), 'H3': (4.0, H - 4.0, 0), 'H4': (W - 4.0, H - 4.0, 0),
    # The seven-port hub's ports 1 to 5 leave its left side and run to sockets 1 to 5 nested, none crossing another;
    # its top side carries, from the left, the upstream pair (to the socket behind it), the pair to the four-port
    # hub (over to the right) and port 6 (round the right side to socket 6). The four-port hub feeds socket 7.
    'U7': (111.0, 22.0, 0),
    'U8': (134.0, 22.0, 0),
    'J2': (100.0, 3.19, 180),     # USB-C upstream, mouth at the rear edge
    'U9': (75.0, 18.0, 0),        # controller, near the middle of the seven columns it serves
    'J4': (70.0, 3.5, 90),        # console header along the rear edge
    'J1': (40.0, 3.19, 180),      # USB-C power: the supply takes the rear left
    'J3': (10.0, 14.0, 0),        # SWD
    'SW1': (10.0, 25.0, 0),       # reset
}

def main(board_path, sch_json):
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
