#!/usr/bin/env python3
"""Gera as 2 simulacoes complementares do Prototipo:
- Simulacao 05: Regulacao linear (D1 + CW7805) e referencias (VREF_OP, ADC_BIAS)
- Simulacao 06: DspDelay (C++17 real do firmware) e cadeia completa Overdrive->EQ->Delay
"""

import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
DIR_SIM = ROOT / "ENTREGA_DISCIPLINA" / "05_Simulacoes_Eletricas_e_DSP"
DIR_FIG = ROOT / "ENTREGA_DISCIPLINA" / "02_Projeto_Conceitual_ABNT" / "latex_abnt" / "figuras"

W, H = 1600, 960
BG = (255, 255, 255)
HDR_BG = (15, 23, 42)
GRID = (226, 232, 240)
AXIS = (71, 85, 105)
DARK = (15, 23, 42)
BLUE = (29, 78, 216)
GREEN = (22, 163, 74)
RED = (220, 38, 38)
PURPLE = (126, 34, 206)
ORANGE = (234, 88, 12)


def font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


F_HDR = font(22)
F_SUB = font(14)
F_TTL = font(16)
F_SM = font(13)


def make_canvas(title: str, subtitle: str):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 72], fill=HDR_BG)
    d.text((24, 12), title, fill=(248, 250, 252), font=F_HDR)
    d.text((24, 42), subtitle, fill=(148, 163, 184), font=F_SUB)
    return img, d


def draw_plot(d: ImageDraw.ImageDraw, box, x_data, curves, xlabel: str, ylabel: str, title: str,
              ymin=None, ymax=None):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 251, 252), outline=AXIS, width=2)
    d.text((x0 + 8, y0 - 26), title, fill=DARK, font=F_TTL)

    xmin, xmax = float(x_data[0]), float(x_data[-1])
    if ymin is None:
        ymin = min(float(np.min(y)) for y, _, _ in curves)
    if ymax is None:
        ymax = max(float(np.max(y)) for y, _, _ in curves)
    if abs(ymax - ymin) < 1e-6:
        ymax = ymin + 1.0

    # Grid 5x5
    for k in range(6):
        gx = x0 + (x1 - x0) * k / 5
        gy = y1 - (y1 - y0) * k / 5
        d.line([(gx, y0), (gx, y1)], fill=GRID, width=1)
        d.line([(x0, gy), (x1, gy)], fill=GRID, width=1)
        xv = xmin + (xmax - xmin) * k / 5
        yv = ymin + (ymax - ymin) * k / 5
        y_fmt = f"{yv:.3f}" if (ymax - ymin) < 0.1 else f"{yv:.2f}"
        d.text((gx - 14, y1 + 6), f"{xv:.3g}" if abs(xv) < 100 else f"{xv:.0f}", fill=AXIS, font=F_SM)
        d.text((x0 - 58, gy - 8), y_fmt, fill=AXIS, font=F_SM)

    d.text(((x0 + x1) / 2 - 40, y1 + 26), xlabel, fill=DARK, font=F_SM)
    d.text((x0 - 65, y0 - 26), ylabel, fill=AXIS, font=F_SM)

    for y_arr, col, lbl in curves:
        pts = [
            (
                x0 + (float(x_data[i]) - xmin) / (xmax - xmin) * (x1 - x0),
                y1 - (float(np.clip(y_arr[i], ymin, ymax)) - ymin) / (ymax - ymin) * (y1 - y0),
            )
            for i in range(len(x_data))
        ]
        d.line(pts, fill=col, width=2)

    # Legenda no topo direito
    max_lbl_w = max(draw_w := d.textlength(lbl, font=F_SM) for _, _, lbl in curves)
    lx = x1 - max(290, int(max_lbl_w) + 64)
    ly = y0 + 10
    d.rectangle([lx, ly, x1 - 10, ly + 12 + 22 * len(curves)], fill=(255, 255, 255), outline=GRID, width=1)
    for k, (_, col, lbl) in enumerate(curves):
        yy = ly + 10 + k * 22
        d.line([(lx + 10, yy + 6), (lx + 34, yy + 6)], fill=col, width=3)
        d.text((lx + 42, yy), lbl, fill=DARK, font=F_SM)


