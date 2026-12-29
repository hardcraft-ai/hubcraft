from blk import *
s = Sheet('mcu', 'HubCraft: controller', 'A3')
C6 = 'Capacitor_SMD:C_0603_1608Metric'
n = {'r': 0, 'c': 0}
def Rn(): n['r'] += 1; return 'R%d' % n['r']
def Cn(): n['c'] += 1; return 'C%d' % n['c']
def lab(net): return None if net.startswith('+') or net == 'GND' else 'labels'
def pull(val, x, y, top, bot):
    r = Rn(); s.add('Device:R', r, x, y, val, R); s.K(r + '.1', net=top, how=lab(top)); s.K(r + '.2', net=bot, how=lab(bot)); return r
def cap(val, x, y, top, fp=None):
    c = Cn(); s.add('Device:C', c, x, y, val, fp or (C6 if val in ('4u7', '10u') else C)); s.K(c + '.1', net=top, how=lab(top)); s.K(c + '.2', net='GND'); return c

PIN = dict(PB9=1, PC10=2, PC11=3, PE4=4, PE5=5, PE6=6, PC12=7, PC13=8, PC14=9, PC15=10, VBAT=11, VREF=12, VDD=13, VSS=14, PF0=15, PF1=16, NRST=17,
           PF3=18, PF4=19, PF5=20, PC0=21, PC1=22, PC2=23, PC3=24, PA0=25, PA1=26, PA2=27, PA3=28, PA4=29, PA5=30, PA6=31, PA7=32, PC4=33, PC5=34,
           PB0=35, PB1=36, PB2=37, PF6=38, PF7=39, PE7=40, PE8=41, PE9=42, PE10=43, PE11=44, PE12=45, PE13=46, PE14=47, PE15=48, PB10=49, PB11=50,
           PB12=51, PB13=52, PB14=53, PB15=54, PA8=55, PA9=56, PC6=57, PC7=58, PD8=59, PD9=60, PD10=61, PD11=62, VSS2=63, VDDIO2=64, PD12=65, PD13=66,
           PD14=67, PD15=68, PA10=69, PA11=70, PA12=71, PF8=72, PA13=73, PA14=74, PA15=75, PC8=76, PC9=77, PD0=78, PD1=79, PD2=80, PD3=81, PD4=82,
           PD5=83, PD6=84, PD7=85, PF9=86, PF10=87, PF11=88, PF12=89, PF13=90, PB3=91, PB4=92, PB5=93, PE0=94, PE1=95, PE2=96, PE3=97, PB6=98, PB7=99, PB8=100)
