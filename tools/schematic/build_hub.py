from blk import *
s = Sheet('hub', 'HubCraft: hub', 'A3')
C6 = 'Capacitor_SMD:C_0603_1608Metric'
n = {'r': 0, 'c': 0}
def Rn(): n['r'] += 1; return 'R%d' % n['r']
def Cn(): n['c'] += 1; return 'C%d' % n['c']
def pull(val, x, y, top, bot):
    r = Rn(); s.add('Device:R', r, x, y, val, R); s.K(r + '.1', net=top, how=None if top.startswith('+') else 'labels'); s.K(r + '.2', net=bot, how=None if bot in ('GND',) else 'labels'); return r
def cap(val, x, y, top, fp=C):
    c = Cn(); s.add('Device:C', c, x, y, val, fp); s.K(c + '.1', net=top, how=None if top.startswith('+') else 'labels'); s.K(c + '.2', net='GND'); return c
def rail(start, y, items, label, fp=C):
    xs = [x for x, v in items]; xe, ve = items[-1]
    ce = Cn(); s.add('Device:C', ce, xe, y + 6.35, ve, C6 if ve in ('4u7', '10u') else fp)
    s.K(start, ce + '.1', how='wires', via=[(xe, y)])
    hung = []
    for x, v in items[:-1]:
        c = Cn(); s.add('Device:C', c, x, y + 3.81, v, C6 if v in ('4u7', '10u') else fp); hung.append(c)
    if hung: s.hang(hung)
    s.K(start, net=label)
    for c in hung + [ce]: s.K(c + '.2', net='GND')

# --- the parts with many pins
s.add('hubcraft:USB2517', 'U1', 190.5, 149.86, 'USB2517', 'hubcraft:QFN-64-1EP_9x9mm_P0.5mm_EP4.7x4.7mm_USB2517',
      fields=['MPN=USB2517-JZX', 'LCSC=C1521556', 'Datasheet=http://ww1.microchip.com/downloads/en/DeviceDoc/USB2517-USB2517i-Data-Sheet-00001598C.pdf'])
s.add('Interface_USB:USB2514B_Bi', 'U2', 330.2, 111.76, 'USB2514B', 'hubcraft:QFN-36-1EP_6x6mm_P0.5mm_EP3.7x3.7mm_USB2514B',
      fields=['MPN=USB2514B/M2', 'LCSC=C220807', 'Datasheet=https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB251xB-xBi-Data-Sheet-DS00001692.pdf'])
s.add('Connector:USB_C_Receptacle_USB2.0_16P', 'J1', 45.72, 83.82, 'USB-C upstream', 'hubcraft:USB_C_Receptacle_HRO_TYPE-C-31-D-15_Vertical',
      fields=['MPN=TYPE-C-31-D-15F', 'LCSC=C22464486', 'Datasheet=https://datasheet.lcsc.com/datasheet/pdf/7ff89d7c4e2c29635e603405f0d7cc7a.pdf'])