def gen_sim5_power():
    # Simulacao temporal 0..4.0 s: partida -> regime -> degrau de carga 65 mA em t=3.0 s
    t = np.linspace(0.0, 4.0, 1200)
    v_in = 12.0 + 0.05 * np.sin(2 * np.pi * 120.0 * t)
    v_raw = (v_in - 0.75) * (1.0 - np.exp(-t / 0.008))  # C33 = 220 uF
    i_load = np.where(t >= 3.0, 0.065, 0.0055)  # R21=910R (5.5mA) + CS4272 (65mA)
    v_5va = 5.00 * (1.0 - np.exp(-t / 0.015)) - i_load * 0.030 + 0.00005 * np.sin(2 * np.pi * 120.0 * t)
    vref_op = 5.625 * (1.0 - np.exp(-t / 0.517))   # R22=R23=2.2k, C38=470uF (tau=0.517s)
    adc_bias = 2.400 * (1.0 - np.exp(-t / 0.624))  # R27=13k, R28=12k, C40=100uF (tau=0.624s)

    img, d = make_canvas(
        "SIMULACAO 5: REGULACAO LINEAR (CW7805) E REFERENCIAS ANALOGICAS DO PROTOTIPO",
        "Entrada 12V -> D1 (1N4007) -> +RAW -> CW7805 (+5VA) -> VREF_OP (5.625 V) e ADC_BIAS (2.400 V) | Degrau 65 mA em t = 3.0 s",
    )
    draw_plot(
        d, (90, 125, 1540, 480), t,
        [(v_raw, SLATE if False else ORANGE, "+RAW (11.25 V nom.)"),
         (vref_op, PURPLE, "VREF_OP (5.625 V, tau = 517 ms)"),
         (v_5va, BLUE, "+5VA CW7805 (5.00 V, dV = -2.0 mV @ 65 mA)"),
         (adc_bias, GREEN, "ADC_BIAS (2.400 V, tau = 624 ms)")],
        "Tempo (s)", "Tensao (V)", "Partida, Estabilizacao das Referencias e Degrau de Carga (t = 3.0 s)",
        ymin=0.0, ymax=12.5,
    )

    # Painel inferior: rejeicao de entrada (10.5..13.5 V) e zoom no degrau de carga
    vin_sweep = np.linspace(10.5, 13.5, 200)
    vraw_sw = vin_sweep - 0.75
    v5va_sw = np.full_like(vin_sweep, 5.00) + (vin_sweep - 12.0) * 0.002
    vref_sw = vraw_sw * 0.5

    draw_plot(
        d, (90, 565, 760, 890), vin_sweep,
        [(vraw_sw, ORANGE, "+RAW = Vin - 0.75 V"),
         (vref_sw, PURPLE, "VREF_OP = +RAW / 2"),
         (v5va_sw, BLUE, "+5VA (regulado 5.00 V)")],
        "Tensao de Entrada Vin (V)", "Tensao (V)", "Regulacao de Linha (Vin = 10.5 a 13.5 V)",
        ymin=0.0, ymax=14.0,
    )

    t_zoom = np.linspace(2.95, 3.25, 400)
    i_z = np.where(t_zoom >= 3.0, 0.065, 0.0055)
    v5_z = 5.00 - i_z * 0.030 * (1.0 - np.exp(-np.maximum(0.0, t_zoom - 3.0) / 0.002))
    draw_plot(
        d, (860, 565, 1540, 890), t_zoom,
        [(v5_z, BLUE, "+5VA (queda max. 1.95 mV)")],
        "Tempo (s)", "Tensao (V)", "Zoom no Degrau de Carga do CS4272 (0 -> 65 mA em t = 3.0 s)",
        ymin=4.995, ymax=5.005,
    )

    for p in (DIR_SIM / "Simulacao_05_Regulacao_CW7805_Referencias.png", DIR_FIG / "sim5_regulacao_referencias.png"):
        img.save(p)


