# Hides the reference texts of the mounting holes: a hole needs no name on the board, and at the corners
# the names end up over the edge or on a test loop. Run with KiCad's own Python after pcbcraft silk --place:
#
#   python3 hide_names.py BOARD.kicad_pcb
import sys
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
n = 0
for f in b.GetFootprints():
    if f.GetReference().startswith('H') and f.GetReference()[1:].isdigit():
        f.Reference().SetVisible(False); n += 1
pcbnew.SaveBoard(sys.argv[1], b)
print(f'hide_names: {n} mounting hole name(s) hidden')
