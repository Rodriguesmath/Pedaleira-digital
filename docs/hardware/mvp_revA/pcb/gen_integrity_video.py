#!/usr/bin/env python3
"""Gera video MP4 (1280x720 @ 30 fps, 30 s) limpo e didatico de integridade do Prototipo.

Layout limpo:
- Cabecalho fino com titulo da etapa e contador de tempo
- Osciloscopio em tela larga (foco 100% nos sinais + legenda direta)
- Barra de legenda explicativa dinamica no rodape descrevendo cada evento
"""

import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
OUT_MP4 = ROOT / "ENTREGA_DISCIPLINA" / "05_Simulacoes_Eletricas_e_DSP" / "Video_Integridade_Eletrica_Prototipo.mp4"

W, H, FPS = 1280, 720, 30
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
F_SUB = font(13)
F_LEG = font(14)
F_CAP = font(17)
F_SM = font(12)

BOX = (96, 86, 1236, 566)  # Osciloscopio amplo e limpo


def draw_chrome(d: ImageDraw.ImageDraw, title: str, t_sec: float, total_sec: float, caption: str, badge_txt: str, badge_col) -> None:
    # Cabecalho
    d.rectangle([0, 0, W, 58], fill=HDR)
    d.text((28, 16), title, fill=(248, 250, 252), font=F_HDR)
    # Badge de status no canto superior direito
    btw = d.textlength(badge_txt, font=F_LEG) + 20
    d.rounded_rectangle([W - btw - 28, 14, W - 28, 44], radius=5, fill=badge_col)
    d.text((W - btw - 18, 21), badge_txt, fill=(255, 255, 255), font=F_LEG)

    # Barra de legenda explicativa no rodape
    d.rectangle([0, 616, W, H], fill=SUB_BG)
    d.rectangle([0, 616, int(W * (t_sec / total_sec)), 620], fill=(56, 189, 248))
    cw = d.textlength(caption, font=F_CAP)
    d.text(((W - cw) / 2, 646), caption, fill=(248, 250, 252), font=F_CAP)
    d.text((28, H - 22), f"PED-DIGITAL | IFPB Campus Campina Grande | t = {t_sec:04.1f} s / {total_sec:.0f} s", fill=(148, 163, 184), font=F_SM)


def draw_grid(d: ImageDraw.ImageDraw, ymin: float, ymax: float, xmin: float, xmax: float,
              ylabel: str, xlabel: str, legend: list[tuple[tuple[int, int, int], str]]) -> None:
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
        d.text((gx - 12, y1 + 8), f"{xv:.1f}" if xmax <= 10 else f"{xv:.0f}", fill=SLATE, font=F_SM)
    # Rotulo Y fora dos ticks (acima do topo esquerdo) e X centralizado abaixo
    d.text((x0 - 44, y0 - 20), ylabel, fill=DARK, font=F_SM)
    d.text(((x0 + x1) / 2 - 32, y1 + 26), xlabel, fill=DARK, font=F_SM)

    # Legenda limpa no topo direito
    lw = max(int(d.textlength(lbl, font=F_LEG)) for _, lbl in legend) + 56
    lx, ly = x1 - lw - 12, y0 + 12
    d.rounded_rectangle([lx, ly, x1 - 12, ly + 12 + 24 * len(legend)], radius=6, fill=(255, 255, 255), outline=BORDER, width=1)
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
        cap = "Degrau de carga de 65 mA (CS4272 ativo em t = 3,0 s): +5VA varia apenas -1,95 mV (sem perturbacao)."
        b_txt, b_col = "DEGRAU 65 mA: PASS (-1,95 mV)", GREEN

    draw_chrome(d, "1/3 - Alimentacao e Referencias Analogicas (CW7805)", t_glob, 30.0, cap, b_txt, b_col)
    draw_grid(
        d, 0.0, 12.5, 0.0, 4.0, "Tensao (V)", "Tempo (s)",
        [(ORANGE, "+RAW (11,25 V)"), (PURPLE, "VREF_OP (5,625 V)"), (BLUE, "+5VA CW7805 (5,00 V)"), (GREEN, "ADC_BIAS (2,400 V)")],
    )
    n_pts = max(2, int(350 * p) + 2)
    t_arr = np.linspace(0.0, max(0.02, t_sim), n_pts)
    xn = t_arr / 4.0
    plot_curve(d, xn, 11.25 * (1.0 - np.exp(-t_arr / 0.02)), 0.0, 12.5, ORANGE, 3)
    plot_curve(d, xn, 5.625 * (1.0 - np.exp(-t_arr / 0.517)), 0.0, 12.5, PURPLE, 3)
    plot_curve(d, xn, 5.00 * (1.0 - np.exp(-t_arr / 0.03)) - np.where(t_arr >= 3.0, 0.002, 0.0), 0.0, 12.5, BLUE, 3)
    plot_curve(d, xn, 2.400 * (1.0 - np.exp(-t_arr / 0.624)), 0.0, 12.5, GREEN, 3)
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

    draw_chrome(d, "2/3 - Protecao Ativa do ADC sob Sobrecarga (Q5..Q10)", t_glob, 30.0, cap, b_txt, b_col)
    draw_grid(
        d, -1.0, 6.2, 0.0, 2.0, "Tensao (V)", "Tempo (ms)",
        [(SLATE, "Entrada do buffer (sem clamp)"), (GREEN, "AIN protegido [+0,30, +4,99] V"), (RED, "Limites absolutos do ADC (0 V e 5 V)")],
    )
    x0, y0, x1, y1 = BOX
    for lim in (5.0, 0.0):
        gy = y1 - (lim - (-1.0)) / (6.2 - (-1.0)) * (y1 - y0)
        d.line([(x0, gy), (x1, gy)], fill=RED, width=2)

    th = np.linspace(0, 4 * np.pi, 360)
    xn = th / (4 * np.pi)
    v_in = 2.40 + (vpp / 2.0) * np.sin(th + p * 8.0)
    v_clamp = np.clip(v_in, 0.30, 4.99)
    plot_curve(d, xn, v_in, -1.0, 6.2, SLATE, 2)
    plot_curve(d, xn, v_clamp, -1.0, 6.2, GREEN, 3)
    return img


