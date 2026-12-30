# HubCraft

An open USB hub for the test bench: seven ports, each with a real power switch and its own current meter, and a
controller inside the hub that a test script or an AI assistant can talk to.

[HubCraft](https://hardcraft.ai/hubcraft/) is part of [Hardcraft](https://hardcraft.ai): open bench tools for embedded developers, designed with AI.

> **Status:** plan, a first schematic and a first board layout (December 2026). No board has been ordered or made, and
> there is no firmware yet. Nothing in this repository has been built or measured. The table below says exactly what
> exists.

## Why

Testing a board that hangs on USB needs three things that hubs from the shop do not give together:

- **cut the power of one port on command**, for a set time, without the other ports noticing: a hundred cold starts in
  a night, or a stuck board brought back without hands
- **see the current of every start**: loading a radio's firmware, joining a network and advertising all show in the
  supply current, and a start that looks different is a finding
- **name the device, not the port**: the script says which board by its USB serial number, and the hub's software finds
  the port

## The plan in short

```
USB-C upstream ──► 7-port hub controller ──► ports 1–6
                        │ port 7
                        └──► 4-port hub controller ──► port 7, the controller, two spare
Each port:   power switch with current limit and fault flag ─► shunt and current-sense amplifier ─► USB-A
Controller:  microcontroller with full-speed USB; measures the ports with its converter, switches them, configures the hub chips
Supply:      a USB-C charger (power delivery, 15 V) ─► buck 5 V / 5 A; the upstream cable's 5 V as a fallback
```

- **A normal hub first.** The hub chips switch port power the way the USB hub class defines it, so tools that already
  switch hub ports work with it. The controller switches the same switches, and if the controller stops the hub goes
  on being a hub.
- **Measurement in every port.** Current, voltage, charge and energy per port; a current profile at about 1 kHz on
  request; statistics per port; overcurrent events counted and reported.
- **The supply watches itself.** Input voltage, total current, ripple, and how far the rail dips at each load step, so
  a tired power supply shows before it spoils a measurement.
- **One line protocol** on the controller's USB serial port, the same as every Hardcraft adapter
  ([craftcore](https://github.com/hardcraft-ai/craftcore)), and a library for
  [TestCraft](https://github.com/hardcraft-ai/testcraft) so a test suite can cut power and record the start-up profile
  as a measurement.
- **Firmware in Rust** (`no_std`, Embassy).

The whole plan, with the parts considered and the choices still open: [docs/plan.md](docs/plan.md).

## What exists

| Part | State |
|---|---|
| Plan ([docs/plan.md](docs/plan.md)) | Written. Revision A is decided in outline: one board, seven ports, supply from a USB-C charger, a debug header and a 0.04 Ω shunt in every port. |
| Part choices | Proposed from the makers' datasheets. No part has been bought or measured. |
| Schematic (`hw/`) | The schematic of revision A is drawn (369 parts on eleven sheets with the 15 mounting holes, ten of them unfitted places to measure and three unfitted places for EMC tuning; KiCad's electrical check finds no errors). A second person went through the design in December 2026 and had no further remarks. The project's own KiCad symbols and footprints for the two parts KiCad's libraries lack (the 7-port hub controller and the buck converter) are drawn by `tools/library.py` from the makers' pin tables and land patterns. They load in KiCad and their pins were compared with the pin tables; no board has been made with them. |
| Board layout (`hw/hubcraft.kicad_pcb`) | A first layout of revision A: 158 x 92 mm, six layers, every connection routed. KiCad's design rule check finds nothing unconnected and the board agrees with the schematic; what it does report is listed in [hw/README.md](hw/README.md). An AI reviewer that took no part in the design went through the layout on 23 December 2026; the six faults it named were corrected by hand the same day, and what was left as it is stands in the same file. A second person has since gone through the board: their wish for more mounting holes was carried out, and they had no further remarks. No board has been ordered; a trial run of the manufacturing files went through, and they are not in the repository. How it was laid out: [tools/board/README.md](tools/board/README.md). |
| Datasheet ([PDF](docs/datasheet/HubCraft-rev-A-datasheet.pdf)) | Issue 0.4, preliminary: design values only, each marked with where it comes from (worked out from the schematic, a maker's datasheet, the board file, or planned firmware). Written in `docs/datasheet/hubcraft-rev-a.html`; `tools/datasheet/outline.py` draws its board drawing from the board file and `tools/datasheet/pdf.sh` prints it. |
| Firmware | Not started. |
| Host library and TestCraft keywords | Not started. |
| AI skill ([skill/hubcraft/SKILL.md](skill/hubcraft/SKILL.md)) | A first page: what is here, what is not, and the rules. |

## Principles

- **Original work only.** No vendor code, no copied documents, facts in our own words:
  [CONTRIBUTING.md](CONTRIBUTING.md).
- **Say what was tested.** Every claim in this repository is either tested, and says on what, or marked as not tested.
- **A port that is off is off.** Switching a port cuts its supply with a switch in the supply line. A port is never
  reported as off because the hub was asked to switch it; it is reported as off when the measured voltage says so.

## Licences

Code: Apache-2.0 ([LICENSE](LICENSE)). Documentation and drawings: CC BY 4.0 ([docs/LICENSE](docs/LICENSE)). Hardware
design files: CERN-OHL-S-2.0 ([hw/LICENSE](hw/LICENSE)).