USE = {  # pin: (net, kind)   kind: i input of the sheet, o output, b both ways, p passive, l a name inside the sheet
 'PA0': ('P1_ISENSE', 'i'), 'PA1': ('P2_ISENSE', 'i'), 'PA3': ('P3_ISENSE', 'i'), 'PA4': ('P4_ISENSE', 'i'), 'PA5': ('P5_ISENSE', 'i'),
 'PA7': ('P6_ISENSE', 'i'), 'PB0': ('P7_ISENSE', 'i'), 'PB1': ('ISENSE_RAIL', 'i'), 'PB2': ('IREF', 'p'), 'PB10': ('VSENSE_MUX', 'l'),
 'PB11': ('VIN_SENSE', 'i'), 'PB12': ('CC1_ADC', 'l'), 'PC4': ('CC2_ADC', 'l'),
 'PA2': ('MUX_A', 'l'), 'PA6': ('MUX_B', 'l'), 'PA8': ('MUX_C', 'l'),
 'PA9': ('CONSOLE_TX', 'l'), 'PA10': ('CONSOLE_RX', 'l'), 'PA11': ('MCU_USB_DM', 'b'), 'PA12': ('MCU_USB_DP', 'b'),
 'PA13': ('SWDIO', 'l'), 'PA14': ('SWCLK', 'l'), 'PA15': ('VBUS_DET', 'i'),
 'PB3': ('HUB4_SCL', 'o'), 'PB4': ('HUB4_SDA', 'b'), 'PB8': ('HUB7_SCL', 'o'), 'PB9': ('HUB7_SDA', 'b'),
 'PB5': ('P7_LED_R', 'o'), 'PB13': ('P3_LED_G', 'o'), 'PB14': ('P3_LED_R', 'o'), 'PB15': ('STATUS_LED', 'l'),
 'PC0': ('PD_SCL', 'o'), 'PC1': ('PD_SDA', 'b'), 'PC2': ('HUB7_RESET_N', 'o'), 'PC3': ('HUB4_RESET_N', 'o'),
 'PC6': ('P7_TX', 'o'), 'PC7': ('P7_RX', 'i'), 'PC8': ('P4_LED_G', 'o'), 'PC9': ('P4_LED_R', 'o'), 'PC10': ('P5_LED_G', 'o'),
 'PC11': ('P5_LED_R', 'o'), 'PC12': ('P6_LED_G', 'o'), 'PC13': ('HUB7_HS_IND', 'i'), 'PC14': ('HUB7_SUSP_IND', 'i'), 'PC15': ('FB_FAULT', 'i'),
 'PD2': ('FB_EN', 'b'), 'PD4': ('P6_LED_R', 'o'), 'PD5': ('P1_TX', 'o'), 'PD6': ('P1_RX', 'i'), 'PD7': ('P7_LED_G', 'o'),
 'PD8': ('P2_TX', 'o'), 'PD9': ('P2_RX', 'i'),
 'PD10': ('P1_DISCH', 'o'), 'PD11': ('P2_DISCH', 'o'), 'PD12': ('P3_DISCH', 'o'), 'PD13': ('P4_DISCH', 'o'), 'PD14': ('P5_DISCH', 'o'),
 'PD15': ('P6_DISCH', 'o'), 'PE7': ('P7_DISCH', 'o'),
 'PE0': ('P1_EN', 'b'), 'PE1': ('P2_EN', 'b'), 'PE2': ('P3_EN', 'b'), 'PE3': ('P4_EN', 'b'), 'PE4': ('P5_EN', 'b'), 'PE5': ('P6_EN', 'b'), 'PE6': ('P7_EN', 'b'),
 'PE8': ('P3_TX', 'o'), 'PE9': ('P3_RX', 'i'), 'PE10': ('P4_TX', 'o'), 'PE11': ('P4_RX', 'i'),
 'PE12': ('P1_LED_G', 'o'), 'PE13': ('P1_LED_R', 'o'), 'PE14': ('P2_LED_G', 'o'), 'PE15': ('P2_LED_R', 'o'),
 'PF0': ('PD_PG', 'i'), 'PF1': ('BUCK_PG', 'i'), 'NRST': ('NRST', 'l'), 'PF3': ('P1_OCS_N', 'i'), 'PF4': ('P6_TX', 'o'), 'PF5': ('P6_RX', 'i'),
 'PF6': ('P2_OCS_N', 'i'), 'PF7': ('P3_OCS_N', 'i'), 'PF8': ('P4_OCS_N', 'i'), 'PF9': ('P5_TX', 'o'), 'PF10': ('P5_RX', 'i'),
 'PF11': ('P5_OCS_N', 'i'), 'PF12': ('P6_OCS_N', 'i'), 'PF13': ('P7_OCS_N', 'i'), 'VREF': ('VREF', 'l'),
}
SH = {'i': 'input', 'o': 'output', 'b': 'bidirectional', 'p': 'passive'}
s.add('MCU_ST_STM32G0:STM32G0B1VETx', 'U1', 200.66, 152.4, 'STM32G0B1VET6', 'Package_QFP:LQFP-100_14x14mm_P0.5mm',
      fields=['MPN=STM32G0B1VET6', 'LCSC=C2829192', 'Datasheet=https://www.st.com/resource/en/datasheet/stm32g0b1ce.pdf'])
s.add('Analog_Switch:CD4051B', 'U3', 320.04, 114.3, 'SN74LV4051A', 'hubcraft:TSSOP-16_4.4x5mm_P0.65mm_TI_PW',
      fields=['MPN=SN74LV4051APWR', 'LCSC=C7793', 'Datasheet=https://www.ti.com/lit/ds/symlink/sn74lv4051a.pdf'])
print('U3', [(p['number'], p['name'], p['x'], p['y'], p['out'][0]) for p in s.pins('U3')])
pp = []; loc = []
for name, (net, kind) in USE.items():
    if kind == 'l': loc.append((f'U1.{PIN[name]}', net))
    else: pp.append(s.pin_port('U1', PIN[name], net, SH[kind]))
