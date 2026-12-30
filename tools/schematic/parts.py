# What is bought for each part the build scripts add without an order number of their own.
# Keyed by (value, footprint): the fields that go on the symbol. lib.add and Sheet.add look every part up here,
# so a part's number is said once, for every sheet. "dnp" marks a part the assembly house does not fit.
R4 = 'Resistor_SMD:R_0402_1005Metric'; C4 = 'Capacitor_SMD:C_0402_1005Metric'
C6 = 'Capacitor_SMD:C_0603_1608Metric'; C12 = 'Capacitor_SMD:C_1206_3216Metric'
LED = 'LED_SMD:LED_0603_1608Metric'; HDR3 = 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'
WSL = 'Datasheet=https://www.vishay.com/docs/30100/wsl.pdf'

BUY = {
    # chosen one by one (docs/plan.md says why)
    ('0R04', 'hubcraft:R_Shunt_Vishay_WSL1206'): ['MPN=WSL1206R0400FEA', 'LCSC=C499497', WSL],
    ('0R01', 'hubcraft:R_Shunt_Vishay_WSL2512'): ['MPN=WSL2512R0100FEA', 'LCSC=C844901', WSL],
    ('100u', 'Capacitor_SMD:CP_Elec_6.3x5.4'): ['MPN=RVT1C101M0605', 'LCSC=C72475'],
    ('2N7002', 'Package_TO_SOT_SMD:SOT-23'): ['MPN=2N7002', 'LCSC=C8545'],
    ('SMAJ24A', 'Diode_SMD:D_SMA'): ['MPN=SMAJ24A', 'LCSC=C148222'],
    ('USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6'): ['MPN=USBLC6-2SC6', 'LCSC=C7519',
                                                    'Datasheet=https://www.st.com/resource/en/datasheet/usblc6-2.pdf',
                                                    # JLCPCB's library draws it a quarter turn from the board's
                                                    'JLCPCB Rotation Offset=270'],
    ('600R 1.3A', 'hubcraft:L_0603_Murata_BLM18'): ['MPN=BLM18KG601SN1D', 'LCSC=C85833'],
    ('2u2', 'Inductor_SMD:L_Sunlord_MWSA0402S'): ['MPN=MWSA0402S-2R2MT', 'LCSC=C408335'],
    ('RESET', 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A'): ['MPN=TS-1187A-B-A-B', 'LCSC=C318884'],
    ('green', LED): ['MPN=KT-0603G', 'LCSC=C12624'],
    ('red', LED): ['MPN=KT-0603R', 'LCSC=C2286'],
    ('blue', LED): ['MPN=KT-0603B', 'LCSC=C2288'],
    # plain resistors and capacitors: what the assembly house stocks, a basic part where it has one
    ('100k', R4): ['MPN=0402WGF1003TCE', 'LCSC=C25741'], ('10k', R4): ['MPN=0402WGF1002TCE', 'LCSC=C25744'],
    ('1k', R4): ['MPN=0402WGF1001TCE', 'LCSC=C11702'], ('330R', R4): ['MPN=0402WGF3300TCE', 'LCSC=C25104'],
    ('100R', R4): ['MPN=0402WGF1000TCE', 'LCSC=C25076'], ('5k1', R4): ['MPN=0402WGF5101TCE', 'LCSC=C25905'],
    ('12k', R4): ['MPN=0402WGF1202TCE', 'LCSC=C25752'], ('15k', R4): ['MPN=0402WGF1502TCE', 'LCSC=C25756'],
    ('20k', R4): ['MPN=0402WGF2002TCE', 'LCSC=C25765'], ('56k', R4): ['MPN=0402WGF5602TCE', 'LCSC=C25796'],
    ('75k', R4): ['MPN=0402WGF7502TCE', 'LCSC=C25798'], ('150k', R4): ['MPN=0402WGF1503TCE', 'LCSC=C25755'],
    ('1M', R4): ['MPN=0402WGF1004TCE', 'LCSC=C26083'],
    ('23k2', R4): ['MPN=GR0402F23K2TAG00', 'LCSC=C49655288'], ('24k9', R4): ['MPN=RC-02K2492FT', 'LCSC=C324780'],
    ('147k', R4): ['MPN=SCR0402F147K', 'LCSC=C3015895'], ('453k', R4): ['MPN=SCR0402F453K', 'LCSC=C3015914'],
    ('3k0', R4): ['MPN=RCT023KFLF', 'LCSC=C173561'],
    ('150R', 'Resistor_SMD:R_1206_3216Metric'): ['MPN=1206W4J0151T5E', 'LCSC=C25353'],
    ('100n', C4): ['MPN=CL05B104KO5NNNC', 'LCSC=C1525'], ('10n', C4): ['MPN=CL05B103KB5NNNC', 'LCSC=C15195'],
    ('1n', C4): ['MPN=0402B102K500NT', 'LCSC=C1523'], ('100p', C4): ['MPN=0402CG101J500NT', 'LCSC=C1546'],
    ('20p', C4): ['MPN=0402CG200J500NT', 'LCSC=C1554'], ('1u', C4): ['MPN=CL05A105KA5NQNC', 'LCSC=C52923'],
    ('100n', C6): ['MPN=CC0603KRX7R9BB104', 'LCSC=C14663'],      # 50 V: the ones on the 15 V input and the boot capacitor
    ('1u', C6): ['MPN=CL10A105KB8NNNC', 'LCSC=C15849'],          # 50 V
    ('4u7', C6): ['MPN=CL10A475KO8NNNC', 'LCSC=C19666'],         # 16 V
    ('10u', C6): ['MPN=CL10A106KP8NNNC', 'LCSC=C19702'],         # 10 V: on 5 V and 3.3 V only
    ('10u', C12): ['MPN=CL31A106KBHNNNE', 'LCSC=C13585'],        # 50 V: the converter's input
    ('22u', C12): ['MPN=CL31A226KPHNNNE', 'LCSC=C5672'],         # 10 V: the converter's 5 V output
    # after the EMC review
    ('120R 3.5A', 'Inductor_SMD:L_1206_3216Metric'): ['MPN=BLM31PG121SN1L', 'LCSC=C85841'],
    ('47u', 'Capacitor_SMD:CP_Elec_6.3x5.7'): ['MPN=FZ47UF35V90RV0143', 'LCSC=C5155337'],      # 35 V
    ('PESD5V0L2UM', 'Package_TO_SOT_SMD:SOT-883'): ['MPN=PESD5V0L2UM,315', 'LCSC=C552559', 'Datasheet=https://assets.nexperia.com/documents/data-sheet/PESD5V0L2UM.pdf'],
    ('PESD24VS1UL', 'Diode_SMD:D_SOD-882'): ['MPN=PESD24VS1UL,315', 'LCSC=C477994', 'Datasheet=https://assets.nexperia.com/documents/data-sheet/PESD24VS1UL.pdf'],
    ('0R', R4): ['MPN=0402WGF0000TCE', 'LCSC=C17168'], ('0R', 'hubcraft:R_0402_Link'): ['MPN=0402WGF0000TCE', 'LCSC=C17168'],
    ('DLW21SN900', 'hubcraft:L_CommonModeChoke_Murata_DLW21S_OverLinks'): ['MPN=DLW21SN900SQ2L', 'LCSC=C97856', 'dnp'],
    ('2R2', 'Resistor_SMD:R_0603_1608Metric'): ['dnp'], ('1n', C6): ['dnp'],      # snubber: values from the first measurement
    # fitted by hand where they are wanted: plain 2.54 mm pin headers
    ('SWD', 'hubcraft:PinHeader_2x05_P1.27mm_Samtec_FTSH-105-01-DV-K'): ['MPN=FTSH-105-01-L-DV-K', 'LCSC=C5155080', 'Datasheet=https://suddendocs.samtec.com/catalog_english/ftsh_smt.pdf'],
    ('UART', HDR3): ['dnp'],
    ('CONSOLE', HDR3): ['dnp'],
    # for the boards that are measured: logic analyser headers and test loops, soldered in by hand
    ('Logic A', 'hubcraft:Logic_2x04_P2.54mm_Vertical'): ['dnp'],
    ('Logic B', 'hubcraft:Logic_2x04_P2.54mm_Vertical'): ['dnp'],
    ('GND', 'TestPoint:TestPoint_Keystone_5000-5004_Miniature'): ['MPN=5001', 'Manufacturer=Keystone', 'dnp'],    # black loop
    ('VIN', 'TestPoint:TestPoint_Keystone_5000-5004_Miniature'): ['MPN=5002', 'Manufacturer=Keystone', 'dnp'],    # white loop
    ('5V_RAW', 'TestPoint:TestPoint_Keystone_5000-5004_Miniature'): ['MPN=5002', 'Manufacturer=Keystone', 'dnp'],    # white loop
    ('+5V', 'TestPoint:TestPoint_Keystone_5000-5004_Miniature'): ['MPN=5003', 'Manufacturer=Keystone', 'dnp'],    # orange loop
    ('+3V3', 'TestPoint:TestPoint_Keystone_5000-5004_Miniature'): ['MPN=5004', 'Manufacturer=Keystone', 'dnp'],    # yellow loop
}

def buy(value, footprint, fields):
    """The fields to put on a part, and whether it is left unfitted: what the script gave, then what BUY adds."""
    out = list(fields); have = {f.split('=', 1)[0] for f in out}; dnp = False
    for f in BUY.get((value, footprint), ()):
        if f == 'dnp': dnp = True
        elif f.split('=', 1)[0] not in have: out.append(f)
    return out, dnp
