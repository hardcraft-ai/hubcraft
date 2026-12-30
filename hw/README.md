# Hardware

KiCad project for the HubCraft hub: seven USB ports with a power switch and a current meter each, and a controller
inside the hub. The plan is in [../docs/plan.md](../docs/plan.md).

Every release will include fabrication files ready for upload to a PCB assembly service (Gerbers, drill files, BOM and
component placement), generated from the KiCad project.

Licensed under CERN-OHL-S-2.0 (see `LICENSE` in this directory).

## Own library

`hubcraft.kicad_sym` and `hubcraft.pretty/` hold only what KiCad's own libraries do not have. They are written by
`python3 tools/library.py` from tables in that file; change the table, run it, commit both.

- `USB2517` and its footprint: the land pattern the maker draws (lands 0.28 x 0.69 mm, centre land with 0.3 mm vias).
- `TPS56637` and its footprint: ten terminals of unequal shape, three of them bars across the package, no thermal pad.
- Footprints drawn to the makers' own land patterns, where KiCad's generic footprint of the package differs from
  them: SC70-6, SOT-23, SOT-23-5 and TSSOP-16 as TI draws them, the 36-pin QFN of USB2514B, Vishay's WSL1206 and WSL2512 current sense resistors, Murata's BLM18 ferrite bead and Samtec's
  FTSH-105 debug header. Each says in its description which drawing it follows. Their origins are those of KiCad's
  own footprints, so that KiCad's 3D models can be used with them; that has not been looked at in the 3D view yet.
- Where KiCad's footprint was kept although the maker's pattern is not identical: the protection diode (inside the
  maker's limits), the small transistors, the lights, the push button (KiCad's footprint is the maker's earlier
  drawing and covers the present one) and the electrolytic capacitors (their maker gives no pattern).
- `Logic_2x04_P2.54mm_Vertical` is the one footprint `tools/library.py` does not write: KiCad's 2x4 pin header with
  texts that print each pin's net and logic analyser channel beside it, taken from the board's own data. It was
  made once with PCBCraft's logic header tool.

`sym-lib-table` and `fp-lib-table` make the library known to the KiCad project in this directory under the name `hubcraft`.

## The board

![The board of revision A, front copper and parts](../docs/img/board-rev-a.png)

`hubcraft.kicad_pcb` is a first layout of revision A: 158 x 94 mm, six copper layers (the fab's 1.6 mm build-up
JLC06161H-7628: front, ground plane, two signal layers, 5 V plane, back), 369 parts with the 15 mounting holes, all on the front. How it is
arranged and which parts of it were decided by hand is in [../tools/board/README.md](../tools/board/README.md); the
decisions and open points tied to parts and nets are in `pcbcraft-notes.md`.

**30 December 2026:** the nine upright USB sockets were changed again, to two whose makers' drawings number the contacts and
give the land pattern: USB-A Molex 105057-0001 (LCSC C586225, 1.5 A a contact) and USB-C G-Switch GT-USB-7051A (C2843970,
5 A, 24 V), with KiCad's own footprints. Both are 10.5 mm high. The board became 2 mm deeper (158 x 94 mm). The EMC
conditions were gone through again on this board and the datasheet (issue 0.5) is of it; the review and the price are of the
board before. What follows from here to the checks is its history.
Vias have to be ordered epoxy filled and capped: three of them touch the ends of USB-C contact pads.

**28 December 2026:** the nine USB sockets were exchanged for upright ones, all 13.7 mm high: USB-A Shou Han
AF 180 ZJB13.7 (LCSC C456015), USB-C HRO TYPE-C-31-D-15F (C22464486; Hong Cheng HC-TYPE-C-16P-LT01C, C48887160, is drawn
with the same lands). Eleven M3 mounting holes were added to the four at the corners: one in front of each USB-A
socket and one on each side of the USB-C sockets, as the upright sockets take a plug's force straight onto the board. The
price below and the reviews of 23 December are of the board before that. No 3D model is named in the two footprints: the makers' models are not ours to publish.

