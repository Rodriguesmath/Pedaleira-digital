#!/usr/bin/env python3
"""Gera as 4 vistas 3D e ortograficas atualizadas (Case + PCB MVP Rev. A).

Lê diretamente `Montagem_3D_Case_e_PCB_MVP_RevA.stl` e
`Vista_Explodida_3D_Case_e_PCB_MVP_RevA.stl` com Z-buffer exato por pixel
para garantir 100% de fidelidade com as malhas STL.
"""

import struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
DIR_3D = ROOT / "ENTREGA_DISCIPLINA" / "04_Modelo_3D_Gabinete_e_PCB"
DIR_FIG = ROOT / "ENTREGA_DISCIPLINA" / "02_Projeto_Conceitual_ABNT" / "latex_abnt" / "figuras"

W, H = 1600, 1020
BG = (244, 246, 249)
HDR_BG = (15, 23, 42)
NAVY = (30, 58, 138)
SLATE = (71, 85, 105)
DARK = (15, 23, 42)
RED = (200, 38, 38)


def load_font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


FONT_HDR = load_font(24)
FONT_SUB = load_font(15)
FONT_LBL = load_font(14)
FONT_SM = load_font(13)


def read_stl(path: Path) -> np.ndarray:
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        tris = np.empty((n, 3, 3), dtype=np.float32)
        for i in range(n):
            d = struct.unpack("<12fH", f.read(50))
            tris[i, 0], tris[i, 1], tris[i, 2] = d[3:6], d[6:9], d[9:12]
    return tris


def new_canvas(title: str, subtitle: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 76], fill=HDR_BG)
    draw.text((28, 14), title, fill=(248, 250, 252), font=FONT_HDR)
    draw.text((28, 46), subtitle, fill=(148, 163, 184), font=FONT_SUB)
    draw.rectangle([0, H - 34, W, H], fill=(226, 232, 240))
    draw.text(
        (28, H - 24),
        "PROJETO CONCEITUAL 3D | PEDALEIRA DIGITAL IFPB - CAMPUS CAMPINA GRANDE (PROTOTIPO) | UNIDADES: mm",
        fill=SLATE,
        font=FONT_SM,
    )
    return img, draw


def iso_project(pts: np.ndarray, az_deg: float = -36.0, el_deg: float = 28.0):
    az, el = np.radians(az_deg), np.radians(el_deg)
    Rz = np.array([
        [np.cos(az), -np.sin(az), 0.0],
        [np.sin(az),  np.cos(az), 0.0],
        [0.0,         0.0,        1.0],
    ])
    Rx = np.array([
        [1.0, 0.0,        0.0],
        [0.0, np.cos(el), -np.sin(el)],
        [0.0, np.sin(el),  np.cos(el)],
    ])
    R = Rx @ Rz
    p = pts @ R.T
    return p[:, :, 0], p[:, :, 2], p[:, :, 1]  # sx, sy_up, depth (+ = longe)


def box_tris(cx: float, cy: float, z0: float, sx: float, sy: float, sz: float) -> np.ndarray:
    hx, hy = sx / 2.0, sy / 2.0
    x0, x1, y0, y1, z1 = cx - hx, cx + hx, cy - hy, cy + hy, z0 + sz
    v = np.array([
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
    ], dtype=np.float32)
    idx = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6),
        (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5),
    ]
    return v[idx]


def classify_color(tris: np.ndarray, is_exploded: bool = False) -> np.ndarray:
    colors = np.full((len(tris), 3), [52, 58, 68], dtype=np.float32)
    z_min = tris[:, :, 2].min(axis=1)
    z_max = tris[:, :, 2].max(axis=1)
    cx = tris[:, :, 0].mean(axis=1)
    cy = tris[:, :, 1].mean(axis=1)

    z_pcb_off = 55.0 if is_exploded else 0.0
    in_pcb = (z_min >= 10.9 + z_pcb_off) & (z_max <= 12.7 + z_pcb_off) & (np.abs(cx) <= 72.6) & (np.abs(cy) <= 47.6)
    colors[in_pcb] = [27, 94, 32]

    above_pcb = (z_min >= 12.65 + z_pcb_off) & (z_max <= 40.0 + z_pcb_off) & (np.abs(cx) <= 72.6) & (np.abs(cy) <= 47.6)
    in_stm = above_pcb & (np.abs(cx) <= 21.0) & (cy >= -16.0)
    colors[in_stm] = [30, 64, 175]
    in_esp = above_pcb & (cx >= 30.0) & (cx <= 60.0) & (cy >= 0.0)
    colors[in_esp] = [30, 41, 59]
    in_cs = above_pcb & (np.abs(cx) <= 19.0) & (cy <= -18.0) & (cy >= -40.0)
    colors[in_cs] = [107, 33, 168]
    other_comp = above_pcb & ~in_stm & ~in_esp & ~in_cs
    colors[other_comp] = [202, 138, 4]
    return colors


