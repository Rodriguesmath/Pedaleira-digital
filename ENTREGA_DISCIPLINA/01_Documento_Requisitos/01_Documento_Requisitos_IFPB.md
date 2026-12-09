# Documento de Requisitos e Especificação Inicial do Projeto — Pedaleira Digital (`PED-DIGITAL`)

**Instituição:** Instituto Federal de Educação, Ciência e Tecnologia da Paraíba (IFPB) — Campus Campina Grande  
**Disciplina:** Técnicas de Prototipagem  
**Curso / Turma:** Bacharelado em Engenharia de Computação — Turma 2026.2  
**Projeto:** Pedaleira Digital de Efeitos Configuráveis para Instrumentos Musicais (`PED-DIGITAL`)  
**Equipe:** Arthur Ramalho Souza Alves, Isabelle Lavínia dos Anjos Confessor, João Paulo Carneiro Fialho, Rodrigues Matheus Lima  
**Data:** Novembro de 2026  
**Versão:** v1.2.0 — Protótipo / MVP Rev. A (Requisitos, Projeto Conceitual 3D, PCB, Simulações e Esquemáticos)

---

## 1. Apresentação e Objetivo do Documento

Este documento consolida a especificação técnica inicial, os requisitos funcionais e não funcionais, a arquitetura preliminar, o projeto conceitual 3D e PCB, as simulações elétricas e DSP, o orçamento, o cronograma, o plano de verificação e a análise de riscos do projeto **Pedaleira Digital de Efeitos Configuráveis para Instrumentos Musicais (`PED-DIGITAL`)**, seguindo integralmente as seções **2 a 32** do *Roteiro para Documentação Inicial do Projeto* da disciplina de **Técnicas de Prototipagem (IFPB)**.

A presente versão (**v1.2.0**) reflete o pacote consolidado do **Protótipo / MVP Rev. A**, mantendo rastreabilidade integral com o relatório técnico em `abnTeX2` (`main.tex`), o gabinete paramétrico 3D (`Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`), o projeto de placa de circuito impresso dupla face para fresagem CNC (`145 × 95 mm`, 75 vias, 0 violações DRC), o pacote de esquemáticos KiCad 10 (**7 folhas**, **92 componentes**, 0 violações ERC) e as simulações elétricas (`ngspice`/analíticas) e de DSP em C++17 a 48 kHz. Conforme o escopo obrigatório da disciplina, a validação é conduzida por projeto elétrico/PCB, modelagem 3D e simulações, sem realização de ensaios físicos em bancada.

---

## 2. Identificação do Projeto

| Campo | Descrição |
| :--- | :--- |
| **Nome do Projeto** | Pedaleira Digital de Efeitos Configuráveis para Instrumentos Musicais |
| **Sigla da Solução** | `PED-DIGITAL` |
| **Integrantes da Equipe** | Arthur Ramalho Souza Alves, Isabelle Lavínia dos Anjos Confessor, João Paulo Carneiro Fialho, Rodrigues Matheus Lima |
| **Disciplina / Turma** | Técnicas de Prototipagem — 2026.2 |
| **Curso / Instituição** | Bacharelado em Engenharia de Computação — IFPB (Campus Campina Grande) |
| **Data / Versão** | Novembro de 2026 — `v1.2.0` (Protótipo / MVP Rev. A: Projeto, 3D, PCB, Esquemáticos e Simulações) |

---

## 3. Descrição da Ideia do Projeto

Pedais analógicos individuais elevam o custo do conjunto e exigem mais cabos, porque cada unidade executa apenas um efeito fixo. Pedaleiras comerciais oferecem múltiplos efeitos, mas têm preço elevado e arquitetura fechada, o que impede modificações de código para personalização e estudo acadêmico.

O projeto `PED-DIGITAL` propõe uma pedaleira digital em tempo real sem efeitos fixos de fábrica. O firmware do `STM32H723VG` (ARM Cortex-M7 a 550 MHz) ligado ao codec `CS4272` (24 bits / 48 kHz) implementa uma biblioteca expansível em C++17, contemplando inicialmente *Overdrive*, Equalizador de 3 bandas e *Delay*, com possibilidade de adicionar novos efeitos no código sem alterar o motor de áudio.

Por meio de uma **aplicação Web conectada via protocolo MQTT** (ponte `ESP32`), o usuário escolhe os efeitos ativos, ajusta seus parâmetros e atribui cada efeito às chaves físicas. A arquitetura escala para $N$ efeitos e $N$ chaves mapeáveis. Por conveniência de montagem, o protótipo emprega quatro chaves de alavanca `MTS-102` com quatro LEDs indicadores (`D2..D5`): **três chaves (`SW1..SW3`) acionam os efeitos atribuídos** pelo usuário e **uma chave (`SW4`) ativa o Modo de Configuração (`Modo Config`)** para sincronização via `ESP32` e Web.

Em operação geral, o instrumento musical conecta-se à pedaleira por um conector P10 mono de entrada (`J2`) de alta impedância (`1 MΩ`, `TL072`). O estágio analógico condiciona o sinal com proteção ativa do ADC (`Q5..Q10` e diodos `D6/D7/D13/D14 = 1N4007`) antes da digitalização a 24 bits / 48 kHz. O áudio é processado em blocos curtos (32 a 64 amostras) com latência total $\le 10\text{ ms}$, transições suaves por `DspCrossfade` ($\cos/\sin$ em 500 amostras / `10,42 ms`) e reconstrução analógica em `U1B TL072`, filtro RC de 2ª ordem e acoplamento AC controlado (`C5`/`R6`) até a saída `J3`.

---

## 4. Contexto e Justificativa

No Brasil, um conjunto com três a cinco pedais individuais custa entre R$ 1.200,00 e R$ 4.000,00, exigindo ainda cabos *patch* e fontes dedicadas. Pedaleiras comerciais com edição por aplicativo superam R$ 2.500,00 e mantêm firmware fechado, inviabilizando inspeção ou experimentação de algoritmos.

O `PED-DIGITAL` permite reconfigurar timbres e reatribuir chaves sem trocar de hardware. Para estudantes de engenharia, o sistema oferece uma plataforma aberta e documentada que integra DSP em ponto flutuante (`float32`), eletrônica analógica protegida, projeto de PCB CNC dupla face, modelagem mecânica 3D para impressão FDM e controle remoto assíncrono via Web e MQTT, mantendo desempenho compatível com áudio em tempo real (latência $\le 10\text{ ms}$, faixa dinâmica $> 95\text{ dB}$) a custo acessível.

---

## 5. Definição do Problema

| Dimensão | Descrição |
| :--- | :--- |
| **Situação Atual** | Pedais analógicos têm função fixa e alto custo acumulado. Pedaleiras comerciais têm firmware fechado e preço elevado. |
| **Problema** | Carência de uma pedaleira digital aberta que permita reatribuir efeitos às chaves físicas e ajustar parâmetros via Web/MQTT mantendo baixa latência de áudio. |
| **Consequências** | Rigidez na construção de timbres, dependência de múltiplos equipamentos e falta de plataforma didática aberta integrando DSP e IoT. |
| **Solução Proposta** | Núcleo DSP (`STM32H723VG` + `CS4272`) desacoplado de ponte `ESP32` (Web/MQTT), escalável para $N$ efeitos/chaves (protótipo com 3 chaves de efeito `SW1..SW3` + 1 chave Config `SW4`). |

