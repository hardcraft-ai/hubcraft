# Board tools

The board of revision A is laid out with PCBCraft (Hardcraft's board layout tool) from the schematic in
`hw/`. What a person decided is in the files here, so that the board can be made again from the schematic:

| File | What it holds |
|---|---|
| `place_anchors.py` | The outline (158 x 88 mm), where the 27 parts of a port stand (one pattern, seven times at 20 mm pitch), where the chips, sockets and holes of the rear half stand, and the strips kept free of parts for the USB pairs. Run with KiCad's Python. |
| `groups.sh` | Which parts of the rear half are placed together (a converter with its inductor and capacitors, a hub chip with its crystal and bypass capacitors …), written into the schematic as fields. |
| `classes.json` | The net classes: track widths by current, the USB pairs at 90 Ω, what the analog lines keep away from. Each class says why. |
| `usb_pairs.py` | The centre line of every USB pair from a hub chip to its socket; the two tracks are drawn either side of it and locked. Run with KiCad's Python. |
| `sense_lines.py` | The two sense lines from each current amplifier into the gap of its shunt, to the middle of each land's inner edge, locked. Run with KiCad's Python. |

The order: board from the schematic (four layers, the fab's 1.6 mm build-up with 0.21 mm between the outer and inner
layers), `place_anchors.py`, the planes (ground on the first inner layer and 5 V on the second: after the outline is
there, so that they cover the whole board), `groups.sh`, the classes, the placer for the parts that are not anchored, `usb_pairs.py`, `sense_lines.py`, then the router for the rest.

## How the board is arranged

- Seven USB-A sockets along the front edge, 20 mm apart, their mouths 1.5 mm over the edge. Behind each socket its
  column: protection array, discharge, shunt and amplifier, 100 µF, power switch, debug header; the two lights beside
  the socket.
- Along the rear edge the charger socket (left, with the converters), the console header, the upstream socket.
- The seven-port hub chip stands so that ports 1 to 5 leave its left side in the order of the sockets and run to them
  side by side without crossing; the upstream pair goes straight back to its socket, the pair to the four-port hub
  and port 6 leave to the right. The four-port hub feeds socket 7 and the controller.
- The USB pairs are on the front over the ground plane and do not change layer. From the rear edge to the sockets
  they form a wall on the front: what crosses it (the controller's lines to the ports) does so on the back.
- The pair between the two hub chips would have to cross itself to reach its pins: it is swapped at port 7 of the
  seven-port chip instead, which the controller tells the chip when it configures it.

Status: see `hw/README.md`. No board has been made.
