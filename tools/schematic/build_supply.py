from blk import *
s = Sheet('supply', 'HubCraft: supply', 'A3')
C6 = 'Capacitor_SMD:C_0603_1608Metric'; C12 = 'Capacitor_SMD:C_1206_3216Metric'
n = {'r': 0, 'c': 0, 'f': 0}
def Rn(): n['r'] += 1; return 'R%d' % n['r']
def Cn(): n['c'] += 1; return 'C%d' % n['c']
def lab(net): return None if net.startswith('+') or net == 'GND' else 'labels'
def pull(val, x, y, top, bot, dnp=False):
    r = Rn(); s.add('Device:R', r, x, y, val, R); s.K(r + '.1', net=top, how=lab(top)); s.K(r + '.2', net=bot, how=lab(bot))
    if dnp: s.cmd('set', r, '--dnp', 'yes', show=False)
    return r
def cap(val, x, y, top, fp=C):
    c = Cn(); s.add('Device:C', c, x, y, val, fp); s.K(c + '.1', net=top, how=lab(top)); s.K(c + '.2', net='GND'); return c
def hangcaps(items, y, fp=C):   # capacitors hanging from a line at height y
    cs = []
    for x, v, f in items:
        c = Cn(); s.add('Device:C', c, x, y + 3.81, v, f); cs.append(c)
    s.hang(cs)
    for c in cs: s.K(c + '.2', net='GND')
    return cs
def flag(x, y, pin, vx):
    n['f'] += 1; f = '#FLG0%d' % n['f']; s.add('power:PWR_FLAG', f, x, y); s.K(f + '.1', pin, how='wires', via=[(vx[0], vx[1])])
def pwr(name, x, y, pin, vx):
    n['f'] += 1; f = '#PWR09%d' % n['f']; s.add('power:' + name, f, x, y); s.K(pin, f + '.1', how='wires', via=[(vx[0], vx[1])])

# ---------------- power socket and PD sink
s.add('Connector:USB_C_Receptacle_USB2.0_16P', 'J1', 45.72, 83.82, 'USB-C power', 'hubcraft:USB_C_Receptacle_HRO_TYPE-C-31-D-15_Vertical',
      fields=['MPN=TYPE-C-31-D-15F', 'LCSC=C22464486', 'Datasheet=https://datasheet.lcsc.com/datasheet/pdf/7ff89d7c4e2c29635e603405f0d7cc7a.pdf'])
s.add('Interface_USB:CH224K', 'U1', 101.6, 78.74, 'CH224A', 'Package_SO:SSOP-10-1EP_3.9x4.9mm_P1mm_EP2.1x3.3mm',
      fields=['MPN=CH224A', 'LCSC=C42459160', 'Datasheet=https://www.wch-ic.com/downloads/CH224DS1_PDF.html'])
s.add('hubcraft:TPS56637', 'U2', 236.22, 71.12, 'TPS56637', 'hubcraft:VQFN-HR-10_3x3mm_TI_RPA0010A',
      fields=['MPN=TPS56637RPAR', 'LCSC=C841386', 'Datasheet=https://www.ti.com/lit/ds/symlink/tps56637.pdf'])
pp = [s.pin_port('U1', 10, 'PD_PG', 'output'), s.pin_port('U1', 2, 'PD_SCL', 'input'), s.pin_port('U1', 3, 'PD_SDA', 'bidirectional'),
      s.pin_port('U2', 4, 'BUCK_PG', 'output')]
