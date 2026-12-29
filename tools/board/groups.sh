#!/bin/sh
# The placement groups of the rear half of the board: which parts are placed together, round which part.
# They are fields of the schematic's symbols (PCBCraft Group), and the top-level schematic is written anew by
# tools/schematic/build_top.py, so they are said here and put on again after every build:
#
#   sh tools/board/groups.sh PATH/hubcraft.kicad_sch
#
# The seven port columns need none: tools/board/place_anchors.py puts every part of a port where it goes.
S="$1"
g() { pcbcraft schematic group "$S" "$@" | tail -1; }
g mcu      U9 C41 C42 C43 C45 R38 R39 R40 R43 R44 C46 C47 C207 C208   # controller, its bypass, the CC lines' filters at its pins
g vref     U11 C40 C50 C48 C49 R45 R46 C51                  # 3.0 V reference and the amplifiers' offset divider
g mux      U10 C44 R41 R42                                  # the multiplexer of the port voltages
g console  J4 R47 R48 D204
g swd      J3 D205
g reset    SW1 C52
g status   R49 D2
g hub7     U7 Y1 C27 C28 R32 R31 FB1 C15 C16 C31 C32 C33 C34 C35 C36 C37 C38 C39 R27 R28 R29 R30 C203 C205
g hub4     U8 Y2 C24 C25 R37 FB2 C17 C18 C19 C20 C21 C22 C23 C29 C30 R33 R34 R35 R36 C204 C206
g upstream J2 U3 C26 R25 R26 R23 R24 FL1 R203 R204 D203      # socket, its protection, CC resistors, the VBUS detect divider
g pd       J1 U1 C1 D1 R3 R4 R5 R6 D201 D202 D206              # power socket, the PD sink chip, the clamp
g buck     U2 L1 C2 C3 C4 C5 C6 C7 C8 R7 R8 R9 C9 R10 R11 R12 FB3 C201 R201 R202 C202   # the 5 V converter with its whole switching loop
g rail     RS1 U4 R90 C10 C11 R1 R2                         # the 5 V rail's shunt and amplifier, the input voltage divider
g buck3    U6 L2 C13 C14 R21 R22                            # the 3.3 V converter
g fallback U5 C12 R13 R14 R15 R16 R17 Q1 R18 R19 R20        # the switch that feeds the rail from the upstream socket
