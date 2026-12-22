#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw HubCraft's own KiCad symbols and footprints from tables.

    python3 tools/library.py        writes hw/hubcraft.kicad_sym and hw/hubcraft.pretty/*.kicad_mod

Only the parts KiCad's own libraries do not have are here. A symbol is a table of pins: where each stands on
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


def _footprint(name, descr, tags, half_body, half_court, body, k=0.5):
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
    return out + body + ["\t(embedded_fonts no)", ")"]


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


FOOTPRINTS = [qfn64_usb2517(), vqfn_hr10_rpa0010a()]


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