s.hier('VIN_SENSE', 'output', 175.26, 74.93, 0)
s.hier('IREF', 'passive', 365.76, 93.98, 0); s.hier('ISENSE_RAIL', 'output', 386.08, 104.14, 0)
s.hier('VBUS_UP', 'input', 38.1, 165.1, 180); s.hier('FB_FAULT', 'output', 132.08, 182.88, 0); s.hier('FB_EN', 'bidirectional', 43.18, 226.06, 180)
s.flush()
for pin, name in pp: s.K(pin, net=name)
# The converter's input stands behind a ferrite bead: VBUS_PD on the socket's side, VIN on the converter's.
# Parts added after the EMC review have numbers from 200 on, so that no other part of the design is renumbered.
s.add('Device:FerriteBead', 'FB3', 154.94, 63.5, '120R 3.5A', 'Inductor_SMD:L_1206_3216Metric', rot=90)
s.K('FB3.2', 'U2.8', how='wires'); s.K('J1.A4', 'FB3.1', how='wires', via=[(66.04, 68.58), (66.04, 63.5)]); s.K('U1.8', 'J1.A4', how='wires', via=[(101.6, 63.5)]); s.K('U1.1', 'J1.A4', how='wires', via=[(104.14, 63.5)])
s.K('J1.A5', 'U1.7', how='wires'); s.K('J1.B5', 'U1.6', how='wires')
s.K('J1.A7', 'U1.5', how='wires'); s.K('J1.B7', 'J1.A7', how='wires')
s.K('J1.A6', 'U1.4', how='wires', via=[(73.66, 86.36), (73.66, 83.82)]); s.K('J1.B6', 'J1.A6', how='wires')
s.K('J1.A5', net='PD_CC1'); s.K('J1.B5', net='PD_CC2')
s.nc('J1.A8', 'J1.B8'); s.K('J1.A1', 'J1.SH', net='GND'); s.K('U1.11', net='GND')
s.K('U1.9', net='CFG1', how='labels')
hangcaps([(134.62, '1u', C6)], 63.5)
s.add('Device:D_Zener', 'D1', 144.78, 67.31, 'SMAJ24A', 'Diode_SMD:D_SMA', rot=270)
print('D1', [(p['number'], p['name'], p['x'], p['y']) for p in s.pins('D1')])
s.hang(['D1']); s.K('D1.2', net='GND')
ra = Rn(); s.add('Device:R', ra, 167.64, 67.31, '100k', R); rb = Rn(); s.add('Device:R', rb, 167.64, 77.47, '15k', R); s.hang([ra, rb])
s.K(ra + '.2', rb + '.1', how='wires'); s.K(rb + '.2', net='GND'); s.K(ra + '.2', net='VIN_SENSE', via=[(167.64, 74.93), (175.26, 74.93)])
flag(124.46, 58.42, 'U1.1', (124.46, 63.5))
s.K('FB3.1', net='VBUS_PD'); s.K('U2.8', net='VIN'); flag(213.36, 58.42, 'U2.8', (213.36, 63.5))
pull('56k', 127, 106.68, 'CFG1', 'GND'); pull('100k', 147.32, 106.68, '+3V3', 'PD_PG')
pull('5k1', 66.04, 121.92, 'PD_CC1', 'GND', dnp=True); pull('5k1', 81.28, 121.92, 'PD_CC2', 'GND', dnp=True)

# ---------------- 5 V converter
hangcaps([(182.88, '100n', C6), (190.5, '10u', C12), (198.12, '10u', C12)], 63.5)
s.add('Device:C_Polarized', 'C201', 205.74, 67.31, '47u', 'Capacitor_SMD:CP_Elec_6.3x5.7'); s.hang(['C201']); s.K('C201.2', net='GND')   # its own resistance damps the bead and the ceramic capacitors
s.K('U2.1', net='BUCK_EN', how='labels'); s.K('U2.10', net='BUCK_MODE', how='labels'); s.K('U2.2', net='BUCK_FB', how='labels')
s.nc('U2.5'); s.K('U2.3', 'U2.9', net='GND')
s.add('Device:L', 'L1', 269.24, 66.04, '3u3', 'Inductor_SMD:L_Changjiang_FXL0630', rot=90,
      fields=['MPN=FXL0630-3R3-M', 'LCSC=C167219', 'Datasheet=http://www.cjiang.com.cn/En_Pr_download_id_1495.html'])
