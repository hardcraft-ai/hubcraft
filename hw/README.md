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

Status: the schematic of revision A is being drawn in the branch `wip/schematic`. The library loads in KiCad; no
board has been made with it.