for i, pin in enumerate((13, 14, 15, 12, 1, 5, 2)):
    pp.append(s.pin_port('U3', pin, f'P{i+1}_VSENSE', 'input'))
s.hier('UP_CC1', 'input', 298.45, 195.58, 180); s.hier('UP_CC2', 'input', 298.45, 215.9, 180)
s.flush()
for pin, name in pp: s.K(pin, net=name)
for pin, name in loc: s.K(pin, net=name, how='labels')
s.nc(*['U1.%d' % PIN[p] for p in ('PC5', 'PB6', 'PB7', 'PD0', 'PD1')])
s.K('U1.%d' % PIN['PD3'], net='GND')
s.K('U1.14', 'U1.63', net='GND')
s.K('U1.11', 'U1.13', 'U1.64', net='+3V3')
cap('100n', 177.8, 46.99, '+3V3'); cap('4u7', 185.42, 46.99, '+3V3'); cap('100n', 215.9, 46.99, '+3V3'); cap('4u7', 223.52, 46.99, '+3V3')

# --- multiplexer of the port voltages
s.K('U3.4', net='RAIL_VSENSE', how='labels')
s.K('U3.3', net='VSENSE_MUX', how='labels')
s.K('U3.11', net='MUX_A', how='labels'); s.K('U3.10', net='MUX_B', how='labels'); s.K('U3.9', net='MUX_C', how='labels')
s.K('U3.6', net='GND'); s.K('U3.8', 'U3.7', net='GND'); s.K('U3.16', net='+3V3')
cap('100n', 337.82, 86.36, '+3V3'); cap('1n', 289.56, 86.36, 'VSENSE_MUX')
pull('100k', 289.56, 147.32, 'MUX_A', 'GND'); pull('100k', 304.8, 147.32, 'MUX_B', 'GND'); pull('100k', 320.04, 147.32, 'MUX_C', 'GND')
ra = Rn(); s.add('Device:R', ra, 370.84, 154.94, '10k', R); rb = Rn(); s.add('Device:R', rb, 370.84, 165.1, '10k', R)
s.K(ra + '.1', net='+5V'); s.K(ra + '.2', rb + '.1', how='wires'); s.K(rb + '.2', net='GND')
s.K(ra + '.2', net='RAIL_VSENSE', via=[(370.84, 160.02), (378.46, 160.02)])
# --- CC lines of the upstream socket into the ADC
for i, y in ((1, 195.58), (2, 215.9)):
    r = Rn(); s.add('Device:R', r, 317.5, y, '10k', R, rot=90)
    s.K(r + '.1', net=f'UP_CC{i}')
    s.K(r + '.2', net=f'CC{i}_ADC', via=[(350.52, y)])
    c = Cn(); s.add('Device:C', c, 332.74, y + 3.81, '100n', C); s.hang([c]); s.K(c + '.2', net='GND')

# --- reference, and the amplifiers' zero level
s.add('Reference_Voltage:REF3030', 'U2', 60.96, 50.8, 'REF3030', 'hubcraft:SOT-23_TI_DBZ',
      fields=['MPN=REF3030AIDBZR', 'LCSC=C38423', 'Datasheet=https://www.ti.com/lit/ds/symlink/ref30.pdf'])
s.K('U2.2', net='VREF', via=[(101.6, 50.8)])
ca, cb = Cn(), Cn(); s.add('Device:C', ca, 78.74, 54.61, '100n', C); s.add('Device:C', cb, 88.9, 54.61, '1u', C); s.hang([ca, cb])
s.K(ca + '.2', net='GND'); s.K(cb + '.2', net='GND')
s.K('U2.1', net='+3V3'); s.K('U2.3', net='GND'); cap('1u', 40.64, 46.99, '+3V3')
rt = Rn(); s.add('Device:R', rt, 127, 46.99, '3k0', R); rb = Rn(); s.add('Device:R', rb, 127, 59.69, '100R', R)
s.K(rt + '.1', net='VREF', how='labels'); s.K(rt + '.2', rb + '.1', how='wires'); s.K(rb + '.2', net='GND')
s.K(rt + '.2', net='IREF', via=[(127, 53.34), (137.16, 53.34)])
c = Cn(); s.add('Device:C', c, 116.84, 59.69, '1u', C); s.K(c + '.1', rb + '.1', how='wires'); s.K(c + '.2', net='GND')

