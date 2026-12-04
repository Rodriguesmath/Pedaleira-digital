# PCB — Pedaleira Digital MVP Rev. A

Placa de 145 × 95 mm, 2 faces, para fresagem na **CNC Bungard CCD** do laboratório.
É gerada a partir do modelo elétrico canônico [`../circuito_mvp_revA.json`](../circuito_mvp_revA.json), com os mesmos 92 componentes e as mesmas redes do esquemático MVP Rev. A.

> **Atenção:** [`docs/escopo.md`](../../../escopo.md) e o RNF05 de [`docs/requisitos.md`](../../../requisitos.md) ainda dizem que não haverá PCB e que o circuito vai em placa perfurada. A fresagem em laboratório não é PCB industrial, mas esses textos precisam ser atualizados pela equipe.

## Arquivos (em `output/MVP_REVA/pcb/`)

| Arquivo | Uso |
|---|---|
| `pedaleira_mvp_revA.kicad_pro` / `.kicad_pcb` | Projeto KiCad 10 editável |
| `pedaleira_mvp.pretty/` | Footprints próprios dos soquetes da WeAct e do ESP32 |
| `fab/*-B_Cu.gbr`, `fab/*-F_Cu.gbr` | Cobre de baixo e de cima (Gerber RS-274X) |
| `fab/*-Edge_Cuts.gbr` | Contorno da placa |
| `fab/*.drl` + `*-drl_map.pdf` | Furação Excellon em mm: 420 furos, 6 diâmetros (0,8 / 0,9 / 1,0 / 1,1 / 1,3 / 3,2 mm) |
| `montagem_componentes.pdf` | Desenho de montagem (vista de cima) |
| `cobre_top.pdf`, `cobre_bottom_espelhado.pdf` | Conferência visual das faces |
| `preview_3d_top.png`, `preview_3d_bottom.png` | Prévia 3D |
| `DRC_pcb.json` | Relatório do último DRC |

## Como regenerar