### Pergunta de Projeto

> *"Como projetar uma pedaleira digital de áudio em tempo real (latência $\le 10\text{ ms}$) que permita atribuir e parametrizar uma biblioteca expansível de efeitos via Web e MQTT, com chaves físicas em arquitetura escalável ($N$ efeitos e $N$ chaves) e estágio analógico seguro para bancada?"*

---

## 6. Público-Alvo

| Perfil | Necessidade Principal | Cenário de Uso |
| :--- | :--- | :--- |
| **Músico Instrumentista** | Alternar timbres com resposta imediata e reconfigurar efeitos conforme o repertório. | Seleciona efeitos e parâmetros no app Web, habilita `SW4` (Config) para sincronizar e aciona os efeitos atribuídos em `SW1..SW3`. |
| **Estudante / Pesquisador** | Plataforma aberta para programar novos algoritmos DSP em C++17 e analisar sinais do projeto. | Adiciona novos efeitos à biblioteca, depura via ST-LINK e verifica sinais nos nós principais de alimentação e áudio. |
| **Técnico / Operador** | Ajustar ganho, equalização e delay à distância durante ensaios. | Envia ajustes pela interface Web/MQTT sem interromper a execução do instrumentista. |

---

## 7. Objetivo Geral

**Projetar** uma pedaleira digital configurável em tempo real (`PED-DIGITAL`) com biblioteca expansível de efeitos e parametrização via aplicação Web e MQTT. O projeto busca latência inferior a $10\text{ ms}$, acionamento por chaves físicas escaláveis (3 de efeito e 1 de configuração no protótipo) e infraestrutura analógica, PCB e gabinete 3D validados por CAD e simulação.

---

## 8. Objetivos Específicos

1. **Modelar a biblioteca modular de efeitos DSP** em C++17 (*Overdrive*, Equalizador de 3 bandas, *Delay* e *Crossfade anti-pop*), de modo a adicionar novos efeitos no código sem alterar o motor de áudio.
2. **Especificar o mapeamento configurável de $N$ efeitos em $N$ chaves**, adotando no protótipo 3 chaves de efeito (`SW1..SW3`) e 1 chave de Modo de Configuração (`SW4`).
3. **Estruturar a ponte de controle Web/MQTT** entre aplicação externa, `ESP32` e `STM32H723VG` via UART (`R_UTX/R_URX` de `1 kΩ`) com quadro binário e CRC-8.
4. **Dimensionar e simular a infraestrutura elétrica de suporte** (entrada Hi-Z `TL072`, codec `CS4272` 24 bits / 48 kHz, proteção ativa do ADC `Q5..Q10` com diodos `1N4007`, regulação `CW7805` e filtro RC de saída).
5. **Desenvolver o modelo 3D do gabinete** para impressão FDM, projetar a PCB CNC dupla face (`145 × 95 mm`) e consolidar os esquemáticos no KiCad (7 folhas) sem erros ERC.

---

## 9. Requisitos Funcionais (RF)

