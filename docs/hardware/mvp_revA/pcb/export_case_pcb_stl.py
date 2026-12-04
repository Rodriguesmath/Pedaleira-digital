#!/usr/bin/env python3
"""Gera STLs combinados da Case 3D com a PCB MVP Rev. A (montada e explodida).

Combina a malha da base e tampa de
`output/ENTREGA_DISCIPLINA/modelo_3d/pedaleira_gabinete_3d.stl`
com a PCB 145 x 95 mm e blocos dos principais modulos/conectores
posicionados conforme `placement_mvp.py`.
"""

import struct
from pathlib import Path
import numpy as np

from placement_mvp import BOARD, PLACE

ROOT = Path(__file__).resolve().parents[4]
CASE_STL = ROOT / "output" / "ENTREGA_DISCIPLINA" / "04_Modelo_3D_Gabinete_e_PCB" / "Gabinete_3D_Pedaleira_Digital_Imprimivel.stl"
OUT_DIR = ROOT / "output" / "MVP_REVA" / "pcb"

PCB_Z0 = 11.0  # Topo dos standoffs M3 da base
PCB_THICK = 1.6
PCB_Z1 = PCB_Z0 + PCB_THICK


def read_binary_stl(path: Path) -> np.ndarray:
    """Le STL binario e retorna array (N, 3, 3) de vertices."""
    with open(path, "rb") as f:
        f.read(80)
        count = struct.unpack("<I", f.read(4))[0]
        tris = np.empty((count, 3, 3), dtype=np.float32)
        for i in range(count):
            data = struct.unpack("<12fH", f.read(50))
            tris[i, 0] = data[3:6]
            tris[i, 1] = data[6:9]
            tris[i, 2] = data[9:12]
    return tris


def write_binary_stl(path: Path, tris: np.ndarray, header_text: str) -> None:
    """Escreve array (N, 3, 3) em STL binario com normais calculadas."""
    v0 = tris[:, 0]
    v1 = tris[:, 1]
    v2 = tris[:, 2]
    normals = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    normals = normals / norms

    hdr = header_text.encode("ascii", errors="replace")[:80].ljust(80, b"\x00")
    with open(path, "wb") as f:
        f.write(hdr)
        f.write(struct.pack("<I", len(tris)))
        for i in range(len(tris)):
            n = normals[i]
            p0, p1, p2 = tris[i]
            f.write(
                struct.pack(
                    "<12fH",
                    float(n[0]), float(n[1]), float(n[2]),
                    float(p0[0]), float(p0[1]), float(p0[2]),
                    float(p1[0]), float(p1[1]), float(p1[2]),
                    float(p2[0]), float(p2[1]), float(p2[2]),
                    0,
                )
            )


def box_tris(cx: float, cy: float, z0: float, sx: float, sy: float, sz: float) -> np.ndarray:
    """Gera 12 triangulos de um paralelepipedo fechado centrado em (cx, cy)."""
    hx, hy = sx / 2.0, sy / 2.0
    x0, x1 = cx - hx, cx + hx
    y0, y1 = cy - hy, cy + hy
    z1 = z0 + sz
    v = np.array([
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
    ], dtype=np.float32)
    idx = [
        (0, 2, 1), (0, 3, 2),  # bottom
        (4, 5, 6), (4, 6, 7),  # top
        (0, 1, 5), (0, 5, 4),  # front (-Y)
        (2, 3, 7), (2, 7, 6),  # back (+Y)
        (0, 4, 7), (0, 7, 3),  # left (-X)
        (1, 2, 6), (1, 6, 5),  # right (+X)
    ]
    return v[idx]


def kicad_to_gab(xk: float, yk: float) -> tuple[float, float]:
    """Converte coordenada KiCad (centro 100,100) para coordenada do gabinete."""
    return xk - 100.0, 100.0 - yk


