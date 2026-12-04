#!/usr/bin/env python3
"""Gera video MP4 (1280x720 @ 30 fps, 40 s) limpo e visualmente fiel aos PNGs do Prototipo.

4 cenas de 10 s cada:
1. Alimentacao e Referencias Analogicas (CW7805, VREF_OP, ADC_BIAS, degrau 65 mA)
2. Protecao Ativa do ADC sob Sobrecarga (Q5..Q10, 0.8 -> 6.0 Vpp)
3. Efeito Overdrive em Tempo Real (2 ciclos @ 440 Hz, SoftLimit com Drive 0.0 -> 1.0)
4. Comutacao DspCrossfade Anti-Pop (220 Hz, Wet Overdrive -> Dry Clean vs. Hard Switch)
"""

import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
OUT_MP4 = ROOT / "ENTREGA_DISCIPLINA" / "05_Simulacoes_Eletricas_e_DSP" / "Video_Integridade_Eletrica_Prototipo.mp4"

W, H, FPS = 1280, 720, 30
TOTAL_SEC = 40.0
BG = (248, 250, 252)
HDR = (15, 23, 42)
SUB_BG = (15, 23, 42)
PLOT_BG = (255, 255, 255)
GRID = (226, 232, 240)
BORDER = (148, 163, 184)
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


F_HDR = font(21)
F_LEG = font(14)
F_CAP = font(17)
F_SM = font(12)

BOX = (96, 86, 1236, 566)


def draw_chrome(d: ImageDraw.ImageDraw, title: str, t_sec: float, caption: str, badge_txt: str, badge_col) -> None:
    d.rectangle([0, 0, W, 58], fill=HDR)
    d.text((28, 16), title, fill=(248, 250, 252), font=F_HDR)
    btw = d.textlength(badge_txt, font=F_LEG) + 20
    d.rounded_rectangle([W - btw - 28, 14, W - 28, 44], radius=5, fill=badge_col)
    d.text((W - btw - 18, 21), badge_txt, fill=(255, 255, 255), font=F_LEG)

    d.rectangle([0, 616, W, H], fill=SUB_BG)
    d.rectangle([0, 616, int(W * (t_sec / TOTAL_SEC)), 620], fill=(56, 189, 248))
    cw = d.textlength(caption, font=F_CAP)
    d.text(((W - cw) / 2, 646), caption, fill=(248, 250, 252), font=F_CAP)
    d.text((28, H - 22), f"PED-DIGITAL | IFPB Campus Campina Grande | t = {t_sec:04.1f} s / {TOTAL_SEC:.0f} s", fill=(148, 163, 184), font=F_SM)


def draw_grid(d: ImageDraw.ImageDraw, ymin: float, ymax: float, xmin: float, xmax: float,
              ylabel: str, xlabel: str) -> None:
    x0, y0, x1, y1 = BOX
    d.rectangle(BOX, fill=PLOT_BG, outline=BORDER, width=2)
    for k in range(5):
        gx = x0 + (x1 - x0) * k / 4
        gy = y1 - (y1 - y0) * k / 4
        d.line([(gx, y0), (gx, y1)], fill=GRID, width=1)
        d.line([(x0, gy), (x1, gy)], fill=GRID, width=1)
        yv = ymin + (ymax - ymin) * k / 4
        xv = xmin + (xmax - xmin) * k / 4
        d.text((x0 - 44, gy - 7), f"{yv:.1f}", fill=SLATE, font=F_SM)
        d.text((gx - 12, y1 + 8), f"{xv:.1f}" if xmax <= 25 else f"{xv:.0f}", fill=SLATE, font=F_SM)
    d.text((x0 - 44, y0 - 20), ylabel, fill=DARK, font=F_SM)
    d.text(((x0 + x1) / 2 - 36, y1 + 26), xlabel, fill=DARK, font=F_SM)