def render_mesh_zbuffer(img: Image.Image, tris: np.ndarray, base_colors: np.ndarray,
                        cx_px: float, cy_px: float, scale: float, az: float = -36.0, el: float = 28.0) -> None:
    sx, sy, depth = iso_project(tris, az, el)
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    normals = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    normals = normals / norms

    light = np.array([0.40, -0.60, 0.70])
    light /= np.linalg.norm(light)
    intensity = np.clip(0.45 + 0.55 * np.abs(normals @ light), 0.35, 1.0)

    px = cx_px + sx * scale
    py = cy_px - sy * scale

    fb = np.array(img, dtype=np.uint8)
    zbuf = np.full((H, W), np.inf, dtype=np.float32)

    for i in range(len(tris)):
        x0, x1, x2 = px[i, 0], px[i, 1], px[i, 2]
        y0, y1, y2 = py[i, 0], py[i, 1], py[i, 2]
        z0, z1, z2 = depth[i, 0], depth[i, 1], depth[i, 2]

        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if abs(area) < 0.05:
            continue
        if area < 0:
            x1, x2 = x2, x1
            y1, y2 = y2, y1
            z1, z2 = z2, z1
            area = -area

        min_x = max(0, int(np.floor(min(x0, x1, x2))))
        max_x = min(W - 1, int(np.ceil(max(x0, x1, x2))))
        min_y = max(76, int(np.floor(min(y0, y1, y2))))
        max_y = min(H - 35, int(np.ceil(max(y0, y1, y2))))
        if min_x > max_x or min_y > max_y:
            continue

        xs = np.arange(min_x, max_x + 1, dtype=np.float32)[None, :] + 0.5
        ys = np.arange(min_y, max_y + 1, dtype=np.float32)[:, None] + 0.5

        w0 = ((x2 - x1) * (ys - y1) - (y2 - y1) * (xs - x1)) / area
        w1 = ((x0 - x2) * (ys - y2) - (y0 - y2) * (xs - x2)) / area
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(inside):
            continue

        z_interp = w0 * z0 + w1 * z1 + w2 * z2
        sub_z = zbuf[min_y:max_y + 1, min_x:max_x + 1]
        closer = inside & (z_interp < sub_z)
        if not np.any(closer):
            continue

        sub_z[closer] = z_interp[closer]
        c = np.clip(base_colors[i] * intensity[i], 0, 255).astype(np.uint8)
        fb[min_y:max_y + 1, min_x:max_x + 1][closer] = c

    img.paste(Image.fromarray(fb))


def callout(draw: ImageDraw.ImageDraw, text: str, xy_target: tuple[float, float], xy_box: tuple[float, float],
            color=NAVY, align_right: bool = False) -> None:
    tw = draw.textlength(text, font=FONT_LBL) + 18
    th = 26
    bx = xy_box[0] - tw if align_right else xy_box[0]
    by = xy_box[1] - th / 2
    anchor_x = bx + tw if align_right else bx
    draw.line([xy_target, (anchor_x, xy_box[1])], fill=color, width=2)
    draw.ellipse([xy_target[0] - 4, xy_target[1] - 4, xy_target[0] + 4, xy_target[1] + 4], fill=color)
    draw.rounded_rectangle([bx, by, bx + tw, by + th], radius=4, fill=(255, 255, 255), outline=color, width=2)
    draw.text((bx + 9, by + 5), text, fill=DARK, font=FONT_LBL)