# --- debug: SWD header, reset button, console
s.add('Connector:Conn_ARM_JTAG_SWD_10', 'J1', 55.88, 114.3, 'SWD', 'hubcraft:PinHeader_2x05_P1.27mm_Samtec_FTSH-105-01-DV-K')
s.K('J1.10', net='NRST', how='labels'); s.K('J1.4', net='SWCLK', how='labels'); s.K('J1.2', net='SWDIO', how='labels')
s.nc('J1.6', 'J1.8', 'J1.7'); s.K('J1.1', net='+3V3'); s.K('J1.3', 'J1.9', net='GND')
s.add('Switch:SW_Push', 'SW1', 55.88, 152.4, 'RESET', 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A')
s.K('SW1.2', net='NRST', how='labels'); s.K('SW1.1', net='GND'); cap('100n', 86.36, 156.21, 'NRST')
s.add('Connector:Conn_01x03_Pin', 'J2', 109.22, 187.96, 'CONSOLE', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', mirror='y')
r1 = Rn(); s.add('Device:R', r1, 55.88, 185.42, '330R', R, rot=90); r2 = Rn(); s.add('Device:R', r2, 83.82, 187.96, '330R', R, rot=90)
s.K(r1 + '.1', net='CONSOLE_TX', how='labels'); s.K(r1 + '.2', 'J2.1', how='wires')
s.K(r2 + '.1', net='CONSOLE_RX', how='labels'); s.K(r2 + '.2', 'J2.2', how='wires'); s.K('J2.3', net='GND')
r = Rn(); s.add('Device:R', r, 55.88, 215.9, '330R', R, rot=90); s.add('Device:LED', 'D1', 71.12, 215.9, 'blue', 'LED_SMD:LED_0603_1608Metric', rot=180)
s.K(r + '.1', net='STATUS_LED', how='labels'); s.K(r + '.2', 'D1.2', how='wires'); s.K('D1.1', net='GND')

# --- logic analyser headers, not fitted: two ports of four channels, a ground pin beside each signal.
# The first port carries the two buses to the hub chips, the second the bus to the charger's controller,
# the converter's power-good line and the seven-port hub's reset: what start-up looks like, in order.
s.cmd('text', 'Logic analyser headers (2x4, 2.54 mm), not fitted', '--at', '40.64,238.76', '--size', '2', show=False)
LOGIC = [('J21', 'Logic A', 55.88, ['HUB7_SCL', 'HUB7_SDA', 'HUB4_SCL', 'HUB4_SDA'], 0),
         ('J22', 'Logic B', 127.0, ['PD_SCL', 'PD_SDA', 'BUCK_PG', 'HUB7_RESET_N'], 4)]
for ref, val, x, nets, first in LOGIC:
    s.add('Connector_Generic:Conn_02x04_Odd_Even', ref, x, 259.08, val, 'hubcraft:Logic_2x04_P2.54mm_Vertical',
          fields=[f'CH{7 - 2 * i}={first + i}' for i in range(4)] + [f'SALEAE=SALEAE D{first}-D{first + 3}'])
    for i, net in enumerate(nets): s.K(f'{ref}.{7 - 2 * i}', net=net, how='labels')
    s.K(*[f'{ref}.{p}' for p in (2, 4, 6, 8)], net='GND')
# Parts added after the EMC review have numbers from 200 on, so that no other part of the design is renumbered.
s.K('J2.1', net='CONSOLE_TX_H'); s.K('J2.2', net='CONSOLE_RX_H')
for ref, x, y, a, b in (('D204', 121.92, 210.82, 'CONSOLE_RX_H', 'CONSOLE_TX_H'), ('D205', 116.84, 114.3, 'SWDIO', 'SWCLK')):
    s.add('Device:D_Zener_Dual_CommonAnode_KKA', ref, x, y, 'PESD5V0L2UM', 'Package_TO_SOT_SMD:SOT-883')
    s.K(ref + '.1', net=a, how='labels'); s.K(ref + '.2', net=b, how='labels'); s.K(ref + '.3', net='GND')
def cap2(ref, val, x, y, top):
    s.add('Device:C', ref, x, y, val, C); s.K(ref + '.1', net=top, how=lab(top)); s.K(ref + '.2', net='GND')
cap2('C207', '100n', 106.68, 156.21, 'NRST'); cap2('C208', '100n', 241.3, 46.99, '+5V')
s.finish()