s.add('Power_Protection:USBLC6-2SC6', 'U3', 83.82, 83.82, 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', fields=['MPN=USBLC6-2SC6'])

pp = []
tab = {1: (2, 1, 29, 28), 2: (4, 3, 26, 27), 3: (7, 6, 23, 22), 4: (9, 8, 20, 21), 5: (12, 11, 30, 35), 6: (54, 53, 39, 38)}
for p, (dp, dm, pw, oc) in tab.items():
    pp += [s.pin_port('U1', dp, f'P{p}_DP', 'bidirectional'), s.pin_port('U1', dm, f'P{p}_DM', 'bidirectional'),
           s.pin_port('U1', pw, f'P{p}_PRTPWR', 'output'), s.pin_port('U1', oc, f'P{p}_OCS_N', 'input')]
pp += [s.pin_port('U1', 44, 'VBUS_DET', 'output'), s.pin_port('U1', 43, 'HUB7_RESET_N', 'input'), s.pin_port('U1', 40, 'HUB7_SDA', 'bidirectional'),
       s.pin_port('U1', 41, 'HUB7_SCL', 'input'), s.pin_port('U1', 42, 'HUB7_HS_IND', 'output'), s.pin_port('U1', 45, 'HUB7_SUSP_IND', 'output')]
pp += [s.pin_port('U2', 1, 'P7_DM', 'bidirectional'), s.pin_port('U2', 2, 'P7_DP', 'bidirectional'), s.pin_port('U2', 12, 'P7_PRTPWR', 'output'),
       s.pin_port('U2', 13, 'P7_OCS_N', 'input'), s.pin_port('U2', 3, 'MCU_USB_DM', 'bidirectional'), s.pin_port('U2', 4, 'MCU_USB_DP', 'bidirectional'),
       s.pin_port('U2', 26, 'HUB4_RESET_N', 'input'), s.pin_port('U2', 22, 'HUB4_SDA', 'bidirectional'), s.pin_port('U2', 24, 'HUB4_SCL', 'input')]
pp += [s.pin_port('J1', 'A5', 'UP_CC1', 'passive', 2.54), s.pin_port('J1', 'B5', 'UP_CC2', 'passive', 2.54)]
s.hier('VBUS_UP', 'passive', 139.7, 68.58, 0)
s.flush()
for pin, name in pp: s.K(pin, net=name)
for pin, name in [('U1.59', 'USB_UP_DP'), ('U1.58', 'USB_UP_DM'), ('U1.61', 'X7_IN'), ('U1.60', 'X7_OUT'), ('U1.63', 'RBIAS7'), ('U1.56', 'HUB4_DM'), ('U1.55', 'HUB4_DP'),   # swapped: see the note on the sheet
                  ('U2.27', 'VBUS_DET'), ('U2.30', 'HUB4_DM'), ('U2.31', 'HUB4_DP'), ('U2.35', 'RBIAS4'), ('U2.33', 'X4_IN'), ('U2.32', 'X4_OUT'),
                  ('U2.34', 'PLLFILT4'), ('U2.14', 'CRFILT4'), ('U2.25', 'HS4')]:
    s.K(pin, net=name, how='labels')
s.nc(*['U1.%d' % p for p in (51, 50, 49, 48, 47, 34, 33, 32, 31, 18, 17, 16, 15, 14, 36, 37)])
s.cmd('text', 'Port 7 of the 7-port hub chip goes to the 4-port one with D+ and D- swapped,\\nso that the pair runs without crossing on the board:\\nthe controller sets bit 7 of the port swap register (FAh) of U7.', '--at', '20.32,22.86', '--size', '1.6', show=False)
s.nc(*['U2.%d' % p for p in (16, 17, 6, 7, 18, 19, 8, 9, 20, 21, 28)])
s.nc('J1.A8', 'J1.B8')
s.K('U1.13', net='GND'); s.K('U1.19', net='GND'); s.K('U1.65', net='GND'); s.K('U2.11', net='GND'); s.K('U2.37', net='GND')

# --- upstream connector: VBUS line, ESD array, the two CC resistors
s.K('J1.A4', net='VBUS_UP')
s.K('U3.5', 'J1.A4', how='wires')
s.K('J1.B7', 'U3.1', how='wires'); s.K('J1.A7', 'J1.B7', how='wires')
s.K('J1.A6', 'U3.3', how='wires'); s.K('J1.B6', 'J1.A6', how='wires')
s.K('U3.6', net='UP_ESD_DM', how='labels'); s.K('U3.4', net='UP_ESD_DP', how='labels')
s.K('U3.2', net='GND'); s.K('J1.A1', 'J1.SH', net='GND')
cv = Cn(); s.add('Device:C', cv, 111.76, 72.39, '4u7', C6)
ra = Rn(); s.add('Device:R', ra, 121.92, 72.39, '100k', R)
rb = Rn(); s.add('Device:R', rb, 121.92, 82.55, '100k', R)
s.hang([cv, ra, rb])
s.K(ra + '.2', rb + '.1', how='wires')
s.K(ra + '.2', net='VBUS_DET', via=[(121.92, 80.01), (129.54, 80.01)])
s.K(cv + '.2', net='GND'); s.K(rb + '.2', net='GND')
pull('5k1', 66.04, 121.92, 'UP_CC1', 'GND'); pull('5k1', 78.74, 121.92, 'UP_CC2', 'GND')

# --- what the seven-port hub needs round it
pull('100k', 38.1, 139.7, 'HUB7_RESET_N', 'GND')
pull('10k', 68.58, 139.7, '+3V3', 'HUB7_SDA')
pull('10k', 93.98, 139.7, '+3V3', 'HUB7_SCL')
pull('100k', 38.1, 167.64, 'HUB7_HS_IND', 'GND')
r = pull('12k', 68.58, 167.64, 'RBIAS7', 'GND'); s.cmd('set', r, '--field', 'Tolerance=1%', show=False)
def xtal(ref, x, y, a, b, shunt):
    s.add('Device:Crystal_GND24', ref, x, y, '24MHz', 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',
          fields=['MPN=X322524MOB4SI', 'LCSC=C70590', 'Datasheet=https://www.yxc.hk/uploadfiles/2025/07/YXC-YSX321SL.pdf'])
    s.K(ref + '.1', net=a, via=[(x - 20.32, y)]); s.K(ref + '.3', net=b, via=[(x + 20.32, y)])
    ca, cb = Cn(), Cn()
    s.add('Device:C', ca, x - 12.7, y + 3.81, '20p', C); s.add('Device:C', cb, x + 12.7, y + 3.81, '20p', C); s.hang([ca, cb])
    if shunt:
        rm = Rn(); s.add('Device:R', rm, x, y - 10.16, '1M', R, rot=90)
        s.K(rm + '.1', ref + '.1', how='wires', via=[(x - 7.62, y - 10.16), (x - 7.62, y)])
        s.K(rm + '.2', ref + '.3', how='wires', via=[(x + 7.62, y - 10.16), (x + 7.62, y)])
    s.K(ref + '.2', net='GND'); s.K(ca + '.2', net='GND'); s.K(cb + '.2', net='GND')
xtal('Y1', 71.12, 208.28, 'X7_IN', 'X7_OUT', True)
cap('100n', 160.02, 46.99, '+3V3'); cap('100n', 167.64, 46.99, '+3V3'); c6 = cap('4u7', 175.26, 46.99, '+3V3', C6)
s.add('Device:FerriteBead', 'FB1', 187.96, 43.18, '600R 1.3A', 'hubcraft:L_0603_Murata_BLM18', rot=90)
print('FB1', [(p['number'], p['x'], p['y']) for p in s.pins('FB1')])
s.K('FB1.1', c6 + '.1', how='wires')
rail('FB1.2', 43.18, [(198.12, '100n'), (205.74, '100n'), (213.36, '100n'), (220.98, '100n'), (228.6, '100n'), (236.22, '1u')], 'VDDA7')
s.add('power:PWR_FLAG', '#FLG01', 201.93, 38.1); s.K('#FLG01.1', 'FB1.2', how='wires', via=[(201.93, 43.18)])
cap('1u', 248.92, 46.99, 'VDD18_7'); cap('1u', 264.16, 46.99, 'VDD18PLL_7')
s.K('U1.46', 'U1.24', net='+3V3')
s.K('U1.64', 'U1.5', 'U1.10', 'U1.52', 'U1.57', how='wires'); s.K('U1.64', net='VDDA7')
s.K('U1.62', net='VDD18PLL_7', via=[(203.2, 81.28), (210.82, 81.28)]); s.K('U1.25', net='VDD18_7', via=[(200.66, 76.2), (210.82, 76.2)])

# --- the four-port hub behind port 7
cap('100n', 289.56, 46.99, '+3V3'); c16 = cap('100n', 297.18, 46.99, '+3V3')
s.add('Device:FerriteBead', 'FB2', 309.88, 43.18, '600R 1.3A', 'hubcraft:L_0603_Murata_BLM18', rot=90)
s.K('FB2.1', c16 + '.1', how='wires')
rail('FB2.2', 43.18, [(320.04, '100n'), (327.66, '100n'), (335.28, '100n'), (342.9, '100n'), (350.52, '1u')], 'VDDA4')
s.add('power:PWR_FLAG', '#FLG02', 323.85, 38.1); s.K('#FLG02.1', 'FB2.2', how='wires', via=[(323.85, 43.18)])
s.K('U2.15', 'U2.23', net='+3V3')
s.K('U2.5', 'U2.10', 'U2.29', 'U2.36', how='wires'); s.K('U2.5', net='VDDA4')
pull('100k', 276.86, 185.42, 'HUB4_RESET_N', 'GND')
pull('10k', 304.8, 185.42, '+3V3', 'HUB4_SDA')
pull('10k', 327.66, 185.42, '+3V3', 'HUB4_SCL')
pull('100k', 350.52, 185.42, 'HS4', 'GND')
r = pull('12k', 368.3, 185.42, 'RBIAS4', 'GND'); s.cmd('set', r, '--field', 'Tolerance=1%', show=False)
cap('100n', 353.06, 226.06, 'CRFILT4'); cap('100n', 373.38, 226.06, 'PLLFILT4')
xtal('Y2', 302.26, 228.6, 'X4_IN', 'X4_OUT', False)
# Parts added after the EMC review have numbers from 200 on, so that no other part of the design is renumbered.
s.cmd('text', 'Common-mode choke for the upstream pair: not fitted.\\nThe two links stand on the same lands and carry the pair until then.', '--at', '152.4,266.7', '--size', '1.6', show=False)
s.add('Filter:Choke_CommonMode_FerriteCore_1243', 'FL1', 180.34, 243.84, 'DLW21SN900', 'hubcraft:L_CommonModeChoke_Murata_DLW21S_OverLinks')
s.add('Device:R', 'R203', 180.34, 233.68, '0R', 'hubcraft:R_0402_Link', rot=90); s.add('Device:R', 'R204', 180.34, 254, '0R', 'hubcraft:R_0402_Link', rot=90)
for line, link, a, b in (('DM', 'R203', 1, 2), ('DP', 'R204', 4, 3)):
    s.K(f'FL1.{a}', net=f'UP_ESD_{line}', how='labels'); s.K(f'{link}.1', net=f'UP_ESD_{line}', how='labels')
    s.K(f'FL1.{b}', net=f'USB_UP_{line}', how='labels'); s.K(f'{link}.2', net=f'USB_UP_{line}', how='labels')
s.add('Device:D_Zener_Dual_CommonAnode_KKA', 'D203', 236.22, 243.84, 'PESD5V0L2UM', 'Package_TO_SOT_SMD:SOT-883')
s.K('D203.1', net='UP_CC1', how='labels'); s.K('D203.2', net='UP_CC2', how='labels'); s.K('D203.3', net='GND')
def cap2(ref, val, x, y, top):
    s.add('Device:C', ref, x, y, val, C); s.K(ref + '.1', net=top, how=None if top.startswith('+') else 'labels'); s.K(ref + '.2', net='GND')
cap2('C203', '100n', 60.96, 50.8, '+5V'); cap2('C204', '100n', 76.2, 50.8, '+5V')      # the back's signals run over the 5 V plane: the way for their return current
cap2('C205', '1n', 96.52, 167.64, 'HUB7_RESET_N'); cap2('C206', '1n', 256.54, 185.42, 'HUB4_RESET_N')
s.finish()