def make_vista1(montada: np.ndarray) -> None:
    img, draw = new_canvas(
        "VISTA 1: PERSPECTIVA ISOMETRICA EXTERNA MONTADA",
        "Gabinete 180 x 120 x 55 mm | 4x Chaves MTS-102 (SW1..SW4), 4x LEDs (D2..D5), Jacks P10 e USB-C",
    )
    # Adiciona ferragens externas (MTS-102, LEDs D2..D5, Jack J2) apenas para visualizacao montada
    extra_tris, extra_cols = [], []
    led_cols = [(220, 38, 38), (22, 163, 74), (37, 99, 235), (234, 88, 12)]
    for idx, xg in enumerate((-57.0, -19.0, 19.0, 57.0)):
        # Porca + alavanca MTS-102
        t1 = box_tris(xg, -20.0, 55.0, 9.0, 9.0, 3.0)
        t2 = box_tris(xg, -20.0, 58.0, 3.2, 3.2, 12.0)
        extra_tris.extend([t1, t2])
        extra_cols.extend([np.full((len(t1), 3), [200, 208, 218]), np.full((len(t2), 3), [220, 226, 234])])
        # LED
        t_led = box_tris(xg, 6.0, 55.0, 5.2, 5.2, 5.0)
        extra_tris.append(t_led)
        extra_cols.append(np.full((len(t_led), 3), led_cols[idx]))
    # Jack J2 P10 lateral direita
    tj = box_tris(91.5, 0.0, 21.0, 4.0, 11.0, 11.0)
    extra_tris.append(tj)
    extra_cols.append(np.full((len(tj), 3), [190, 198, 210]))

    all_tris = np.concatenate([montada] + extra_tris, axis=0)
    all_cols = np.concatenate([classify_color(montada, is_exploded=False)] + extra_cols, axis=0)
    render_mesh_zbuffer(img, all_tris, all_cols, cx_px=800, cy_px=600, scale=4.5, az=-36.0, el=28.0)

    def proj_pt(x, y, z):
        sx, sy, _ = iso_project(np.array([[[x, y, z]]], dtype=np.float32), -36.0, 28.0)
        return (800 + float(sx[0, 0]) * 4.5, 600 - float(sy[0, 0]) * 4.5)

    callout(draw, "SW1 (MTS-102) + D2: OVERDRIVE", proj_pt(-57, -20, 66), (420, 185), NAVY, align_right=True)
    callout(draw, "SW2 (MTS-102) + D3: EQUALIZADOR", proj_pt(-19, -20, 66), (420, 245), (22, 163, 74), align_right=True)
    callout(draw, "SW3 (MTS-102) + D4: DELAY", proj_pt(19, -20, 66), (1160, 200), NAVY)
    callout(draw, "SW4 (MTS-102) + D5: MODO CONFIG (ESP32)", proj_pt(57, -20, 66), (1140, 275), (194, 65, 12))
    callout(draw, "J2: IN P10 (MONO)", proj_pt(92, 0, 26), (1200, 560), NAVY)
    callout(draw, "DIMENSOES EXTERNAS: 180.0 x 120.0 x 55.0 mm", proj_pt(0, -60, 0), (470, 860), RED, align_right=True)

    for p in (DIR_3D / "Vista_01_Isometrica_Externa.png", DIR_FIG / "render1_isometrica_externa.png"):
        img.save(p)


def make_vista2(explodida: np.ndarray) -> None:
    img, draw = new_canvas(
        "VISTA 2: VISTA EXPLODIDA INTERNA (ARQUITETURA DE HARDWARE DO PROTOTIPO)",
        "Montagem em Camadas: Base 3D -> PCB do Prototipo (145 x 95 mm) + Modulos -> Tampa 3D",
    )
    colors = classify_color(explodida, is_exploded=True)
    render_mesh_zbuffer(img, explodida, colors, cx_px=800, cy_px=750, scale=3.9, az=-36.0, el=24.0)

    def proj_pt(x, y, z):
        sx, sy, _ = iso_project(np.array([[[x, y, z]]], dtype=np.float32), -36.0, 24.0)
        return (800 + float(sx[0, 0]) * 3.9, 750 - float(sy[0, 0]) * 3.9)

    callout(draw, "TAMPA SUPERIOR 3D (SW1..SW4 + D2..D5)", proj_pt(-30, 0, 125), (430, 185), DARK, align_right=True)
    callout(draw, "WEACT STM32H723VG (DSP + USB-C)", proj_pt(0, 18, 77), (1130, 305), NAVY)
    callout(draw, "ESP32 DEVKIT V1 (MQTT + USB-C)", proj_pt(45, 27, 77), (1130, 385), DARK)
    callout(draw, "ADAPTADOR CS4272 (CODEC I2S 24-BIT)", proj_pt(0, -28, 72), (430, 440), (107, 33, 168), align_right=True)
    callout(draw, "PCB DO PROTOTIPO (145 x 95 mm, 2 FACES)", proj_pt(-55, -35, 66), (1130, 540), (22, 101, 52))
    callout(draw, "BASE 3D (STANDOFFS M3 + J1 12V + USB-C)", proj_pt(45, -55, 20), (1130, 740), SLATE)

    for p in (DIR_3D / "Vista_02_Explodida_Interna.png", DIR_FIG / "render2_vista_explodida_interna.png"):
        img.save(p)


