# Schematic generators

The rev A schematic is drawn by scripts, one command of `pcbcraft schematic` at a time, so that a
block can be drawn again from nothing and the seven port sheets stay copies of one drawing.

| script | writes |
| --- | --- |
| `build_port.py` | `hw/blocks/port/port.kicad_sch`: one downstream port |
| `build_hub.py` | `hw/blocks/hub/hub.kicad_sch`: upstream socket and the two hub chips |
| `build_mcu.py` | `hw/blocks/mcu/mcu.kicad_sch`: the controller |
| `build_supply.py` | `hw/blocks/supply/supply.kicad_sch`: power input, 5 V and 3.3 V |
| `build_top.py` | `hw/hubcraft.kicad_sch` and the sheets beside it, from the blocks |

`hw/blocks/` holds the drawings to change. `hw/*.kicad_sch` are made from them by `build_top.py`
(the port block seven times, each with its own net names) and are written over on every run: a
change made there by hand is lost.

    python3 tools/schematic/build_port.py     # after changing the port
    python3 tools/schematic/build_top.py      # then the whole schematic again

They need `pcbcraft` and KiCad on the machine. Each run ends with `pcbcraft schematic check`.
