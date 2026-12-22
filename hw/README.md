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
  them: SC70-6, SOT-23, SOT-23-5 and TSSOP-16 as TI draws them, the 36-pin QFN of USB2514B, HRO's USB-C receptacle
  TYPE-C-31-M-12, Vishay's WSL1206 and WSL2512 current sense resistors, Murata's BLM18 ferrite bead and Samtec's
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

`hubcraft.kicad_pcb` is a first layout of revision A: 158 x 88 mm, six copper layers (the fab's 1.6 mm build-up
JLC06161H-7628: front, ground plane, two signal layers, 5 V plane, back), 331 parts, all on the front. How it is
arranged and which parts of it were decided by hand is in [../tools/board/README.md](../tools/board/README.md); the
decisions and open points tied to parts and nets are in `pcbcraft-notes.md`.

What was checked, on the layout as committed (22 December 2026):

- PCBCraft's check: 242 nets, no connection open, no clearance, edge, courtyard, keep-out or hole fault.
- KiCad 10.0.8's design rule check: nothing unconnected, the board agrees with the schematic. It reports
  - 8 hole clearance errors inside the footprint of the two USB-C sockets (a ground pad 0.203 mm from a locating
    hole, where the board's rules ask 0.25 mm). The footprint is KiCad's for this socket and was left as it is.
  - warnings: 10 places where an analog line runs nearer than the 1 mm wished to a USB pair or the switching node,
    3 track pieces of 0.1 mm that start part-way along another track of their own net, one silkscreen overlap.
- A trial run of the manufacturing files went through: 59 lines in the bill of materials, 306 parts in the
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

- No board has been ordered, and no person has reviewed the layout. An AI reviewer that took no part in the design
  read the board file on 23 December 2026 (commit 43ed2e8). The two findings marked "confirmed" were checked again
  from the board file; the others are the reviewer's and are still to be looked at. To be corrected before a board
  is ordered:
  - confirmed: on ports 1, 2, 3 and 6 the supply track ends on the amplifier's input pad, so the port current runs
    through about 2 mm of the 0.2 mm sense line to reach the shunt. That copper is in series with the shunt inside
    the measuring points: those four meters would read roughly a tenth high and drift with temperature as copper
    does. Ports 4, 5 and 7 are joined at the shunt's lands as intended.
  - confirmed: the fallback supply from the upstream socket joins the rail shunt's sense line and not its land, so
    the rail meter would read far too high on upstream power.
  - the 5 V converter's ground pin reaches the ground layer through a thin neck with no vias close by, and the
    chip has little copper to cool into.
  - the controller's reference and analog supply pins have their capacitors far away by copper (16 mm for the
    reference).
  - the input capacitor of the 3.3 V converter is on the far side of the chip from its input pin.
  - a 15 V track runs on the front under the metal shell of the upstream socket.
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

Status: schematic and a first layout of revision A, in the branch `wip/schematic`. The library loads in KiCad; no
board has been made with it.