The same day the USB pairs were moved apart: from 0.51 mm to at least 1.34 mm between neighbouring pairs, edge to edge,
which is five track widths, the "5W rule" of TI's layout guides for high-speed interfaces
([SPRAAR7](https://www.ti.com/lit/an/spraar7j/spraar7j.pdf), [SLLA414](https://www.ti.com/lit/an/slla414/slla414.pdf)).
The board became 4 mm deeper for it. At the hub chips' pins, 0.5 mm apart, the pairs start 0.23 to 0.73 mm from each
other and reach the full distance within 12 mm of the chip.

On 29 December 2026 the board was gone through for the design conditions that make it likely to pass EMC tests. Nothing was
simulated or measured. Mended on the board: two slow lines that ran beside or between USB pairs, the crystal nets of the
seven-port hub (now on the front without vias), the controller's USB laid as a pair, two bypass capacitors brought nearer,
ground poured on both outer layers with vias along the edge.

The same day 27 parts were added to the schematic and the board for what the review had found missing (numbers from 200 up,
so that no older part changed its name):

- An input filter for the 5 V converter: ferrite bead FB3 behind the power socket and 47 µF (C201) at the converter. The net
  behind the bead is `/supply/VIN`; the input voltage divider and test loop TP1 are on it.
- Protection diodes on the lines that had none: CC1, CC2, D+ and D- of the power socket (D201, D202, D206), CC1 and CC2 of the
  upstream socket (D203), the console (D204), SWD (D205), the seven UART headers (D211 to D217).
- Capacitors at the reset pins of the controller and the two hub chips (C205 to C207), and 100 nF from 5 V to ground by each
  of the three (C203, C204, C208).
- Places for tuning: a snubber at the switch node (R202, C202, not fitted), a resistor in series with the bootstrap capacitor
  (R201, 0 Ω), a common-mode choke on the upstream pair (FL1, not fitted) over two 0 Ω links (R203, R204): take the links off
  before the choke goes on.
- The 15 mounting holes are plated and joined to ground, with 6.4 mm lands on both sides. With metal standoffs and screws
  they join the board's ground to a metal box; the shells of the sockets do not touch the lid.

Open: the values of the snubber and of R201, and whether the choke is wanted, are for measurements on a made board; what
standard and what cable lengths the board is held to is an assumption (`pcbcraft-notes.md`).

What was checked on the layout after these changes:

- PCBCraft's check: 247 nets, no connection open, no clearance, edge or hole fault. It names FL1 three times, for standing
  over R203 and R204, which is meant. One break of a rule of our
  own: 4.6 mm of the upstream D- runs on the back, where the class keeps the USB pairs to the front (two contact rows
  with D+ and D- crosswise cannot be joined on one layer). It also names the three vias at USB-C pads.
- KiCad 10.0.8's design rule check: nothing unconnected, the board agrees with the schematic, the same one break of the
  layer rule. Warnings: 10 places where an analog line runs nearer than the 1 mm wished to a USB pair or the switching
  node, 6 track pieces of 0.1 mm, 46 places where silkscreen meets silkscreen or bare copper. Seven parts have no name
  printed, for want of room: C16, C48, D202, D204, R108, R114, R121. The 8 hole errors of the earlier USB-C footprint are gone.
- `tools/board/check_kelvin.py`: at all eight shunts each land is fed by a track of 0.6 mm or wider, and nothing
  but the 0.2 mm sense line ends on the amplifier's input pads or along the sense line. (On the layout before the
  corrections it reported 19 faults at five shunts.)
- `tools/board/check_pair_spacing.py`: no two high-speed pairs nearer than 1.34 mm except at the hub chips, 2.5 to 6.5 mm
  of each pair.
- Before the pairs were moved apart, a trial run of the manufacturing files went through: 59 lines in the bill of materials, 306 parts in the
  placement list. The files are not in the repository.

### Places to measure

Ten of the parts are places for a probe and are not fitted by the assembly house; whoever measures a board solders
in the ones they need.

| Part | What it is | On |
|---|---|---|
| J21 | 2x4 pin header, 2.54 mm, for a logic analyser's port D0-D3 | the two hub chips' configuration buses: `HUB7_SCL`, `HUB7_SDA`, `HUB4_SCL`, `HUB4_SDA` |
| J22 | the same, port D4-D7 | `PD_SCL`, `PD_SDA` (the bus to the power delivery controller), `BUCK_PG` (the converter's power good), `HUB7_RESET_N` |
| TP1 | loop, white (Keystone 5002) | the input from the power socket, 15 V when the charger agrees to it |
| TP2 | loop, white | 5 V at the converter's output, before the rail shunt |
| TP3 | loop, orange (5003) | 5 V after the shunt |
| TP4 | loop, yellow (5004) | 3.3 V |
| TP5 to TP8 | loops, black (5001) | ground, one near each corner |

On the headers the odd pins carry the signals and each has ground beside it on the even pin; pin 1 (the square
pad) is the top channel of its port. The silkscreen prints the net and the channel at every pin. `saleae.json`
holds the same as data (header, channel, net, which pairs decode as I2C, 3.3 V levels), written from the board.
The pinout is the one Saleae publishes for a header on one's own board; it has not been tried with an analyser,
since no board has been made. Saleae and Logic are trademarks of Saleae, Inc.; HubCraft is not connected with them.

The two tracks of a port's USB pair differ in length by 2.3 mm (1.4 mm between the hub chips): the inner track of
each corner is shorter and the corners do not cancel. The net class allows 2.5 mm, which is 15 ps on this build-up
against a bit of 2.08 ns; its first figure, 0.5 mm, was a default. Whether the difference shows in the signal has
not been measured.

What is not done and not known:

- No board has been ordered. A second person went through the board in December 2026: their wish for more mounting
  holes was carried out, and they had no further remarks (told to the project, no written answers). Before that an AI reviewer that took no part in the design
  read the board file on 23 December 2026 (commit 43ed2e8) and named six faults. The first two were checked again
  from the board file before anything was changed; the others were taken on the reviewer's word and a look at the
  copper. What was done about each, by hand on the routed board:
  - Ports 1, 2, 3 and 6: the supply track ended on the amplifier's input pad, so the port current ran through
    about 2 mm of the 0.2 mm sense line to reach the shunt, and those meters would have read roughly a tenth high.
    The supply tracks now end in the shunts' lands, on both sides of the shunt; `check_kelvin.py` finds no such
    place left.
  - The fallback supply from the upstream socket joined the rail shunt's sense line. It now joins the 2.5 mm track
    before the shunt through a via of its own, and its inner-layer track is 0.65 to 1.0 mm wide where it was 0.6 mm.
  - The 5 V converter: the neck between its ground strip and the input capacitors is 1.0 mm where it was 0.4 mm,
    and the capacitors' ground has six vias where it had three. Not changed: the two 10 µF input capacitors stand
    3 and 6 mm from the chip (the 100 nF one is beside it), and the chip has no copper pour on the front to cool
    into. How warm it runs at 5 A is to be measured on the first board.
  - The controller: the 100 nF capacitor of the reference stands at the reference pin now, with its ground at the
    pin next but one; the 1 µF one stays at the reference chip. The capacitor of the analog supply is joined to the
    supply pins on the front.
  - The 3.3 V converter: its input capacitor is joined to the input pin and the ground pin on the front.
  - The 15 V track under the shell of the upstream socket is gone from the front; it passes the socket on an inner
    layer at its full 1.2 mm.
- What the reviewer named as risks and was left as it is: 3.3 V reaches the hub chips through about 0.3 Ω of track
  (about 3.14 V at the chips by the reviewer's sum; they work from 3.0 V); the planes come within 0.3 mm of the
  mounting holes' walls; the bias resistors of the hub chips and the controller's reset capacitor stand far from
  their pins; each port switch feeds its port through one 0.3 mm via; each port has 100 µF behind its own
  switch, less than the 120 µF the USB specification asks a hub to have on its downstream supply; the board has no fiducial marks.
- When the charger is plugged in or pulled out while the upstream cable feeds the hub, the 5 V rail changes its
  source and the hub is expected to restart. A charger that offers 5 V only leaves the converter below its
  start-up voltage while the fallback is switched off: the hub then has no supply. Neither has been tried.
- The review did not cover the silkscreen, the polarity of the lights, the 3D fit, the paste layer, the footprints
  against the makers' drawings, or the pin order of the USB-A sockets.
- A price was asked from JLCPCB's order form on 23 December 2026, to see what the choices cost; nothing was
  ordered. Two things it showed: the build-up the USB pairs are sized for (JLC06161H-7628) has to be named on the
  form, carries a surcharge there and rules out the cheaper of the two assembly services; and of the 59 kinds of
  parts 30 are outside the fab's basic library, each with a fee of its own for the batch. For five boards the
  fees that do not grow with the number of boards came to about as much as the parts.
- The layout of the 5 V converter follows the general rules for such converters (short switching loop, input
  capacitors at the chip, output capacitors after the coil); it has not been compared line by line with the
  maker's layout example, and nothing has been simulated or measured.
- The two bypass capacitors of the seven-port hub chip's analog supply stand 5.8 and 7.8 mm from their pins.
- 3D models, heights and an enclosure have not been looked at.

Status: schematic and a first layout of revision A. The library loads in KiCad; no
board has been made with it.