s.add('Device:R', 'RS1', 345.44, 66.04, '0R01', 'hubcraft:R_Shunt_Vishay_WSL2512', rot=90)
s.K('U2.6', 'L1.1', how='wires'); s.K('L1.2', 'RS1.1', how='wires')
cb = Cn(); s.add('Device:C', cb, 256.54, 55.88, '100n', C6, rot=90)
s.add('Device:R', 'R201', 251.46, 48.26, '0R', R)      # slows the switch when more than 0 ohm
s.K('U2.7', net='BOOT', how='labels'); s.K('R201.1', net='BOOT', how='labels'); s.K('R201.2', cb + '.1', how='wires')
s.add('Device:R', 'R202', 302.26, 205.74, '2R2', 'Resistor_SMD:R_0603_1608Metric'); s.add('Device:C', 'C202', 302.26, 215.9, '1n', C6)   # snubber, not fitted
s.K('R202.1', net='BUCK_SW', how='labels'); s.K('R202.2', 'C202.1', how='wires'); s.K('C202.2', net='GND')
s.K(cb + '.2', 'U2.6', how='wires', via=[(260.35, 66.04)])
hangcaps([(281.94, '22u', C12), (289.56, '22u', C12), (297.18, '22u', C12)], 66.04)
rt = Rn(); s.add('Device:R', rt, 307.34, 69.85, '75k', R); rbb = Rn(); s.add('Device:R', rbb, 307.34, 80.01, '10k', R); s.hang([rt, rbb])
s.K(rt + '.2', rbb + '.1', how='wires'); s.K(rbb + '.2', net='GND'); s.K(rt + '.2', net='BUCK_FB', via=[(307.34, 77.47), (312.42, 77.47)])
cf = Cn(); s.add('Device:C', cf, 325.12, 69.85, '100p', C); s.hang([cf])
rf = Rn(); s.add('Device:R', rf, 325.12, 82.55, '20k', R); s.K(cf + '.2', rf + '.1', how='wires'); s.K(rf + '.2', net='BUCK_FB', how='labels')
s.K('L1.2', net='5V_RAW')
pwr('+5V', 368.3, 60.96, 'RS1.2', (368.3, 66.04)); flag(360.68, 60.96, 'RS1.2', (360.68, 66.04))
s.add('Amplifier_Current:INA199xxDCK', 'U4', 345.44, 86.36, 'INA213B', 'hubcraft:SC-70-6_TI_DCK', rot=270, mirror='y',
      fields=['MPN=INA213BIDCKR', 'LCSC=C2060842', 'Datasheet=https://www.ti.com/lit/ds/symlink/ina213.pdf'])
s.K('U4.4', 'RS1.1', how='wires', via=[(342.9, 73.66), (336.55, 73.66), (336.55, 66.04)])
s.K('U4.5', 'RS1.2', how='wires', via=[(347.98, 73.66), (354.33, 73.66), (354.33, 66.04)])
s.K('U4.3', net='+3V3'); cap('100n', 309.88, 105.41, '+3V3')
s.add('Device:R', 'R90', 355.6, 104.14, '100R', R, rot=90)
s.K('R90.2', net='ISENSE_RAIL')
hangcaps([(370.84, '10n', C)], 104.14)
s.cmd('tidy', show=False)
s.K('U4.6', 'R90.1', how='wires', via=[(345.44, 104.14)])
s.K('U4.1', net='IREF', via=[(355.6, 88.9), (355.6, 93.98), (365.76, 93.98)]); s.K('U4.2', net='GND')
pull('147k', 198.12, 111.76, 'VIN', 'BUCK_EN'); pull('24k9', 218.44, 111.76, 'BUCK_EN', 'GND')
pull('10k', 238.76, 111.76, 'BUCK_MODE', 'GND', dnp=True); pull('100k', 259.08, 111.76, '+3V3', 'BUCK_PG')

# ---------------- fallback from the upstream socket
s.add('Power_Management:BD2222G', 'U5', 96.52, 167.64, 'TPS2553', 'Package_TO_SOT_SMD:SOT-23-6', fields=['MPN=TPS2553DBVR', 'LCSC=C55266'])
s.K('U5.1', net='VBUS_UP')
hangcaps([(50.8, '100n', C)], 165.1)
rp = Rn(); s.add('Device:R', rp, 63.5, 168.91, '100k', R); rd = Rn(); s.add('Device:R', rd, 63.5, 179.07, '150k', R); s.hang([rp, rd])
s.K(rp + '.2', rd + '.1', how='wires'); s.K(rd + '.2', net='GND')
s.K('U5.3', rp + '.2', how='wires', via=[(78.74, 170.18), (78.74, 176.53), (63.5, 176.53)])
flag(43.18, 160.02, 'U5.1', (43.18, 165.1))
s.K('U5.6', net='5V_RAW', via=[(121.92, 165.1)])
ri = Rn(); s.add('Device:R', ri, 111.76, 173.99, '23k2', R); s.K('U5.5', ri + '.1', how='wires'); s.K(ri + '.2', net='GND')
s.K('U5.4', net='FB_FAULT', via=[(106.68, 170.18), (106.68, 182.88), (132.08, 182.88)]); s.K('U5.2', net='GND')
pull('100k', 152.4, 195.58, '+3V3', 'FB_FAULT')
s.K('U5.3', net='FB_SW_EN')
s.add('Transistor_FET:2N7002', 'Q1', 104.14, 208.28, '2N7002', 'Package_TO_SOT_SMD:SOT-23')
s.K('Q1.3', net='FB_SW_EN', how='labels'); s.K('Q1.2', net='GND'); s.K('Q1.1', net='PD_PRESENT', how='labels')
pull('100k', 45.72, 203.2, 'VBUS_PD', 'PD_PRESENT'); pull('100k', 71.12, 203.2, 'PD_PRESENT', 'GND')
r = Rn(); s.add('Device:R', r, 60.96, 226.06, '1k', R, rot=90); s.K(r + '.1', net='FB_EN'); s.K(r + '.2', net='FB_SW_EN', how='labels')

