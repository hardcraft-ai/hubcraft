#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw HubCraft's own KiCad symbols and footprints from tables.

    python3 tools/library.py        writes hw/hubcraft.kicad_sym and hw/hubcraft.pretty/*.kicad_mod

Here are the parts KiCad's own libraries do not have, and footprints drawn to the makers' own land patterns
where KiCad's generic footprint of the package differs from them. A symbol is a table of pins: where each stands on
the box, its number, name and electrical type. A footprint is a list of pads in millimetres. Both are written
from the makers' pin descriptions and package drawings; the document a table was read from is named with it.
Nothing else draws these files: change the table, run this, commit both.
"""
from pathlib import Path

HW = Path(__file__).resolve().parent.parent / "hw"

# ------------------------------------------------------------------------------------------------ symbols

STEP = 2.54
MARGIN = 5      # steps between the box edge and the first side pin
FONT = "(effects (font (size 1.27 1.27)))"
HIDE = "(effects (font (size 1.27 1.27)) (hide yes))"


def _usb2517():
    """Microchip USB2517, 64-pin QFN. Pins from the maker's datasheet DS00001598C, the pin table of the
    64-pin package; the exposed pad (the part's only ground) is numbered 65 here."""
    ports = {1: (2, 1, 29, 28), 2: (4, 3, 26, 27), 3: (7, 6, 23, 22), 4: (9, 8, 20, 21),
             5: (12, 11, 30, 35), 6: (54, 53, 39, 38), 7: (56, 55, 36, 37)}   # DP, DM, PRTPWR, OCS_N
    right = [[(str(dp), f"USBDN{n}_DP/PRT_DIS_P{n}", "bidirectional"),
              (str(dm), f"USBDN{n}_DM/PRT_DIS_M{n}", "bidirectional"),
              (str(pwr), f"PRTPWR{n}", "output"),
              (str(ocs), f"OCS{n}_N", "input")] for n, (dp, dm, pwr, ocs) in ports.items()]
    led = {1: (51, "LED_A1_N/PRT_SWP1", 50, "LED_B1_N/BOOST0"), 2: (49, "LED_A2_N/PRT_SWP2", 48, "LED_B2_N/BOOST1"),
           3: (47, "LED_A3_N/PRT_SWP3", 34, "LED_B3_N/GANG_EN"), 4: (33, "LED_A4_N/PRT_SWP4", 32, "LED_B4_N"),
           5: (31, "LED_A5_N/PRT_SWP5", 18, "LED_B5_N"), 6: (17, "LED_A6_N/PRT_SWP6", 16, "LED_B6_N"),
           7: (15, "LED_A7_N/PRT_SWP7", 14, "LED_B7_N")}
    left = [
        [("59", "USBUP_DP", "bidirectional"), ("58", "USBUP_DM", "bidirectional")],
        [("44", "VBUS_DET", "input"), ("43", "RESET_N", "input")],
        [("61", "XTAL1/CLKIN", "input"), ("60", "XTAL2", "output"), ("63", "RBIAS", "passive")],
        [("40", "SDA/SMBDATA/NON_REM1", "bidirectional"), ("41", "SCL/SMBCLK/CFG_SEL0", "bidirectional")],
        [("42", "HS_IND/CFG_SEL1", "bidirectional"), ("13", "CFG_SEL2", "input"),
         ("45", "SUSP_IND/LOCAL_PWR/NON_REM0", "bidirectional"), ("19", "TEST", "input")],
    ] + [[(str(a), an, "bidirectional"), (str(b), bn, "bidirectional")] for a, an, b, bn in led.values()]
    return {
        "name": "USB2517",
        "footprint": "hubcraft:QFN-64-1EP_9x9mm_P0.5mm_EP4.7x4.7mm_USB2517",
        "datasheet": "https://ww1.microchip.com/downloads/en/DeviceDoc/USB2517-USB2517i-Data-Sheet-00001598C.pdf",
        "description": "USB 2.0 hi-speed hub controller, 7 downstream ports, a power enable and an over-current "
                       "input for each port, configuration by straps, SMBus or I2C EEPROM, 3.3 V, QFN-64; "
                       "the exposed pad (65) is the only ground",
        "keywords": "usb hub 7-port hi-speed smbus port power",
        "filters": "QFN*1EP*9x9mm*P0.5mm*",
        "half_width": 33.02,
        "left": left,
        "right": right,
        "top": [[("46", "VDD33", "power_in"), ("24", "VDD33CR", "power_in"), ("64", "VDD33PLL", "power_in")],
                [("5", "VDDA33", "power_in"), ("10", "VDDA33", "power_in"),
                 ("52", "VDDA33", "power_in"), ("57", "VDDA33", "power_in")],
                [("25", "VDD18", "power_out"), ("62", "VDD18PLL", "power_out")]],
        "bottom": [[("65", "VSS", "power_in")]],
    }


# Texas Instruments TPS56637, VQFN-HR of ten terminals (drawing RPA0010A). Pins from the maker's datasheet
# SLVSEG1A, the pin table. Pin 5 is not connected inside and is to be left open.
TPS56637 = {
    "name": "TPS56637",
    "footprint": "hubcraft:VQFN-HR-10_3x3mm_TI_RPA0010A",
    "datasheet": "https://www.ti.com/lit/ds/symlink/tps56637.pdf",
    "description": "Synchronous step-down converter, 4.5-28 V in, 6 A, 500 kHz, 0.6 V feedback, power good, "
                   "light-load mode chosen by the MODE pin, VQFN-HR 3 x 3 mm without a thermal pad; "
                   "EN not above 5.5 V",
    "keywords": "buck step-down converter synchronous 6A 28V",
    "filters": "VQFN*HR*10*3x3mm*",
    "half_width": 10.16,
    "left": [[("8", "VIN", "power_in")], [("1", "EN", "input"), ("10", "MODE", "input")]],
    "right": [[("7", "BOOT", "passive"), ("6", "SW", "power_out")],
              [("2", "FB", "input"), ("4", "PG", "open_collector")],
              [("5", "NC", "no_connect")]],
    "top": [],
    "bottom": [[("3", "AGND", "power_in"), ("9", "PGND", "power_in")]],
}

SYMBOLS = [_usb2517(), TPS56637]


def _rows(groups):
    """Positions (in steps from the first) of the pins of a side, a gap of one step between groups."""
    out, i = [], 0
    for g in groups:
        for pin in g:
            out.append((i, pin))
            i += 1
        i += 1
    return out, i - 1


def _f(x):
    return f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) > 1e-9 else "0"


def symbol(s, length=STEP):
    name = s["name"]
    left, nl = _rows(s["left"])
    right, nr = _rows(s["right"])
    top, nt = _rows(s["top"])
    bottom, nb = _rows(s["bottom"])
    n = max(nl, nr, 0)
    half_h = (round((n - 1) / 2 + 0.4999) + MARGIN) * STEP
    hw = s["half_width"]
    assert (max(nt, nb) - 1) * STEP / 2 < hw, "box too narrow for the top or bottom pins"
    pins = []

    def pin(kind, x, y, rot, number, pin_name):
        pins.append(f'\t\t\t(pin {kind} line (at {_f(x)} {_f(y)} {rot}) (length {_f(length)}) '
                    f'(name "{pin_name}" {FONT}) (number "{number}" {FONT}))')

    y0 = half_h - MARGIN * STEP
    for i, (num, pn, kind) in left:
        pin(kind, -hw - length, y0 - i * STEP, 0, num, pn)
    for i, (num, pn, kind) in right:
        pin(kind, hw + length, y0 - i * STEP, 180, num, pn)
    x0 = -round((nt - 1) / 2) * STEP
    for i, (num, pn, kind) in top:
        pin(kind, x0 + i * STEP, half_h + length, 270, num, pn)
    x0 = -round((nb - 1) / 2) * STEP
    for i, (num, pn, kind) in bottom:
        pin(kind, x0 + i * STEP, -half_h - length, 90, num, pn)
    numbers = [p[1][0] for p in left + right + top + bottom]
    assert len(numbers) == len(set(numbers)), "a pin number is used twice"
    box = (f'\t\t\t(rectangle (start {_f(-hw)} {_f(half_h)}) (end {_f(hw)} {_f(-half_h)}) '
           "(stroke (width 0.254) (type default)) (fill (type background)))")
    reference = f'(at {_f(-hw)} {_f(half_h + 1.27)} 0) (effects (font (size 1.27 1.27)) (justify left))'
    value = f'(at {_f(hw)} {_f(half_h + 1.27)} 0) (effects (font (size 1.27 1.27)) (justify right))'
    return "\n".join([
        f'\t(symbol "{name}"',
        "\t\t(exclude_from_sim no)", "\t\t(in_bom yes)", "\t\t(on_board yes)",
        f'\t\t(property "Reference" "U" {reference})',
        f'\t\t(property "Value" "{name}" {value})',
        f'\t\t(property "Footprint" "{s["footprint"]}" (at 0 0 0) {HIDE})',
        f'\t\t(property "Datasheet" "{s["datasheet"]}" (at 0 0 0) {HIDE})',
        f'\t\t(property "Description" "{s["description"]}" (at 0 0 0) {HIDE})',
        f'\t\t(property "ki_keywords" "{s["keywords"]}" (at 0 0 0) {HIDE})',
        f'\t\t(property "ki_fp_filters" "{s["filters"]}" (at 0 0 0) {HIDE})',
        f'\t\t(symbol "{name}_0_1"', box, "\t\t)",
        f'\t\t(symbol "{name}_1_1"', *pins, "\t\t)",
        "\t\t(embedded_fonts no)",
        "\t)",
    ]), len(numbers)


# --------------------------------------------------------------------------------------------- footprints

def _pad(number, x, y, w, h, layers='"F.Cu" "F.Mask" "F.Paste"', ratio=None):
    r = ratio if ratio is not None else min(0.25, 0.05 / min(w, h))
    return (f'\t(pad "{number}" smd roundrect (at {_f(x)} {_f(y)}) (size {_f(w)} {_f(h)}) '
            f'(layers {layers}) (roundrect_rratio {_f(r)}))')


def _via(number, x, y, drill, size):
    return (f'\t(pad "{number}" thru_hole circle (at {_f(x)} {_f(y)}) (size {_f(size)} {_f(size)}) '
            f'(drill {_f(drill)}) (layers "*.Cu") (remove_unused_layers no))')


def _line(x1, y1, x2, y2, layer, width):
    return (f'\t(fp_line (start {_f(x1)} {_f(y1)}) (end {_f(x2)} {_f(y2)}) '
            f'(stroke (width {_f(width)}) (type solid)) (layer "{layer}"))')


def _rect(half_x, half_y, layer, width):
    c = [(-half_x, -half_y), (half_x, -half_y), (half_x, half_y), (-half_x, half_y)]
    return [_line(*c[i], *c[(i + 1) % 4], layer, width) for i in range(4)]


def _text(kind, text, y, layer):
    return (f'\t(property "{kind}" "{text}" (at 0 {_f(y)} 0) (layer "{layer}") '
            "(effects (font (size 1 1) (thickness 0.15))))")


def _model(path):
    """A 3D model of KiCad's own library, for footprints whose origin and turn are the library footprint's."""
    return [f'\t(model "${{KICAD10_3DMODEL_DIR}}/{path}.step"', "\t\t(offset (xyz 0 0 0))", "\t\t(scale (xyz 1 1 1))",
            "\t\t(rotate (xyz 0 0 0))", "\t)"]


def _footprint(name, descr, tags, half_body, half_court, body, k=0.5, model=None):
    """The frame every footprint here shares: texts, body outline on the fabrication layer with pin 1's
    corner cut, courtyard, and silkscreen corners with a mark outside pin 1's corner."""
    b, c, s = half_body, half_court, half_body + 0.11
    out = [f'(footprint "{name}"', "\t(version 20241229)", '\t(generator "hubcraft")', '\t(layer "F.Cu")',
           f'\t(descr "{descr}")', f'\t(tags "{tags}")',
           _text("Reference", "REF**", -c - 1.0, "F.SilkS"), _text("Value", name, c + 1.0, "F.Fab"),
           "\t(attr smd)"]
    cut = min(1.0, b / 3)
    fab = [(-b + cut, -b), (b, -b), (b, b), (-b, b), (-b, -b + cut)]
    out += [_line(*fab[i], *fab[(i + 1) % 5], "F.Fab", 0.1) for i in range(5)]
    out += _rect(c, c, "F.CrtYd", 0.05)
    for sx, sy in ((1, -1), (1, 1), (-1, 1)):                       # three corners; pin 1's is left open
        out += [_line(sx * s, sy * s, sx * (s - k), sy * s, "F.SilkS", 0.12),
                _line(sx * s, sy * s, sx * s, sy * (s - k), "F.SilkS", 0.12)]
    out.append(_line(-s, -s, -(s - k), -s, "F.SilkS", 0.12))        # pin 1: one stroke only, on its edge
    return out + body + ["\t(embedded_fonts no)"] + (_model(model) if model else []) + [")"]


def _leaded(name, descr, tags, body_x, body_y, pads, pad_out, model):
    """The frame of a small package with leads on its left and right sides: the body on the fabrication layer
    with pin 1's corner cut, courtyard round the lands, and silkscreen along the two sides without leads. The
    upper line runs on to the left as far as the lands do: that end marks pin 1."""
    bx, by = body_x / 2, body_y / 2
    cx, cy = pad_out + 0.25, by + 0.25
    sy = by + 0.11
    out = [f'(footprint "{name}"', "\t(version 20241229)", '\t(generator "hubcraft")', '\t(layer "F.Cu")',
           f'\t(descr "{descr}")', f'\t(tags "{tags}")',
           _text("Reference", "REF**", -cy - 1.0, "F.SilkS"), _text("Value", name, cy + 1.0, "F.Fab"),
           "\t(attr smd)"]
    cut = min(0.5, bx / 2)
    fab = [(-bx + cut, -by), (bx, -by), (bx, by), (-bx, by), (-bx, -by + cut)]
    out += [_line(*fab[i], *fab[(i + 1) % 5], "F.Fab", 0.1) for i in range(5)]
    c = [(-cx, -cy), (cx, -cy), (cx, cy), (-cx, cy)]
    out += [_line(*c[i], *c[(i + 1) % 4], "F.CrtYd", 0.05) for i in range(4)]
    out += [_line(-pad_out, -sy, bx, -sy, "F.SilkS", 0.12), _line(-bx, sy, bx, sy, "F.SilkS", 0.12)]
    return out + pads + ["\t(embedded_fonts no)"] + _model(model) + [")"]


def qfn64_usb2517():
    """Microchip's 64-pin QFN, 9 x 9 mm, as the maker draws its land pattern (DS00001598C, the package
    drawing's second sheet): perimeter lands 0.28 x 0.69 mm, 8.00 to 8.10 mm between the inner ends of
    opposite rows (8.05 taken), centre land 4.70 x 4.70 mm with vias of 0.30 to 0.40 mm at 0.8 to 1.2 mm
    pitch (sixteen of 0.30 mm at 1.0 mm here). The paste of the centre land is our own choice: 25 openings
    between the vias, about half of the land's area."""
    w, length, inner = 0.28, 0.69, 8.05
    centre = inner / 2 + length / 2
    pads = []
    for i in range(16):
        along = -3.75 + 0.5 * i
        pads.append(_pad(1 + i, -centre, along, length, w))             # left side, downwards
        pads.append(_pad(17 + i, along, centre, w, length))             # bottom, to the right
        pads.append(_pad(33 + i, centre, -along, length, w))            # right side, upwards
        pads.append(_pad(49 + i, -along, -centre, w, length))           # top, to the left
    pads.sort(key=lambda p: int(p.split('"')[1]))
    pads.append(_pad(65, 0, 0, 4.7, 4.7, layers='"F.Cu" "F.Mask"', ratio=0.01))
    pads.append(_pad(65, 0, 0, 4.7, 4.7, layers='"B.Cu"', ratio=0.01))
    for ix in range(4):
        for iy in range(4):
            pads.append(_via(65, -1.5 + ix, -1.5 + iy, 0.3, 0.6))
    for ix in range(5):
        for iy in range(5):
            pads.append(_pad("", -2.0 + ix, -2.0 + iy, 0.66, 0.66, layers='"F.Paste"', ratio=0.1))
    return _footprint(
        "QFN-64-1EP_9x9mm_P0.5mm_EP4.7x4.7mm_USB2517",
        "QFN, 64 pins, 9 x 9 mm, pitch 0.5 mm, centre land 4.7 x 4.7 mm with thermal vias; the land pattern "
        "Microchip draws for USB2517 (DS00001598C): lands 0.28 x 0.69 mm, vias 0.3 mm",
        "QFN NoLead USB2517", 4.5, centre + length / 2 + 0.25, pads)


def vqfn_hr10_rpa0010a():
    """TI's VQFN-HR of ten terminals, 3 x 3 mm, drawing RPA0010A (4224047/A), as its example board layout
    gives the lands; coordinates from the package centre, pin 1 at the upper left, seen from above. Seven
    small lands of 0.25 x 0.6 mm; three bars reach in across the package: PGND (9) and VIN (8) from the top
    edge, SW (6) from the bottom edge, and VIN has three fingers to the right edge. The paste of bars 6 and
    9 is in two openings each, as the maker's stencil example has it. No thermal pad: the bars carry the
    heat into the copper they are soldered to."""
    cu_mask = '"F.Cu" "F.Mask"'
    pads = [
        _pad(1, -1.4, -0.75, 0.6, 0.25), _pad(2, -1.4, -0.25, 0.6, 0.25),
        _pad(3, -1.4, 0.25, 0.6, 0.25), _pad(4, -1.4, 0.75, 0.6, 0.25),
        _pad(5, -0.93, 1.4, 0.25, 0.6),
        _pad(6, 0.37, 0.85, 0.25, 1.7, layers=cu_mask),
        _pad("", 0.37, 0.375, 0.25, 0.75, layers='"F.Paste"'), _pad("", 0.37, 1.325, 0.25, 0.75, layers='"F.Paste"'),
        _pad(7, 0.87, 1.4, 0.25, 0.6),
        _pad(8, 0.945, -0.65, 0.4, 2.1),
        _pad(8, 1.3225, -0.75, 0.755, 0.25), _pad(8, 1.3225, -0.25, 0.755, 0.25), _pad(8, 1.3225, 0.25, 0.755, 0.25),
        _pad(9, -0.205, -0.65, 0.4, 2.1, layers=cu_mask),
        _pad("", -0.205, -1.225, 0.4, 0.95, layers='"F.Paste"'), _pad("", -0.205, -0.075, 0.4, 0.95, layers='"F.Paste"'),
        _pad(10, -0.93, -1.4, 0.25, 0.6),
    ]
    return _footprint(
        "VQFN-HR-10_3x3mm_TI_RPA0010A",
        "VQFN-HR, 10 terminals of unequal shape, 3 x 3 mm, no thermal pad; the land pattern of TI's drawing "
        "RPA0010A (4224047/A), as used by TPS56637",
        "VQFN-HR NoLead RPA0010A TPS56637", 1.5, 1.95, pads, k=0.3)


def _two_rows(per_side, pitch, column, w, h):
    """Lands of a package with two rows of leads: 1 at the upper left going down, then up the right side."""
    top = -(per_side - 1) * pitch / 2
    left = [_pad(1 + i, -column, top + i * pitch, w, h) for i in range(per_side)]
    right = [_pad(per_side + 1 + i, column, -top - i * pitch, w, h) for i in range(per_side)]
    return left + right


def sc70_6_dck():
    """TI's SC70 of six leads, drawing DCK0006A, as its example board layout gives the lands (datasheet
    SBOS437K of INA213, the package pages): six lands of 0.9 x 0.4 mm at 0.65 mm pitch, the two columns
    2.2 mm apart centre to centre. Body 2.0 x 1.25 mm nominal."""
    return _leaded(
        "SC-70-6_TI_DCK",
        "SC70, 6 leads, pitch 0.65 mm, body 1.25 x 2.0 mm; the land pattern of TI's drawing DCK0006A: lands "
        "0.9 x 0.4 mm, columns 2.2 mm apart",
        "SC70 SOT-363 DCK INA213", 1.25, 2.0, _two_rows(3, 0.65, 1.1, 0.9, 0.4), 1.55,
        "Package_TO_SOT_SMD.3dshapes/SOT-363_SC-70-6")


def sot23_3_dbz():
    """TI's SOT-23 of three leads, drawing DBZ0003A, as its example board layout gives the lands (datasheet
    SBVS032K of REF30xx, the package pages): three lands of 1.3 x 0.6 mm, pins 1 and 2 on the left 1.9 mm
    apart, pin 3 alone on the right, the two columns 2.1 mm apart centre to centre. Body 2.92 x 1.3 mm
    nominal."""
    pads = [_pad(1, -1.05, -0.95, 1.3, 0.6), _pad(2, -1.05, 0.95, 1.3, 0.6), _pad(3, 1.05, 0, 1.3, 0.6)]
    return _leaded(
        "SOT-23_TI_DBZ",
        "SOT-23, 3 leads, pitch 0.95 mm, body 1.3 x 2.92 mm; the land pattern of TI's drawing DBZ0003A: lands "
        "1.3 x 0.6 mm, columns 2.1 mm apart",
        "SOT-23 TO-236 DBZ REF3030", 1.3, 2.92, pads, 1.7, "Package_TO_SOT_SMD.3dshapes/SOT-23")


def sot23_5_dbv():
    """TI's SOT-23 of five leads, drawing DBV0005A, as its example board layout gives the lands (datasheet
    SLVSDG1C of TLV62569, the package pages): five lands of 1.1 x 0.6 mm at 0.95 mm pitch, the two columns
    2.6 mm apart centre to centre; pins 1 to 3 down the left side, 4 at the lower right, 5 at the upper
    right. Body 2.9 x 1.6 mm nominal."""
    pads = [_pad(1, -1.3, -0.95, 1.1, 0.6), _pad(2, -1.3, 0, 1.1, 0.6), _pad(3, -1.3, 0.95, 1.1, 0.6),
            _pad(4, 1.3, 0.95, 1.1, 0.6), _pad(5, 1.3, -0.95, 1.1, 0.6)]
    return _leaded(
        "SOT-23-5_TI_DBV",
        "SOT-23, 5 leads, pitch 0.95 mm, body 1.6 x 2.9 mm; the land pattern of TI's drawing DBV0005A: lands "
        "1.1 x 0.6 mm, columns 2.6 mm apart",
        "SOT-23-5 DBV TLV62569", 1.6, 2.9, pads, 1.85, "Package_TO_SOT_SMD.3dshapes/SOT-23-5")


def tssop16_pw():
    """TI's TSSOP of sixteen leads, drawing PW0016A, as its example board layout gives the lands (datasheet
    SCLS428K of SN74LV4051A, the package pages): sixteen lands of 1.5 x 0.45 mm at 0.65 mm pitch, the two
    rows 5.8 mm apart centre to centre. Body 4.4 x 5.0 mm nominal."""
    return _leaded(
        "TSSOP-16_4.4x5mm_P0.65mm_TI_PW",
        "TSSOP, 16 leads, pitch 0.65 mm, body 4.4 x 5.0 mm; the land pattern of TI's drawing PW0016A: lands "
        "1.5 x 0.45 mm, rows 5.8 mm apart",
        "TSSOP PW SN74LV4051A", 4.4, 5.0, _two_rows(8, 0.65, 2.9, 1.5, 0.45), 3.65,
        "Package_SO.3dshapes/TSSOP-16_4.4x5mm_P0.65mm")


def qfn36_usb2514b():
    """Microchip's 36-pin SQFN, 6 x 6 mm, as the maker draws its land pattern (DS00001692E, the package
    drawing 36SQFN-3706-6x6B): perimeter lands 0.28 x 0.90 mm at 0.5 mm pitch, 4.60 to 4.70 mm between the
    inner ends of opposite rows (4.65 taken), centre land 3.70 x 3.70 mm. The older QFN of the same part
    (USB2514B-AEZC) gives the same figures as limits, so this serves both. The vias and the paste of the
    centre land are our own choice: nine vias of 0.30 mm at 1.2 mm pitch, and sixteen openings between and
    round them, about half of the land's area."""
    w, length, inner = 0.28, 0.90, 4.65
    centre = inner / 2 + length / 2
    pads = []
    for i in range(9):
        along = -2.0 + 0.5 * i
        pads.append(_pad(1 + i, -centre, along, length, w))             # left side, downwards
        pads.append(_pad(10 + i, along, centre, w, length))             # bottom, to the right
        pads.append(_pad(19 + i, centre, -along, length, w))            # right side, upwards
        pads.append(_pad(28 + i, -along, -centre, w, length))           # top, to the left
    pads.sort(key=lambda p: int(p.split('"')[1]))
    pads.append(_pad(37, 0, 0, 3.7, 3.7, layers='"F.Cu" "F.Mask"', ratio=0.01))
    pads.append(_pad(37, 0, 0, 3.7, 3.7, layers='"B.Cu"', ratio=0.01))
    for ix in (-1.2, 0, 1.2):
        for iy in (-1.2, 0, 1.2):
            pads.append(_via(37, ix, iy, 0.3, 0.6))
    cells = [(-1.6, 0.45), (-0.6, 0.85), (0.6, 0.85), (1.6, 0.45)]      # centre and size along one axis
    for x, wx in cells:
        for y, wy in cells:
            pads.append(_pad("", x, y, wx, wy, layers='"F.Paste"', ratio=0.1))
    return _footprint(
        "QFN-36-1EP_6x6mm_P0.5mm_EP3.7x3.7mm_USB2514B",
        "SQFN (QFN), 36 pins, 6 x 6 mm, pitch 0.5 mm, centre land 3.7 x 3.7 mm with thermal vias; the land pattern "
        "Microchip draws for USB2514B (DS00001692E): lands 0.28 x 0.90 mm, vias 0.3 mm",
        "QFN SQFN NoLead USB2514B", 3.0, centre + length / 2 + 0.25, pads,
        model="Package_DFN_QFN.3dshapes/QFN-36-1EP_6x6mm_P0.5mm_EP3.7x3.7mm")


def usb_c_hro_31_m_12():
    """HRO's USB-C receptacle TYPE-C-31-M-12 (16 contacts, USB 2.0), from the land pattern of the maker's
    drawing (revision A, 2020.12.08). The drawing measures from the line through the two peg holes; here
    that line is at y = -2.6 and the mouth points down the sheet, so that the origin is where KiCad's own
    footprint of this part has it and the library's 3D model fits. Twelve lands 1.14 mm long, 0.30 mm wide
    for the single contacts and 0.60 mm for the four pairs of ground and supply contacts: each pair is
    two pads on one land, one for each contact of the symbol. Slots for the four legs with copper round
    them: 0.60 x 1.70 mm at the rear, 0.60 x 1.40 mm at the front. The line on the drawing layer is where
    the maker puts the board's edge; the mouth stands 0.49 mm out over it."""
    peg = -2.6
    y_land = peg - 0.5 - 1.14 / 2
    single = [("B8", -1.75), ("A5", -1.25), ("B7", -0.75), ("A6", -0.25), ("A7", 0.25), ("B6", 0.75),
              ("A8", 1.25), ("B5", 1.75)]
    pairs = [("A1", "B12", -3.2), ("A4", "B9", -2.4), ("B4", "A9", 2.4), ("B1", "A12", 3.2)]
    lands = [(n, x, 0.3) for n, x in single] + [(n, x, 0.6) for a, b, x in pairs for n in (a, b)]
    order = ["A1", "A4", "A5", "A6", "A7", "A8", "A9", "A12", "B1", "B4", "B5", "B6", "B7", "B8", "B9", "B12"]
    lands.sort(key=lambda t: order.index(t[0]))
    pads = [_pad(n, x, y_land, w, 1.14) for n, x, w in lands]
    for sx in (-1, 1):
        pads.append(f'\t(pad "" np_thru_hole circle (at {_f(sx * 2.89)} {_f(peg)}) (size 0.6 0.6) (drill 0.6) '
                    '(layers "*.Cu" "*.Mask"))')
    rear, front = peg - 0.5, peg - 0.5 + 4.18
    for sx in (-1, 1):
        for y, hole, copper in ((rear, 1.7, 2.0), (front, 1.4, 1.7)):
            pads.append(f'\t(pad "SH" thru_hole oval (at {_f(sx * 4.325)} {_f(y)}) (size 0.9 {_f(copper)}) '
                        f'(drill oval 0.6 {_f(hole)}) (layers "*.Cu" "*.Mask") (remove_unused_layers no))')
    name = "USB_C_Receptacle_HRO_TYPE-C-31-M-12"
    bx, y_rear, y_mouth, y_edge = 4.47, peg + 6.28 - 7.35, peg + 6.28, peg + 5.79
    cx, cy0, cy1 = 4.325 + 0.45 + 0.25, y_land - 0.57 - 0.25, y_mouth + 0.25
    out = [f'(footprint "{name}"', "\t(version 20241229)", '\t(generator "hubcraft")', '\t(layer "F.Cu")',
           '\t(descr "USB-C receptacle, 16 contacts (USB 2.0), HRO TYPE-C-31-M-12, mid-mount legs in slots; the '
           'land pattern of the maker\'s drawing: lands 1.14 mm long, front slots 0.6 x 1.4 mm")',
           '\t(tags "USB-C receptacle HRO TYPE-C-31-M-12")',
           _text("Reference", "REF**", cy0 - 1.0, "F.SilkS"), _text("Value", name, cy1 + 1.0, "F.Fab"),
           "\t(attr smd)"]
    fab = [(-bx, y_rear), (bx, y_rear), (bx, y_mouth), (-bx, y_mouth)]
    out += [_line(*fab[i], *fab[(i + 1) % 4], "F.Fab", 0.1) for i in range(4)]
    c = [(-cx, cy0), (cx, cy0), (cx, cy1), (-cx, cy1)]
    out += [_line(*c[i], *c[(i + 1) % 4], "F.CrtYd", 0.05) for i in range(4)]
    out.append(_line(-cx, y_edge, cx, y_edge, "Dwgs.User", 0.1))
    out.append(f'\t(fp_text user "board edge" (at 0 {_f(y_edge - 0.6)} 0) (layer "Dwgs.User") '
               "(effects (font (size 0.5 0.5) (thickness 0.08))))")
    for sx in (-1, 1):                                                   # silkscreen down each side, between the slots
        out.append(_line(sx * (bx + 0.11), rear + 1.3, sx * (bx + 0.11), front - 1.15, "F.SilkS", 0.12))
    return out + pads + ["\t(embedded_fonts no)"] + _model("Connector_USB.3dshapes/" + name) + [")"]


def _chip(name, descr, tags, body_x, body_y, pad_x, pad_y, centre, model):
    """A part of two lands, left and right: body on the fabrication layer, courtyard round the lands and the
    body, and two silkscreen lines along the body between the lands."""
    bx, by = body_x / 2, body_y / 2
    cx, cy = centre + pad_x / 2 + 0.25, max(by, pad_y / 2) + 0.25
    sx, sy = centre - pad_x / 2 - 0.3, by + 0.11
    out = [f'(footprint "{name}"', "\t(version 20241229)", '\t(generator "hubcraft")', '\t(layer "F.Cu")',
           f'\t(descr "{descr}")', f'\t(tags "{tags}")',
           _text("Reference", "REF**", -cy - 1.0, "F.SilkS"), _text("Value", name, cy + 1.0, "F.Fab"),
           "\t(attr smd)"]
    out += _rect(bx, by, "F.Fab", 0.1)
    c = [(-cx, -cy), (cx, -cy), (cx, cy), (-cx, cy)]
    out += [_line(*c[i], *c[(i + 1) % 4], "F.CrtYd", 0.05) for i in range(4)]
    if sx > 0.15:
        out += [_line(-sx, -sy, sx, -sy, "F.SilkS", 0.12), _line(-sx, sy, sx, sy, "F.SilkS", 0.12)]
    pads = [_pad(1, -centre, 0, pad_x, pad_y), _pad(2, centre, 0, pad_x, pad_y)]
    return out + pads + ["\t(embedded_fonts no)"] + _model(model) + [")"]


def shunt_wsl1206():
    """Vishay's WSL1206 current sense resistor as the maker draws its lands (document 30100): two lands
    1.65 mm long and 1.93 mm wide, 1.80 mm between them. KiCad's 1206 has the same gap with lands 0.53 mm
    shorter and 0.18 mm narrower. Body 3.20 x 1.60 mm."""
    return _chip(
        "R_Shunt_Vishay_WSL1206",
        "Current sense resistor, 1206, Vishay WSL1206; the land pattern of the maker's datasheet (document "
        "30100): lands 1.65 x 1.93 mm, 1.80 mm between them",
        "resistor shunt current sense WSL1206", 3.2, 1.6, 1.65, 1.93, 1.725,
        "Resistor_SMD.3dshapes/R_1206_3216Metric")


def shunt_wsl2512():
    """Vishay's WSL2512 as the maker draws its lands (document 30100): two lands 1.65 mm long and 3.68 mm
    wide, 4.06 mm between them. KiCad's 2512 leaves 4.70 mm between its lands, so the maker's reach 0.32 mm
    further in under each terminal, where the sense lines are taken off. Body 6.35 x 3.18 mm."""
    return _chip(
        "R_Shunt_Vishay_WSL2512",
        "Current sense resistor, 2512, Vishay WSL2512; the land pattern of the maker's datasheet (document "
        "30100): lands 1.65 x 3.68 mm, 4.06 mm between them",
        "resistor shunt current sense WSL2512", 6.35, 3.18, 1.65, 3.68, 2.855,
        "Resistor_SMD.3dshapes/R_2512_6332Metric")


def bead_blm18():
    """Murata's BLM18 ferrite bead (0603) as the maker draws its lands for reflow (specification
    JENF243A-0003): 0.7 mm between the lands, 2.0 mm over both, 0.7 mm wide. KiCad's 0603 inductor has the
    same gap with lands 0.23 mm longer and 0.25 mm wider; the maker ties cracking in temperature cycling to
    the size of the land and the amount of solder. Body 1.6 x 0.8 mm."""
    return _chip(
        "L_0603_Murata_BLM18",
        "Ferrite bead, 0603, Murata BLM18; the reflow land pattern of the maker's specification: lands "
        "0.65 x 0.7 mm, 0.7 mm between them",
        "ferrite bead BLM18 0603", 1.6, 0.8, 0.65, 0.7, 0.675,
        "Inductor_SMD.3dshapes/L_0603_1608Metric")


def header_ftsh_105_dv_k():
    """Samtec's FTSH-105-01-x-DV-K, a 2 x 5 header at 1.27 mm pitch with a keying shroud, as the maker draws
    its lands (the footprint drawing of the FTSH series, surface mount): ten lands 0.74 mm wide and 2.79 mm
    long, 6.86 mm over the outer ends of the two rows. KiCad's pin header of this pitch has lands 0.39 mm
    shorter. Odd pins on the left, 1 at the top, as KiCad's header has them, so its 3D model fits; the slot
    of the shroud is in the wall beside the odd row, at pin 5. The courtyard leaves room for the plug of a
    ribbon cable."""
    name = "PinHeader_2x05_P1.27mm_Samtec_FTSH-105-01-DV-K"
    centre, length, w = (6.86 - 2.79) / 2, 2.79, 0.74
    pads = []
    for i in range(5):
        y = -2.54 + 1.27 * i
        pads.append(_pad(1 + 2 * i, -centre, y, length, w))
        pads.append(_pad(2 + 2 * i, centre, y, length, w))
    bx, by, cx, cy = 3.43 / 2, 6.35 / 2, 4.0, 4.75
    out = [f'(footprint "{name}"', "\t(version 20241229)", '\t(generator "hubcraft")', '\t(layer "F.Cu")',
           '\t(descr "Pin header, 2 x 5, pitch 1.27 mm, surface mount, keying shroud, Samtec FTSH-105-01-x-DV-K; '
           'the land pattern of the maker\'s drawing: lands 0.74 x 2.79 mm, 6.86 mm over the two rows")',
           '\t(tags "pin header 1.27mm SWD Cortex debug FTSH")',
           _text("Reference", "REF**", -cy - 1.0, "F.SilkS"), _text("Value", name, cy + 1.0, "F.Fab"),
           "\t(attr smd)"]
    out += _rect(bx, by, "F.Fab", 0.1)
    c = [(-cx, -cy), (cx, -cy), (cx, cy), (-cx, cy)]
    out += [_line(*c[i], *c[(i + 1) % 4], "F.CrtYd", 0.05) for i in range(4)]
    sy = by + 0.11
    out += [_line(-bx, -sy, bx, -sy, "F.SilkS", 0.12), _line(-bx, sy, bx, sy, "F.SilkS", 0.12)]
    out.append(_line(-centre - length / 2, -2.54 - 0.6, -bx, -2.54 - 0.6, "F.SilkS", 0.12))     # pin 1
    return (out + pads + ["\t(embedded_fonts no)"]
            + _model("Connector_PinHeader_1.27mm.3dshapes/PinHeader_2x05_P1.27mm_Vertical_SMD") + [")"])


FOOTPRINTS = [qfn64_usb2517(), vqfn_hr10_rpa0010a(), sc70_6_dck(), sot23_3_dbz(), sot23_5_dbv(), tssop16_pw(),
              qfn36_usb2514b(), usb_c_hro_31_m_12(),
              shunt_wsl1206(), shunt_wsl2512(), bead_blm18(), header_ftsh_105_dv_k()]


def main():
    out = ["(kicad_symbol_lib", "\t(version 20241209)", '\t(generator "hubcraft")']
    for s in SYMBOLS:
        text, count = symbol(s)
        out.append(text)
        print(f'{s["name"]}: {count} pins')
    out.append(")")
    (HW / "hubcraft.kicad_sym").write_text("\n".join(out) + "\n", encoding="utf-8")
    pretty = HW / "hubcraft.pretty"
    pretty.mkdir(exist_ok=True)
    for fp in FOOTPRINTS:
        name = fp[0].split('"')[1]
        (pretty / f"{name}.kicad_mod").write_text("\n".join(fp) + "\n", encoding="utf-8")
        print(f"{name}: {sum(1 for line in fp if line.startswith(chr(9) + '(pad'))} pads")


if __name__ == "__main__":
    main()