def build_pcb_assembly_tris() -> np.ndarray:
    """Constroi malha da PCB 145 x 95 mm e blocos dos principais componentes."""
    parts = []

    # Placa FR4 145 x 95 x 1.6 mm
    bx0, by0, bx1, by1 = BOARD
    w, h = bx1 - bx0, by1 - by0
    cx, cy = kicad_to_gab((bx0 + bx1) / 2.0, (by0 + by1) / 2.0)
    parts.append(box_tris(cx, cy, PCB_Z0, w, h, PCB_THICK))

    # WeAct MiniSTM32H723 V1.2 (40.64 x 66.88 mm) sobre barras femea (8.5 mm)
    sx, sy = kicad_to_gab(*PLACE["H_STM32"][:2])
    parts.append(box_tris(sx - 17.78, sy, PCB_Z1, 5.0, 55.88, 8.5))
    parts.append(box_tris(sx + 17.78, sy, PCB_Z1, 5.0, 55.88, 8.5))
    parts.append(box_tris(sx, sy, PCB_Z1 + 8.5, 40.64, 66.88, 1.6))
    # Conector USB-C na traseira da WeAct (+Y)
    parts.append(box_tris(sx, sy + 66.88 / 2.0 - 2.0, PCB_Z1 + 10.1, 9.0, 7.5, 3.2))

    # ESP32 DOIT DevKit V1 (28.2 x 51.8 mm) sobre barras femea (8.5 mm)
    ex, ey = kicad_to_gab(*PLACE["H_ESP32"][:2])
    parts.append(box_tris(ex - 12.7, ey, PCB_Z1, 2.54, 38.1, 8.5))
    parts.append(box_tris(ex + 12.7, ey, PCB_Z1, 2.54, 38.1, 8.5))
    parts.append(box_tris(ex, ey, PCB_Z1 + 8.5, 28.2, 51.8, 1.6))
    # Blindagem RF e Micro-USB do ESP32
    parts.append(box_tris(ex, ey - 14.0, PCB_Z1 + 10.1, 16.0, 18.0, 3.0))
    parts.append(box_tris(ex, ey + 51.8 / 2.0 - 2.0, PCB_Z1 + 10.1, 8.0, 6.0, 2.8))

    # Adaptador CS4272 DIP-28 (600 mil)
    ux, uy = kicad_to_gab(*PLACE["U2"][:2])
    parts.append(box_tris(ux, uy, PCB_Z1, 35.6, 17.8, 7.0))

    # Op-Amps U1, U3 (DIP-8) e Regulador U5 (CW7805) + Borne 12V
    for ref, (w_b, h_b, z_b) in [
        ("U1", (10.0, 8.0, 7.0)),
        ("U3", (10.0, 8.0, 7.0)),
        ("U5", (10.0, 4.5, 14.0)),
        ("PSU_12V", (10.0, 8.0, 10.0)),
    ]:
        px, py = kicad_to_gab(*PLACE[ref][:2])
        parts.append(box_tris(px, py, PCB_Z1, w_b, h_b, z_b))

    # Headers de painel e jacks (SW1..SW4, D2..D5, J2, J3)
    for ref in ["SW1", "SW2", "SW3", "SW4"]:
        px, py = kicad_to_gab(*PLACE[ref][:2])
        parts.append(box_tris(px, py, PCB_Z1, 3.0, 8.0, 8.5))
    for ref in ["D2", "D3", "D4", "D5", "J2", "J3"]:
        px, py = kicad_to_gab(*PLACE[ref][:2])
        parts.append(box_tris(px, py, PCB_Z1, 3.0, 5.5, 8.5))

    return np.concatenate(parts, axis=0)


