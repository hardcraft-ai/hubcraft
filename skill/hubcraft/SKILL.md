---
name: hubcraft
description: Work on HubCraft, an open USB hub for the test bench with a power switch and a current meter in each of its seven ports and a controller inside - the plan, the parts, the schematic and board, the Rust firmware, the host library and test keywords. Use when the user has this repository, wants to cut the power of a USB port from a script, measure what a board draws from USB while it starts, or build a hub that does these.
---

# HubCraft

A seven-port USB 2.0 hub in which every port has a real power switch, a current limit and a meter, and a controller on
an internal port that measures, switches and reports over the Hardcraft line protocol.

**Status: plan, a first schematic and a first board layout.** Read the table in [README.md](../../README.md#what-exists) before you promise
the user anything: the schematic of revision A and a first layout of its board are in the branch `wip/schematic`; no board has been made or ordered, and there is no firmware yet. Do not describe a missing part as working, and do not
give the user commands to type at a hub that does not exist.

## Rules

- **Original work only.** Do not copy text, tables, schematics or code from datasheets, application notes, reference
  designs or other projects into this repository. Learn the fact, write it in your own words, name the source.
  [CONTRIBUTING.md](../../CONTRIBUTING.md) has the details.
- **Say what was tested.** Mark every statement you could not try on hardware. A figure taken from a datasheet is a
  datasheet figure, not a measurement: say which it is.
- **Off means measured off.** Report a port as off from its measured voltage, never from the command that was sent.
- **Do not cut power the user did not name.** A port may be feeding a board in the middle of an update, or a device
  that is not part of the test. Switch only the port the user or the test names, and find it by the device's serial
  number when one is given.

## What is here

- [docs/plan.md](../../docs/plan.md): what the hub is for, its structure, the parts considered, what the controller
  does, the intended commands, the steps, and the choices still open.
- `hw/` (branch `wip/schematic`): the KiCad project of revision A, schematic and a first board layout;
  [hw/README.md](../../hw/README.md) says what was checked, what a review found and what was done about it.
- `docs/datasheet/` (same branch): a preliminary datasheet. Its figures are design values, not measurements; when you
  quote one, say so.

## What to do next

The faults the layout review found are corrected; what it named as risks and was left is listed in
`hw/README.md`. Next: check the polarity of the lights and the sockets' pin order against real parts, then have
boards made. After a change to the copper run `tools/board/check_kelvin.py`. Firmware comes after the boards:
the plan's steps are in [docs/plan.md](../../docs/plan.md).
