#!/usr/bin/env python3
"""Mapeamento de footprints KiCad 10 para o MVP Rev. A (PCB fresada em CNC Bungard CCD).

Fonte eletrica: docs/hardware/mvp_revA/circuito_mvp_revA.json.
Fontes das dimensoes dos modulos: ver README.md desta pasta.
"""

# Pino do modelo JSON -> pad do footprint, quando diferem.
# Diodos KiCad: pad 1 = catodo (K); no modelo pino 1 = anodo (A).
PAD_SWAP_AK = {'1': '2', '2': '1'}

R_AXIAL = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal'
C_DISC = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
D_DO41 = 'Diode_THT:D_DO-41_SOD81_P7.62mm_Horizontal'
HDR2 = 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical'
HDR3 = 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'

# Eletroliticos: diametro tipico para o valor/tensao da BOM; conferir com as pecas compradas.
CP_BY_VALUE = {
    '10 uF': 'Capacitor_THT:CP_Radial_D5.0mm_P2.00mm',
    '47 uF': 'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm',
    '100 uF': 'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm',
    '220 uF': 'Capacitor_THT:CP_Radial_D8.0mm_P3.50mm',
    '470 uF': 'Capacitor_THT:CP_Radial_D10.0mm_P5.00mm',
    '1000 uF': 'Capacitor_THT:CP_Radial_D10.0mm_P5.00mm',
}

BY_KIND = {
    'R': R_AXIAL,
    'C': C_DISC,
    'D': D_DO41,
    'OP': 'Package_DIP:DIP-8_W7.62mm_Socket',
    'REG': 'Package_TO_SOT_THT:TO-220-3_Vertical',  # 1=IN 2=GND 3=OUT (serie 7805)
    'LINK': HDR2,
    'PSU': 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
    'CODEC': 'Package_DIP:DIP-28_W15.24mm_Socket',  # adaptador TSSOP-28 -> DIP-28 600 mil
    'LED': HDR2,  # LED no painel: header 1=A (+), 2=K
    'J': HDR2,    # jack P10 na lateral: header 1=sinal, 2=GND
    'SW': HDR3,   # MTS-102 no painel: header 1=C, 2=pino 1 (GND), 3=pino 2 (NC)
}

# Footprints proprios gerados por build_pcb.py (biblioteca pedaleira_mvp.pretty).
BY_REF = {
    'H_STM32': 'pedaleira_mvp:WeAct_MiniSTM32H7xx_V1.2_Socket',
    'H_ESP32': 'pedaleira_mvp:ESP32_DOIT_DevKit_V1_30pin_Socket',
}

PAD_MAP_BY_KIND = {
    'D': PAD_SWAP_AK,
    'SW': {'C': '1', '1': '2', '2': '3'},
}


def footprint_for(comp):
    """Retorna (footprint 'lib:nome', mapa pino_modelo -> pad)."""
    ref, kind = comp['ref'], comp['kind']
    if ref in BY_REF:
        return BY_REF[ref], {}
    if kind == 'CP':
        return CP_BY_VALUE[comp['value']], {}
    return BY_KIND[kind], PAD_MAP_BY_KIND.get(kind, {})
