# HubCraft: the plan

December 2026. This is a plan. Nothing here has been built or measured, and the figures about parts come from the
makers' datasheets as we read them. The schematic of revision A is being drawn in the branch `wip/schematic`; it
passes KiCad's electrical check, and no board has been made from it. Choices that are still open are listed at the end.

Revision A is decided as: **one board**, seven ports, supply from a **USB-C power delivery charger**, a **debug
header on every port**, and a **0.05 Ω shunt** in every port.

## What it is for

A hub for a bench where boards are developed and tested over USB.

- Seven ports out. Each has a switch in its supply line, a current limit, and a meter for current and voltage.
- A controller inside the hub, on an eighth port, that measures, keeps the sums (charge in mAh, energy in mWh) and
  the statistics for each port, switches the ports and sets up the hub chips.
- It works as a standard hub with per-port power switching, and as an instrument with a command protocol. Both ways
  reach the same switch.

What the first user, a test bench for small microcontroller modules, needs from it:

- **A power cut on one port on command**: off for N milliseconds, then on, the other ports undisturbed. Series of cold
  starts overnight, and a stuck board recovered without anyone at the bench. A cold start finds faults that a soft
  restart hides.
- **The current profile of every start**, at about 1 kHz, kept with the test result as a measurement.
- **Control by the device's USB serial number**, not by port number.

## Structure

```
USB-C upstream ──► USB2517 (7 ports) ──► ports 1–6 out
                        │ port 7
                        └──► USB2514B (4 ports) ──► port 7 out, controller, 2 spare
Each port out:   hub's port power pin ─► power switch (current limit, fault flag) ─► shunt + amplifier ─► USB-A
Controller:      STM32G0B1: its converter reads the amplifiers, SMBus to the hub chips, UARTs to debug headers, full-speed USB
Supply:          USB-C (power only) ─► power delivery sink, 15 V ─► buck 5 V / 5 A ─────────┬─► shunt + amplifier ─► 5 V rail
                 upstream 5 V (fallback) ─► power switch, off while the charger is in ─────┘
                 controller and hub chips from their own 3.3 V regulator
```

## Parts considered

- **Hub**: a 7-port and a 4-port USB 2.0 high-speed hub controller in cascade (Microchip USB2517 and USB2514B): ten
  downstream ports, seven out, one for the controller, two spare. Both have a power control pin and an overcurrent
  pin for each port, and both can take their configuration over SMBus at start-up. No single-chip 8-port USB 2.0
  controller with per-port power pins was found; the cascade is accepted for the first revision. USB 3 is not planned
  for it.
- **Hub configuration from the controller**: the controller releases a hub chip from reset, writes its configuration
  over SMBus (individual port power switching, individual overcurrent sensing, which ports are permanently attached,
  the strings, and **the controller's unique ID as the hub's serial number**) and only then tells it to attach to the
  host. The host sees the hub and its controller as one device in the USB tree, without a configuration memory on the
  board. Both hub chips answer at the same fixed SMBus address, so each gets a bus of its own.
- **Power switch**: a current-limited USB power switch with a fault output in each port (TI TPS2553; limit set
  by a resistor, about 1.1 A). The hub's port power pin drives its enable through a resistor and a pin of the
  controller sits on the same node: left floating, the hub chip decides, as in any hub; driven low the port is off,
  driven high it is on whatever the hub chip says. A resistor and a transistor discharge the port when it is off.
- **Current and voltage**: a current-sense amplifier with a gain of 50 over the shunt of each port (TI INA213) and
  one over a shunt in the 5 V rail, read by the controller's 12-bit converter against a 3.0 V reference. The port
  voltages go through dividers and an 8-channel multiplexer to one more input. The first plan had a 20-bit power
  monitor chip in every port; in December 2026 those cost more than ten times as much and were scarce, and the
  amplifier and the converter the controller already has do what the bench needs: by the datasheet figures a step of
  about 0.3 mA, finer with oversampling, at tens of thousands of samples a second. What is given up is accuracy
  below a milliampere and the sums kept in a chip: charge and energy are summed in the controller.
  Shunt **0.05 Ω**: 1.2 A gives 3.0 V at the converter, and a drop of 55 mV in the port's supply at 1.1 A. That is
  the top of the converter's range with no room above it, see the open choices.
  The amplifier's output cannot reach ground (typically some millivolts above it, by the datasheet), so the
  amplifiers' reference pins stand on a common level of about 0.1 V, which the controller measures too. Each port's
  zero is read while the port is off. Noise and accuracy are results of revision A, not figures of this plan.
- **Controller**: STM32G0B1: full-speed USB without a crystal, enough UARTs for a debug header on every port, a
  12-bit converter with inputs for every port's current, and a bootloader in ROM. The controller's USB runs through
  the hub chips, which wait for the controller to configure them: a new board is programmed the first time over
  the debug connector (SWD), after that over USB.
  The 100-pin package, so that every port gets its debug header.
- **Debug header per port**: three pins (TX, RX, ground, 3.3 V levels) from one of the controller's UARTs, so the
  serial console of the board in port *n* is reached through the hub without a separate adapter. In revision A.
- **Lights**: a green and a red light per port (off, on, overcurrent, reserved by a test), each on a pin of the
  controller.
