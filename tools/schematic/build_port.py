# Builds hw/blocks/port.kicad_sch from nothing: one downstream port of HubCraft.
import os, re, sys, uuid, shutil, time
import lib
from lib import run, add, connect, R, C
B = lib.HW + '/blocks/port'
F = B + '/port.kicad_sch'
for n in ('port.kicad_sch', 'port.kicad_pro', 'port.kicad_prl'):
    if os.path.exists(B + '/' + n): os.remove(B + '/' + n)
shutil.copy(lib.HW + '/schematic-style.json', B + '/schematic-style.json')
for n in ('sym-lib-table', 'fp-lib-table'):          # the project's own library, as the other blocks have it
    shutil.copy(lib.HW + '/blocks/hub/' + n, B + '/' + n)
print(run(['new', F, '--title', 'HubCraft: downstream port', '--paper', 'A4']))
Y0 = 60.96
def P(x, dy): return f"{round(x,2)},{round(Y0+dy,2)}"
t0 = time.time()
def A(sym, ref, x, dy, value=None, fp=None, rot=None, mirror=None, fields=()):
    add(sym, ref, P(x, dy), value, fp, rot, mirror, fields, f=F)
A('Power_Management:BD2222G', 'U1', 86.36, 2.54, 'TPS2553', 'Package_TO_SOT_SMD:SOT-23-6', fields=['MPN=TPS2553DBVR', 'LCSC=C55266'])
A('Device:C', 'C1', 71.12, -6.35, '100n', C)
A('Device:R', 'R1', 48.26, 5.08, '10k', R, rot=90)
A('Device:R', 'R4', 76.2, 16.51, '100k', R)
A('Device:R', 'R3', 101.6, 8.89, '23k2', R)
A('Device:R', 'RS1', 132.08, 0, '0R04', 'hubcraft:R_Shunt_Vishay_WSL1206', rot=90)
A('Amplifier_Current:INA199xxDCK', 'U2', 132.08, 20.32, 'INA213B', 'hubcraft:SC-70-6_TI_DCK', rot=270, mirror='y', fields=['MPN=INA213BIDCKR', 'LCSC=C2060842', 'Datasheet=https://www.ti.com/lit/ds/symlink/ina213.pdf'])
A('Device:C', 'C5', 116.84, 24.13, '100n', C)
A('Device:R', 'R5', 142.24, 38.1, '100R', R, rot=90)
A('Transistor_FET:2N7002', 'Q1', 193.04, 17.78, '2N7002', 'Package_TO_SOT_SMD:SOT-23')
A('Power_Protection:USBLC6-2SC6', 'U3', 236.22, 5.08, 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', fields=['MPN=USBLC6-2SC6'])
A('Connector:USB_A', 'J1', 269.24, 5.08, 'USB-A', 'hubcraft:USB_A_Receptacle_ShouHan_AF180-ZJB13.7_Vertical', mirror='y', fields=['MPN=AF 180 ZJB13.7', 'LCSC=C456015', 'Datasheet=https://datasheet.lcsc.com/datasheet/pdf/89928a87f5caf165461474533f396455.pdf'])
Yg, Yr, Yu = 55.88, 66.04, 60.96
A('Device:R', 'R10', 53.34, Yg, '1k', R, rot=90)
A('Device:LED', 'D1', 66.04, Yg, 'green', 'LED_SMD:LED_0603_1608Metric', rot=180)
A('Device:R', 'R11', 53.34, Yr, '1k', R, rot=90)
A('Device:LED', 'D2', 66.04, Yr, 'red', 'LED_SMD:LED_0603_1608Metric', rot=180)
A('Device:R', 'R12', 127, Yu - 2.54, '330R', R, rot=90)
A('Device:R', 'R13', 142.24, Yu, '330R', R, rot=90)
A('Connector:Conn_01x03_Pin', 'J2', 170.18, Yu, 'UART', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', mirror='y')
print('added', round(time.time() - t0), 's')


def K(*pins, net=None, how=None, via=()):
    connect(*pins, net=net, how=how, via=[P(x, dy) for x, dy in via], f=F)
# the sheet's ports: hierarchical labels where the lines end
ports = [('PRTPWR', 38.1, 5.08, 180, 'input'), ('EN_CTRL', 38.1, 12.7, 180, 'bidirectional'), ('OCS_N', 38.1, 22.86, 180, 'output'),
         ('LED_G', 38.1, Yg, 180, 'input'), ('LED_R', 38.1, Yr, 180, 'input'),
         ('UART_TX', 114.3, Yu - 2.54, 180, 'input'), ('UART_RX', 114.3, Yu, 180, 'output'),
         ('VSENSE', 165.1, 11.43, 0, 'output'), ('ISENSE', 165.1, 38.1, 0, 'output'), ('DISCH', 175.26, 17.78, 180, 'input'),
         ('IREF', 149.86, 27.94, 0, 'input'),
         ('USB_DP', 223.52, 5.08, 180, 'bidirectional'), ('USB_DM', 223.52, 7.62, 180, 'bidirectional')]
s = open(F).read()
txt = ''
for name, x, dy, ang, shape in ports:
    just = 'right' if ang == 180 else 'left'
    txt += f'''\t(hierarchical_label "{name}"
\t\t(shape {shape})
\t\t(at {round(x,2)} {round(Y0+dy,2)} {ang})
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.27 1.27)
\t\t\t)
\t\t\t(justify {just})
\t\t)
\t\t(uuid "{uuid.uuid4()}")
\t)
'''
i = s.rfind('(sheet_instances')
if i < 0: i = s.rfind(')')
i = s.rfind('\n', 0, i) + 1
open(F, 'w').write(s[:i] + txt + s[i:])
print('ports written')
# the lines first, then the parts that hang from them: each then joins straight
K('U1.6', 'RS1.1', how='wires')
K('U3.5', 'J1.1', how='wires')
K('RS1.2', 'U3.5', how='wires')
A('power:PWR_FLAG', '#FLG01', 172.72, -5.08)
K('#FLG01.1', 'RS1.2', how='wires', via=[(172.72, 0)])
K('R1.2', 'U1.3', how='wires')
K('R1.1', net='PRTPWR')
K('Q1.1', net='DISCH')
K('R5.2', net='ISENSE')
A('Device:R', 'R2', 66.04, 8.89, '100k', R)
A('Device:C_Polarized', 'C2', 111.76, 3.81, '100u', 'Capacitor_SMD:CP_Elec_6.3x5.4')
A('Device:C', 'C3', 149.86, 41.91, '10n', C)
A('Device:R', 'R6', 157.48, 3.81, '10k', R)
A('Device:R', 'R7', 157.48, 13.97, '10k', R)
A('Device:R', 'R9', 180.34, 21.59, '100k', R)
A('Device:R', 'R8', 195.58, 3.81, '150R', 'Resistor_SMD:R_1206_3216Metric')
A('Device:C', 'C4', 205.74, 3.81, '100n', C)
print(run(['move', F] + [r + '+0,2.54' for r in ['C2', 'R6', 'R7', 'R8', 'C4', 'R2', 'R9', 'C3']]))
K('U2.4', 'RS1.1', how='wires', via=[(129.54, 7.62), (124.46, 7.62), (124.46, 0)])
K('U2.5', 'RS1.2', how='wires', via=[(134.62, 7.62), (139.7, 7.62), (139.7, 0)])
K('R6.2', 'R7.1', how='wires')
K('R6.2', net='VSENSE', via=[(157.48, 11.43), (165.1, 11.43)])
K('R8.2', 'Q1.3', how='wires')
K('U3.6', 'J1.3', how='wires')
K('U3.4', 'J1.2', how='wires')
K('U3.1', net='USB_DP')
K('U3.3', net='USB_DM')
K('U1.3', net='EN_CTRL', via=[(58.42, 5.08), (58.42, 12.7), (38.1, 12.7)])
K('U1.5', 'R3.1', how='wires')
K('R4.2', 'U1.4', how='wires', via=[(76.2, 22.86), (96.52, 22.86), (96.52, 5.08)])
K('U1.4', net='OCS_N', via=[(76.2, 22.86), (38.1, 22.86)])
K('U1.1', 'C1.1', how='wires', via=[(76.2, 0), (76.2, -10.16)])
K('C1.1', net='+5V')
K('U2.3', 'C5.1', how='wires')
K('U2.3', net='+3V3')
K('R4.1', net='+3V3')
print(run(['tidy', F])[1][-4:])
K('U2.6', 'R5.1', how='wires', via=[(132.08, 38.1)])
K('U2.1', net='IREF', via=[(142.24, 22.86), (142.24, 27.94), (149.86, 27.94)])
K('U2.2', net='GND')
K('R10.1', net='LED_G'); K('R10.2', 'D1.2', how='wires')
K('R11.1', net='LED_R'); K('R11.2', 'D2.2', how='wires')
K('R12.1', net='UART_TX'); K('R12.2', 'J2.1', how='wires')
K('R13.1', net='UART_RX'); K('R13.2', 'J2.2', how='wires')
for p in ['C1.2', 'U1.2', 'R2.2', 'R3.2', 'C2.2', 'C5.2', 'C3.2', 'R7.2', 'Q1.2', 'R9.2', 'C4.2', 'U3.2', 'D1.1', 'D2.1', 'J2.3']:
    K(p, net='GND')
K('J1.4', 'J1.SH', net='GND')
# protection of the debug header's two lines; the number is given anew on every sheet by build_top.py
A('Device:D_Zener_Dual_CommonAnode_KKA', 'D200', 215.9, Yu, 'PESD5V0L2UM', 'Package_TO_SOT_SMD:SOT-883')
K('J2.1', net='UART_TX_H'); K('J2.2', net='UART_RX_H')
K('D200.1', net='UART_TX_H', how='labels'); K('D200.2', net='UART_RX_H', how='labels'); K('D200.3', net='GND')
# names for the nets a board's net classes go by: the switched supply before and behind the shunt, the pair at the socket
K('U1.6', net='VBUS_SW'); K('J1.1', net='VBUS_OUT'); K('J1.3', net='CONN_DP'); K('J1.2', net='CONN_DM')
print(run(['tidy', F])[1][-6:])
rc, out = run(['check', F])
print('\n'.join(l for l in out if 'Hierarchical' not in l and 'not driven' not in l))
