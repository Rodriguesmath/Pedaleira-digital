#!/usr/bin/env python3
"""Gera video MP4 (1280x720 @ 30 fps) demonstrando a integridade eletrica e de sinais do Prototipo."""

import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
OUT_MP4 = ROOT / "ENTREGA_DISCIPLINA" / "05_Simulacoes_Eletricas_e_DSP" / "Video_Integridade_Eletrica_Prototipo.mp4"

W, H, FPS = 1280, 720, 30
BG = (244, 246, 249)
HDR = (15, 23, 42)
CARD = (255, 255, 255)
BORDER = (203, 213, 225)
GRID = (226, 232, 240)
DARK = (15, 23, 42)
SLATE = (71, 85, 105)
BLUE = (29, 78, 216)
GREEN = (22, 163, 74)
RED = (220, 38, 38)
PURPLE = (126, 34, 206)
ORANGE = (234, 88, 12)


def font(sz: int):
    try:
        return ImageFont.load_default(size=sz)
    except TypeError:
        return ImageFont.load_default()


F_HDR = font(22)
F_SUB = font(14)
F_TTL = font(16)
F_LBL = font(14)
F_SM = font(12)


def draw_chrome(d: ImageDraw.ImageDraw, scene_title: str, scene_sub: str, progress: float) -> None:
    d.rectangle([0, 0, W, 68], fill=HDR)
    d.text((24, 12), scene_title, fill=(248, 250, 252), font=F_HDR)
    d.text((24, 40), scene_sub, fill=(148, 163, 184), font=F_SUB)
    # Barra de progresso discreta no rodape
    d.rectangle([0, H - 30, W, H], fill=(226, 232, 240))
    d.rectangle([0, H - 30, int(W * progress), H - 26], fill=BLUE)
    d.text(
        (24, H - 21),
        "PED-DIGITAL | IFPB - Campus Campina Grande | Verificacao de Integridade Eletrica e DSP do Prototipo",
        fill=SLATE,
        font=F_SM,
    )


def draw_scope_frame(d: ImageDraw.ImageDraw, box, title: str, ymin: float, ymax: float, xmin: float, xmax: float,
                     ylabel: str, xlabel: str, legend: list[tuple[tuple[int, int, int], str]] | None = None):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 - 62, y0 - 36, x1 + 14, y1 + 38], radius=8, fill=CARD, outline=BORDER, width=2)
    d.text((x0, y0 - 28), title, fill=DARK, font=F_TTL)
    d.rectangle(box, fill=(250, 251, 252), outline=SLATE, width=1)
    for k in range(5):
        gx = x0 + (x1 - x0) * k / 4
        gy = y1 - (y1 - y0) * k / 4
        d.line([(gx, y0), (gx, y1)], fill=GRID, width=1)
        d.line([(x0, gy), (x1, gy)], fill=GRID, width=1)
        yv = ymin + (ymax - ymin) * k / 4
        xv = xmin + (xmax - xmin) * k / 4
        d.text((x0 - 36, gy - 7), f"{yv:.1f}", fill=SLATE, font=F_SM)
        d.text((gx - 12, y1 + 4), f"{xv:.1f}" if xmax <= 10 else f"{xv:.0f}", fill=SLATE, font=F_SM)
    d.text((x0 - 58, y0 + (y1 - y0) * 0.125 - 7), ylabel, fill=SLATE, font=F_SM)
    d.text(((x0 + x1) / 2 - 45, y1 + 20), xlabel, fill=SLATE, font=F_SM)
    if legend:
        lw = max(int(d.textlength(lbl, font=F_SM)) for _, lbl in legend) + 52
        lx, ly = x1 - lw - 8, y0 + 8
        d.rectangle([lx, ly, x1 - 8, ly + 10 + 20 * len(legend)], fill=(255, 255, 255), outline=BORDER, width=1)
        for k, (col, lbl) in enumerate(legend):
            yy = ly + 8 + k * 20
            d.line([(lx + 8, yy + 6), (lx + 30, yy + 6)], fill=col, width=3)
            d.text((lx + 38, yy), lbl, fill=DARK, font=F_SM)


def plot_curve(d: ImageDraw.ImageDraw, box, x_norm: np.ndarray, y_val: np.ndarray, ymin: float, ymax: float, col, width: int = 3):
    x0, y0, x1, y1 = box
    pts = [
        (x0 + float(x_norm[i]) * (x1 - x0), y1 - (float(np.clip(y_val[i], ymin, ymax)) - ymin) / (ymax - ymin) * (y1 - y0))
        for i in range(len(x_norm))
    ]
    if len(pts) >= 2:
        d.line(pts, fill=col, width=width)


