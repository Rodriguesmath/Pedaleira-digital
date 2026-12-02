#!/usr/bin/env python3
"""Confere a PCB contra o modelo eletrico canonico (circuito_mvp_revA.json).

Executar com o Python do KiCad.  Verifica, pino a pino, que cada pad tem a rede do
modelo (inclusive pinos sem conexao) e que nenhum pad de componente tem cobre em F.Cu.
"""
import json
import sys
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from footprints_mvp import footprint_for  # noqa: E402

ROOT = HERE.parents[3]
PCB = ROOT / 'output' / 'MVP_REVA' / 'pcb' / 'pedaleira_mvp_revA.kicad_pcb'


def main():
    model = json.loads((HERE.parent / 'circuito_mvp_revA.json').read_text(encoding='utf-8'))
    board = pcbnew.LoadBoard(str(PCB))
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    errors = []
    checked = 0
    for c in model['components']:
        fp = fps.get(c['ref'])
        if fp is None:
            errors.append(f"{c['ref']}: ausente na PCB")
            continue
        _, padmap = footprint_for(c)
        pads = {}
        for p in fp.Pads():
            pads.setdefault(p.GetNumber(), []).append(p)
        modeled = set()
        for pin, net in c['pins'].items():
            num = padmap.get(pin, pin)
            modeled.add(num)
            for p in pads.get(num, []):
                got = p.GetNetname()
                if got != (net or ''):
                    errors.append(f"{c['ref']}.{pin} (pad {num}): PCB={got!r} modelo={net!r}")
                checked += 1
        for num, plist in pads.items():
            if num not in modeled:
                for p in plist:
                    if p.GetNetname():
                        errors.append(f"{c['ref']} pad {num}: rede {p.GetNetname()!r} fora do modelo")
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            bot = p.GetSize(pcbnew.B_Cu)
            drill = p.GetDrillSize()
            if min(bot.x, bot.y) - max(drill.x, drill.y) < pcbnew.FromMM(0.6):
                errors.append(f'{fp.GetReference()} pad {p.GetNumber()}: anel em B.Cu < 0,3 mm')
    # Placa sem metalizacao: nada em F.Cu pode encostar num pad (so vias ligam as faces).
    pads = [(fp.GetReference(), p) for fp in board.GetFootprints() for p in fp.Pads()
            if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    polys = [(ref, p, p.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_OUTSIDE)) for ref, p in pads]
    for t in board.GetTracks():
        if t.GetClass() != 'PCB_TRACK' or t.GetLayer() != pcbnew.F_Cu:
            continue
        seg = pcbnew.SEG(t.GetStart(), t.GetEnd())
        for ref, p, poly in polys:
            if poly.Collide(seg, t.GetWidth() // 2 + pcbnew.FromMM(0.29)):
                errors.append(f'trilha F.Cu ({t.GetNetname()}) a menos de 0,3 mm do pad {ref}.{p.GetNumber()}')
    for z in board.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(pcbnew.F_Cu) \
                and z.GetPadConnection() != pcbnew.ZONE_CONNECTION_NONE:
            errors.append(f'zona {z.GetZoneName()} em F.Cu conecta pads')
    if any(t.GetClass() == 'PCB_TRACK' for t in board.GetTracks()):
        vias = sum(1 for t in board.GetTracks() if t.GetClass() == 'PCB_VIA')
        print(f'vias (fios passantes): {vias}')
    print(f'pads conferidos: {checked}; componentes: {len(model["components"])}')
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print('PCB == modelo JSON (100% dos pinos); nada em F.Cu encosta em pads')


if __name__ == '__main__':
    main()