Use o Python que vem com o KiCad 10 (`%LOCALAPPDATA%\Programs\KiCad\10.0\bin\python.exe`) e o [Freerouting CLI](https://github.com/freerouting/freerouting/releases):

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" docs\hardware\mvp_revA\pcb\build_pcb.py
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" docs\hardware\mvp_revA\pcb\route_pcb.py C:\caminho\freerouting-cli.exe 60
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" docs\hardware\mvp_revA\pcb\verify_pcb.py
python docs\hardware\mvp_revA\pcb\export_fab.py
```

- `build_pcb.py`: cria os footprints próprios, a placa, as redes e o posicionamento ([`placement_mvp.py`](placement_mvp.py)).
- `route_pcb.py`: roteia com o Freerouting e cria os planos de GND.
- `verify_pcb.py`: confere cada pino da placa contra o JSON e verifica que nada da face de cima encosta em pad.
- `export_fab.py`: roda o DRC e exporta Gerber, furação e PDFs.

O Freerouting não é determinístico: um novo roteamento sai diferente. Para fabricar, use os arquivos já gerados ou rode tudo de novo, incluindo a verificação.

**Último resultado:** 100% roteado, **75 vias**, DRC com 0 violações e 0 ligações pendentes. `verify_pcb.py` conferiu os 250 pinos contra o modelo.
O DRC ignora só dois grupos de avisos. Os de serigrafia não importam, porque a CNC não imprime serigrafia. Os de "footprint diferente da biblioteca" vêm dos pads ampliados de propósito para a fresagem.

## Regras de projeto para a fresagem

O CCD fresa as duas faces, mas **não metaliza os furos**. Por isso:

- **Todo componente é soldado só por baixo (B.Cu).** Na face de cima o roteamento foi proibido sobre o contorno de cada pad. O anel de cobre que sobra em cima fica isolado, sem função elétrica.
- **A face de cima só tem trilhas de travessia.** Cada **via é um fio passante** (sobra de terminal de resistor) soldado nas duas faces: são 75. Solde as vias antes dos componentes e corte rente as que ficam embaixo dos módulos.
- **Plano de GND em cima** liga ao GND só pelas vias e nunca encosta em pad.
- **Isolação mínima de 0,3 mm.** Trilhas de 0,4 mm (sinal) e 1,0 mm (alimentação e GND). Pads de no mínimo 1,7 mm, exceto nos soquetes dos módulos: 1,5 mm com furo de 0,9 mm, para caber uma trilha entre os pinos.
- **Folga de 0,6 mm** entre o cobre e a borda.
- Não precisa remover o cobre restante (rubout). Os planos de GND ocupam as áreas livres.

Ferramentas: a isolação de 0,3 mm funciona com fresa ou gravador em V de 0,1 a 0,2 mm na profundidade de corte. Uma ponta de 0,05 mm atende, mas a largura do canal depende da profundidade. Ajuste no CAM da Bungard para isolar 0,3 mm.

## Posicionamento

Segue a placa interna do gabinete 3D ([`README_3D.md`](../../../../output/ENTREGA_DISCIPLINA/modelo_3d/README_3D.md)):

- **Furos M3** nos standoffs em (±64, ±38) mm.
- **USB da WeAct** na traseira, com a ponta do USB 4,4 mm para fora da borda. **USB do ESP32** em Xgab = +45, 6 mm para fora. As duas pontas sem pinos ficam para fora; os pinos ficam dentro da placa.
- **Lado esquerdo:** entrada 12 V em borne, CW7805, J5 e VREF_OP na traseira; no meio, conectores do painel (SW1–SW4 e D2–D5) e resistores dos LEDs; na frente, rede de entrada do ADC, bias do ADC, filtro de saída e J3 (OUT, na lateral esquerda).
- **Centro-frente:** adaptador do CS4272, com a fileira digital (pinos 1–14) voltada para a WeAct e os desacoplamentos junto de VA, VD, VL, FILT+ e VCOM.
- **Direita-frente:** J2 (IN, na lateral direita), proteção de entrada, U1, U3 e as redes dos amplificadores.
- **Sem cobre** sob a antena do ESP32.

**Ficam no painel ou na lateral, ligados por fio** (headers de 2,54 mm na placa):

| Ref. | Header | Pinagem |
|---|---|---|
| SW1–SW4 | 1×3 | 1 = comum C, 2 = GND, 3 = NC |
| D2–D5 (LEDs) | 1×2 | 1 = anodo (+), 2 = catodo |
| J2, J3 (jacks) | 1×2 | 1 = sinal, 2 = GND |

## Premissas de dimensão (sem medição física) — conferir antes de fresar

Imprima `montagem_componentes.pdf` em escala 1:1 e encaixe as peças sobre o papel. Confira:

1. **WeAct MiniSTM32H723 V1.2:** 40,64 × 66,88 mm; dois headers 2×22 com passo de 2,54 mm. As colunas ficam a 1,27 e 3,81 mm de cada borda e a 1ª fileira a 6,77 mm do topo. A numeração é em ziguezague, com o pino 1 longe do USB-C.
   - Fontes: [esquemático V1.2 e desenho de contorno V1.2](https://gitee.com/WeActStudio/WeActStudio.MiniSTM32H723/tree/master/Hardware) (`STM32H7xx SchDoc V12.pdf`, `STM32H7xx_BoardShape Board Shape 外形 V12.pdf`) e o [README da WeAct](https://github.com/WeActStudio/MiniSTM32H7xx).
   - Os 21 pinos usados (P1.1, P1.2, P1.4–6, P1.38–40, P2.2, P2.5–7, P2.11–14, P2.17, P2.30–32, P2.38) conferem com o esquemático oficial.
2. **ESP32 DOIT DevKit V1 (30 pinos):** fileiras a **25,4 mm** (1,0″), 28,2 × 51,8 mm, 1º pino a 6,05 mm da ponta da antena. TX2/RX2 ficam na 9ª/10ª posição da coluna D23…3V3.
   - Fontes: peça Fritzing publicada em [mischianti.org](https://mischianti.org/doit-esp32-dev-kit-v1-high-resolution-pinout-and-specs/) e footprint KiCad em [github.com/tyme2tb/doit-esp32-devkit-v1](https://github.com/tyme2tb/doit-esp32-devkit-v1).
   - **Existem clones com fileiras de 22,86 mm (0,9″)**: meça o exemplar da equipe.
3. **Adaptador TSSOP-28 do CS4272:** considerado **DIP-28 de 600 mil** (fileiras a 15,24 mm), o formato padrão desses adaptadores. Fontes: [Protosupplies](https://protosupplies.com/product/pcb-soic-tssop-28-to-dip-adapter-enig/) e [Logical Systems PA-SSD6SM18-28](https://www.digikey.co.uk/en/products/detail/logical-systems-inc/PA-SSD6SM18-28/3911362). O pino 1 do adaptador tem que coincidir com o pad quadrado.
4. **CW7805:** 1 = IN, 2 = GND, 3 = OUT, o padrão da série 7805 ([TI LM7800](https://www.ti.com/document-viewer/lm7800/datasheet), [onsemi MC7800](https://www.onsemi.com/pdf/datasheet/mc7800-d.pdf)). O projeto já pedia para confirmar a peça antes de ligar.
5. **Eletrolíticos:** diâmetros típicos (10 µF Ø5; 47 e 100 µF Ø6,3; 220 µF Ø8; 470 e 1000 µF Ø10). Se a peça comprada for maior, ela invade a vizinha; ajuste em `footprints_mvp.py` e regenere.

## Montagem

1. Fresar, furar e cortar o contorno. Verificar curtos com multímetro, principalmente entre GND e +RAW, +5VA e +3V3_STM.
2. Soldar as **75 vias** (fio passante dos dois lados).
3. Soldar por baixo os componentes baixos (resistores, diodos, cerâmicos), depois os soquetes DIP-8 e DIP-28, as barras fêmea da WeAct e do ESP32, os headers, o borne e o CW7805, e por último os eletrolíticos.
4. Seguir as etapas de energização de [`../PLANO_IMPLEMENTACAO_MVP.md`](../PLANO_IMPLEMENTACAO_MVP.md): J5 aberto, CW7805 qualificado antes de inserir o codec, e a ordem de ligar e desligar.
