# Board tools

The board of revision A is laid out with PCBCraft (Hardcraft's board layout tool) from the schematic in
`hw/`. What a person decided is in the files here, so that the board can be made again from the schematic:

| File | What it holds |
|---|---|
| `place_anchors.py` | The outline (158 x 88 mm), where the 27 parts of a port stand (one pattern, seven times at 20 mm pitch), where the chips, sockets and holes of the rear half stand, where the two logic analyser headers and eight test loops stand, and the strips kept free of parts for the USB pairs. Run with KiCad's Python. |
| `groups.sh` | Which parts of the rear half are placed together (a converter with its inductor and capacitors, a hub chip with its crystal and bypass capacitors …), written into the schematic as fields. |
| `classes.json` | The net classes: track widths by current, the USB pairs at 90 Ω, what the analog lines keep away from. Each class says why. |
| `usb_pairs.py` | The centre line of every USB pair from a hub chip to its socket; the two tracks are drawn either side of it and locked. Run with KiCad's Python. |
| `sense_lines.py` | The two sense lines from each current amplifier into the gap of its shunt, to the middle of each land's inner edge, locked. Run with KiCad's Python. |
| `hide_names.py` | Hides the names of the four mounting holes on the silkscreen. Run with KiCad's Python, after the names are placed. |
| `check_kelvin.py` | A check, not a step: at every shunt, that each land is fed by a wide track and that nothing but the thin sense line ends on the amplifier's input pads or along the sense line. Exit code 1 if it finds such a place. Run with KiCad's Python: `check_kelvin.py hw/hubcraft.kicad_pcb`. |
| `supply_copper.py` | The copper of the 5 V converter that is not left to the router: the 2.5 mm track from the coil over the output capacitors to the rail shunt, the input loop over the input capacitors, vias to the planes where the current is high, the three small nets at the converter chip (its pads are too fine for the router's grid), a loop that joins two supply pins of the controller, and the sockets' end ground pads to their shield legs. Locked. Run with KiCad's Python, after `sense_lines.py`. |

The order: board from the schematic (six layers, the fab's 1.6 mm build-up with 0.21 mm between the outer layers
and the planes next to them), `place_anchors.py`, the planes (ground on the first inner layer and 5 V on the last:
after the outline is there, so that they cover the whole board), `groups.sh`, the classes, the placer for the parts
that are not anchored, `usb_pairs.py`, `sense_lines.py`, `supply_copper.py`, then the router for the rest.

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
layers the same placement routes in full with about 630.

## How the board is arranged

- Seven USB-A sockets along the front edge, 20 mm apart, their mouths 1.5 mm over the edge. Behind each socket its
  column: protection array, discharge, shunt and amplifier, 100 µF, power switch, debug header; the two lights beside
  the socket.
- Along the rear edge the charger socket (left, with the converters), the console header, the upstream socket.
- The 5 V converter is placed by hand: the input capacitors above the chip across its input and ground strips, the
  smallest nearest; the coil below it under the switching strip; the three output capacitors in a row after the
  coil, in line with the rail shunt. The current runs in one straight track from the coil to the shunt, and the
  shunt's amplifier stands above the gap between its lands.
- The seven-port hub chip stands so that ports 1 to 5 leave its left side in the order of the sockets and run to them
  side by side without crossing; the upstream pair goes straight back to its socket, the pair to the four-port hub
  and port 6 leave to the right. The four-port hub feeds socket 7 and the controller.
- The USB pairs are on the front over the ground plane and do not change layer. From the rear edge to the sockets
  they form a wall on the front: what crosses it (the controller's lines to the ports) does so on the back.
- The pair between the two hub chips would have to cross itself to reach its pins: it is swapped at port 7 of the
  seven-port chip instead, which the controller tells the chip when it configures it.

Status: see `hw/README.md`. The layout is a first one, reviewed once by an AI reviewer and by no person; no board has been made.