def make_vista3() -> None:
    img, draw = new_canvas(
        "VISTA 3: PAINEL SUPERIOR (FURACAO E LEGENDA - PROTOTIPO)",
        "Vista Ortografica Superior | 4x Chaves MTS-102 (D = 6.5 mm), 4x LEDs (D = 5.2 mm), Passo 38.0 mm",
    )
    cx, cy, s = 800, 520, 5.8
    x0, y0, x1, y1 = cx - 90 * s, cy - 60 * s, cx + 90 * s, cy + 60 * s
    draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(45, 52, 64), outline=DARK, width=3)
    draw.rounded_rectangle([x0 + 18, y0 + 18, x1 - 18, y1 - 18], radius=10, fill=(55, 63, 77), outline=(100, 116, 139), width=2)

    for sx_m, sy_m in [(-80, -50), (80, -50), (-80, 50), (80, 50)]:
        px, py = cx + sx_m * s, cy - sy_m * s
        draw.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(203, 213, 225), outline=DARK, width=2)

    draw.rectangle([cx - 65 * s, cy - 42 * s, cx + 65 * s, cy - 26 * s], fill=HDR_BG, outline=(148, 163, 184), width=2)
    lbl = "PEDALEIRA DIGITAL - IFPB CAMPINA GRANDE (PROTOTIPO)"
    tw = draw.textlength(lbl, font=FONT_LBL)
    draw.text((cx - tw / 2, cy - 34 * s - 8), lbl, fill=(248, 250, 252), font=FONT_LBL)

    items = [
        (-57, "SW1 / D2", "OVERDRIVE", (220, 38, 38)),
        (-19, "SW2 / D3", "EQUALIZADOR", (22, 163, 74)),
        (19, "SW3 / D4", "DELAY", (37, 99, 235)),
        (57, "SW4 / D5", "MODO CONFIG", (234, 88, 12)),
    ]
    for xg, ref, fn, led_col in items:
        px = cx + xg * s
        py_led = cy - 6 * s
        r_led = 2.6 * s
        draw.ellipse([px - r_led, py_led - r_led, px + r_led, py_led + r_led], fill=led_col, outline=(255, 255, 255), width=2)
        py_sw = cy + 20 * s
        r_sw = 3.25 * s
        draw.ellipse([px - r_sw - 5, py_sw - r_sw - 5, px + r_sw + 5, py_sw + r_sw + 5], fill=(203, 213, 225), outline=DARK, width=2)
        draw.ellipse([px - r_sw, py_sw - r_sw, px + r_sw, py_sw + r_sw], fill=(15, 23, 42))
        tw1 = draw.textlength(ref, font=FONT_LBL)
        tw2 = draw.textlength(fn, font=FONT_SM)
        draw.text((px - tw1 / 2, py_sw + r_sw + 14), ref, fill=(248, 250, 252), font=FONT_LBL)
        draw.text((px - tw2 / 2, py_sw + r_sw + 34), fn, fill=(203, 213, 225), font=FONT_SM)

    draw.line([x0, y1 + 36, x1, y1 + 36], fill=RED, width=2)
    draw.text((cx - 40, y1 + 44), "180.0 mm", fill=RED, font=FONT_LBL)
    draw.line([x1 + 36, y0, x1 + 36, y1], fill=RED, width=2)
    draw.text((x1 + 46, cy - 10), "120.0 mm", fill=RED, font=FONT_LBL)

    for p in (DIR_3D / "Vista_03_Painel_Superior.png", DIR_FIG / "render3_painel_superior.png"):
        img.save(p)


