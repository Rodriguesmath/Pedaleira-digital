# Resumo das Simulações Elétricas (SPICE) e Funcionais (DSP C++17) — Protótipo (`v1.2.0`)

Este documento consolida as evidências de simulação da cadeia analógica de áudio e dos algoritmos DSP do **Protótipo / MVP Rev. A** da **Pedaleira Digital de Efeitos Configuráveis para Instrumentos Musicais (`PED-DIGITAL`)** (`Fs = 48 kHz`), alinhadas ao Capítulo 5 e à Tabela 11 de `main.tex` (`v1.2.0`).

## 1. Índice das Figuras Anotadas (Ordem da Tabela 11 de `main.tex`)

| # | Arquivo | Domínio | O que comprova |
| :--- | :--- | :--- | :--- |
| 1 | [`Simulacao_01_Clamp_Ativo_ADC_SPICE.png`](Simulacao_01_Clamp_Ativo_ADC_SPICE.png) | SPICE (`ngspice`) | Clamp ativo do ADC (`Q5..Q10`) compensado por $V_{be}$, cantos PVT (`0–70 °C`), falta *off-state* (`±12 V`) e THD na faixa útil. |
| 2 | [`Simulacao_02_Resposta_Frequencia_Bode_SPICE.png`](Simulacao_02_Resposta_Frequencia_Bode_SPICE.png) | SPICE (`ngspice`) | Diagrama de Bode (`100 Hz – 10 kHz`) e margens de *headroom* da cadeia `TL072` (`10,5 V` e `12,6 V`). |
| 3 | [`Simulacao_05_Regulacao_CW7805_Referencias.png`](Simulacao_05_Regulacao_CW7805_Referencias.png) | Analítico / Elétrico | Regulação `CW7805` (`+5VA = 5,00 V`), degrau de `65 mA` (`ΔV = 1,95 mV`) e referências `VREF_OP` (`5,625 V`) / `ADC_BIAS` (`2,400 V`). |
| 4 | [`Simulacao_07_Buffer_HiZ_Captador_Guitarra.png`](Simulacao_07_Buffer_HiZ_Captador_Guitarra.png) | Analítico / Elétrico | Casamento de impedância do buffer Hi-Z (`U1A TL072`, `1 MΩ`) com captador passivo ($R_s = 6{,}5\text{ k}\Omega$, $L_s = 2{,}5\text{ H}$, $C_{\text{tot}} = 600\text{ pF}$) vs. cargas de `100 kΩ` e `10 kΩ`. |
| 5 | [`Simulacao_03_DSP_Overdrive_EQ_3Bandas.png`](Simulacao_03_DSP_Overdrive_EQ_3Bandas.png) | DSP C++17 (`48 kHz`) | Curva de transferência `SoftLimit`, espectro FFT do *Overdrive* (`THD = 39,5%` / `34,9%`) e resposta do EQ de 3 bandas. |
| 6 | [`Simulacao_04_DSP_Crossfade_AntiPop.png`](Simulacao_04_DSP_Crossfade_AntiPop.png) | DSP C++17 (`48 kHz`) | Supressão de clique com *crossfade* de potência constante ($\cos/\sin$) em `500` amostras (`10,42 ms`) vs. corte abrupto (`47,0 dB` de atenuação). |
| 7 | [`Simulacao_06_DSP_Delay_Cadeia_Completa.png`](Simulacao_06_DSP_Delay_Cadeia_Completa.png) | DSP (`48 kHz`) | Resposta temporal do `DspDelay` (`120 ms`, *feedback* `0,55`, *mix* `0,50`) e cadeia completa *Overdrive* $\rightarrow$ EQ $\rightarrow$ *Delay*. |

> **Nota Técnica:** Os gráficos [`Simulacao_01_Clamp_Ativo_ADC_SPICE.png`](Simulacao_01_Clamp_Ativo_ADC_SPICE.png) e [`Simulacao_02_Resposta_Frequencia_Bode_SPICE.png`](Simulacao_02_Resposta_Frequencia_Bode_SPICE.png) foram capturados diretamente na bancada SPICE de validação do *front-end* (preservando o banner legado no rodapé da figura) e correspondem à verificação de integridade elétrica da cadeia analógica do protótipo.

## 2. Vídeo Demonstrativo

- [`Video_Integridade_Eletrica_Prototipo.mp4`](Video_Integridade_Eletrica_Prototipo.mp4) (`1280×720`, `40 s`, 5 etapas) — Síntese animada da integridade elétrica (clamp ativo, Bode, regulação `CW7805`, buffer Hi-Z) e validação funcional DSP.

## 3. Resultados Elétricos (SPICE e Analíticos)

- **Clamp Ativo do ADC (`Simulacao_01`):** excursão contida em **`[+0,3159 V, +4,7416 V]`** (nominal) e dentro de **`[+0,30 V, +4,99 V]`** em `0–70 °C`, com **`0,000 mA`** de injeção de retorno em `+5VA` e `THD = 0,00088%` em `0 dBFS`.
- **Cadeia Analógica `TL072` (`Simulacao_02`):** resposta plana em `100 Hz – 10 kHz` e excursão interna dentro de `[3,85 V, 6,65 V]` com fonte em `10,5 V` (margem de *headroom* de `3,85 V`).
- **Regulação Linear `CW7805` e Referências (`Simulacao_05`):** com entrada de `12,0 V` via `D1` (`1N4007`), **`+RAW = 11,25 V`** e o regulador **`CW7805`** mantém **`+5VA = 5,00 V`** com queda de apenas **`1,95 mV`** sob degrau de carga de `65 mA` do `CS4272`; os divisores filtrados estabilizam **`VREF_OP = 5,625 V`** ($\tau = 517\text{ ms}$) e **`ADC_BIAS = 2,400 V`** ($\tau = 624\text{ ms}$).
- **Buffer Hi-Z de Entrada (`Simulacao_07`, `U1A TL072`):** impedância de entrada de **`1 MΩ`** preserva o pico de ressonância natural do captador em `~4,1 kHz`, evitando perda de agudos superior a `6 dB` típica de cargas de `10 kΩ`.

## 4. Resultados Funcionais (DSP C++17, `Fs = 48 kHz`)

- **Overdrive (`DspOverdrive`, `Simulacao_03`):** saturação cúbica suave `SoftLimit` + filtro passa-baixas `DspSvf` (`THD = 39,5%` com `Tone = 1,0` e `34,9%` com `Tone = 0,25`).
- **Equalizador 3 Bandas (`DspEqualizer`, `Simulacao_03`):** três bandas SVF (`100 Hz`, `1 kHz`, `4 kHz`) com excursão de `-14,4 dB` a `+12,1 dB`.
- **Crossfade Anti-Pop (`DspCrossfade`, `Simulacao_04`):** redução do degrau $|\Delta y|$ na troca de efeitos de `0,3500` para `0,0016` (`47,0 dB` de atenuação em `500` amostras / `10,42 ms`).
- **Efeito Delay e Cadeia Completa (`DspDelay`, `Simulacao_06`):** `DspDelay` (`120 ms`, *feedback* `0,55`, *mix* `0,50`) reproduz ecos decrescentes exatos em **`120, 240, 360 e 480 ms`**, mantendo a cadeia completa (*Overdrive* $\rightarrow$ EQ $\rightarrow$ *Delay*) normalizada em **`[-1,0, +1,0]`**.
