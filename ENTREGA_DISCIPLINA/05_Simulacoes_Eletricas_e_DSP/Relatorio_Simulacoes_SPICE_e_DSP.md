# Resumo das Simulações Elétricas (SPICE) e Funcionais (DSP C++17) — Protótipo

Este documento consolida as evidências de simulação da cadeia analógica de áudio e dos algoritmos DSP do protótipo da **Pedaleira Digital (`PED-DIGITAL`)** (`Fs = 48 kHz`).

## 1. Índice das Figuras Anotadas

| # | Arquivo | Domínio | O que comprova |
| :--- | :--- | :--- | :--- |
| 1 | [`Simulacao_01_Clamp_Ativo_ADC_SPICE.png`](Simulacao_01_Clamp_Ativo_ADC_SPICE.png) | SPICE (`ngspice`) | Clamp ativo compensado por $V_{be}$, corners PVT (`0–70 °C`), falta *off-state* (`±12 V`) e THD na faixa útil. |
| 2 | [`Simulacao_02_Resposta_Frequencia_Bode_SPICE.png`](Simulacao_02_Resposta_Frequencia_Bode_SPICE.png) | SPICE (`ngspice`) | Diagrama de Bode (`100 Hz – 10 kHz`) dos estágios `TL072` e margens de *headroom* (`10.5 V` e `12.6 V`). |
| 3 | [`Simulacao_03_DSP_Overdrive_EQ_3Bandas.png`](Simulacao_03_DSP_Overdrive_EQ_3Bandas.png) | DSP C++17 (`48 kHz`) | Curva de transferência `SoftLimit`, espectro FFT (`THD = 39.5%` / `34.9%`) e resposta em frequência do EQ de 3 bandas. |
| 4 | [`Simulacao_04_DSP_Crossfade_AntiPop.png`](Simulacao_04_DSP_Crossfade_AntiPop.png) | DSP C++17 (`48 kHz`) | Supressão de clique de chaveamento via crossfade $\cos/\sin$ em `500` amostras (`10.42 ms`): atenuação de **`47.0 dB`**. |
| 5 | [`Simulacao_05_Regulacao_CW7805_Referencias.png`](Simulacao_05_Regulacao_CW7805_Referencias.png) | Analítico / Elétrico | Regulação `CW7805` (`+5VA = 5.00 V`), degrau `65 mA` (`ΔV = -1.95 mV`) e referências `VREF_OP` (`5.625 V`) / `ADC_BIAS` (`2.400 V`). |
| 6 | [`Simulacao_06_DSP_Delay_Cadeia_Completa.png`](Simulacao_06_DSP_Delay_Cadeia_Completa.png) | DSP (`48 kHz`) | Resposta temporal do `DspDelay` (`120 ms`, *feedback* `0.55`) e cadeia completa `Overdrive → EQ → Delay`. |
| 7 | [`Simulacao_07_Buffer_HiZ_Captador_Guitarra.png`](Simulacao_07_Buffer_HiZ_Captador_Guitarra.png) | Analítico / Elétrico | Captador passivo ($R_s = 6{,}5\text{ k}\Omega$, $L_s = 2{,}5\text{ H}$, $C_{\text{tot}} = 600\text{ pF}$): buffer Hi-Z `U1A TL072` (`1 MΩ`) vs. cargas de `100 kΩ` e `10 kΩ`. |

## 2. Resultados Elétricos (SPICE)
- **Buffer Hi-Z de Entrada (`U1A TL072`):** impedância de entrada de **`1 MΩ`** preserva o pico de ressonância natural do captador em `~4,1 kHz`, evitando perda de agudos superior a `6 dB` típica de entradas de `10 kΩ`.
- **Clamp Ativo do ADC:** excursão contida em **`[+0.3159 V, +4.7416 V]`** (nominal) e dentro de `[+0.30 V, +4.99 V]` em `0–70 °C`, com **`0.000 mA`** de injeção em `+5VA` e `THD = 0.00088%` em `0 dBFS`.
- **Cadeia Analógica (`TL072`):** resposta plana em `100 Hz – 10 kHz` e margem de `3.85 V` sem ceifamento com fonte em `10.5 V`.

## 3. Resultados Funcionais (DSP C++17)
- **Overdrive (`DspOverdrive`):** saturação cúbica suave `SoftLimit` + filtro passa-baixas `DspSvf` (`THD = 39.5%` com `Tone = 1.0`).
- **Equalizador 3 Bandas (`DspEqualizer`):** excursão de `-14.4 dB` a `+12.1 dB` nas bandas de `100 Hz`, `1 kHz` e `4 kHz`.
- **Crossfade Anti-Pop (`DspCrossfade`):** redução do degrau $|\Delta y|$ na troca de efeitos de `0.3500` para `0.0016` (`47.0 dB` de atenuação).