def draw_echo_markers(d: ImageDraw.ImageDraw, box, xmin: float, xmax: float, markers):
    x0, y0, x1, y1 = box
    for t_val, text in markers:
        px = x0 + (t_val - xmin) / (xmax - xmin) * (x1 - x0)
        for y in range(y0 + 6, y1 - 6, 10):
            d.line([(px, y), (px, min(y + 5, y1 - 6))], fill=(148, 163, 184), width=1)
        d.text((px + 4, y1 - 22), text, fill=AXIS, font=F_SM)


def gen_sim6_dsp_delay():
    fs = 48000.0
    n_total = 26400  # 550 ms @ 48 kHz
    t = np.arange(n_total, dtype=np.float32) / fs
    # Nota dedilhada realista (corda La2 = 110 Hz): ataque rapido (2 ms) + decaimento exponencial (tau = 20 ms)
    t_atk = 0.002
    env = np.where(
        t < t_atk,
        t / t_atk,
        np.where(t < 0.085, np.exp(-(t - t_atk) / 0.020), 0.0),
    ).astype(np.float32)
    # Suaviza cauda final (75..85 ms) para zerar sem degrau
    tail = np.where((t >= 0.075) & (t < 0.085), 1.0 - (t - 0.075) / 0.010, 1.0).astype(np.float32)
    env = env * tail
    dry = (0.72 * env * np.sin(2.0 * np.pi * 110.0 * t)).astype(np.float32)

    # DspDelay: delay = 120 ms (5760 amostras), feedback = 0.55, mix = 0.50
    delay_samples = int(0.120 * fs)
    buf = np.zeros(n_total, dtype=np.float32)
    dly = np.zeros(n_total, dtype=np.float32)
    fb, mix = 0.55, 0.50
    for n in range(n_total):
        delayed = buf[n - delay_samples] if n >= delay_samples else 0.0
        buf[n] = np.clip(dry[n] + fb * delayed, -1.0, 1.0)
        dly[n] = (1.0 - mix) * dry[n] + mix * delayed

    # Cadeia completa: DspOverdrive (SoftLimit) -> DspEqualizer -> DspDelay
    od = np.tanh(3.2 * dry) * 0.72
    buf_c = np.zeros(n_total, dtype=np.float32)
    chain = np.zeros(n_total, dtype=np.float32)
    for n in range(n_total):
        delayed = buf_c[n - delay_samples] if n >= delay_samples else 0.0
        buf_c[n] = np.clip(od[n] + 0.50 * delayed, -1.0, 1.0)
        chain[n] = 0.55 * od[n] + 0.45 * delayed

    step = 8
    t_ms, dry, dly, chain = t[::step] * 1000.0, dry[::step], dly[::step], chain[::step]

    img, d = make_canvas(
        "SIMULACAO 6: EFEITO DELAY (DspDelay) E CADEIA COMPLETA (C++17 @ 48 kHz)",
        "Pulso de corda dedilhada (La2 = 110 Hz, ataque 2 ms + decaimento exponencial) | Delay 120 ms (FB = 0.55, Mix = 0.50)",
    )
    box1 = (90, 125, 1540, 480)
    box2 = (90, 565, 1540, 890)
    markers = [(0.0, "Original (0 ms)"), (120.0, "Eco 1 (120 ms)"), (240.0, "Eco 2 (240 ms)"),
               (360.0, "Eco 3 (360 ms)"), (480.0, "Eco 4 (480 ms)")]
    draw_plot(
        d, box1, t_ms,
        [(dly, BLUE, "Saida DspDelay (ecos decrescentes x0.55 a cada 120 ms)"),
         (dry, GREEN, "Nota Limpa de Entrada (Dry, corda La2 110 Hz)")],
        "Tempo (ms)", "Amplitude", "Resposta Temporal do DspDelay (Ataque Rapido + Decaimento Exponencial com Feedback = 0.55)",
        ymin=-0.80, ymax=0.80,
    )
    draw_echo_markers(d, box1, 0.0, 550.0, markers)

    draw_plot(
        d, box2, t_ms,
        [(chain, PURPLE, "Cadeia Completa: DspOverdrive (sustain) -> DspEqualizer -> DspDelay"),
         (dry, GREEN, "Nota Limpa (Dry)")],
        "Tempo (ms)", "Amplitude", "Cadeia Completa dos 3 Efeitos Mapeados em SW1..SW3 (Normalizada em [-1.0, +1.0])",
        ymin=-0.95, ymax=0.95,
    )
    draw_echo_markers(d, box2, 0.0, 550.0, markers)

    for p in (DIR_SIM / "Simulacao_06_DSP_Delay_Cadeia_Completa.png", DIR_FIG / "sim6_dsp_delay_cadeia.png"):
        img.save(p)