def fix_lid_switch_holes(lid: np.ndarray) -> np.ndarray:
    """Remove triangulos horizontais que tampam os furos SW1..SW4 e retriangula o anel."""
    sw_centers = [(-57.0, -20.0), (-19.0, -20.0), (19.0, -20.0), (57.0, -20.0)]
    keep = np.ones(len(lid), dtype=bool)
    added = []

    for cx, cy in sw_centers:
        for z_level in (52.0, 55.0):
            # Seleciona triangulos horizontais no retangulo [cx+-5.6, cy+-6.6] em z_level
            in_z = np.abs(lid[:, :, 2] - z_level).max(axis=1) < 0.05
            in_x = np.abs(lid[:, :, 0] - cx).max(axis=1) < 5.6
            in_y = np.abs(lid[:, :, 1] - cy).max(axis=1) < 6.6
            mask = in_z & in_x & in_y
            if not np.any(mask):
                continue

            patch = lid[mask]
            keep &= ~mask

            # Coleta vertices unicos do anel: internos (r <= 3.35) e externos (r > 3.35)
            pts = np.unique(np.round(patch.reshape(-1, 3), 4), axis=0)
            radii = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
            inner = pts[radii <= 3.35]
            outer = pts[radii > 3.35]
            if len(inner) < 3 or len(outer) < 3:
                continue

            # Ordena ambos os loops por angulo em torno de (cx, cy)
            inner = inner[np.argsort(np.arctan2(inner[:, 1] - cy, inner[:, 0] - cx))]
            outer = outer[np.argsort(np.arctan2(outer[:, 1] - cy, outer[:, 0] - cx))]

            # Fecha os loops e triangula o anel avancando pelo menor angulo
            ni, no = len(inner), len(outer)
            ai = np.arctan2(inner[:, 1] - cy, inner[:, 0] - cx)
            ao = np.arctan2(outer[:, 1] - cy, outer[:, 0] - cx)
            i, j = 0, 0
            flip = z_level < 53.5  # Z=52 aponta -Z, Z=55 aponta +Z
            while i < ni or j < no:
                p_i0 = inner[i % ni]
                p_o0 = outer[j % no]
                ang_i_next = ai[(i + 1) % ni] + (2 * np.pi if i + 1 >= ni else 0.0)
                ang_o_next = ao[(j + 1) % no] + (2 * np.pi if j + 1 >= no else 0.0)
                if i < ni and (j >= no or ang_i_next <= ang_o_next):
                    p_i1 = inner[(i + 1) % ni]
                    tri = [p_o0, p_i0, p_i1] if not flip else [p_o0, p_i1, p_i0]
                    added.append(tri)
                    i += 1
                else:
                    p_o1 = outer[(j + 1) % no]
                    tri = [p_o0, p_i0, p_o1] if not flip else [p_o0, p_o1, p_i0]
                    added.append(tri)
                    j += 1

    if added:
        return np.concatenate([lid[keep], np.array(added, dtype=np.float32)], axis=0)
    return lid[keep]


