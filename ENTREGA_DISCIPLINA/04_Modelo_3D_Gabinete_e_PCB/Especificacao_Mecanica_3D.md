# Modelo 3D e PCB do Protótipo — Pedaleira Digital (`PED-DIGITAL` v1.2.0)

Conjunto mecânico paramétrico e projeto de circuito impresso dupla face referentes ao **Protótipo / MVP Rev. A** (**`v1.2.0`**), em conformidade com o Projeto Conceitual ABNT (`main.tex`) para documentação, fresagem CNC da PCB e impressão 3D do gabinete da **Pedaleira Digital de Efeitos Configuráveis para Instrumentos Musicais (`PED-DIGITAL`)**.

## Arquivos Gerados

| Arquivo | Descrição |
| :--- | :--- |
| [`Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`](Gabinete_3D_Pedaleira_Digital_Imprimivel.stl) | Malha STL binária (`4384` triângulos) contendo **Base + Tampa** (com furação completa para `SW1..SW4`, `D2..D5`, `J1..J3` e USB-C) dispostas lado a lado no plano `Z = 0` para fatiamento FDM sem suportes. |
| [`Montagem_3D_Case_e_PCB_Prototipo.stl`](Montagem_3D_Case_e_PCB_Prototipo.stl) | Malha STL binária (`4500` triângulos) com a montagem integrada do gabinete e da PCB CNC do protótipo (`145 × 95 mm`). |
| [`Vista_Explodida_3D_Case_e_PCB_Prototipo.stl`](Vista_Explodida_3D_Case_e_PCB_Prototipo.stl) | Malha STL binária (`4500` triângulos) em vista explodida do conjunto gabinete 3D + PCB do protótipo. |
| [`Vista_01_Isometrica_Externa.png`](Vista_01_Isometrica_Externa.png) | Vista isométrica montada com cotas externas (`180.0 × 120.0 × 55.0 mm`), 4 chaves `MTS-102` (`SW1..SW4`), 4 LEDs (`D2..D5`) e Jack `J2` (`IN P10`). |
| [`Vista_02_Explodida_Interna.png`](Vista_02_Explodida_Interna.png) | Vista explodida em 4 camadas mostrando Base 3D (`Standoffs M3`), PCB dupla face do protótipo (`145 × 95 mm`), `Adaptador CS4272`, `WeAct STM32H723VG`, `ESP32 DevKit V1` e Tampa Superior 3D. |
| [`Vista_03_Painel_Superior.png`](Vista_03_Painel_Superior.png) | Vista ortográfica superior com furação e legenda completa (`SW1..SW4`, `D2..D5`, passo `38.0 mm`, `PEDALEIRA DIGITAL - IFPB CAMPINA GRANDE (PROTOTIPO)`). |
| [`Vista_04_Conectores_Laterais.png`](Vista_04_Conectores_Laterais.png) | Folha ortográfica com laterais (`J2 IN P10`, `J3 OUT P10`) e painel traseiro (`J1 12V DC`, `USB-C STM32`, `USB-C ESP32` em `12.0 × 6.5 mm`). |
| [`PCB_Prototipo_Vista_Superior_3D.png`](PCB_Prototipo_Vista_Superior_3D.png) | Prévia 3D da face superior (*Top*) da PCB CNC dupla face do protótipo (`145 × 95 mm`). |
| [`PCB_Prototipo_Vista_Inferior_3D.png`](PCB_Prototipo_Vista_Inferior_3D.png) | Prévia 3D da face inferior (*Bottom*) da PCB CNC dupla face do protótipo com trilhas de soldagem. |

## Mapeamento do Painel e Conectores (Protótipo / MVP Rev. A)

