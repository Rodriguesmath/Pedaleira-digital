#!/usr/bin/env python3
"""Posicionamento da PCB MVP Rev. A (coordenadas KiCad em mm, centroide dos pads).

Placa 145 x 95 mm centrada em (100, 100), igual a placa interna do gabinete
(output/ENTREGA_DISCIPLINA/modelo_3d/README_3D.md): standoffs M3 em (+-64, +-38).
Conversao gabinete -> KiCad: x = 100 + Xgab, y = 100 - Ygab (traseira = topo).

Regioes:
- traseira-centro: WeAct STM32H723 (USB-C para a traseira, Xgab = 0);
- traseira-direita: ESP32 DevKit (USB para a traseira, Xgab = +45);
- traseira-esquerda: alimentacao 12 V, CW7805, J5 e referencia VREF_OP;
- meio-esquerda: conectores do painel (chaves e LEDs) e resistores dos LEDs;
- frente-centro: adaptador do CS4272 (linha digital voltada ao STM32);
- frente-esquerda: rede de entrada do ADC, bias do ADC, filtro de saida e J3;
- frente-direita: J2, protecao de entrada, TL072 U1/U3 e redes associadas.
"""

BOARD = (27.5, 52.5, 172.5, 147.5)  # x0, y0, x1, y1
MOUNT_HOLES = [(36.0, 62.0), (164.0, 62.0), (36.0, 138.0), (164.0, 138.0)]

# ref: (x, y, rot_graus).  Rotacao KiCad: positiva = anti-horaria na tela.
# Para pecas de 2 pinos: 0 = pino 1 a esquerda, 90 = pino 1 embaixo,
# 180 = pino 1 a direita, 270 = pino 1 em cima.
PLACE = {
    # ---------------- modulos ----------------
    'H_STM32': (100.0, 81.5, 180),
    'H_ESP32': (145.0, 72.4, 180),
    # ---------------- alimentacao (traseira-esquerda) ----------------
    'PSU_12V': (52.0, 57.5, 0),
    'D1': (64.5, 57.5, 0),
    'C33': (73.0, 62.5, 0),
    'C21': (46.5, 68.5, 90),
    'U5': (55.0, 68.5, 0),
    'C22': (63.5, 68.5, 90),
    'D8': (55.0, 74.0, 180),
    'R21': (55.0, 78.0, 0),
    'C37': (70.5, 74.5, 0),
    'J5': (72.0, 83.0, 0),
    'R22': (44.5, 83.0, 0),
    'R23': (44.5, 87.0, 0),
    'C39': (55.0, 83.0, 0),
    'C38': (63.0, 88.0, 0),
    # ---------------- painel (meio-esquerda) ----------------
    'SW1': (34.5, 97.0, 90),
    'SW2': (43.5, 97.0, 90),
    'SW3': (52.5, 97.0, 90),
    'SW4': (61.5, 97.0, 90),
    'D2': (35.0, 105.0, 90),
    'D3': (42.5, 105.0, 90),
    'D4': (50.0, 105.0, 90),
    'D5': (57.5, 105.0, 90),
    'R_D2': (73.0, 94.0, 0),
    'R_D3': (73.0, 98.0, 0),
    'R_D4': (73.0, 102.0, 0),
    'R_D5': (73.0, 106.0, 0),
    # ---------------- UART (canal STM32 / ESP32) ----------------
    'R_UTX': (123.6, 68.0, 90),
    'R_URX': (127.6, 68.0, 90),
    # ---------------- codec (frente-centro) ----------------
    'U2': (100.49, 128.62, 270),
    'C27': (87.0, 117.7, 0),
    'C25': (95.0, 117.7, 0),
    'C26': (103.0, 117.7, 0),
    'C28': (111.0, 117.7, 0),
    'R11': (73.0, 112.0, 0),
    'R12': (73.0, 116.0, 0),
    'R13': (73.0, 120.0, 0),
    'R14': (123.0, 108.0, 90),
    'C15': (84.0, 142.5, 90),
    'C14': (88.0, 142.5, 90),
    'C34': (92.5, 142.5, 90),
    'C23': (97.0, 142.5, 90),
    'C24': (101.0, 142.5, 90),
    'C13': (105.0, 142.5, 90),
    'C12': (110.5, 142.5, 0),
    # ---------------- entrada do ADC e bias (frente-esquerda) ----------------
    'C20': (74.5, 128.5, 0),
    'C35': (74.5, 132.5, 0),
    'C36': (74.5, 136.5, 0),
    'R15': (74.0, 140.8, 0),
    'R16': (74.0, 144.8, 0),
    'C2': (64.0, 125.0, 0),
    'C16': (64.0, 130.5, 0),
    'R10': (62.0, 135.5, 0),
    'R27': (52.0, 140.5, 0),
    'R28': (52.0, 144.5, 0),
    'C40': (52.0, 133.5, 0),
    'C41': (52.0, 128.0, 0),
    # ---------------- filtro de saida e J3 (frente-esquerda) ----------------
    'J3': (31.0, 118.0, 0),
    'R4': (44.5, 113.0, 0),
    'C4': (44.5, 117.0, 0),
    'R5': (56.5, 113.0, 0),
    'C6': (56.5, 117.0, 0),
    'C5': (56.5, 121.5, 0),
    'R6': (44.5, 121.5, 0),
    # ---------------- frente-direita: entrada, U1, U3 ----------------
    'J2': (170.0, 112.0, 0),
    'C1': (165.5, 117.5, 90),
    'R26': (165.5, 126.0, 90),
    'D6': (155.0, 111.0, 0),
    'D13': (155.0, 115.0, 0),
    'D7': (155.0, 119.0, 0),
    'D14': (155.0, 123.0, 0),
    'R3': (155.0, 127.0, 0),
    'U1': (142.0, 118.0, 180),
    'U3': (142.0, 135.0, 180),
    'C29': (142.0, 110.3, 0),
    'C30': (135.0, 104.5, 0),
    'C31': (142.0, 126.5, 0),
    'C32': (156.0, 131.5, 0),
    'R17': (152.5, 136.5, 0),
    'C18': (152.5, 140.5, 0),
    'R18': (152.5, 144.5, 0),
    'R24': (131.5, 128.5, 0),
    'R19': (131.5, 132.5, 0),
    'C19': (131.5, 136.5, 0),
    'R20': (131.5, 140.5, 0),
    'R1': (131.5, 112.0, 0),
    'R2': (131.5, 116.0, 0),
    'R7': (131.5, 120.0, 0),
    'R8': (131.5, 124.0, 0),
    'C10': (117.3, 142.5, 0),
    'C11': (123.1, 142.5, 0),
}

# Area sem cobre sob a antena do ESP32 (lado oposto ao USB, apos rotacao 180).
ESP_ANTENNA_KEEPOUT = (130.4, 93.6, 159.6, 100.8)