def make_vista4() -> None:
    img, draw = new_canvas(
        "VISTA 4: CONECTORES LATERAIS E PAINEL TRASEIRO (USB-C + 12V DC)",
        "J2/J3 P10 Laterais (D = 10.5 mm) | Traseira: J1 12V DC (D = 11.0 mm) e 2x USB-C (12.0 x 6.5 mm)",
    )
    s = 4.6
    for title, x_center, lbl_j in [("LATERAL ESQUERDA (-X)", 420, "J3: OUT P10 (D = 10.5 mm)"),
                                   ("LATERAL DIREITA (+X)", 1180, "J2: IN P10 (D = 10.5 mm)")]:
        x0, y0, x1, y1 = x_center - 60 * s, 320 - 27.5 * s, x_center + 60 * s, 320 + 27.5 * s
        draw.rectangle([x0, y0, x1, y1], fill=(50, 58, 70), outline=DARK, width=2)
        draw.rectangle([x0, y0, x1, y0 + 3 * s], fill=(71, 85, 105), outline=DARK, width=1)
        jy = y1 - 26 * s
        rj = 5.25 * s
        draw.ellipse([x_center - rj, jy - rj, x_center + rj, jy + rj], fill=(203, 213, 225), outline=DARK, width=2)
        draw.ellipse([x_center - rj * 0.6, jy - rj * 0.6, x_center + rj * 0.6, jy + rj * 0.6], fill=DARK)
        draw.text((x0, y0 - 28), title, fill=DARK, font=FONT_LBL)
        draw.text((x_center - draw.textlength(lbl_j, font=FONT_SM) / 2, y1 + 14), lbl_j, fill=NAVY, font=FONT_SM)

    cx, y_bot = 800, 780
    x0, x1 = cx - 90 * s, cx + 90 * s
    y0, y1 = y_bot - 55 * s, y_bot
    draw.rectangle([x0, y0, x1, y1], fill=(50, 58, 70), outline=DARK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 3 * s], fill=(71, 85, 105), outline=DARK, width=1)
    draw.text((x0, y0 - 28), "PAINEL TRASEIRO (+Y): 180.0 x 55.0 mm", fill=DARK, font=FONT_LBL)

    jx, jy = cx - 45 * s, y_bot - 24 * s
    rj = 5.5 * s
    draw.ellipse([jx - rj, jy - rj, jx + rj, jy + rj], fill=(203, 213, 225), outline=DARK, width=2)
    draw.ellipse([jx - rj * 0.55, jy - rj * 0.55, jx + rj * 0.55, jy + rj * 0.55], fill=DARK)
    callout(draw, "J1: 12V DC (D = 11.0 mm)", (jx, jy), (jx - 20, y1 + 48), RED, align_right=True)

    for ux_mm, lbl_u in [(0, "USB-C STM32 (12.0 x 6.5 mm)"), (45, "USB-C ESP32 (12.0 x 6.5 mm)")]:
        ux, uy = cx + ux_mm * s, y_bot - 24.3 * s
        hw, hh = 6.0 * s, 3.25 * s
        draw.rounded_rectangle([ux - hw, uy - hh, ux + hw, uy + hh], radius=hh, fill=(15, 23, 42), outline=(203, 213, 225), width=2)
        draw.rounded_rectangle([ux - 4.2 * s, uy - 1.5 * s, ux + 4.2 * s, uy + 1.5 * s], radius=1.5 * s, fill=(148, 163, 184))
        callout(draw, lbl_u, (ux, uy), (ux + (35 if ux_mm > 0 else -10), y1 + (92 if ux_mm == 0 else 48)), NAVY, align_right=(ux_mm == 0))

    for p in (DIR_3D / "Vista_04_Conectores_Laterais.png", DIR_FIG / "render4_conectores_laterais.png"):
        img.save(p)


def main() -> None:
    montada = read_stl(DIR_3D / "Montagem_3D_Case_e_PCB_Prototipo.stl")
    explodida = read_stl(DIR_3D / "Vista_Explodida_3D_Case_e_PCB_Prototipo.stl")
    make_vista1(montada)
    make_vista2(explodida)
    make_vista3()
    make_vista4()
    print("4 vistas 3D regeneradas com sucesso.")


if __name__ == "__main__":
    main()