| Referência | Componente | Função | Posição `(X, Y, Z)` (mm) | Furo / Recorte |
| :--- | :--- | :--- | :--- | :--- |
| `SW1` + `D2` | MTS-102 + LED Vermelho | **Efeito Atribuído 1** | `X = -57.0`, `Y = -20.0 / +6.0` | `Ø 6.5 mm` / `Ø 5.2 mm` |
| `SW2` + `D3` | MTS-102 + LED Verde | **Efeito Atribuído 2** | `X = -19.0`, `Y = -20.0 / +6.0` | `Ø 6.5 mm` / `Ø 5.2 mm` |
| `SW3` + `D4` | MTS-102 + LED Azul | **Efeito Atribuído 3** | `X = +19.0`, `Y = -20.0 / +6.0` | `Ø 6.5 mm` / `Ø 5.2 mm` |
| `SW4` + `D5` | MTS-102 + LED Âmbar | **Modo Config (Web/ESP32)** | `X = +57.0`, `Y = -20.0 / +6.0` | `Ø 6.5 mm` / `Ø 5.2 mm` |
| `J1` | Jack P4 / Barrel | **Entrada 12 V DC** | `X = -45.0, Y = +60.0, Z = 24.0` | `Ø 11.0 mm` |
| `J2` | Jack P10 Mono | **IN P10** (Entrada) | `X = +90.0, Y = 0.0, Z = 26.0` | `Ø 10.5 mm` |
| `J3` | Jack P10 Mono | **OUT P10** (Saída) | `X = -90.0, Y = 0.0, Z = 26.0` | `Ø 10.5 mm` |
| `USB1` / `USB2` | Recortes USB-C | STM32H723 / ESP32 | `X = 0.0 / +45.0, Y = +60.0, Z = 24.0` | `12.0 × 6.5 mm` |

## PCB CNC Dupla Face do Protótipo

Conforme a Seção 4.3 do Projeto Conceitual (`main.tex` v1.2.0), o protótipo utiliza uma placa de circuito impresso dupla face projetada para fresagem em CNC Bungard CCD:

- **Dimensões da placa:** `145 × 95 mm` (FR4 dupla face).
- **Fixação mecânica:** 4 furos de montagem alinhados aos *standoffs* M3 da base do gabinete em `(±64, ±38) mm`, mantendo o alinhamento dos conectores USB-C traseiros (`12.0 × 6.5 mm`).
- **Roteamento e verificação elétrica/geométrica:** `100%` roteada, **`75` vias passantes**, **`0` violações de DRC** e **`250` pinos** conferidos.
- **Prévias 3D:** [`PCB_Prototipo_Vista_Superior_3D.png`](PCB_Prototipo_Vista_Superior_3D.png) (*Top*) e [`PCB_Prototipo_Vista_Inferior_3D.png`](PCB_Prototipo_Vista_Inferior_3D.png) (*Bottom*).

## Dimensões Principais (mm)

- **Gabinete externo montado:** `180.0 × 120.0 × 55.0 mm` (espessura de parede `3.0 mm`, chanfros externos de `5.0 mm`).
- **Base (`Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`):** `180.0 × 120.0 × 52.0 mm` com 4 torres internas `M3` nos cantos (`(±80, ±50)`) e 4 *standoffs* de `8.0 mm` para a PCB dupla face (`(±64, ±38)`).
- **Tampa (`Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`):** `180.0 × 120.0 × 3.0 mm` + aba de encaixe de `2.5 mm`, invertida no leito de impressão em `Y = +142 mm`.

## Recomendações de Impressão 3D (FDM)

- **Material:** PETG ou ABS (maior resistência mecânica e térmica que PLA para uso em bancada).
- **Altura de camada:** `0.20 mm`, **Preenchimento:** `25%–30%` (giroide), **Perímetros:** `3` a `4`.
- **Suportes:** Não necessários — a tampa encontra-se invertida com a face superior apoiada na mesa (`Z = 0`).
- **Pós-processamento:** Insertos metálicos ou parafusos `M3 × 10 mm` nos 4 cantos; 4 pés de borracha adesivos (`Ø 16 × 5 mm`) na base.