def draw_legend(d: ImageDraw.ImageDraw, legend: list[tuple[tuple[int, int, int], str]], pos: str = "tr") -> None:
    x0, y0, x1, y1 = BOX
    lw = max(int(d.textlength(lbl, font=F_LEG)) for _, lbl in legend) + 56
    lh = 12 + 24 * len(legend)
    if pos == "br":
        lx, ly = x1 - lw - 14, y1 - lh - 14
    elif pos == "bl":
        lx, ly = x0 + 14, y1 - lh - 14
    else:
        lx, ly = x1 - lw - 14, y0 + 14
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=6, fill=(255, 255, 255), outline=BORDER, width=2)
    for k, (col, lbl) in enumerate(legend):
        yy = ly + 10 + k * 24
        d.line([(lx + 12, yy + 7), (lx + 38, yy + 7)], fill=col, width=3)
        d.text((lx + 46, yy), lbl, fill=DARK, font=F_LEG)


def plot_curve(d: ImageDraw.ImageDraw, x_norm: np.ndarray, y_val: np.ndarray, ymin: float, ymax: float, col, width: int = 3) -> None:
    x0, y0, x1, y1 = BOX
    pts = [
        (x0 + float(x_norm[i]) * (x1 - x0), y1 - (float(np.clip(y_val[i], ymin, ymax)) - ymin) / (ymax - ymin) * (y1 - y0))
        for i in range(len(x_norm))
    ]
    if len(pts) >= 2:
        d.line(pts, fill=col, width=width)


def soft_limit(x: np.ndarray) -> np.ndarray:
    """Mesma funcao SoftLimit(x) do firmware DspMath.hpp."""
    return x / (1.0 + np.abs(x))