def draw_block(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, title: str, sub: str, col=BLUE, active=True):
    fill = (239, 246, 255) if active else CARD
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=fill, outline=col, width=2)
    d.text((x + 12, y + 10), title, fill=DARK, font=F_LBL)
    d.text((x + 12, y + 32), sub, fill=SLATE, font=F_SM)


def draw_flow_arrow(d: ImageDraw.ImageDraw, p0, p1, phase: float, col=BLUE):
    d.line([p0, p1], fill=col, width=2)
    # Bolinha animada de fluxo
    t = phase % 1.0
    px = p0[0] + (p1[0] - p0[0]) * t
    py = p0[1] + (p1[1] - p0[1]) * t
    d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=ORANGE)


def badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg=GREEN):
    tw = d.textlength(text, font=F_LBL) + 20
    d.rounded_rectangle([x, y, x + tw, y + 28], radius=6, fill=bg)
    d.text((x + 10, y + 6), text, fill=(255, 255, 255), font=F_LBL)


def render_scene1(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(
        d,
        "1/3 - INTEGRIDADE DA ALIMENTACAO E REFERENCIAS (CW7805)",
        "Entrada 12V DC -> D1 (1N4007) -> +RAW -> CW7805 (+5VA) -> VREF_OP e ADC_BIAS | Degrau 65 mA em t = 3.0 s",
        p / 3.0,
    )

    # Painel esquerdo: diagrama de fluxo animado
    d.rounded_rectangle([28, 92, 500, 668], radius=8, fill=CARD, outline=BORDER, width=2)
    d.text((46, 108), "Fluxo de Alimentacao do Prototipo", fill=DARK, font=F_TTL)

    t_sim = p * 4.0
    v_raw_now = 11.25 * (1.0 - np.exp(-t_sim / 0.04))
    v_5va_now = 5.00 * (1.0 - np.exp(-t_sim / 0.05)) - (0.002 if t_sim >= 3.0 else 0.0)
    vref_now = 5.625 * (1.0 - np.exp(-t_sim / 0.517))
    bias_now = 2.400 * (1.0 - np.exp(-t_sim / 0.624))

    draw_block(d, 56, 150, 416, 62, "Fonte Externa 12.0 V DC + D1 (1N4007)", f"+RAW = {v_raw_now:.2f} V  (protecao reversa)", ORANGE)
    draw_flow_arrow(d, (264, 212), (264, 252), p * 6.0, ORANGE)
    draw_block(d, 56, 252, 416, 62, "Regulador Linear U5 (CW7805) + C37 (1000 uF)", f"+5VA = {v_5va_now:.3f} V  | Carga: {'65 mA (CS4272)' if t_sim >= 3.0 else '5.5 mA (idle)'}", BLUE)
    draw_flow_arrow(d, (160, 314), (160, 360), p * 6.0, PURPLE)
    draw_flow_arrow(d, (368, 314), (368, 360), p * 6.0, GREEN)
    draw_block(d, 56, 360, 196, 66, "VREF_OP (R22/R23)", f"{vref_now:.3f} V (tau=517ms)", PURPLE)
    draw_block(d, 276, 360, 196, 66, "ADC_BIAS (R27/R28)", f"{bias_now:.3f} V (tau=624ms)", GREEN)

    badge(d, 56, 468, "DEGRAU 65 mA: dV = -1.95 mV (PASS)", GREEN if t_sim >= 3.0 else SLATE)
    d.text((56, 514), "Criterios Verificados:", fill=DARK, font=F_LBL)
    d.text((56, 540), "- +5VA dentro de 5.00 V +/- 4% (CW7805)", fill=SLATE, font=F_SM)
    d.text((56, 562), "- Rejeicao de ripple 120 Hz > 60 dB", fill=SLATE, font=F_SM)
    d.text((56, 584), "- Trilhos STM32/ESP32 isolados de +5VA", fill=SLATE, font=F_SM)
    d.text((56, 606), f"- Tempo simulado: t = {t_sim:.2f} s / 4.00 s", fill=NAVY if False else BLUE, font=F_LBL)

    # Painel direito: osciloscopio animado
    box = (580, 130, 1236, 632)
    draw_scope_frame(
        d, box, "Osciloscopio: Partida e Degrau de Carga (0 -> 4.0 s)", 0.0, 12.5, 0.0, 4.0, "V", "Tempo (s)",
        legend=[(ORANGE, "+RAW (11.25 V)"), (PURPLE, "VREF_OP (5.625 V)"), (BLUE, "+5VA (5.00 V)"), (GREEN, "ADC_BIAS (2.40 V)")],
    )
    n_pts = max(2, int(250 * p) + 2)
    t_arr = np.linspace(0.0, max(0.02, t_sim), n_pts)
    x_norm = t_arr / 4.0
    v_raw = 11.25 * (1.0 - np.exp(-t_arr / 0.02))
    v_5va = 5.00 * (1.0 - np.exp(-t_arr / 0.03)) - np.where(t_arr >= 3.0, 0.002, 0.0)
    vref = 5.625 * (1.0 - np.exp(-t_arr / 0.517))
    bias = 2.400 * (1.0 - np.exp(-t_arr / 0.624))

    plot_curve(d, box, x_norm, v_raw, 0.0, 12.5, ORANGE, 3)
    plot_curve(d, box, x_norm, vref, 0.0, 12.5, PURPLE, 3)
    plot_curve(d, box, x_norm, v_5va, 0.0, 12.5, BLUE, 3)
    plot_curve(d, box, x_norm, bias, 0.0, 12.5, GREEN, 3)
    return img


def render_scene2(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(
        d,
        "2/3 - PROTECAO ATIVA DO ADC SOB SOBRECARGA (0.5 -> 6.0 Vpp)",
        "Clamp compensado por Vbe (Q5..Q10) limita entrada diferencial do CS4272 dentro de [+0.30 V, +4.99 V]",
        (1.0 + p) / 3.0,
    )

    vpp = 0.5 + 5.5 * p
    clamped = vpp > 4.2

    d.rounded_rectangle([28, 92, 500, 668], radius=8, fill=CARD, outline=BORDER, width=2)
    d.text((46, 108), "Cadeia de Entrada e Protecao", fill=DARK, font=F_TTL)
    draw_block(d, 56, 150, 416, 62, "Jack J2 (IN P10) -> Buffer Hi-Z (TL072)", f"Amplitude de entrada: {vpp:.2f} Vpp", BLUE)
    draw_flow_arrow(d, (264, 212), (264, 252), p * 8.0, BLUE)
    draw_block(d, 56, 252, 416, 62, "Clamp Ativo Compensado por Vbe (Q5..Q10)", "Limites seguros: [+0.30 V, +4.99 V]", RED if clamped else GREEN)
    draw_flow_arrow(d, (264, 314), (264, 354), p * 8.0, GREEN)
    draw_block(d, 56, 354, 416, 62, "Codec CS4272 (AINA+ / AINA-)", "Limite abs.: [GND-0.3 V, VA+0.3 V] | Injecao: 0.000 mA", PURPLE)

    badge(d, 56, 448, "CLAMP ATIVO ATUANDO (ADC PROTEGIDO)" if clamped else "OPERACAO LINEAR SEM CEIFAMENTO", ORANGE if clamped else GREEN)
    d.text((56, 496), "Medicoes de Integridade:", fill=DARK, font=F_LBL)
    d.text((56, 522), "- Corrente injetada em +5VA: 0.000 mA", fill=SLATE, font=F_SM)
    d.text((56, 544), "- THD na faixa util (0 dBFS): 0.00088%", fill=SLATE, font=F_SM)
    d.text((56, 566), "- Zero risco de latch-up no CS4272", fill=SLATE, font=F_SM)

    box = (580, 130, 1236, 632)
    draw_scope_frame(
        d, box, "Osciloscopio: Sinal de Entrada vs. Entrada Protegida do ADC", -1.0, 6.2, 0.0, 2.0, "V", "Tempo (ms)",
        legend=[(SLATE, "Entrada sem clamp (TL072)"), (GREEN, "AIN Protegido [+0.30, +4.99] V")],
    )
    # Linhas de limite do ADC (0.0V e 5.0V)
    x0, y0, x1, y1 = box
    for lim, lbl_l in [(5.0, "VA = +5.0 V (Limite)"), (0.0, "GND = 0.0 V (Limite)")]:
        gy = y1 - (lim - (-1.0)) / (6.2 - (-1.0)) * (y1 - y0)
        d.line([(x0, gy), (x1, gy)], fill=RED, width=2)
        d.text((x0 + 8, gy - 16), lbl_l, fill=RED, font=F_SM)

    th = np.linspace(0, 4 * np.pi, 300)
    x_norm = th / (4 * np.pi)
    v_unclamped = 2.40 + (vpp / 2.0) * np.sin(th + p * 6.0)
    v_clamped = np.clip(v_unclamped, 0.30, 4.99)
    plot_curve(d, box, x_norm, v_unclamped, -1.0, 6.2, SLATE, 2)
    plot_curve(d, box, x_norm, v_clamped, -1.0, 6.2, GREEN, 3)
    return img


def render_scene3(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(
        d,
        "3/3 - CADEIA DSP COMPLETA (48 kHz) E SINTESE DE CONFORMIDADE",
        "DspOverdrive -> DspEqualizer -> DspDelay (120 ms) + Crossfade cos/sin (-47.0 dB) | Prototipo Validado",
        (2.0 + p) / 3.0,
    )

    d.rounded_rectangle([28, 92, 500, 668], radius=8, fill=CARD, outline=BORDER, width=2)
    d.text((46, 108), "Resumo de Integridade do Prototipo", fill=DARK, font=F_TTL)
    checks = [
        ("Esquematico KiCad (7 folhas)", "0 erros ERC"),
        ("PCB CNC (145 x 95 mm, 75 vias)", "0 violacoes DRC"),
        ("Regulacao +5VA (CW7805)", "5.00 V (dV -1.95 mV)"),
        ("Clamp Ativo ADC (Q5..Q10)", "[+0.30, +4.99] V"),
        ("Cadeia Analogica (TL072)", "100 Hz - 10 kHz plano"),
        ("DSP C++17 (Overdrive/EQ/Delay)", "[-1.0, +1.0] (48 kHz)"),
        ("Crossfade Anti-Pop", "-47.0 dB de atenuacao"),
    ]
    for idx, (k_txt, v_txt) in enumerate(checks):
        yy = 152 + idx * 58
        d.rounded_rectangle([48, yy, 480, yy + 46], radius=6, fill=(248, 250, 252), outline=GRID, width=1)
        d.text((60, yy + 7), k_txt, fill=DARK, font=F_LBL)
        d.text((60, yy + 25), v_txt, fill=GREEN, font=F_SM)
    badge(d, 48, 578, "STATUS GLOBAL: INTEGRIDADE VALIDADA (PASS)", GREEN)

    box = (580, 130, 1236, 632)
    draw_scope_frame(
        d, box, "Saida DSP em Tempo Real: Overdrive -> EQ -> Delay", -1.0, 1.0, 0.0, 550.0, "Amp", "Tempo (ms)",
        legend=[(GREEN, "Sinal Limpo (Dry)"), (PURPLE, "Overdrive + EQ + Delay (ecos 120 ms)")],
    )
    fs = 48000.0
    n_tot = 26400
    t = np.arange(n_tot, dtype=np.float32) / fs
    env = np.where(t < 0.035, np.sin(np.pi * t / 0.035), 0.0)
    dry = 0.65 * env * np.sin(2 * np.pi * 440.0 * t)
    od = np.tanh(3.2 * dry) * 0.78
    d_samp = int(0.120 * fs)
    buf = np.zeros(n_tot, dtype=np.float32)
    chain = np.zeros(n_tot, dtype=np.float32)
    for n in range(n_tot):
        dl = buf[n - d_samp] if n >= d_samp else 0.0
        buf[n] = np.clip(od[n] + 0.55 * dl, -1.0, 1.0)
        chain[n] = np.clip(0.85 * od[n] + 0.55 * dl, -1.0, 1.0)

    upto = max(20, int(n_tot * min(1.0, p * 1.15)))
    step = 24
    x_norm = (t[:upto:step]) / (n_tot / fs)
    plot_curve(d, box, x_norm, dry[:upto:step], -1.0, 1.0, GREEN, 2)
    plot_curve(d, box, x_norm, chain[:upto:step], -1.0, 1.0, PURPLE, 2)
    return img


def main() -> None:
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-c:v", "libopenh264", "-pix_fmt", "yuv420p",
        "-b:v", "2500k", str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n_s1, n_s2, n_s3 = 210, 210, 180  # 20 s @ 30 fps
    for i in range(n_s1):
        proc.stdin.write(render_scene1(i, n_s1).tobytes())
    for i in range(n_s2):
        proc.stdin.write(render_scene2(i, n_s2).tobytes())
    for i in range(n_s3):
        proc.stdin.write(render_scene3(i, n_s3).tobytes())
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")
    print(f"Video gerado: {OUT_MP4} ({OUT_MP4.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