def reshape_rear_usbc_cutouts(base: np.ndarray) -> np.ndarray:
    """Substitui recortes retangulares USB1/USB2 por rasgos tipo pílula USB-C (12.0 x 6.5 mm)."""
    zc = 24.3  # Centro dos conectores USB-C sobre a PCB (Z=22.7..25.9)
    half_flat = 2.75  # 12.0 = 2*half_flat + 2*r
    r = 3.25
    n_arc = 12
    keep = np.ones(len(base), dtype=bool)
    added = []

    # Perfil pilula USB-C em (dx, z) ordenado em sentido anti-horario
    pill = []
    for k in range(n_arc + 1):
        a = -np.pi / 2 + np.pi * k / n_arc
        pill.append((half_flat + r * np.cos(a), zc + r * np.sin(a)))
    for k in range(n_arc + 1):
        a = np.pi / 2 + np.pi * k / n_arc
        pill.append((-half_flat + r * np.cos(a), zc + r * np.sin(a)))
    pill = np.array(pill, dtype=np.float32)

    for cx in (0.0, 45.0):
        in_x = (base[:, :, 0].min(axis=1) >= cx - 8.05) & (base[:, :, 0].max(axis=1) <= cx + 8.05)
        in_y = (base[:, :, 1].min(axis=1) >= 56.95) & (base[:, :, 1].max(axis=1) <= 60.05)
        in_z = (base[:, :, 2].min(axis=1) >= 15.95) & (base[:, :, 2].max(axis=1) <= 32.05)
        keep &= ~(in_x & in_y & in_z)

        outer_xz = np.array([
            [cx - 8.0, 16.0], [cx + 8.0, 16.0],
            [cx + 8.0, 18.5], [cx + 8.0, 20.0], [cx + 8.0, 28.0], [cx + 8.0, 29.5], [cx + 8.0, 32.0],
            [cx - 8.0, 32.0],
            [cx - 8.0, 29.5], [cx - 8.0, 28.0], [cx - 8.0, 20.0], [cx - 8.0, 18.5],
        ], dtype=np.float32)
        inner_xz = np.column_stack([cx + pill[:, 0], pill[:, 1]])

        ao = np.arctan2(outer_xz[:, 1] - zc, outer_xz[:, 0] - cx)
        ai = np.arctan2(inner_xz[:, 1] - zc, inner_xz[:, 0] - cx)
        o_ord = np.argsort(ao)
        i_ord = np.argsort(ai)
        outer_xz, ao = outer_xz[o_ord], ao[o_ord]
        inner_xz, ai = inner_xz[i_ord], ai[i_ord]

        ni, no = len(inner_xz), len(outer_xz)
        for y_val, flip in ((57.0, True), (60.0, False)):
            i, j = 0, 0
            while i < ni or j < no:
                pi0 = np.array([inner_xz[i % ni, 0], y_val, inner_xz[i % ni, 1]], dtype=np.float32)
                po0 = np.array([outer_xz[j % no, 0], y_val, outer_xz[j % no, 1]], dtype=np.float32)
                ai_next = ai[(i + 1) % ni] + (2 * np.pi if i + 1 >= ni else 0.0)
                ao_next = ao[(j + 1) % no] + (2 * np.pi if j + 1 >= no else 0.0)
                if i < ni and (j >= no or ai_next <= ao_next):
                    pi1 = np.array([inner_xz[(i + 1) % ni, 0], y_val, inner_xz[(i + 1) % ni, 1]], dtype=np.float32)
                    added.append([po0, pi1, pi0] if not flip else [po0, pi0, pi1])
                    i += 1
                else:
                    po1 = np.array([outer_xz[(j + 1) % no, 0], y_val, outer_xz[(j + 1) % no, 1]], dtype=np.float32)
                    added.append([po0, po1, pi0] if not flip else [po0, pi0, po1])
                    j += 1

        # Parede interna do tunel USB-C entre Y=57 e Y=60
        for k in range(ni):
            p0 = inner_xz[k]
            p1 = inner_xz[(k + 1) % ni]
            a0 = np.array([p0[0], 57.0, p0[1]], dtype=np.float32)
            a1 = np.array([p1[0], 57.0, p1[1]], dtype=np.float32)
            b0 = np.array([p0[0], 60.0, p0[1]], dtype=np.float32)
            b1 = np.array([p1[0], 60.0, p1[1]], dtype=np.float32)
            added.append([a0, b0, b1])
            added.append([a0, b1, a1])

    return np.concatenate([base[keep], np.array(added, dtype=np.float32)], axis=0)


