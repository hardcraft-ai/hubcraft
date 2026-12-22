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

`sym-lib-table` and `fp-lib-table` make both known to the KiCad project in this directory under the name `hubcraft`.

Status: the schematic of revision A is being drawn in the branch `wip/schematic`. The library loads in KiCad; no
board has been made with it.