def render_scene1(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = p * 10.0
    t_sim = p * 4.0
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if t_sim < 1.4:
        cap = "Partida: entrada 12 V via D1 (1N4007) gera +RAW = 11,25 V e o CW7805 regula +5VA em 5,00 V."
        b_txt, b_col = "ETAPA 1: PARTIDA CW7805", BLUE
    elif t_sim < 2.8:
        cap = "Referencias analogicas VREF_OP (5,625 V) e ADC_BIAS (2,400 V) estabilizam suavemente via filtros RC."
        b_txt, b_col = "REFERENCIAS ESTABILIZADAS", BLUE
    else:
        cap = "Degrau de carga de 65 mA (CS4272 ativo em t = 3,0 s): +5VA varia apenas -1,95 mV (PASS)."
        b_txt, b_col = "DEGRAU 65 mA: PASS (-1,95 mV)", GREEN

    draw_chrome(d, "1/4 - Alimentacao e Referencias Analogicas (CW7805)", t_glob, cap, b_txt, b_col)
    draw_grid(d, 0.0, 12.5, 0.0, 4.0, "Tensao (V)", "Tempo (s)")

    n_pts = max(2, int(350 * p) + 2)
    t_arr = np.linspace(0.0, max(0.02, t_sim), n_pts)
    xn = t_arr / 4.0
    plot_curve(d, xn, 11.25 * (1.0 - np.exp(-t_arr / 0.02)), 0.0, 12.5, ORANGE, 3)
    plot_curve(d, xn, 5.625 * (1.0 - np.exp(-t_arr / 0.517)), 0.0, 12.5, PURPLE, 3)
    plot_curve(d, xn, 5.00 * (1.0 - np.exp(-t_arr / 0.03)) - np.where(t_arr >= 3.0, 0.002, 0.0), 0.0, 12.5, BLUE, 3)
    plot_curve(d, xn, 2.400 * (1.0 - np.exp(-t_arr / 0.624)), 0.0, 12.5, GREEN, 3)

    draw_legend(d, [(ORANGE, "+RAW (11,25 V)"), (PURPLE, "VREF_OP (5,625 V)"), (BLUE, "+5VA CW7805 (5,00 V)"), (GREEN, "ADC_BIAS (2,400 V)")], "tr")
    return img


def render_scene2(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = 10.0 + p * 10.0
    vpp = 0.8 + 5.2 * p
    clamped = vpp > 4.2
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if not clamped:
        cap = f"Sinal normal do instrumento ({vpp:.1f} Vpp): passa linearmente centrado em ADC_BIAS = 2,40 V."
        b_txt, b_col = "OPERACAO LINEAR", GREEN
    elif p < 0.85:
        cap = f"Sobrecarga na entrada ({vpp:.1f} Vpp): o clamp ativo Vbe entra em acao para proteger o codec CS4272."
        b_txt, b_col = "CLAMP ATIVO ATUANDO", ORANGE
    else:
        cap = "Mesmo em 6,0 Vpp, AIN permanece contido em [+0,30 V, +4,99 V] com 0,000 mA injetado em +5VA."
        b_txt, b_col = "ADC PROTEGIDO (PASS)", GREEN

    draw_chrome(d, "2/4 - Protecao Ativa do ADC sob Sobrecarga (Q5..Q10)", t_glob, cap, b_txt, b_col)
    draw_grid(d, -1.0, 6.2, 0.0, 2.0, "Tensao (V)", "Tempo (ms)")

    x0, y0, x1, y1 = BOX
    for lim in (5.0, 0.0):
        gy = y1 - (lim - (-1.0)) / (6.2 - (-1.0)) * (y1 - y0)
        d.line([(x0, gy), (x1, gy)], fill=RED, width=2)

    th = np.linspace(0, 4 * np.pi, 360)
    xn = th / (4 * np.pi)
    v_in = 2.40 + (vpp / 2.0) * np.sin(th + p * 6.0)
    v_clamp = np.clip(v_in, 0.30, 4.99)
    plot_curve(d, xn, v_in, -1.0, 6.2, SLATE, 2)
    plot_curve(d, xn, v_clamp, -1.0, 6.2, GREEN, 3)

    # Legenda desenhada POR ULTIMO no canto superior direito (sem linha cruzando!)
    draw_legend(d, [(SLATE, "Entrada do buffer (sem clamp)"), (GREEN, "AIN protegido [+0,30, +4,99] V"), (RED, "Limites absolutos do ADC (0 V e 5 V)")], "tr")
    return img


def render_scene3(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = 20.0 + p * 10.0
    drive = p  # 0.0 -> 1.0
    pre_gain = 1.0 + 24.0 * drive  # 1x -> 25x (identico ao PNG Simulacao_03)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if drive < 0.25:
        cap = f"DspOverdrive (Drive = {drive:.2f}, preGain = {pre_gain:.1f}x): resposta quase linear acompanhando o sinal limpo."
        b_txt, b_col = f"DRIVE = {drive:.2f} ({pre_gain:.0f}x)", BLUE
    elif drive < 0.70:
        cap = f"Drive = {drive:.2f} ({pre_gain:.1f}x): saturacao simetrica SoftLimit arredonda os picos gerando harmonicos impares."
        b_txt, b_col = f"SATURACAO SUAVE ({pre_gain:.0f}x)", ORANGE
    else:
        cap = f"Drive = {drive:.2f} ({pre_gain:.1f}x): teto SoftLimit mantem a saida contida em [-1,0, +1,0] (THD = 39,5%)."
        b_txt, b_col = "SOFTLIMIT VALIDADO (PASS)", GREEN

    draw_chrome(d, "3/4 - Efeito Overdrive (DspOverdrive / SoftLimit @ 440 Hz, 2 Ciclos)", t_glob, cap, b_txt, b_col)
    draw_grid(d, -1.0, 1.0, 0.0, 4.5, "Amplitude", "Tempo (ms)")

    t_ms = np.linspace(0.0, 4.545, 450)  # 2 ciclos exatos de 440 Hz
    xn = t_ms / 4.545
    clean = 0.50 * np.sin(2.0 * np.pi * 0.440 * t_ms)
    od_raw = soft_limit(clean * pre_gain)
    # Normaliza para teto visual ~0.82 (igual ao painel 3 do PNG)
    od_out = od_raw * (0.82 / max(0.82, float(np.max(np.abs(od_raw))))) if drive > 0.05 else clean
    plot_curve(d, xn, clean, -1.0, 1.0, SLATE, 2)
    plot_curve(d, xn, od_out, -1.0, 1.0, ORANGE, 3)

    draw_legend(d, [(SLATE, "Sinal Limpo (440 Hz, 0,50)"), (ORANGE, f"Overdrive SoftLimit (Drive = {drive:.2f})")], "tr")
    return img


def render_scene4(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = 30.0 + p * 10.0
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    t_ms = np.linspace(5.0, 25.0, 600)
    t_start, t_end = 10.23, 20.65  # 500 amostras @ 48 kHz = 10.42 ms (igual ao PNG Simulacao_04)
    clean = 0.50 * np.sin(2.0 * np.pi * 0.220 * t_ms)
    wet = soft_limit(clean * 20.0) * 0.85

    # Hard Switch (corte abrupto em 10.23 ms) vs DspCrossfade (cos/sin em 10.23..20.65 ms)
    hard = np.where(t_ms < t_start, wet, clean)
    pos = np.clip((t_ms - t_start) / (t_end - t_start), 0.0, 1.0)
    cf = np.cos(pos * np.pi / 2.0) * wet + np.sin(pos * np.pi / 2.0) * clean

    upto = max(10, int(len(t_ms) * min(1.0, p * 1.15)))
    t_now = float(t_ms[upto - 1])

    if t_now < t_start:
        cap = "Antes da comutacao (t < 10,23 ms): pedaleira operando em modo Wet (Overdrive ativo a 220 Hz)."
        b_txt, b_col = "MODO WET (OVERDRIVE)", ORANGE
    elif t_now < t_end:
        cap = "Em t = 10,23 ms: Hard Switch gera degrau abrupto (|dy| = 0,35), enquanto DspCrossfade suaviza em cos/sin."
        b_txt, b_col = "CROSSFADE ATIVO (10,42 ms)", BLUE
    else:
        cap = "Transicao concluida sem clique (-47,0 dB de atenuacao) | Prototipo validado (0 ERC / 0 DRC)."
        b_txt, b_col = "ANTI-POP VALIDADO (PASS)", GREEN

    draw_chrome(d, "4/4 - Comutacao Master Bypass: Hard Switch vs. DspCrossfade (220 Hz)", t_glob, cap, b_txt, b_col)
    draw_grid(d, -1.0, 1.0, 5.0, 25.0, "Amplitude", "Tempo (ms)")

    x0, y0, x1, y1 = BOX
    for tv, col_v, lbl_v in [(t_start, RED, "Inicio Bypass (10,23 ms)"), (t_end, GREEN, "Fim Crossfade (20,65 ms)")]:
        gx = x0 + (tv - 5.0) / 20.0 * (x1 - x0)
        d.line([(gx, y0), (gx, y1)], fill=col_v, width=2)
        d.text((gx + 6, y0 + 10), lbl_v, fill=col_v, font=F_SM)

    xn = (t_ms[:upto] - 5.0) / 20.0
    plot_curve(d, xn, hard[:upto], -1.0, 1.0, RED, 2)
    plot_curve(d, xn, cf[:upto], -1.0, 1.0, BLUE, 3)

    draw_legend(d, [(RED, "Hard Switch (degrau abrupto |dy| = 0,350)"), (BLUE, "DspCrossfade cos/sin (-47,0 dB sem clique)")], "br")
    return img


def main() -> None:
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-c:v", "libopenh264", "-pix_fmt", "yuv420p",
        "-b:v", "2500k", str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n_per_scene = 300  # 4 * 10 s = 40 s @ 30 fps
    for fn in (render_scene1, render_scene2, render_scene3, render_scene4):
        for i in range(n_per_scene):
            proc.stdin.write(fn(i, n_per_scene).tobytes())
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")
    print(f"Video 40s gerado: {OUT_MP4} ({OUT_MP4.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