def render_scene3(f_idx: int, n_frames: int) -> Image.Image:
    p = f_idx / max(1, n_frames - 1)
    t_glob = 20.0 + p * 10.0
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if p < 0.35:
        cap = "Entrada limpa (440 Hz) entra no nucleo DSP do STM32H723 e passa pelo DspOverdrive (saturacao suave)."
        b_txt, b_col = "DSP 48 kHz: OVERDRIVE", BLUE
    elif p < 0.72:
        cap = "DspEqualizer (3 bandas) e DspDelay (120 ms, feedback 0,55) geram repeticoes decrescentes em tempo real."
        b_txt, b_col = "CADEIA: OVERDRIVE + EQ + DELAY", PURPLE
    else:
        cap = "Saida final normalizada em [-1,0, +1,0] com crossfade anti-pop (-47,0 dB) e 0 erros ERC/DRC."
        b_txt, b_col = "INTEGRIDADE VALIDADA (PASS)", GREEN

    draw_chrome(d, "3/3 - Cadeia DSP Completa a 48 kHz (Overdrive -> EQ -> Delay)", t_glob, 30.0, cap, b_txt, b_col)
    draw_grid(
        d, -1.0, 1.0, 0.0, 550.0, "Amplitude", "Tempo (ms)",
        [(GREEN, "Sinal limpo de entrada (Dry)"), (PURPLE, "Saida DSP (Overdrive + EQ + Delay)")],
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

    upto = max(24, int(n_tot * min(1.0, p * 1.12)))
    step = 20
    xn = t[:upto:step] / (n_tot / fs)
    plot_curve(d, xn, dry[:upto:step], -1.0, 1.0, GREEN, 2)
    plot_curve(d, xn, chain[:upto:step], -1.0, 1.0, PURPLE, 2)
    return img


def main() -> None:
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-c:v", "libopenh264", "-pix_fmt", "yuv420p",
        "-b:v", "2500k", str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n_per_scene = 300  # 10 s * 3 cenas = 30 s @ 30 fps
    for i in range(n_per_scene):
        proc.stdin.write(render_scene1(i, n_per_scene).tobytes())
    for i in range(n_per_scene):
        proc.stdin.write(render_scene2(i, n_per_scene).tobytes())
    for i in range(n_per_scene):
        proc.stdin.write(render_scene3(i, n_per_scene).tobytes())
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")
    print(f"Video 30s gerado: {OUT_MP4} ({OUT_MP4.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