- **Upstream**: USB-C as a device port (pull-downs on the configuration channel pins), data only in normal use.
- **Supply**: a second USB-C socket, for power only, with a stand-alone power delivery sink (WCH CH224A proposed)
  that asks the charger for 15 V (the controller can ask for another voltage), then a synchronous buck converter to 5 V / 5 A (TI TPS56637 proposed). Seven ports at their 1.1 A limit are about 39 W before losses, so a 12 V / 3 A
  contract does not carry the full load. The controller reads what was negotiated and sets the budget from it: how
  many ports may be on, and at what current limit. The converter starts at about 8 V at its input: **a charger that
  only gives 5 V does not power the ports in revision A**.
- **Upstream 5 V as a fallback**: with no charger the 5 V rail comes from the upstream cable through a
  current-limited switch, which a transistor turns off whenever the charger socket has voltage; the controller can
  turn it off as well and reads its fault flag. The budget is then small (0.5 or 0.9 A) and the controller limits
  the ports to it. All seven ports only from a charger.

## What the controller does

- Samples each port's current many times a millisecond and keeps the 1 kHz means in a ring buffer, for profiles.
- **Sums**: charge and energy per port, summed from the samples and cleared on request.
- **Statistics** per port and window (1 s by default, and "since cleared"): minimum, maximum, mean, standard
  deviation, height and length of the highest peak, a coarse histogram; overcurrent events counted and time-stamped.
- **Ports**: off, on, cycle with a set off-time, current limit selection where the hardware allows, reaction to the
  switch's fault flag (off, and a report).
- **Supply**: which source is in use, the negotiated input voltage, rail voltage, total current, power,
  ripple (a fast burst of conversions: peak-to-peak and RMS), the present budget and how many ports it allows.
- **Supply health**: every port switched on is a load step. The controller records how deep the rail dips and how long
  it takes to recover for each step, and from that the supply's effective series resistance and its trend. A poor
  supply is reported before it fails a test.
- **Hub**: reset, configuration, port status. If the controller's own USB link drops, the hub chips carry on.

## Protocol

The controller is a USB serial device that speaks the Hardcraft line protocol
([craftcore](https://github.com/hardcraft-ai/craftcore)): text lines, commands beginning with `++`, the same on every
adapter of the family. The commands are not fixed yet. The intent:

```
++id                         who are you: name, version, unique ID
++port 3                     state of port 3: on/off, volts, amps, watts, mAh, mWh, faults
++port 3 off | on            switch
++port 3 cycle 500           off for 500 ms, then on
++port 3 profile 2000        record 2 s of current at 1 kHz from now (or from the next switch-on) and return it
++port 3 clear               clear the sums and statistics
++supply                     source, voltages, current, ripple, budget
```

Finding the port of a device by its serial number is the host library's job: the hub's serial number is the
controller's unique ID, so the library reads the operating system's USB tree, finds the device, and its place under
this hub is the port number.

For [TestCraft](https://github.com/hardcraft-ai/testcraft): a library with keywords such as "power cut" and
"start-up profile", where the profile is stored as a measurement of the run.

## Firmware

Rust, `no_std`, on Embassy. Updates through the microcontroller's ROM bootloader over the hub's own controller port.

## Mechanics and manufacture

- One board. Seven USB-A sockets on the front, the two USB-C sockets (upstream, power) at the back, a light per port,
  debug headers by the ports.
- Four-layer board, parts chosen from what a board assembly service stocks, fabrication files (Gerbers, drill files,
  bill of materials, placement) generated from the KiCad project.
- The schematic is checked by script before layout: electrical rules, netlist, controller pins against the datasheet.

## Steps

1. Look up the parts; settle the open choices; schematic and pin table. (The schematic is drawn, in the branch
   `wip/schematic`, by the scripts in `tools/schematic/`.)
2. Revision A: seven ports; firmware that measures, switches and updates.
3. Host library: find a device's port by its serial number; TestCraft keywords.
4. Measure revision A: noise floor and accuracy of the port meters against a bench multimeter, switching times,
   supply health against known supplies. Publish the results here.
5. Revision B: what revision A taught, and the larger model below.

## Later: a debug probe in every port

One probe and a multiplexer would do for flashing boards one after another, but not for debugging several at once, and
microcontrollers are cheap. In the larger model every port position has **its own small controller**: a debug probe
(serial wire debug and trace), a UART bridge, reset and boot pins, target voltage sensing, and that position's meter,
switch and light. Seven boards flashed and tested at the same time.

- Each position as a small module on the main board, so the plain and the larger model differ only in what is fitted.
- A programmable I/O voltage per position, following the target's own supply by default, so one header and one cable
  serve boards from low-voltage logic to 5 V.
- Two 7-port hub chips behind a 4-port one: position *n* is port *n* of the first (the device under test) and port
  *n* of the second (its probe), paired by number.

## Open choices

- **The shunt's value**: with 0.05 Ω the converter's range ends at about 1.16 A (1.2 A less the zero level), close
  to where the power switch limits. 0.04 Ω would end at about 1.45 A, at a step a quarter larger.
- **Which version of the amplifier**: the datasheet warns that the first version's inputs can latch on very fast
  edges, which a port that boards are plugged into may see; the later versions are free of it.
- **Land patterns**: KiCad's generic footprints for some of the small packages differ a little from what the makers
  draw. Which to use is decided before the board is laid out.
- **The small controllers of the larger model**: which microcontroller, and the level shifter for the low end of the
  I/O voltage range.

Decided for revision A, and why: one board, because the shortest way to a working hub comes first and port modules
belong to the larger model; a charger instead of a barrel jack, because one common charger covers the whole load and
the bridge and the wide-range converter fall away; 15 V from the charger, because more chargers offer it than 20 V
and the parts at the input stay well inside their ratings; an amplifier and the controller's converter instead of a
monitor chip in every port, because of price and stock.