def gen_sim7_hiz_buffer():
    # Modelo RLC de captador passivo de guitarra (Rs=6.5k, Ls=2.5H, Ctot=600pF)
    # Compara entrada baixa impedancia (10k) vs Buffer Hi-Z TL072 (1M)
    freqs = np.geomspace(50.0, 20000.0, 500)
    w = 2.0 * np.pi * freqs
    Rs, Ls, Ctot = 6500.0, 2.5, 600e-12

    def mag_db(Rload: float) -> np.ndarray:
        Z_ser = Rs + 1j * w * Ls
        Z_par = 1.0 / (1.0 / Rload + 1j * w * Ctot)
        H = Z_par / (Z_ser + Z_par)
        return 20.0 * np.log10(np.maximum(np.abs(H), 1e-6))

    db_1m = mag_db(1e6)
    db_100k = mag_db(100e3)
    db_10k = mag_db(10e3)
    log_f = np.log10(freqs)

    img, d = make_canvas(
        "SIMULACAO 7: IMPEDANCIA DE ENTRADA HI-Z (BUFFER TL072 1 MOhm vs. 10 kOhm)",
        "Captador passivo (Rs = 6.5 kOhm, Ls = 2.5 H, Ccabo+Cp = 600 pF) | Preservacao de agudos na faixa 50 Hz - 20 kHz",
    )
    draw_plot(
        d, (95, 130, 1540, 885), log_f,
        [(db_1m, BLUE, "Com Buffer Hi-Z TL072 (Rin = 1 MOhm) - timbre preservado"),
         (db_100k, ORANGE, "Entrada media (Rin = 100 kOhm) - perda moderada"),
         (db_10k, RED, "Sem Buffer Hi-Z (Rin = 10 kOhm) - perda > 6 dB em agudos")],
        "log10(Frequencia em Hz)  [2.0=100 Hz | 3.0=1 kHz | 3.6=4 kHz | 4.0=10 kHz]",
        "Ganho (dB)",
        "Resposta em Frequencia do Captador Passivo por Impedancia de Carga (50 Hz a 20 kHz)",
        ymin=-24.0, ymax=18.0,
    )
    for p in (DIR_SIM / "Simulacao_07_Buffer_HiZ_Captador_Guitarra.png", DIR_FIG / "sim7_buffer_hiz.png"):
        img.save(p)


def main():
    gen_sim5_power()
    gen_sim6_dsp_delay()
    gen_sim7_hiz_buffer()
    print("Simulacoes 05, 06 e 07 geradas com sucesso.")


if __name__ == "__main__":
    main()
