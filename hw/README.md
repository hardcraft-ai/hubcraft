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

`sym-lib-table` and `fp-lib-table` make the library known to the KiCad project in this directory under the name `hubcraft`.

## The board

![The board of revision A, front copper and parts](../docs/img/board-rev-a.png)

`hubcraft.kicad_pcb` is a first layout of revision A: 158 x 88 mm, six copper layers (the fab's 1.6 mm build-up
JLC06161H-7628: front, ground plane, two signal layers, 5 V plane, back), 321 parts, all on the front. How it is
arranged and which parts of it were decided by hand is in [../tools/board/README.md](../tools/board/README.md); the
decisions and open points tied to parts and nets are in `pcbcraft-notes.md`.

What was checked, on the layout as committed (22 December 2026):

- PCBCraft's check: 242 nets, no connection open, no clearance, edge, courtyard, keep-out or hole fault.
- KiCad 10.0.8's design rule check: nothing unconnected, the board agrees with the schematic. It reports
  - 8 hole clearance errors inside the footprint of the two USB-C sockets (a ground pad 0.203 mm from a locating
    hole, where the board's rules ask 0.25 mm). The footprint is KiCad's for this socket and was left as it is.
  - warnings: 10 places where an analog line runs nearer than the 1 mm wished to a USB pair or the switching node,
    3 track pieces of 0.1 mm that start part-way along another track of their own net, the names of two mounting
    holes over the board edge, one silkscreen overlap.

The two tracks of a port's USB pair differ in length by 2.3 mm (1.4 mm between the hub chips): the inner track of
each corner is shorter and the corners do not cancel. The net class allows 2.5 mm, which is 15 ps on this build-up
against a bit of 2.08 ns; its first figure, 0.5 mm, was a default. Whether the difference shows in the signal has
not been measured.

What is not done and not known:

- Nobody else has reviewed the layout. No fabrication files have been made and no board has been ordered.
- The layout of the 5 V converter follows the general rules for such converters (short switching loop, input
  capacitors at the chip, output capacitors after the coil); it has not been compared line by line with the
  maker's layout example, and nothing has been simulated or measured.
- The two bypass capacitors of the seven-port hub chip's analog supply stand 5.8 and 7.8 mm from their pins.
- 3D models, heights and an enclosure have not been looked at.

Status: schematic and a first layout of revision A, in the branch `wip/schematic`. The library loads in KiCad; no
board has been made with it.