| Cód. | Requisito | Descrição | Prior. | Critério de Aceite |
| :--- | :--- | :--- | :---: | :--- |
| **RF01** | **Biblioteca Expansível DSP** | Firmware na `STM32H723VG` com biblioteca modular de efeitos (protótipo: *Overdrive*, EQ 3 bandas em `100 Hz / 1 kHz / 4 kHz` e *Delay*), expansível no código. | Essencial | Execução em `float32` a 48 kHz em $< 70\%$ do bloco DMA; EQ $\pm 12\text{ dB}$. |
| **RF02** | **Mapeamento Dinâmico e Chaves** | Arquitetura escalável para $N$ efeitos/$N$ chaves; protótipo lê 4 chaves `MTS-102` (debounce 20 ms): `SW1..SW3` acionam efeitos atribuídos e `SW4` ativa Modo Config, com LEDs `D2..D5`. | Essencial | Alternância determinística ativo/*bypass* em `SW1..SW3` e sinalização de Config em `SW4`/`D5`. |
| **RF03** | **App Web e MQTT** | Selecionar os efeitos atribuídos a cada chave e ajustar seus parâmetros por aplicação Web via broker MQTT e `ESP32`. | Alta | Atualização de parâmetros e reatribuição de chaves em até 200 ms em rede local. |
| **RF04** | **Ponte UART Inter-MCU** | Comunicação `ESP32 <-> STM32` a 115.200 bps via resistores limitadores (`1 kΩ`, `R_UTX/R_URX`) com quadro `[0xAA, 0x55, CMD, LEN, PAYLOAD, CRC8]`. | Alta | Perda $< 0{,}1\%$ em 1.000 quadros e zero corrupção aceita. |
| **RF05** | **Entrada Hi-Z e ADC** | Captar sinal do instrumento em `J2` via buffer Hi-Z (`1 MΩ`, `TL072`), proteção ativa do ADC (`Q5..Q10`, `D6/D7/D13/D14 = 1N4007`) e conversão no `CS4272` (24b/48k). | Essencial | Linearidade de $100\text{ mV}_{\text{pp}}$ a $2\text{ V}_{\text{pp}}$; excursão contida nos limites do codec. |
| **RF06** | **Reconstrução D/A e Saída** | Enviar amostras via `SAI1 TX DMA` ao DAC do `CS4272`, recombinar em `U1B`, filtrar (RC 2ª ordem), acoplar via `C5`/`R6` e entregar em `J3`. | Essencial | Áudio contínuo (20 Hz–20 kHz) e $\text{THD} < 0{,}05\%$ em *bypass*. |
| **RF07** | **Crossfade Anti-Pop** | Rampa de *crossfade* de potência constante ($\cos/\sin$, 500 amostras / `10,42 ms`) nas comutações DSP e acoplamento AC controlado em `J3`. | Alta | Atenuação de degrau $\ge 45\text{ dB}$ (`-47,0 dB` simulado). |

---

## 10. Requisitos Não Funcionais (RNF)

| Cód. | Requisito | Descrição | Métrica / Tolerância | Categoria |
| :--- | :--- | :--- | :--- | :--- |
| **RNF01** | **Latência Total** | Atraso ponta a ponta (`J2 -> J3`) imperceptível ao vivo. | $\le 10{,}0\text{ ms}$ (nominal $4\text{ a }7\text{ ms}$). | Tempo Real |
| **RNF02** | **Fidelidade de Áudio** | Conversão 24 bits / 48 kHz e aritmética `float32` na FPU. | Faixa dinâmica $> 95\text{ dB}$; 20 Hz–20 kHz ($\pm 0{,}5\text{ dB}$). | Qualidade |
| **RNF03** | **Desacoplamento Áudio/Rede** | Falhas de Wi-Fi/MQTT ou do `ESP32` não travam o áudio nem causam retorno elétrico. | `0` interrupções de áudio; acoplamento UART com resistores `1 kΩ` e proteção de `+5VA`. | Robustez |
| **RNF04** | **Supressão de Ruído** | Partida, desligamento e troca de efeitos sem estalos ou zumbido. | Pop físico $< 5\text{ mV}$; ruído $< -80\text{ dBV}$. | Acústica |
| **RNF05** | **Viabilidade Acadêmica** | Projeto em PCB dupla face (CNC) com módulos comerciais e componentes THT. | Custo unitário estimado $\le \text{R\$ } 520{,}00$ (`R$ 427,50` na BOM consolidada). | Custo |
| **RNF06** | **Escalabilidade e Uso** | Arquitetura pronta para expandir efeitos/chaves e sincronismo ágil. | Debounce 20 ms; Web/MQTT $\rightarrow$ DSP $\le 200\text{ ms}$. | Usabilidade |

---

## 11. Escopo Positivo (O que SERÁ implementado)

- **Núcleo DSP Configurável**: Firmware C++17 na `WeAct STM32H723VG` com `SAI1 DMA` duplo, biblioteca modular (*Overdrive*, EQ 3 bandas em `100 Hz / 1 kHz / 4 kHz`, *Delay*, extensível no código), mapeamento configurável de efeitos às chaves e *crossfade anti-pop* (`500 amostras` / `10,42 ms`).
- **Ponte IoT e Aplicação Web/MQTT**: Firmware `ESP32` conectado a broker MQTT sobre Wi-Fi, que recebe seleção de efeitos, atribuição de chaves e parâmetros de uma aplicação Web e os envia à `STM32` via UART (`R_UTX/R_URX` de `1 kΩ`, quadro binário com `CRC-8`).
- **Interface Física de Protótipo**: Quatro chaves `MTS-102` (`SW1..SW3` para os efeitos atribuídos e `SW4` para o Modo de Configuração) com quatro LEDs indicadores (`D2..D5`).
- **Infraestrutura Analógica e Proteções**: Entrada P10 Hi-Z (`J2`, `TL072`), codec `CS4272` com proteção ativa do ADC (`Q5..Q10`, diodos clamp `D6/D7/D13/D14 = 1N4007`), receptor diferencial `U1B`, filtro RC de 2ª ordem, acoplamento `C5`/`R6` para `J3` e regulação linear `U5 CW7805` para `+5VA` a partir de `12 V DC` (`D1 = 1N4007`).
- **Projeto 3D, PCB e Esquemáticos**: Gabinete paramétrico para impressão FDM (`Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`), placa de circuito impresso dupla face para fresagem CNC Bungard CCD (`145 × 95 mm`, 75 vias, 0 DRC) e 7 folhas esquemáticas no KiCad 10 (92 componentes, 0 ERC).

---

## 12. Escopo Negativo (O que NÃO será implementado)

- **Sem PCB industrial terceirizada**: Placa de circuito impresso dupla face projetada especificamente para fresagem CNC em laboratório (sem contratação de fabricação industrial terceirizada).
- **Sem *footswitches* 3PDT ou display gráfico local**: Chaves `MTS-102` e LEDs `D2..D5` no painel, com parametrização visual na aplicação Web.
- **Sem efeitos dependentes de SDRAM externa**: Algoritmos como *Reverb* longo ou *Looper* multipista ficam fora para manter execução na SRAM interna da `STM32H723`.
- **Sem bateria interna nem saída para fones de baixa impedância**: Alimentação analógica externa de `12 V DC`, USBs dedicadas para as placas digitais em bancada e saída de linha ($\ge 10\text{ k}\Omega$).
- **Sem ensaios físicos em bancada no escopo da disciplina**: Validação conduzida integralmente por projeto elétrico/PCB, modelagem 3D e simulações SPICE/DSP.

---

## 13. Diagrama Conceitual

O diagrama conceitual representa os blocos funcionais independentes de fabricante, separando o caminho de áudio em tempo real da configuração remota via Web e MQTT:

```mermaid
flowchart LR
    PSU["Alimentação Segmentada<br/>(12 V Analógico + USBs Digitais)"] -.-> INPUT["Entrada Hi-Z e<br/>Proteção Analógica"]
    PSU -.-> ADC["Conversão A/D<br/>(24 bits / 48 kHz)"]
    PSU -.-> ACT["Saída de Linha<br/>(Filtro RC + Anti-Pop)"]

    INST["Instrumento Musical<br/>(Sinal Analógico)"] --> INPUT
    INPUT --> ADC
    ADC --> DSP["Núcleo DSP<br/>(Biblioteca de N Efeitos)"]
    DSP --> DAC["Reconstrução D/A<br/>e Filtragem"]
    DAC --> ACT
    ACT --> AMP["Amplificador /<br/>Sistema de Som"]

    UI_IN["Chaves Físicas<br/>(SW1..3 Efeitos, SW4 Config)"] --> DSP
    DSP --> UI_OUT["Sinalização<br/>(LEDs D2..D5)"]

    DSP <--> COMM["Ponte IoT Sem Fio<br/>(Protocolo MQTT)"]
    COMM <--> APP["Aplicação Web<br/>(Seleção e Parâmetros)"]
```

---

## 14. Arquitetura Preliminar

Detalhamento dos módulos digitais (`WeAct STM32H723VG`, `CS4272`, `ESP32 DevKit V1`) e da infraestrutura analógica de suporte (`TL072`, clamp ativo do ADC, acoplamento UART por resistores limitadores `1 kΩ`, saída filtrada e regulação linear `CW7805`):

```mermaid
flowchart TD
    subgraph PWR["Alimentação e Referências"]
        CW["J1 12V -> D1 (1N4007) -> U5 CW7805<br/>Trilhos +RAW (~11,25 V) / +5VA (5,00 V)"]
        SUP["Referências / Reset<br/>VREF_OP (5,625 V), ADC_BIAS (2,400 V), /RST"]
        CW --> SUP
    end

    subgraph ANA["Cadeia Analógica"]
        J2["J2 Jack P10 IN<br/>(Hi-Z 1 MΩ)"] --> U1A["U1A / U3 TL072<br/>Buffer + Dif. + Clamp (Q5..Q10, D6/D7/D13/D14 1N4007)"]
        U1A -->|"AINA+/-"| CODEC["U2 CS4272<br/>Codec 24-bit / 48 kHz"]
        CODEC -->|"AOUTA+/-"| U1B["U1B TL072<br/>Receptor + Filtro RC 2ª Ordem"]
        U1B -->|"C5 / R6"| J3["Saída de Linha / J3<br/>(Anti-Pop por DspCrossfade)"]
    end

    subgraph DIG["Controle Digital e Conectividade Web/MQTT"]
        SW["SW1..4 (MTS-102) / D2..5<br/>3 Efeitos + 1 Modo Config"] <-->|"GPIO"| STM["WeAct STM32H723VG<br/>Cortex-M7 @ 550 MHz (C++17)"]
        CODEC <-->|"SAI1 DMA + I2C1"| STM
        STM <-->|"USART3 115,2 kbps"| UART["R_UTX / R_URX (1 kΩ)<br/>UART Direta Limitada"]
        UART <-->|"UART2"| ESP["ESP32 DevKit V1<br/>Ponte Wi-Fi / MQTT"]
        ESP <-->|"Wi-Fi"| BROKER["Broker MQTT<br/>+ Aplicação Web"]
    end

    CW -->|"+RAW/+5VA"| U1A
    SUP -->|"+5VA, /RST"| CODEC
```

---

## 15. Divisão em Subsistemas

O sistema foi particionado em sete subsistemas modulares (`SS01..SS07`):

| Subsistema | Função Principal | Componentes / Módulos | Responsável |
| :--- | :--- | :--- | :--- |
| **SS01 — Processamento DSP** | Motor `SAI1 DMA`, biblioteca expansível, mapeamento dinâmico e *crossfade*. | `STM32H723VG`, `DspEngine`, `DspOverdrive/EQ/Delay`, `DspCrossfade`. | João Paulo Fialho |
| **SS02 — Web e MQTT** | Ponte UART (`CRC-8`), cliente MQTT e aplicação Web de configuração. | `ESP32 DevKit V1`, `R_UTX/R_URX` (`1 kΩ`), App Web + Broker MQTT. | João Paulo Fialho |
| **SS03 — Interface Física** | Leitura das chaves configuráveis (`SW1..SW3`), chave Config (`SW4`) e LEDs. | `SW1..SW4` (`MTS-102`), LEDs `D2..D5`, resistores `330 Ω`. | Rodrigues Lima |
| **SS04 — Codec de Áudio** | Amostragem e reconstrução em 24 bits / 48 kHz via I2S e I2C. | `U2 CS4272` (TSSOP-28 em adaptador) e filtros. | Rodrigues Lima |
| **SS05 — Cadeia Analógica** | Buffer Hi-Z, driver diferencial com clamp ativo, receptor e filtro RC de saída. | `J2`, `J3`, `U1/U3 TL072`, clamp `Q5..Q10`, `D6/D7/D13/D14` (`1N4007`), `C5/R6`. | Rodrigues Lima; Arthur Ramalho (sim.) |
| **SS06 — Alimentação** | Entrada `12 V DC`, regulação `+5VA` (`CW7805`), referências e reset. | `J1`, `D1` (`1N4007`), `U5 CW7805`, `VREF_OP`, `ADC_BIAS`, `/RST`. | Rodrigues Lima; Arthur Ramalho (sim.) |
| **SS07 — PCB e Gabinete 3D** | Placa de circuito impresso dupla face (CNC) e gabinete mecânico 3D. | PCB `145 × 95 mm` (75 vias, 0 DRC) e malhas STL (`Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`). | Isabelle Confessor (3D); Rodrigues Lima (PCB) |

---

## 16. Seleção dos Componentes (BOM Consolidada — 92 Itens)

A lista de materiais consolidada no KiCad (7 folhas esquemáticas, 0 violações ERC) soma **92 componentes**:

| Grupo | Referências | Qtd. | Função | Encaps. | Situação |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **MCU DSP** | `WeAct STM32H723VG V1.2` | 1 | Núcleo DSP em tempo real (550 MHz) | Módulo 2x22 | Em posse |
| **Módulo IoT** | `ESP32 DevKit V1 (WROOM)` | 1 | Wi-Fi e ponte MQTT | DevKit 30p | Em posse |
| **Codec Áudio** | `Cirrus Logic CS4272` | 1 | ADC/DAC 24 bits / 48 kHz (114 dB) | TSSOP-28+ad. | Em posse |
| **Amp-Ops** | `U1, U3 (TL072)` | 2 | Buffer Hi-Z e estágio diferencial | DIP-8 | Em posse |
| **Regulador** | `U5 (CW7805)` | 1 | Trilho analógico `+5VA` do codec | TO-220 | Em posse |
| **Chaves/LEDs** | `SW1..4 (MTS-102)`, `D2..5` | 8 | 3 efeitos + 1 Modo Config + LEDs | THT | Adquirir |
| **Discretos** | `Q5..10`, `1N4007` (`D1, D6/7/13/14`), `J2/J3`, `R`, `C` | 78 | Clamp ativo do ADC, acoplamento UART (`1 kΩ`) e filtros RC | THT / Axial | Adquirir |

---

## 17. Justificativa da Escolha dos Componentes

As escolhas principais seguiram critérios técnicos mensuráveis:

1. **`STM32H723VG` (`WeAct V1.2`)**: Fornece FPU nativa a 550 MHz, periférico `SAI1 DMA` e 564 KB de SRAM interna (dispensando SDRAM externa), com folga de CPU acima de 70% em blocos DMA de 32–64 amostras a 48 kHz.
2. **Codec `CS4272`**: Entrega faixa dinâmica de 114 dB, conversão de 24 bits / 48 kHz em modo *Slave* I2S com controle I2C (`0x10`) e entradas/saídas diferenciais com alta imunidade a ruído de modo comum.
3. **Módulo `ESP32-WROOM-32` (`DevKit V1`)**: Isola o tráfego Wi-Fi e MQTT em FreeRTOS fora do laço de áudio, permitindo atualização remota de efeitos e parâmetros sem introduzir *jitter* ou travamentos no DSP.
4. **`TL072` (`U1` e `U3`)**: Amplificador operacional duplo com entrada JFET de altíssima impedância ($\sim 10^{12}\,\Omega$), permitindo buffer Hi-Z (`1 MΩ`) que preserva o pico de ressonância natural de captadores passivos ($\approx 4{,}1\text{ kHz}$), além de estágio diferencial com *headroom* verificado em SPICE ($\ge 3{,}85\text{ V}$).
5. **Regulador `CW7805` (`U5`)**: Dedicado exclusivamente ao trilho analógico `+5VA` (`< 65 mA`) do `CS4272`, garantindo tensão regulada de `5,00 V` isolada do ruído digital dos barramentos USB.
6. **Resistores Limitadores `R_UTX/R_URX` (`1 kΩ`) e Diodos `1N4007`**: Os resistores de `1 kΩ` acoplam diretamente a UART entre `STM32H723` e `ESP32` limitando correntes de fuga entre domínios digitais, enquanto os diodos `1N4007` asseguram proteção de polaridade (`D1`) e grampeamento robusto no circuito de entrada/ADC (`D6/D7/D13/D14`) em conjunto com o clamp ativo `Q5..Q10`.

---

## 18. Consulta aos Datasheets

Os parâmetros abaixo foram extraídos dos manuais oficiais dos fabricantes:

| Componente | Fabricante | Alimentação | Consumo | Desempenho | Cuidado de Projeto |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **STM32H723VG** | STMicro. | `3,3 V` (buck WeAct) | $\le 329{,}4\text{ mA}$ | 550 MHz, FPU, `SAI1` | Conferir capacidade do buck `U2`. |
| **CS4272** | Cirrus Logic | `VA: 5 V`; `VD/VL: 3,3 V` | `IA: 53 mA`; `ID+IL: 28 mA` | 114 dB DR; 24b/48k | Limite estrito em `AIN`: $[\text{GND}-0{,}3,\ \text{VA}+0{,}3]\text{ V}$. |
| **ESP32** | Espressif | `3,3 V` (USB 5 V) | $\sim 80\text{ mA}$ (pico 500 mA) | Wi-Fi; UART 115,2k | Confirmar `WROOM` (`GPIO16/17` livres). |
| **TL072** | Texas Inst. | `+RAW` ($\sim 11{,}25\text{ V}$) | $\sim 4\text{ mA}$ / CI | $R_{\text{in}} \sim 10^{12}\text{ }\Omega$ | Sinal $< 1{,}4\text{ V}_{\text{p}}$ e carga $\ge 10\text{ k}\Omega$. |
| **CW7805** | Multicomp / ST | `7,5–20 V IN` | $< 65\text{ mA}$ (codec) | $+5{,}0\text{ V} \pm 4\%$ | Confirmar pinagem `IN/GND/OUT`. |

---

## 19. Tecnologias de Software

| Tecnologia / Ferramenta | Aplicação | Justificativa Técnica |
| :--- | :--- | :--- |
| **C++17 + CMSIS-DSP** | Firmware DSP na `STM32H723VG` | Zero alocação dinâmica no loop de áudio e uso de FPU/SIMD. |
| **FreeRTOS / ESP-IDF** | Firmware ponte no `ESP32` | Execução concorrente de Wi-Fi, cliente MQTT e UART sem bloqueios. |
| **Aplicação Web + MQTT** | Configuração pelo usuário | Seleciona efeitos da biblioteca, mapeia às chaves (`SW1..SW3`) e ajusta parâmetros. |
| **Protocolo UART CRC-8** | Ligação `STM32 <-> ESP32` | Quadro binário compacto `[0xAA, 0x55, CMD, LEN, PAYLOAD, CRC8]` dispensando *parsing* JSON na STM32. |
| **KiCad 10 + `ngspice`** | Esquemáticos, PCB e simulações | Fluxo aberto para verificação ERC (0 erros), DRC de PCB CNC (0 erros) e validação analógica. |

---

## 20. Fluxo de Dados

O sistema coordena dois fluxos principais sobre uma alimentação segmentada:

1. **Áudio em Tempo Real**:
   - O sinal entra em `J2` ($1\text{ M}\Omega$), passa pelo buffer Hi-Z (`U1A`) e estágio diferencial `TL072` (`U3`) protegido pelo clamp ativo (`Q5..Q10` e diodos `D6/D7/D13/D14 = 1N4007`) e é digitalizado pelo `CS4272` (24 bits / 48 kHz).
   - O barramento `SAI1` com `DMA` duplo entrega blocos (32–64 amostras) à `STM32H723VG`, que processa os efeitos ativos atribuídos às chaves (*Overdrive*, EQ 3 bandas SVF em `100 Hz / 1 kHz / 4 kHz`, *Delay* ou novos módulos da biblioteca) com *crossfade anti-pop* (`DspCrossfade`, $\cos/\sin$ em `500 amostras` / `10,42 ms`).
   - As amostras processadas retornam via `SAI1 TX DMA` ao DAC do `CS4272`, sendo recombinadas por `U1B`, filtradas pelo filtro passa-baixas RC de 2ª ordem e entregues via acoplamento AC (`C5`/`R6`) ao conector de saída `J3`.
2. **Configuração via Rede ($\text{Web} \leftrightarrow \text{MQTT} \leftrightarrow \text{Chaves}$)**:
   - Na aplicação Web, o músico atribui efeitos da biblioteca às chaves físicas (`SW1..SW3`) e ajusta parâmetros em tempo real.
   - Os comandos trafegam via broker MQTT ao `ESP32` e seguem pela interface UART direta (`115.200 bps` com resistores limitadores `R_UTX/R_URX` de `1 kΩ` e quadro `CRC-8`) à `STM32`.
   - A chave `SW4` habilita o **Modo Config (Web/ESP32)** no painel (`D5`). Durante a execução, `SW1..SW3` ligam ou contornam os efeitos mapeados (`D2..D4`) e sincronizam o estado com a aplicação Web.

---

## 21. Sistema de Alimentação

A alimentação é segmentada em domínios independentes com referência `GND` comum:

- **Trilho Analógico (`12 V DC` via `J1`)**: Fonte externa regulada de **12 V DC / 1,5 A** protege a entrada contra inversão de polaridade por meio de `D1` (`1N4007`), estabilizando o barramento `+RAW` em `11,25 V` para os amplificadores operacionais `U1/U3 TL072` e geração das referências filtradas `VREF_OP = 5,625 V` ($\tau = 517\text{ ms}$) e `ADC_BIAS = 2,400 V` ($\tau = 624\text{ ms}$).
- **Trilho Analógico do Codec (`+5VA` via `U5 CW7805`)**: O regulador linear `U5 CW7805` deriva `+5VA = 5,00 V` exclusivamente para a seção analógica (`VA`) do codec `CS4272` e polarizações associadas (`< 65 mA`; queda de apenas `1,95 mV` no degrau de `65 mA` simulado).
- **Trilhos Digitais Independentes (`USB STM32` e `USB ESP32`)**: As placas `WeAct STM32H723VG` e `ESP32 DevKit V1` utilizam portas USB-C independentes em bancada, mantendo apenas o `GND` comum e os trilhos `+3V3` e `5V/VIN` isolados entre si (com `R_UTX/R_URX` de `1 kΩ` limitando corrente na interface UART). Os pinos digitais `VD` e `VL` do `CS4272` são alimentados por `+3V3` do regulador buck interno da placa WeAct (`<= 329,4 mA` pior caso).

---

## 22. Orçamento Estimado

A estimativa de custo unitário de referência do protótipo totaliza **R$ 427,50**, com base nos **92 componentes** da BOM consolidada no esquemático:

| Item | Descrição | Qtd. | Unit. (R$) | Subtot. (R$) | Referência |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | Placa `WeAct STM32H723VG V1.2` | 1 | 145,00 | 145,00 | AliExpress / ML |
| 2 | Módulo `ESP32 DevKit V1 (WROOM-32)` | 1 | 38,00 | 38,00 | Varejo BR |
| 3 | Codec `CS4272` + Adaptador TSSOP-28 | 1 | 85,00 | 85,00 | Distribuidor |
| 4 | Amp-Ops `TL072` (2x) + Regulador `CW7805` | 3 | 4,50 | 13,50 | Comércio local |
| 5 | Fonte `12 V DC / 1,5 A` + Conector `J1` | 1 | 38,00 | 38,00 | Varejo BR |
| 6 | Chaves `MTS-102` (`SW1..4`) + LEDs (`D2..5`) | 4 cj. | 6,00 | 24,00 | Loja local |
| 7 | Conectores P10 (`J2, J3`) e Borne 12 V | 1 kit | 15,00 | 15,00 | Loja local |
| 8 | Transistores (`Q5..10`), Diodos (`1N4007`) e Resistores/Capacitores | 1 kit | 45,00 | 45,00 | Varejo BR |
| 9 | Placa FR4 Virgem (`145 × 95 mm`) + Soquetes | 1 kit | 24,00 | 24,00 | Lab. IFPB / Local |
| **--** | **Custo Total Unitário Estimado** | **--** | **--** | **427,50** | **Resumo** |

---

## 23. Planejamento e Cronograma

O cronograma executado contempla as cinco etapas obrigatórias da disciplina (documentação de requisitos, esquemáticos/PCB, modelo 3D, código/simulações elétricas e DSP, e relatório técnico ABNT), com início das atividades no **final de agosto de 2026** e encerramento em **dezembro de 2026**:

| Etapa | Entregável | Descrição das Atividades Obrigatórias | Responsável | Estado / Período |
| :--- | :--- | :--- | :--- | :--- |
| **Etapa 1** | Requisitos | Estruturação do repositório, definição do problema, `RF01..RF07`, `RNF01..RNF06` e escopo. | Equipe completa | Concluída (Fin. Ago–Out/26) |
| **Etapa 2** | Esquemáticos e PCB | Esquemáticos KiCad (7 folhas, 0 ERC), BOM (92 itens) e PCB CNC (`145 × 95 mm`, 75 vias, 0 DRC). | Rodrigues Lima | Concluída (Out–Dez/26) |
| **Etapa 3** | Modelo 3D | Gabinete 3D paramétrico (`Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`), montagem com PCB e 4 vistas técnicas. | Isabelle Confessor | Concluída (Nov–Dez/26) |
| **Etapa 4** | Código e Simulações | Firmware DSP C++17/`ESP32` e simulações elétricas (SPICE/analíticas) e funcionais DSP (48 kHz). | João Paulo Fialho; Arthur Ramalho | Concluída (Out–Dez/26) |
| **Etapa 5** | Projeto ABNT | Consolidação do relatório técnico em `abnTeX2` (`main.tex`), revisão cruzada e entrega final. | Equipe completa | Concluída (Nov–Dez/26) |

**Acompanhamento do cronograma:** As atividades iniciaram no final de agosto de 2026, com a criação da estrutura do repositório Git, incorporação das diretrizes da disciplina no início de setembro e conclusão da especificação de requisitos e arquitetura em outubro (*Milestone 1*, em 22/10/2026). Entre o final de outubro e meados de novembro, a equipe executou em paralelo o desenvolvimento do código DSP em C++17, da ponte `ESP32`/MQTT e dos testes unitários de host (25/10 a 12/11/2026) enquanto os esquemáticos evoluíam até a consolidação das 7 folhas com 0 ERC (12/11/2026). Entre o final de novembro e o início de dezembro, foram finalizados a PCB CNC dupla face (02/12/2026), o gabinete 3D paramétrico com montagem Case+PCB e vistas técnicas (24/11 a 03/12/2026), as 7 simulações elétricas/DSP com vídeo de integridade (12/11 a 04/12/2026) e a revisão integrada do relatório técnico ABNT e deste Documento de Requisitos (03/12 a 09/12/2026), cumprindo integralmente todas as etapas obrigatórias no prazo.

---

## 24. Estratégia de Prototipagem Conceitual

O escopo obrigatório da disciplina concentra-se na validação por projeto, CAD elétrico/mecânico e simulação, **sem realização de ensaios físicos em bancada**, estruturado em três ciclos (**E1, E2 e E3**):

```mermaid
flowchart LR
    E1["Ciclo E1 — Especificação<br/>• Requisitos RF01..RF07 e RNF01..RNF06<br/>• Arquitetura de subsistemas SS01..SS07<br/>• Seleção de componentes e BOM (92 itens)"] -->|"E1 -> E2"| E2["Ciclo E2 — CAD Elétrico e 3D<br/>• Esquemático KiCad (7 folhas, 0 ERC)<br/>• PCB CNC 145x95 mm (75 vias, 0 DRC)<br/>• Gabinete 3D (.stl) e encaixes"]
    E2 -->|"E2 -> E3"| E3["Ciclo E3 — Simulação e Entrega<br/>• Simulações SPICE e analíticas Hi-Z/Reg.<br/>• Validação DSP C++17 (48 kHz)<br/>• Relatório ABNT e vídeo técnico"]
```

- **Ciclo E1 — Especificação**: Levantamento do problema, especificação de requisitos `RF01..RF07` e `RNF01..RNF06`, divisão em subsistemas `SS01..SS07` e consolidação da lista de 92 componentes.
- **Ciclo E2 — CAD Elétrico e 3D**: Elaboração das 7 folhas esquemáticas no KiCad 10 (0 ERC), roteamento completo da PCB CNC dupla face (`145 × 95 mm`, 75 vias, 0 DRC, fresagem Bungard CCD, standoffs M3 em $\pm 64, \pm 38\text{ mm}$) e modelagem do gabinete 3D (`180,0 × 120,0 × 55,0 mm`, parede `3,0 mm`).
- **Ciclo E3 — Simulação e Entrega**: Validação elétrica da cadeia analógica e proteções em `ngspice`/modelos analíticos, validação dos algoritmos DSP em C++17 a 48 kHz e consolidação do relatório ABNT e documentos da entrega.

---

## 25. Plano de Verificação (Simulação e Revisão de CAD)

Cada requisito é verificado exclusivamente em ambiente digital por simulação elétrica/DSP e revisão de CAD/esquemático/PCB:

| ID Verif. | Req. | Método de Verificação (Digital / Simulação) | Evidência Gerada | Critério de Aceite |
| :--- | :---: | :--- | :--- | :--- |
| **VER-RF01** | `RF01` | Simulação DSP C++17 a 48 kHz (*Overdrive*, EQ 3 bandas `100 Hz/1 kHz/4 kHz` e *Delay*). | Gráficos `SoftLimit`/FFT/EQ e resposta temporal do `DspDelay`. | EQ $\pm 12\text{ dB}$ (`-14,4` a `+12,1 dB`); saída contida em `[-1, +1]`. |
| **VER-RF02** | `RF02` | Revisão de esquemático/PCB (`SW1..4` e `D2..5`) e CAD 3D. | Anexo A (7 folhas KiCad) e vistas 3D do painel superior. | 0 ERC, 0 DRC e furos alinhados (`SW1..SW4` + `D2..D5`). |
| **VER-RF03** | `RF03` | Validação de arquitetura Web/MQTT e protocolo de controle. | Diagrama de arquitetura e código-fonte (`app/` e `esp32/`). | Separação áudio em tempo real vs. controle IoT. |
| **VER-RF04** | `RF04` | Verificação do protocolo UART binário (`1 kΩ`) com `CRC-8`. | Firmware (`stm32/`, `esp32/`) e revisão de interface. | Quadros validados sem corrupção aceita. |
| **VER-RF05** | `RF05` | Simulação SPICE do clamp ativo (`Q5..Q10`, `1N4007`) e buffer Hi-Z (`U1A`). | Curvas PVT (0–70 °C), THD e resposta do captador passivo. | `AIN` em `[+0,30, +4,99] V`; `0,000 mA` em `+5VA`; $Z_{\text{in}} = 1\text{ M}\Omega$. |
| **VER-RF06** | `RF06` | Simulação Bode `TL072` e regulação `CW7805` + referências. | Diagrama de Bode/*headroom* e degrau de `65 mA`. | Plana 100 Hz–10 kHz; `+5,00 V` (`-1,95 mV` no degrau). |
| **VER-RF07** | `RF07` | Simulação do *crossfade* de potência constante ($\cos/\sin$, `500 amostras` / `10,42 ms`). | Comparativo clique abrupto vs. `DspCrossfade`. | Atenuação de degrau $\ge 45\text{ dB}$ (`47,0 dB` simulado). |
| **VER-RNF01** | `RNF01` | Análise de orçamento de blocos DMA (32–64 amostras @ 48 kHz). | Especificação de arquitetura e biblioteca DSP. | Latência teórica $\le 10{,}0\text{ ms}$ (nominal $4\text{ a }7\text{ ms}$). |

---

## 26. Análise de Riscos Técnicos

Matriz de riscos técnicos considerados no projeto conceitual e medidas adotadas em nível de circuito, firmware e mecânica:

| ID | Risco Técnico | Sev./Prob. | Estado | Estratégia de Mitigação |
| :--- | :--- | :---: | :--- | :--- |
| **`R01`** | Latência $> 10\text{ ms}$ ou *overrun* de DMA | Média / Baixa | Mitigado | Blocos de 32–64 amostras, compilação `-O3` e FPU Cortex-M7. |
| **`R02`** | Dessincronia entre Web/MQTT e chaves | Média / Média | Mitigado | Quadros UART com `CRC-8` e chave `SW4` dedicada ao Modo Config. |
| **`R03`** | Sobretensão ou retorno elétrico no codec | Alta / Média | Mitigado SPICE | Clamp ativo $V_{be}$ (`Q5..Q10`, `1N4007`), resistores UART `1 kΩ` e `+5VA` dedicado (`CW7805`). |
| **`R04`** | Perda de agudos com captador passivo | Média / Alta | Mitigado | Buffer JFET Hi-Z (`U1A TL072`, `1 MΩ`) preservando ressonância em `4,1 kHz`. |
| **`R05`** | Estalos audíveis na troca de efeitos | Alta / Alta | Mitigado DSP | *Crossfade* de potência constante ($\cos/\sin$, 500 amostras / `10,42 ms`, atenuação de `47,0 dB`). |
| **`R06`** | Incompatibilidade mecânica PCB vs. gabinete | Alta / Média | Mitigado CAD | Furação unificada ($\pm 64, \pm 38\text{ mm}$) e conferência 3D de todos os recortes. |

---

## 27. Organização da Equipe

| Integrante | Responsabilidades Principais | Subsistemas |
| :--- | :--- | :--- |
| **Arthur Ramalho Souza Alves** | Simulações elétricas (SPICE/analíticas: clamp, Bode `TL072`, regulação `CW7805` e buffer Hi-Z), validação numérica DSP (48 kHz) e vídeo técnico de integridade. | `SS05`, `SS06` (sim.), `SS01` (val. DSP) |
| **Isabelle Lavínia dos Anjos Confessor** | Modelagem 3D paramétrica do gabinete imprimível (`.stl`), montagem integrada Case+PCB, conferência de furos/recortes e geração das vistas técnicas 3D. | `SS07` (Gabinete 3D) |
| **João Paulo Carneiro Fialho** | Desenvolvimento do código-fonte e firmware DSP em C++17 (`STM32H723VG`, motor `SAI/DMA`, efeitos e *crossfade*), ponte UART `CRC-8`/MQTT (`ESP32`) e suíte de testes de host. | `SS01`, `SS02` |
| **Rodrigues Matheus Lima** | Projeto dos esquemáticos elétricos no KiCad 10 (7 folhas, 0 ERC), lista de materiais (BOM), roteamento da PCB CNC (0 DRC) e consolidação documental ABNT. | `SS03`, `SS04`, `SS05`, `SS06`, `SS07` (PCB) |

---

## 28. Repositório do Projeto

- **Repositório Git:** `https://github.com/Rodriguesmath/Pedaleira-digital.git`

### Estrutura do Repositório

```text
Pedaleira-digital/
|-- docs/               # Requisitos, escopo, protocolos e esquematicos
|-- firmware/           # stm32/ (C++17 DSP) e esp32/ (ponte MQTT)
|-- app/                # Aplicacao Web e servico MQTT de configuracao
|-- ENTREGA_DISCIPLINA/ # Relatorio ABNT, esquematicos, 3D/PCB e simulacoes
`-- tests/              # Testes unitarios e scripts de simulacao
```

---

## 29. Registro do Desenvolvimento

As atividades foram conduzidas de forma incremental desde o final de agosto até dezembro de 2026, com histórico rastreável no repositório Git e divisão de responsabilidades por frente técnica: **Rodrigues Matheus Lima** concentrou-se nos esquemáticos elétricos (KiCad 10, 7 folhas, 0 ERC), na BOM (92 itens) e no roteamento da PCB CNC (0 DRC); **João Paulo Carneiro Fialho** desenvolveu o código-fonte do firmware DSP em C++17 (`STM32H723VG`), a ponte UART `CRC-8`/MQTT (`ESP32`) e os testes automatizados de host; **Arthur Ramalho Souza Alves** conduziu as simulações elétricas (SPICE/analíticas), as validações numéricas DSP a 48 kHz e o vídeo técnico de integridade; e **Isabelle Lavínia dos Anjos Confessor** realizou a modelagem 3D paramétrica do gabinete imprimível (`.stl`), a conferência mecânica Case+PCB e as vistas técnicas 3D. Todos os cinco entregáveis obrigatórios encontram-se concluídos e sincronizados na revisão `v1.2.0`. Conforme o escopo definido, a validação do projeto é integralmente conduzida por revisão de esquemáticos, projeto de PCB, modelagem 3D e simulações elétricas/DSP, sem execução de ensaios em bancada:

- **Esquemáticos KiCad 10**: **7 folhas** consolidadas com **92 componentes** e **0 violações ERC** (alimentação `CW7805` e referências, entrada analógica com clamp ativo `Q5..Q10` e `D6/D7/D13/D14 = 1N4007`, codec `CS4272`, estágio de saída `U1B` + RC 2ª ordem + `C5`/`R6` -> `J3`, `STM32H723VG`, interface UART com `ESP32` via `R_UTX/R_URX` `1 kΩ`, e chaves `SW1..SW4` com LEDs `D2..D5`).
- **Projeto de PCB CNC**: Placa dupla face (`145 × 95 mm`) para fresagem em CNC Bungard CCD, com 100% de roteamento concluído (**75 vias passantes**, **0 violações de DRC**, 250 pinos conferidos) e furação compatível com os *standoffs* M3 ($\pm 64, \pm 38\text{ mm}$) do gabinete.
- **Modelo 3D Paramétrico**: Gabinete `Gabinete_3D_Pedaleira_Digital_Imprimivel.stl` ($180{,}0 \times 120{,}0 \times 55{,}0\text{ mm}$, parede `3,0 mm`) para impressão FDM (PETG ou ABS), com furos e recortes validados para `SW1..SW4`, `D2..D5`, `J1`, `J2/J3` e `USB1/2`.
- **Simulações Elétricas (`ngspice`/Analíticas)**: Clamp ativo mantendo `AINA+/-` em `[+0,30 V, +4,99 V]` (0–70 °C) com `0,000 mA` de retorno em `+5VA` e `THD = 0,00088%` @ `0 dBFS`; resposta plana 100 Hz–10 kHz e *headroom* em `[3,85 V, 6,65 V]`; `+RAW = 11,25 V` via `D1 (1N4007)` e `+5VA = 5,00 V` (`-1,95 mV` no degrau de `65 mA`); `VREF_OP = 5,625 V`, `ADC_BIAS = 2,400 V`; preservação da ressonância em `4,1 kHz` no buffer Hi-Z (`1 MΩ`).
- **Simulações DSP C++17 (48 kHz)**: `DspOverdrive` (`THD = 39,5%` com `Tone = 1,0` e `34,9%` com `Tone = 0,25`), `DspEqualizer` (3 bandas SVF em `100 Hz`, `1 kHz` e `4 kHz`, excursão `-14,4 dB` a `+12,1 dB`), `DspCrossfade` ($\cos/\sin$ em `500 amostras` / `10,42 ms`, reduzindo degrau `|\Delta y|` de `0,3500` para `0,0016`, atenuação de `47,0 dB`) e `DspDelay` (`120 ms`, *feedback* `0,55`, *mix* `0,50`) mantendo cadeia completa em `[-1,0, +1,0]`.

---

## 30. Consolidação da Entrega Obrigatória

Com a consolidação da documentação **v1.2.0**, os artefatos obrigatórios da disciplina encontram-se unificados em `ENTREGA_DISCIPLINA/`:

1. **Documento de Requisitos (`01_Documento_Requisitos_IFPB.md`)**: Especificação integral alinhada ao relatório técnico `abnTeX2` (`main.tex`).
2. **Relatório Técnico ABNT (`02_Projeto_Conceitual_ABNT/`)**: Compilação final com figuras do gabinete 3D, prévias 3D da PCB CNC, gráficos de simulação e Anexo A com as 7 folhas esquemáticas do KiCad.
3. **CAD 3D, PCB e Simulações**: Arquivos `.stl` do gabinete, layout da PCB dupla face (`145 × 95 mm`), scripts/resultados de simulação SPICE e suíte DSP C++17 a 48 kHz.

---

## 31. Referências

- **IFPB.** *Técnicas de Prototipagem — Roteiro para Documentação Inicial do Projeto*. Instituto Federal de Educação, Ciência e Tecnologia da Paraíba (IFPB), 2026.
- **STMICROELECTRONICS.** *STM32H723xE/G — Arm Cortex-M7 32-bit MCU+FPU, 550 MHz, 1 MB Flash, 564 KB RAM* (`DS13313` Rev. 5), 2023. Disponível em: `https://www.st.com/resource/en/datasheet/stm32h723vg.pdf`.
- **CIRRUS LOGIC.** *CS4272 — 24-Bit, 192 kHz Stereo Audio CODEC* (`DS593F2`), 2015. Disponível em: `https://statics.cirrus.com/pubs/proDatasheet/CS4272_F2.pdf`.
- **ESPRESSIF SYSTEMS.** *ESP32-WROOM-32 Datasheet*, 2023. Disponível em: `https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf`.
- **TEXAS INSTRUMENTS.** *TL07xx Low-Noise FET-Input Operational Amplifiers* (`SLOS080W`), 2024. Disponível em: `https://www.ti.com/lit/ds/symlink/tl072.pdf`.
- **WEACT STUDIO.** *MiniSTM32H723 V1.2 Hardware Schematic*, 2022. Disponível em: `https://github.com/WeActStudio/WeActStudio.MiniSTM32H723`.

---

## 32. Checklist para Entrega

Verificação integral dos 23 critérios obrigatórios da Seção 32 do Roteiro IFPB:

- [x] **1. O nome do projeto foi definido?** Sim — `PED-DIGITAL`, Seção 2.
- [x] **2. O problema está claramente explicado?** Sim — Seção 5 (quadro estruturado e Pergunta de Projeto).
- [x] **3. A justificativa está fundamentada?** Sim — Seção 4.
- [x] **4. O público-alvo foi identificado?** Sim — Seção 6.
- [x] **5. O objetivo geral está definido?** Sim — Seção 7.
- [x] **6. Os objetivos específicos foram definidos?** Sim — Seção 8.
- [x] **7. Os requisitos funcionais foram especificados?** Sim — Seção 9 (`RF01..RF07`).
- [x] **8. Os requisitos não funcionais foram especificados?** Sim — Seção 10 (`RNF01..RNF06`).
- [x] **9. O escopo positivo foi definido?** Sim — Seção 11.
- [x] **10. O escopo negativo foi definido?** Sim — Seção 12.
- [x] **11. Existe um diagrama conceitual?** Sim — Seção 13.
- [x] **12. Existe uma arquitetura preliminar?** Sim — Seção 14.
- [x] **13. O projeto foi dividido em subsistemas?** Sim — Seção 15 (`SS01..SS07`).
- [x] **14. Os principais componentes foram selecionados?** Sim — Seção 16 (92 itens).
- [x] **15. A escolha dos componentes foi justificada?** Sim — Seção 17.
- [x] **16. Os datasheets foram consultados?** Sim — Seção 18.
- [x] **17. Existe uma estimativa de custo?** Sim — Seção 22 (R$ 427,50).
- [x] **18. Existe um cronograma?** Sim — Seção 23 (Etapas 1–5).
- [x] **19. Existem responsáveis pelas atividades?** Sim — Seções 15, 23 e 27.
- [x] **20. Existe uma estratégia de prototipagem?** Sim — Seção 24 (`E1`, `E2`, `E3`).
- [x] **21. Existe um plano de verificação?** Sim — Seção 25 (`VER-RF01..VER-RNF01`).
- [x] **22. Os principais riscos foram identificados?** Sim — Seção 26 (`R01..R06`).
- [x] **23. O repositório Git foi criado?** Sim — Seção 28 (`https://github.com/Rodriguesmath/Pedaleira-digital.git`).
