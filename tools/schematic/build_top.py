# Puts the blocks on the top sheet: seven copies of the port, hub, controller, supply.
import os, glob, subprocess
import lib
from lib import run
HW = lib.HW; T = HW + '/hubcraft.kicad_sch'
for f in glob.glob(HW + '/*.kicad_sch'):
    os.remove(f)
# With a board beside it the project file carries the board's rules and net classes: kept as it is.
PRO = HW + '/hubcraft.kicad_pro'
kept = open(PRO, encoding='utf-8').read() if os.path.exists(PRO) and os.path.exists(HW + '/hubcraft.kicad_pcb') else None
if os.path.exists(PRO): os.remove(PRO)
print(run(['new', T, '--title', 'HubCraft', '--paper', 'A1'])[1][:1])
def add(src, name, nets, at=None):
    a = ['sheet', T, '--add', f'{HW}/blocks/{src}/{src}.kicad_sch', '--name', name] + (['--at', at] if at else []) + ['--nets', ','.join(f'{k}={v}' for k, v in nets.items())]
    rc, out = run(a, quiet=True)
    print(name, rc, ' | '.join(l for l in out if l.startswith(('open', 'pcbcraft', 'note', 'sheet', 'added')))[:400])
same = lambda names: {n: n for n in names}
hubp = ['VBUS_UP', 'VBUS_DET', 'UP_CC1', 'UP_CC2', 'HUB7_RESET_N', 'HUB7_SDA', 'HUB7_SCL', 'HUB7_HS_IND', 'HUB7_SUSP_IND', 'HUB4_RESET_N', 'HUB4_SDA', 'HUB4_SCL',
        'MCU_USB_DP', 'MCU_USB_DM'] + [f'P{i}_{s}' for i in range(1, 8) for s in ('DP', 'DM', 'PRTPWR', 'OCS_N')]
supp = ['VBUS_UP', 'PD_PG', 'PD_SCL', 'PD_SDA', 'BUCK_PG', 'VIN_SENSE', 'IREF', 'ISENSE_RAIL', 'FB_FAULT', 'FB_EN']
mcup = ['IREF', 'ISENSE_RAIL', 'VIN_SENSE', 'MCU_USB_DM', 'MCU_USB_DP', 'VBUS_DET', 'UP_CC1', 'UP_CC2', 'HUB4_SCL', 'HUB4_SDA', 'HUB7_SCL', 'HUB7_SDA',
        'PD_SCL', 'PD_SDA', 'HUB7_RESET_N', 'HUB4_RESET_N', 'HUB7_HS_IND', 'HUB7_SUSP_IND', 'FB_FAULT', 'FB_EN', 'PD_PG', 'BUCK_PG'] + \
       [f'P{i}_{s}' for i in range(1, 8) for s in ('ISENSE', 'VSENSE', 'EN', 'DISCH', 'OCS_N', 'LED_G', 'LED_R', 'TX', 'RX')]
add('supply', 'supply', same(supp))
add('hub', 'hub', same(hubp))
add('mcu', 'mcu', same(mcup))
for i in range(1, 8):
    m = {'USB_DP': f'P{i}_DP', 'USB_DM': f'P{i}_DM', 'PRTPWR': f'P{i}_PRTPWR', 'OCS_N': f'P{i}_OCS_N', 'EN_CTRL': f'P{i}_EN', 'ISENSE': f'P{i}_ISENSE',
         'VSENSE': f'P{i}_VSENSE', 'DISCH': f'P{i}_DISCH', 'LED_G': f'P{i}_LED_G', 'LED_R': f'P{i}_LED_R', 'UART_TX': f'P{i}_TX', 'UART_RX': f'P{i}_RX', 'IREF': 'IREF'}
    add('port', f'port{i}', m)
    print(run(['set', T, 'D200', '--ref', f'D{210 + i}', '--sheet', f'port{i}'])[1][-1:])
rc, out = run(['sheets', T, '--layout', '--size', '101.6,88.9'])
print('\n'.join(out)[:3000])
if kept is not None: open(PRO, 'w', encoding='utf-8').write(kept)
# The placement groups are fields of the symbols, so they are written anew onto the new sheets.
subprocess.run(['sh', os.path.dirname(os.path.abspath(__file__)) + '/../board/groups.sh', T], stdout=subprocess.DEVNULL, check=True)
rc, out = run(['check', T])
print('\n'.join(out)[:5000])