# ---------------- 3.3 V converter
s.add('Regulator_Switching:TLV62569DBV', 'U6', 220.98, 170.18, 'TLV62569', 'hubcraft:SOT-23-5_TI_DBV',
      fields=['MPN=TLV62569DBVR', 'LCSC=C141836', 'Datasheet=https://www.ti.com/lit/ds/symlink/tlv62569.pdf'])
s.add('Device:L', 'L2', 241.3, 167.64, '2u2', 'Inductor_SMD:L_Sunlord_MWSA0402S', rot=90)
s.K('U6.3', 'L2.1', how='wires')
s.K('U6.3', net='SW3'); s.K('U2.6', net='BUCK_SW')      # named for the board's net classes
pwr('+3V3', 289.56, 162.56, 'L2.2', (289.56, 167.64)); flag(281.94, 162.56, 'L2.2', (281.94, 167.64))
hangcaps([(254, '10u', C6)], 167.64)
rt = Rn(); s.add('Device:R', rt, 266.7, 171.45, '453k', R); rbb = Rn(); s.add('Device:R', rbb, 266.7, 181.61, '100k', R); s.hang([rt, rbb])
s.K(rt + '.2', rbb + '.1', how='wires'); s.K(rbb + '.2', net='GND'); s.K(rt + '.2', net='FB3', via=[(266.7, 179.07), (271.78, 179.07)])
s.K('U6.5', net='FB3', how='labels')
s.K('U6.4', 'U6.1', net='+5V'); s.K('U6.2', net='GND')
cap('10u', 198.12, 173.99, '+5V', C6)
n['f'] += 1; s.add('power:PWR_FLAG', '#FLG09', 160.02, 233.68); s.K('#FLG09.1', net='GND')
# --- test loops, not fitted: a place for a probe on every rail, and ground for its clip near each corner
s.cmd('text', 'Test loops, not fitted: one on each rail, four on ground', '--at', '40.64,231.14', '--size', '2', show=False)
LOOP = 'TestPoint:TestPoint_Keystone_5000-5004_Miniature'
# The value is the net, so that a list of the points reads as what they measure; the loop's colour is its part
# number in parts.py: white on the converter's 15 V input and on 5 V before the shunt, orange on 5 V, yellow on 3.3 V, black on ground.
LOOPS = ['VIN', '5V_RAW', '+5V', '+3V3'] + ['GND'] * 4
for i, net in enumerate(LOOPS):
    s.add('Connector:TestPoint', f'TP{i + 1}', 50.8 + 30.48 * i, 251.46, net, LOOP)
    s.K(f'TP{i + 1}.1', net=net, how=lab(net))

# The board's mounting holes, four at the corners and one or two at every USB socket: plated and on ground, so that the
# screws join the board's ground to the metal box beside every cable.
s.cmd('text', 'Protection at the power socket: the CC lines stand 24 V,\\nas the sink chip does, since VBUS is beside them in the plug', '--at', '195.58,200.66', '--size', '1.6', show=False)
for ref, x, net in (('D201', 200.66, 'PD_CC1'), ('D206', 220.98, 'PD_CC2')):
    s.add('Device:D_Zener', ref, x, 213.36, 'PESD24VS1UL', 'Diode_SMD:D_SOD-882', rot=270)
    s.K(ref + '.1', net=net, how='labels'); s.K(ref + '.2', net='GND')
s.K('J1.A6', net='PD_DP'); s.K('J1.A7', net='PD_DM')
s.add('Device:D_Zener_Dual_CommonAnode_KKA', 'D202', 259.08, 210.82, 'PESD5V0L2UM', 'Package_TO_SOT_SMD:SOT-883')
s.K('D202.1', net='PD_DP', how='labels'); s.K('D202.2', net='PD_DM', how='labels'); s.K('D202.3', net='GND')
s.cmd('text', 'Mounting holes, M3, on ground', '--at', '330.2,186.69', '--size', '2', show=False)
for i in range(15):
    s.add('Mechanical:MountingHole_Pad', f'H{i + 1}', 335.28 + 12.7 * (i % 5), 195.58 + 12.7 * (i // 5), 'M3', 'MountingHole:MountingHole_3.2mm_M3_Pad_TopBottom')
    s.K(f'H{i + 1}.1', net='GND')
s.finish()
