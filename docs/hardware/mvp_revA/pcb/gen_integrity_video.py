#!/usr/bin/env python3
"""Gera video MP4 (1280x720 @ 30 fps, 40 s) com escalas inteiras de tensao,
rotulos de referencia diretos e 5 cenas fiéis aos PNGs do Prototipo:
1. Alimentacao e Referencias (CW7805, +RAW, VREF_OP, +5VA, ADC_BIAS)
2. Buffer Hi-Z TL072 (1 MOhm vs 10 kOhm no captador passivo)
3. Protecao Ativa do ADC sob Sobrecarga (Q5..Q10, 0.8 -> 6.0 Vpp)
4. Efeito Overdrive (SoftLimit @ 440 Hz, 2 ciclos, Drive 0.0 -> 1.0)
5. Comutacao DspCrossfade Anti-Pop (220 Hz, Hard Switch vs cos/sin)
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


def y_to_px(y: float, ymin: float, ymax: float) -> float:
    _, y0, _, y1 = BOX
    return y1 - (y - ymin) / (ymax - ymin) * (y1 - y0)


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


def draw_grid(d: ImageDraw.ImageDraw, ymin: float, ymax: float, y_ticks: list[float],
              x_labels: list[tuple[float, str]], ylabel: str, xlabel: str) -> None:
    x0, y0, x1, y1 = BOX
    d.rectangle(BOX, fill=PLOT_BG, outline=BORDER, width=2)
    for yv in y_ticks:
        gy = y_to_px(yv, ymin, ymax)
        d.line([(x0, gy), (x1, gy)], fill=GRID, width=1)
        lbl = f"{yv:.0f}" if abs(yv - round(yv)) < 1e-6 else f"{yv:.1f}"
        d.text((x0 - 42, gy - 7), lbl, fill=SLATE, font=F_SM)
    for xn, xlbl in x_labels:
        gx = x0 + xn * (x1 - x0)
        d.line([(gx, y0), (gx, y1)], fill=GRID, width=1)
        tw = d.textlength(xlbl, font=F_SM)
        d.text((gx - tw / 2, y1 + 8), xlbl, fill=SLATE, font=F_SM)
    d.text((x0 - 44, y0 - 20), ylabel, fill=DARK, font=F_SM)
    tw_x = d.textlength(xlabel, font=F_SM)
    d.text(((x0 + x1 - tw_x) / 2, y1 + 26), xlabel, fill=DARK, font=F_SM)


def draw_ref_line(d: ImageDraw.ImageDraw, y_val: float, ymin: float, ymax: float, col, label: str, side: str = "left") -> None:
    x0, _, x1, _ = BOX
    gy = y_to_px(y_val, ymin, ymax)
    # Linha tracejada horizontal
    for seg in range(int(x0), int(x1), 16):
        d.line([(seg, gy), (min(seg + 9, x1), gy)], fill=col, width=2)
    tw = d.textlength(label, font=F_SM) + 12
    tx = x0 + 10 if side == "left" else x1 - tw - 10
    d.rounded_rectangle([tx, gy - 19, tx + tw, gy - 3], radius=3, fill=(255, 255, 255), outline=col, width=1)
    d.text((tx + 6, gy - 17), label, fill=col, font=F_SM)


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
    return x / (1.0 + np.abs(x))


def render_scene1(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = p * 8.0
    t_sim = p * 4.0
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if t_sim < 1.4:
        cap = "Partida: entrada 12 V via D1 (1N4007) gera +RAW = 11,25 V e o CW7805 regula +5VA em 5,00 V."
        b_txt, b_col = "PARTIDA CW7805 (+5,00 V)", BLUE
    elif t_sim < 2.8:
        cap = "Referencias VREF_OP (+5,625 V) e ADC_BIAS (+2,400 V) estabilizam suavemente via filtros RC."
        b_txt, b_col = "REFERENCIAS ESTAVEIS", BLUE
    else:
        cap = "Degrau de carga 65 mA (CS4272 em t = 3,0 s): +5VA varia apenas -1,95 mV (sem perturbacao)."
        b_txt, b_col = "DEGRAU 65 mA: PASS (-1,95 mV)", GREEN

    draw_chrome(d, "1/5 - Alimentacao e Referencias Analogicas (CW7805)", t_glob, cap, b_txt, b_col)
    draw_grid(
        d, 0.0, 12.5, [0, 2, 4, 6, 8, 10, 12],
        [(0.0, "0,0 s"), (0.25, "1,0 s"), (0.5, "2,0 s"), (0.75, "3,0 s"), (1.0, "4,0 s")],
        "Tensao (V)", "Tempo (s)",
    )
    draw_ref_line(d, 11.25, 0.0, 12.5, ORANGE, "+RAW = 11,25 V", "left")
    draw_ref_line(d, 5.625, 0.0, 12.5, PURPLE, "VREF_OP = 5,63 V", "left")
    draw_ref_line(d, 5.00, 0.0, 12.5, BLUE, "+5VA = 5,00 V (Regulado)", "right")
    draw_ref_line(d, 2.40, 0.0, 12.5, GREEN, "ADC_BIAS = 2,40 V", "left")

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
    t_glob = 8.0 + p * 8.0
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if p < 0.45:
        cap = "Sem buffer Hi-Z (10 kOhm): a impedancia baixa carrega o captador e derruba os agudos acima de 1 kHz."
        b_txt, b_col = "ENTRADA 10 kOhm (PERDA)", RED
    else:
        cap = "Com Buffer Hi-Z TL072 (1 MOhm): preserva o brilho natural do captador passivo (pico em ~4,1 kHz)."
        b_txt, b_col = "BUFFER HI-Z 1 MOhm (PASS)", GREEN

    draw_chrome(d, "2/5 - Buffer Hi-Z de Entrada (TL072: 1 MOhm vs. 10 kOhm)", t_glob, cap, b_txt, b_col)
    f_min, f_max = 50.0, 20000.0
    lf0, lf1 = np.log10(f_min), np.log10(f_max)
    x_lbls = [((np.log10(f) - lf0) / (lf1 - lf0), lbl) for f, lbl in [(50, "50 Hz"), (100, "100 Hz"), (500, "500 Hz"), (1000, "1 kHz"), (4000, "4 kHz"), (10000, "10 kHz"), (20000, "20 kHz")]]
    draw_grid(d, -24.0, 18.0, [-24, -18, -12, -6, 0, 6, 12, 18], x_lbls, "Ganho (dB)", "Frequencia (escala logaritmica)")
    draw_ref_line(d, 0.0, -24.0, 18.0, SLATE, "0 dB (Referencia)", "left")

    freqs = np.geomspace(f_min, f_max, 400)
    w = 2.0 * np.pi * freqs
    Rs, Ls, Ctot = 6500.0, 2.5, 600e-12

    def mag_db(Rload: float) -> np.ndarray:
        Z_ser = Rs + 1j * w * Ls
        Z_par = 1.0 / (1.0 / Rload + 1j * w * Ctot)
        return 20.0 * np.log10(np.maximum(np.abs(Z_par / (Z_ser + Z_par)), 1e-6))

    upto = max(4, int(len(freqs) * min(1.0, p * 1.15)))
    xn = (np.log10(freqs[:upto]) - lf0) / (lf1 - lf0)
    plot_curve(d, xn, mag_db(10e3)[:upto], -24.0, 18.0, RED, 3)
    plot_curve(d, xn, mag_db(100e3)[:upto], -24.0, 18.0, ORANGE, 2)
    plot_curve(d, xn, mag_db(1e6)[:upto], -24.0, 18.0, BLUE, 3)

    draw_legend(d, [(BLUE, "Com Buffer Hi-Z TL072 (1 MOhm)"), (ORANGE, "Carga media (100 kOhm)"), (RED, "Sem Buffer Hi-Z (10 kOhm)")], "bl")
    return img


def render_scene3(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = 16.0 + p * 8.0
    vpp = 0.8 + 5.2 * p
    clamped = vpp > 4.2
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if not clamped:
        cap = f"Sinal normal do instrumento ({vpp:.1f} Vpp): excursao linear centrada em ADC_BIAS = +2,40 V."
        b_txt, b_col = f"LINEAR ({vpp:.1f} Vpp)", GREEN
    elif p < 0.85:
        cap = f"Sobrecarga ({vpp:.1f} Vpp): o clamp ativo Vbe segura AIN dentro dos limites seguros do CS4272."
        b_txt, b_col = f"CLAMP ATIVO ({vpp:.1f} Vpp)", ORANGE
    else:
        cap = "Mesmo em 6,0 Vpp, AIN fica travado em [+0,30 V, +4,99 V] com 0,000 mA injetado em +5VA."
        b_txt, b_col = "ADC PROTEGIDO (PASS)", GREEN

    draw_chrome(d, "3/5 - Protecao Ativa do ADC sob Sobrecarga (Q5..Q10)", t_glob, cap, b_txt, b_col)
    draw_grid(
        d, -1.0, 6.0, [-1, 0, 1, 2, 3, 4, 5, 6],
        [(0.0, "0,0 ms"), (0.25, "0,5 ms"), (0.5, "1,0 ms"), (0.75, "1,5 ms"), (1.0, "2,0 ms")],
        "Tensao (V)", "Tempo (ms)",
    )
    draw_ref_line(d, 5.0, -1.0, 6.0, RED, "VA = +5,00 V (Limite superior ADC)", "left")
    draw_ref_line(d, 2.40, -1.0, 6.0, BLUE, "ADC_BIAS = +2,40 V (Centro)", "left")
    draw_ref_line(d, 0.30, -1.0, 6.0, ORANGE, "Clamp min = +0,30 V", "right")
    draw_ref_line(d, 0.0, -1.0, 6.0, RED, "GND = 0,00 V (Limite inferior ADC)", "left")

    th = np.linspace(0, 4 * np.pi, 360)
    xn = th / (4 * np.pi)
    v_in = 2.40 + (vpp / 2.0) * np.sin(th + p * 6.0)
    v_clamp = np.clip(v_in, 0.30, 4.99)
    plot_curve(d, xn, v_in, -1.0, 6.0, SLATE, 2)
    plot_curve(d, xn, v_clamp, -1.0, 6.0, GREEN, 3)

    draw_legend(d, [(SLATE, "Entrada do buffer (sem clamp)"), (GREEN, "AIN protegido [+0,30, +4,99] V")], "tr")
    return img


def render_scene4(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = 24.0 + p * 8.0
    drive = p
    pre_gain = 1.0 + 24.0 * drive
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if drive < 0.25:
        cap = f"DspOverdrive (Drive = {drive:.2f}, preGain = {pre_gain:.1f}x): sinal segue a senoide limpa de entrada."
        b_txt, b_col = f"DRIVE = {drive:.2f} ({pre_gain:.0f}x)", BLUE
    elif drive < 0.70:
        cap = f"Drive = {drive:.2f} ({pre_gain:.1f}x): saturacao simetrica SoftLimit arredonda os picos suavemente."
        b_txt, b_col = f"SATURACAO SUAVE ({pre_gain:.0f}x)", ORANGE
    else:
        cap = f"Drive = {drive:.2f} ({pre_gain:.1f}x): saida limitada em [-1,0, +1,0] sem clipping digital (THD = 39,5%)."
        b_txt, b_col = "SOFTLIMIT VALIDADO (PASS)", GREEN

    draw_chrome(d, "4/5 - Efeito Overdrive (DspOverdrive / SoftLimit @ 440 Hz, 2 Ciclos)", t_glob, cap, b_txt, b_col)
    draw_grid(
        d, -1.0, 1.0, [-1.0, -0.5, 0.0, 0.5, 1.0],
        [(0.0, "0,0 ms"), (0.25, "1,1 ms"), (0.5, "2,2 ms"), (0.75, "3,4 ms"), (1.0, "4,5 ms")],
        "Amplitude", "Tempo (ms)",
    )
    t_ms = np.linspace(0.0, 4.545, 450)
    xn = t_ms / 4.545
    clean = 0.50 * np.sin(2.0 * np.pi * 0.440 * t_ms)
    od_raw = soft_limit(clean * pre_gain)
    od_out = od_raw * (0.82 / max(0.82, float(np.max(np.abs(od_raw))))) if drive > 0.05 else clean
    plot_curve(d, xn, clean, -1.0, 1.0, SLATE, 2)
    plot_curve(d, xn, od_out, -1.0, 1.0, ORANGE, 3)

    draw_legend(d, [(SLATE, "Sinal Limpo (440 Hz, 0,50)"), (ORANGE, f"Overdrive SoftLimit (Drive = {drive:.2f})")], "tr")
    return img


def render_scene5(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = 32.0 + p * 8.0
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    t_ms = np.linspace(5.0, 25.0, 600)
    t_start, t_end = 10.23, 20.65
    clean = 0.50 * np.sin(2.0 * np.pi * 0.220 * t_ms)
    wet = soft_limit(clean * 20.0) * 0.85
    hard = np.where(t_ms < t_start, wet, clean)
    pos = np.clip((t_ms - t_start) / (t_end - t_start), 0.0, 1.0)
    cf = np.cos(pos * np.pi / 2.0) * wet + np.sin(pos * np.pi / 2.0) * clean

    upto = max(10, int(len(t_ms) * min(1.0, p * 1.15)))
    t_now = float(t_ms[upto - 1])

    if t_now < t_start:
        cap = "Antes da comutacao (t < 10,23 ms): pedaleira operando em modo Wet (Overdrive ativo a 220 Hz)."
        b_txt, b_col = "MODO WET (OVERDRIVE)", ORANGE
    elif t_now < t_end:
        cap = "Em t = 10,23 ms: Hard Switch gera degrau abrupto (|dy| = 0,35); DspCrossfade suaviza em cos/sin."
        b_txt, b_col = "CROSSFADE ATIVO (10,42 ms)", BLUE
    else:
        cap = "Transicao sem clique (-47,0 dB de atenuacao) | Prototipo validado (0 ERC / 0 DRC)."
        b_txt, b_col = "ANTI-POP VALIDADO (PASS)", GREEN

    draw_chrome(d, "5/5 - Comutacao Master Bypass: Hard Switch vs. DspCrossfade (220 Hz)", t_glob, cap, b_txt, b_col)
    draw_grid(
        d, -1.0, 1.0, [-1.0, -0.5, 0.0, 0.5, 1.0],
        [(0.0, "5,0 ms"), (0.25, "10,0 ms"), (0.5, "15,0 ms"), (0.75, "20,0 ms"), (1.0, "25,0 ms")],
        "Amplitude", "Tempo (ms)",
    )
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
    n_per_scene = 240  # 5 * 8 s = 40 s @ 30 fps
    for fn in (render_scene1, render_scene2, render_scene3, render_scene4, render_scene5):
        for i in range(n_per_scene):
            proc.stdin.write(fn(i, n_per_scene).tobytes())
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")
    print(f"Video 40s (5 cenas) gerado: {OUT_MP4} ({OUT_MP4.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