def fix_rear_j1_hole(base: np.ndarray) -> np.ndarray:
    """Remove triangulos que tampam o furo de J1 (12V DC, Ø 11 mm) em (-45, 24) na traseira."""
    cx, zc = -45.0, 24.0
    keep = np.ones(len(base), dtype=bool)
    added = []

    for y_val, flip in ((57.0, True), (60.0, False)):
        in_y = np.abs(base[:, :, 1] - y_val).max(axis=1) < 0.05
        in_x = (base[:, :, 0].min(axis=1) >= cx - 8.05) & (base[:, :, 0].max(axis=1) <= cx + 8.05)
        in_z = (base[:, :, 2].min(axis=1) >= 15.95) & (base[:, :, 2].max(axis=1) <= 32.05)
        mask = in_y & in_x & in_z
        if not np.any(mask):
            continue

        patch = base[mask]
        keep &= ~mask
        pts = np.unique(np.round(patch.reshape(-1, 3), 4), axis=0)
        radii = np.hypot(pts[:, 0] - cx, pts[:, 2] - zc)
        inner = pts[radii <= 5.6]
        outer = pts[(np.abs(pts[:, 0] - cx) > 7.9) | (np.abs(pts[:, 2] - zc) > 7.9)]
        if len(inner) < 3 or len(outer) < 3:
            continue

        ai = np.arctan2(inner[:, 2] - zc, inner[:, 0] - cx)
        ao = np.arctan2(outer[:, 2] - zc, outer[:, 0] - cx)
        inner, ai = inner[np.argsort(ai)], np.sort(ai)
        outer, ao = outer[np.argsort(ao)], np.sort(ao)

        ni, no = len(inner), len(outer)
        i, j = 0, 0
        while i < ni or j < no:
            pi0, po0 = inner[i % ni], outer[j % no]
            ai_next = ai[(i + 1) % ni] + (2 * np.pi if i + 1 >= ni else 0.0)
            ao_next = ao[(j + 1) % no] + (2 * np.pi if j + 1 >= no else 0.0)
            if i < ni and (j >= no or ai_next <= ao_next):
                pi1 = inner[(i + 1) % ni]
                added.append([po0, pi1, pi0] if not flip else [po0, pi0, pi1])
                i += 1
            else:
                po1 = outer[(j + 1) % no]
                added.append([po0, po1, pi0] if not flip else [po0, pi0, po1])
                j += 1

    if added:
        return np.concatenate([base[keep], np.array(added, dtype=np.float32)], axis=0)
    return base[keep]


def main() -> None:
    case_tris = read_binary_stl(CASE_STL)
    base_tris = case_tris[case_tris[:, :, 1].max(axis=1) <= 65.0].copy()
    base_tris = reshape_rear_usbc_cutouts(base_tris)
    base_tris = fix_rear_j1_hole(base_tris)
    lid_raw = case_tris[case_tris[:, :, 1].min(axis=1) >= 75.0].copy()

    # Desfaz inversao de impressao da tampa (centrada em Y=+142, Z=0..5.5 -> Z=55..49.5)
    lid_closed = lid_raw.copy()
    lid_closed[:, :, 1] = 142.0 - lid_raw[:, :, 1]
    lid_closed[:, :, 2] = 55.0 - lid_raw[:, :, 2]
    lid_closed = fix_lid_switch_holes(lid_closed)

    pcb_tris = build_pcb_assembly_tris()

    # 1. Montagem fechada
    montada = np.concatenate([base_tris, pcb_tris, lid_closed], axis=0)
    out_montada = OUT_DIR / "pedaleira_case_pcb_montada.stl"
    write_binary_stl(out_montada, montada, "Pedaleira Digital MVP Rev.A - Case + PCB Montada (mm)")

    # 2. Vista explodida (Base Z=0, PCB +55 mm, Tampa +105 mm)
    pcb_exp = pcb_tris.copy()
    pcb_exp[:, :, 2] += 55.0
    lid_exp = lid_closed.copy()
    lid_exp[:, :, 2] += 70.0
    explodida = np.concatenate([base_tris, pcb_exp, lid_exp], axis=0)
    out_explodida = OUT_DIR / "pedaleira_case_pcb_explodida.stl"
    write_binary_stl(out_explodida, explodida, "Pedaleira Digital MVP Rev.A - Case + PCB Explodida (mm)")

    for name, arr in [("montada", montada), ("explodida", explodida)]:
        mins = arr.reshape(-1, 3).min(axis=0)
        maxs = arr.reshape(-1, 3).max(axis=0)
        print(f"{name}: {len(arr)} tris | X[{mins[0]:.1f},{maxs[0]:.1f}] Y[{mins[1]:.1f},{maxs[1]:.1f}] Z[{mins[2]:.1f},{maxs[2]:.1f}]")


if __name__ == "__main__":
    main()
