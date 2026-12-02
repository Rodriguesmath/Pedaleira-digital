#!/usr/bin/env python3
"""Exporta DRC, Gerbers, furacao e PDFs da PCB MVP Rev. A (KiCad 10, kicad-cli).

    python docs/hardware/mvp_revA/pcb/export_fab.py

Saidas em output/MVP_REVA/pcb/fab (para o CAM da Bungard: Gerber RS-274X + Excellon em mm).
"""
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PCBDIR = ROOT / 'output' / 'MVP_REVA' / 'pcb'
PCB = PCBDIR / 'pedaleira_mvp_revA.kicad_pcb'
FAB = PCBDIR / 'fab'
CLI = Path(os.environ['LOCALAPPDATA']) / 'Programs/KiCad/10.0/bin/kicad-cli.exe'

# Avisos esperados por decisao de projeto (nao sao erros eletricos):
# - lib_footprint_*: pads alterados para so B.Cu (placa sem metalizacao);
# - silk_*: serigrafia nao e fabricada na CNC (fica so no desenho de montagem).
IGNORED = {'lib_footprint_issues', 'lib_footprint_mismatch', 'silk_overlap', 'silk_edge_clearance',
           'silk_over_copper', 'text_height', 'text_thickness'}


def run(*args):
    subprocess.run([str(CLI), *args], check=True, stdout=subprocess.DEVNULL)


def drc():
    rep = PCBDIR / 'DRC_pcb.json'
    run('pcb', 'drc', '--format', 'json', '--severity-all', '-o', str(rep), str(PCB))
    d = json.loads(rep.read_text(encoding='utf-8'))
    viol = [v for v in d['violations'] if v['type'] not in IGNORED]
    unconnected = d.get('unconnected_items', [])
    print('DRC (fora os ignorados):', dict(Counter(v['type'] for v in viol)) or 'nenhuma violacao')
    print('nao conectados:', len(unconnected))
    for v in viol[:40]:
        print(' -', v['type'], '|', ' || '.join(i['description'] for i in v['items']))
    return len(viol) + len(unconnected)


def export():
    FAB.mkdir(parents=True, exist_ok=True)
    run('pcb', 'export', 'gerbers', '--layers', 'F.Cu,B.Cu,Edge.Cuts,F.SilkS,B.Mask',
        '--no-protel-ext', '-o', str(FAB), str(PCB))
    run('pcb', 'export', 'drill', '--format', 'excellon', '--excellon-units', 'mm',
        '--excellon-zeros-format', 'decimal', '--generate-map', '--map-format', 'pdf', '-o', str(FAB) + os.sep, str(PCB))
    run('pcb', 'export', 'pdf', '--layers', 'Edge.Cuts,F.Fab,F.SilkS', '--mode-single',
        '-o', str(PCBDIR / 'montagem_componentes.pdf'), str(PCB))
    run('pcb', 'export', 'pdf', '--layers', 'Edge.Cuts,B.Cu', '--mode-single', '--mirror',
        '-o', str(PCBDIR / 'cobre_bottom_espelhado.pdf'), str(PCB))
    run('pcb', 'export', 'pdf', '--layers', 'Edge.Cuts,F.Cu', '--mode-single',
        '-o', str(PCBDIR / 'cobre_top.pdf'), str(PCB))
    print('arquivos em', FAB)


if __name__ == '__main__':
    problems = drc()
    export()
    sys.exit(1 if problems else 0)
