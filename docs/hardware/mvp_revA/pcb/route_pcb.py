#!/usr/bin/env python3
"""Roteia a PCB do MVP Rev. A com Freerouting e finaliza (planos GND, DRC-ready).

Executar com o Python do KiCad, depois de build_pcb.py:
    python.exe route_pcb.py <caminho do executavel freerouting> [passes]

Etapas:
1. exporta Specctra DSN;
2. corrige o DSN para placa sem metalizacao: retira F.Cu dos pads dos componentes
   (o exportador do KiCad sempre declara furos PTH nas duas faces) e cria keepout em F.Cu
   sobre cada furo, para nenhuma trilha de cima passar por cima de um furo;
3. roda o Freerouting (sem interface) e importa o SES;
4. cria planos GND em B.Cu e F.Cu (F.Cu so liga ao GND por vias) e preenche.
"""
import re
import subprocess
import sys
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / 'output' / 'MVP_REVA' / 'pcb'
PCB = OUT / 'pedaleira_mvp_revA.kicad_pcb'
DSN = OUT / 'pedaleira_mvp_revA.dsn'
SES = OUT / 'pedaleira_mvp_revA.ses'

MM = pcbnew.FromMM
ZONE_CLEARANCE = 0.5
ZONE_MIN_WIDTH = 0.6


def sexpr_end(text, start):
    depth = 0
    i = start
    in_str = False
    while i < len(text):
        ch = text[i]
        if ch == '"':
            in_str = not in_str
        elif not in_str:
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    return i + 1
        i += 1
    raise ValueError('parenteses desbalanceados')


def strip_top_from_padstacks(text):
    out = []
    pos = 0
    for m in re.finditer(r'\(padstack ', text):
        if m.start() < pos:
            continue
        end = sexpr_end(text, m.start())
        block = text[m.start():end]
        name = block[len('(padstack '):].split()[0].strip('"')
        if not name.startswith('Via'):
            pieces = []
            j = 0
            for s in re.finditer(r'\(shape \(', block):
                if s.start() < j:
                    continue
                e = sexpr_end(block, s.start())
                shape = block[s.start():e]
                pieces.append(block[j:s.start()])
                if not re.match(r'\(shape \(\w+ F\.Cu ', shape):
                    pieces.append(shape)
                j = e
            pieces.append(block[j:])
            block = ''.join(pieces)
        out.append(text[pos:m.start()])
        out.append(block)
        pos = end
    out.append(text[pos:])
    return ''.join(out)


def poly_keepout(layer, pts):
    coords = ' '.join(f'{x / 1000:.1f} {-y / 1000:.1f}' for x, y in pts + pts[:1])
    return f'    (keepout "" (polygon {layer} 0 {coords}))'


def hole_keepouts(board):
    """Keepout em F.Cu com o contorno exato de cada pad (o anel de F.Cu fica isolado)."""
    lines = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            poly = p.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_OUTSIDE)
            outline = poly.COutline(0)
            pts = [(outline.CPoint(i).x, outline.CPoint(i).y) for i in range(outline.PointCount())]
            lines.append(poly_keepout('F.Cu', pts))
    return '\n'.join(lines)


def edge_keepouts(board, width_mm):
    """Faixa sem cobre junto a borda (o DSN do KiCad nao exporta a folga de borda)."""
    bb = board.GetBoardEdgesBoundingBox()
    x0, y0, x1, y1 = bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()
    w = MM(width_mm)
    bands = [((x0, y0), (x1, y0), (x1, y0 + w), (x0, y0 + w)),
             ((x0, y1 - w), (x1, y1 - w), (x1, y1), (x0, y1)),
             ((x0, y0), (x0 + w, y0), (x0 + w, y1), (x0, y1)),
             ((x1 - w, y0), (x1, y0), (x1, y1), (x1 - w, y1))]
    return '\n'.join(poly_keepout(layer, list(b)) for layer in ('F.Cu', 'B.Cu') for b in bands)


def fix_dsn(board):
    text = DSN.read_text(encoding='utf-8')
    text = strip_top_from_padstacks(text)
    b = text.index('(boundary')
    e = sexpr_end(text, b)
    edge = pcbnew.ToMM(board.GetDesignSettings().m_CopperEdgeClearance) + 0.1
    text = text[:e] + '\n' + hole_keepouts(board) + '\n' + edge_keepouts(board, edge) + text[e:]
    DSN.write_text(text, encoding='utf-8')


def add_gnd_zone(board, layer, net):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetLocalClearance(MM(ZONE_CLEARANCE))
    z.SetMinThickness(MM(ZONE_MIN_WIDTH))
    # F.Cu: pads nao sao soldaveis por cima, entao o plano de cima so liga ao GND por vias.
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if layer == pcbnew.B_Cu
                       else pcbnew.ZONE_CONNECTION_NONE)
    z.SetThermalReliefGap(MM(0.5))
    z.SetThermalReliefSpokeWidth(MM(0.8))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(f'GND_{board.GetLayerName(layer)}')
    bb = board.GetBoardEdgesBoundingBox()
    o = z.Outline()
    o.NewOutline()
    for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()),
                 (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())):
        o.Append(x, y)
    board.Add(z)


def main():
    router = sys.argv[1]
    passes = sys.argv[2] if len(sys.argv) > 2 else '100'
    board = pcbnew.LoadBoard(str(PCB))
    for z in list(board.Zones()):
        if not z.GetIsRuleArea():
            board.Remove(z)
    for t in list(board.GetTracks()):
        board.Remove(t)
    if not pcbnew.ExportSpecctraDSN(board, str(DSN)):
        raise SystemExit('falha ao exportar DSN')
    fix_dsn(board)

    if SES.exists():
        SES.unlink()
    cmd = [router, '-de', str(DSN), '-do', str(SES), '-mp', passes, '-l', 'en']
    print(' '.join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    if not SES.exists():
        raise SystemExit('Freerouting nao gerou o SES')

    if not pcbnew.ImportSpecctraSES(board, str(SES)):
        raise SystemExit('falha ao importar SES')
    gnd = board.FindNet('GND')
    add_gnd_zone(board, pcbnew.B_Cu, gnd)
    add_gnd_zone(board, pcbnew.F_Cu, gnd)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(str(PCB))
    vias = sum(1 for t in board.GetTracks() if t.GetClass() == 'PCB_VIA')
    print(f'roteada: {PCB} | vias (fios passantes): {vias}')


if __name__ == '__main__':
    main()
