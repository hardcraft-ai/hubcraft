# Board tools

The board of revision A is laid out with PCBCraft (Hardcraft's board layout tool) from the schematic in
`hw/`. What a person decided is in the files here, so that the board can be made again from the schematic:

| File | What it holds |
|---|---|
| `place_anchors.py` | The outline (158 x 92 mm), where the 27 parts of a port stand (one pattern, seven times at 20 mm pitch), where the chips, sockets and holes of the rear half stand, where the two logic analyser headers and eight test loops stand, and the strips kept free of parts for the USB pairs. Run with KiCad's Python. |
| `groups.sh` | Which parts of the rear half are placed together (a converter with its inductor and capacitors, a hub chip with its crystal and bypass capacitors …), written into the schematic as fields. |
| `classes.json` | The net classes: track widths by current, the USB pairs at 90 Ω, what the analog lines keep away from. Each class says why. |
| `usb_pairs.py` | The centre line of every USB pair from a hub chip to its socket; the two tracks are drawn either side of it and locked. Run with KiCad's Python. |
| `sense_lines.py` | The two sense lines from each current amplifier into the gap of its shunt, to the middle of each land's inner edge, locked. Run with KiCad's Python. |
| `hide_names.py` | Hides the names of the mounting holes on the silkscreen. Run with KiCad's Python, after the names are placed. |
| `check_kelvin.py` | A check, not a step: at every shunt, that each land is fed by a wide track and that nothing but the thin sense line ends on the amplifier's input pads or along the sense line. Exit code 1 if it finds such a place. Run with KiCad's Python: `check_kelvin.py hw/hubcraft.kicad_pcb`. |
| `crystal_copper.py` | The seven-port hub's crystal with its parts and its two nets, on the front without a via, and the two analog supply capacitors between the upper USB pairs. Locked. Run with KiCad's Python, after the placer. |
| `mcu_usb_copper.py` | The controller's own USB lines as a pair, with the crossing its pins ask for made at the vias. Locked. Run with KiCad's Python, before the router. |
| `emc_parts.py` | The parts that came after the EMC review: the input filter, the protection diodes, the reset and 5 V capacitors, the snubber and bootstrap resistor, the 0 Ω links and the choke over them, each with its own copper. Locked. Run with KiCad's Python, after `socket_copper.py`. |
| `ground_pour.py` | Ground on the two outer layers, joined to the mounting holes and kept clear of the USB pairs, and the ground vias along the edge and over the board. Run with KiCad's Python, on the routed board; fill the zones after it. |
| `check_pair_spacing.py` | A check, not a step: that the high-speed USB pairs keep five track widths (1.34 mm) from each other everywhere but at the hub chips' pins, and how long they are nearer there. Exit code 1 if not. Run with KiCad's Python. |
| `supply_copper.py` | The copper of the 5 V converter that is not left to the router: the 2.5 mm track from the coil over the output capacitors to the rail shunt, the input loop over the input capacitors, vias to the planes where the current is high, the three small nets at the converter chip (its pads are too fine for the router's grid), and a loop that joins two supply pins of the controller. Locked. Run with KiCad's Python, after `sense_lines.py`. |
| `socket_copper.py` | The copper at the two upright USB-C sockets: supply across the two contact rows, the upstream pair to its protection array, and the 15 V past the sockets. Locked. Run with KiCad's Python, after `supply_copper.py`. |

The order: board from the schematic (six layers, the fab's 1.6 mm build-up with 0.21 mm between the outer layers
and the planes next to them), `place_anchors.py`, the planes (ground on the first inner layer and 5 V on the last:
after the outline is there, so that they cover the whole board), `groups.sh`, the classes, the placer for the parts
that are not anchored, `usb_pairs.py`, `sense_lines.py`, `supply_copper.py`, `socket_copper.py`,
`emc_parts.py`, `crystal_copper.py`, `mcu_usb_copper.py`, then the router for the rest, and last
`ground_pour.py` with the zones filled after it.

The board in `hw/` was made in that order, with these steps by hand after the router: one net at the four-port hub
chip (a filter pin shut in between two 3.3 V tracks) was freed by laying 3.3 V again with it; the 15 V feed to the
converter, which the router took along the back, got a second via where it comes up at the converter; the planes
were filled; the parts' names were placed on the silkscreen and the board's name printed on it. The headers and
loops for measuring came into the schematic after the first routing: they were brought to the routed board, put
where their holes meet no copper on any layer (which left the two ends of the board for the headers), and the
eleven nets they opened were routed again; the board's name and code then got new places, as a header stands
where they were. After an independent review the following was changed by hand as well, and is in no script here: the supply
tracks of ports 1, 2, 3 and 6, which the router had ended on the amplifiers' input pads, were laid into the
shunts' lands; the fallback feed was taken off the rail shunt's sense line; the converter's ground neck was
widened and three vias added; one reference capacitor was moved to the controller's reference pin; the input
capacitor of the 3.3 V converter was joined to its pins on the front; the 15 V track under the upstream socket
went to an inner layer. On this board the router ended supply tracks on locked sense lines, which are copper of the same
net to it: run `check_kelvin.py` after every routing.

Run again from the schematic, the
scripts give the same anchored parts and locked copper; the router's part may come out differently and may need such
a correction elsewhere.

Four layers were tried first, with both inner layers as planes. The router then left 14 to 15 of 803 connections
open in several attempts, in knots round the controller and the seven-port hub chip, and used 911 vias. On six
layers the same placement routes in full with about 650 (the ground vias of `ground_pour.py` come on top: about 400).

## How the board is arranged

- Seven USB-A sockets stand upright along the front, 20 mm apart, 7.5 mm from the board's edge to the body. Behind each socket its
  column: protection array, discharge, shunt and amplifier, 100 µF, power switch, debug header; the two lights beside
  the socket.
- All nine USB sockets open upwards at the same height, 13.7 mm above the board, for one lid with nine openings. Until
  28 December 2026 they lay on the board with their mouths at its edges. The USB-A sockets were exchanged on the routed
  board: their contact holes are the same, and no track at the ports moved.
- Along the rear edge the charger socket (left, with the converters), the console header, the upstream socket.
- The 5 V converter is placed by hand: the input capacitors above the chip across its input and ground strips, the
  smallest nearest; the coil below it under the switching strip; the three output capacitors in a row after the
  coil, in line with the rail shunt. The current runs in one straight track from the coil to the shunt, and the
  shunt's amplifier stands above the gap between its lands.
- The seven-port hub chip stands so that ports 1 to 5 leave its left side in the order of the sockets and run to them
  side by side without crossing; the upstream pair goes straight back to its socket, the pair to the four-port hub
  and port 6 leave to the right. The four-port hub feeds socket 7 and the controller.
- The USB pairs are on the front over the ground plane and do not change layer (but for 1.5 mm of D+ at the upstream
  socket, whose contact B6 cannot be reached on the front). From the rear edge to the sockets
  they form a wall on the front: what crosses it (the controller's lines to the ports) does so on the back.
- Neighbouring pairs stand 2.05 mm apart, centre to centre, so that 1.34 mm (five track widths) is free between them. At
  the seven-port chip they leave the pins at 0.5 mm pitch and turn off one after the other at 45 degrees. On the routed
  board this was made room for by moving everything in front of the pairs 4 mm forward, with the tracks across that line
  stretched, and five small parts beside the upper pairs 0.5 to 1 mm back; the fifteen nets that opened were routed again.
- The pair between the two hub chips would have to cross itself to reach its pins: it is swapped at port 7 of the
  seven-port chip instead, which the controller tells the chip when it configures it.

Status: see `hw/README.md`. The layout is a first one, reviewed once by an AI reviewer and once by a person; no board has been made.
