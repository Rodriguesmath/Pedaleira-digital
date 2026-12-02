#!/usr/bin/env python3
"""Gera a PCB do MVP Rev. A (KiCad 10) a partir de circuito_mvp_revA.json.

Executar com o Python do KiCad:
    "%LOCALAPPDATA%/Programs/KiCad/10.0/bin/python.exe" docs/hardware/mvp_revA/pcb/build_pcb.py

Premissas de fabricacao (CNC Bungard CCD, 2 faces, SEM metalizacao de furos):
- todos os pads existem apenas em B.Cu: cada terminal e soldado so por baixo;
- F.Cu so recebe trilhas entre vias; cada via e um fio passante soldado nas duas faces;
- isolacao minima 0,3 mm, trilha minima 0,4 mm (alimentacao 1,0 mm), pad minimo 1,7 mm
  (soquetes dos modulos: pad 1,5 mm, furo 0,9 mm, para caber uma trilha entre pinos).

Saidas em output/MVP_REVA/pcb/.
"""
import json
import os
import sys
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
from footprints_mvp import footprint_for  # noqa: E402
from placement_mvp import BOARD, MOUNT_HOLES, PLACE, ESP_ANTENNA_KEEPOUT  # noqa: E402

OUT = ROOT / 'output' / 'MVP_REVA' / 'pcb'
LIB = OUT / 'pedaleira_mvp.pretty'
PCB = OUT / 'pedaleira_mvp_revA.kicad_pcb'
KILIB = Path(os.environ['LOCALAPPDATA']) / 'Programs/KiCad/10.0/share/kicad/footprints'

MM = pcbnew.FromMM
POWER_NETS = ['GND', '12V_IN', '+RAW', '+5V_CW', '+5VA', '+3V3_STM', 'VREF_OP']

CLEARANCE = 0.3
TRACK = 0.4
TRACK_POWER = 1.0
VIA_DIA, VIA_DRILL = 1.8, 0.8
PAD_MIN = 1.7
EDGE_CLEARANCE = 0.6


def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


# --------------------------------------------------------------------------
# Footprints proprios (geometria das fontes oficiais; ver README.md)
# --------------------------------------------------------------------------
def kicad_mod(name, descr, pads, outline, extra=''):
    lines = [f'(footprint "{name}" (version 20240108) (generator "pedaleira_build_pcb") (layer "F.Cu")',
             f'  (descr "{descr}")',
             f'  (property "Reference" "REF**" (at 0 {outline[1] - 1.5:.3f} 0) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))))',
             f'  (property "Value" "{name}" (at 0 {outline[3] + 1.5:.3f} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
             '  (attr through_hole)']
    x0, y0, x1, y1 = outline
    for layer, w in (('F.SilkS', 0.15), ('F.Fab', 0.1)):
        lines.append(f'  (fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))')
    lines.append(f'  (fp_rect (start {x0 - 0.25:.3f} {y0 - 0.25:.3f}) (end {x1 + 0.25:.3f} {y1 + 0.25:.3f}) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))')
    lines.append(extra)
    for num, x, y, square in pads:
        shape = 'rect' if square else 'circle'
        lines.append(f'  (pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size 1.5 1.5) (drill 0.9) (layers "*.Cu" "*.Mask"))')
    lines.append(')')
    return '\n'.join(lines) + '\n'


def weact_footprint():
    """WeAct MiniSTM32H7xx V1.2: 40,64 x 66,88 mm; 2 headers 2x22 passo 2,54.

    Frame natural (vista de cima, pino 1 longe do USB-C, USB-C embaixo), origem no centro.
    Colunas a 1,27/3,81 mm de cada borda; 1a fileira a 6,77 mm do topo.
    P2 (esquerda): impar na coluna 3,81, par na 1,27.  P1 (direita): impar 39,37, par 36,83.
    """
    w, h = 40.64, 66.88
    pads = []
    for k in range(1, 23):
        y = 6.77 + (k - 1) * 2.54 - h / 2
        pads.append((f'P2.{2 * k - 1}', 3.81 - w / 2, y, k == 1))
        pads.append((f'P2.{2 * k}', 1.27 - w / 2, y, False))
        pads.append((f'P1.{2 * k - 1}', 39.37 - w / 2, y, k == 1))
        pads.append((f'P1.{2 * k}', 36.83 - w / 2, y, False))
    extra = (f'  (fp_text user "USB-C" (at 0 {h / 2 - 3:.3f} 0) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))))\n'
             f'  (fp_text user "P2" (at {-w / 2 + 2.54:.3f} {-h / 2 + 3.5:.3f} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
             f'  (fp_text user "P1" (at {w / 2 - 2.54:.3f} {-h / 2 + 3.5:.3f} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
    return kicad_mod('WeAct_MiniSTM32H7xx_V1.2_Socket',
                     'Soquete 2x(2x22) femea para WeAct MiniSTM32H723 V1.2 (contorno oficial V12)',
                     pads, (-w / 2, -h / 2, w / 2, h / 2), extra)


ESP_LEFT = ['EN', 'VP', 'VN', 'D34', 'D35', 'D32', 'D33', 'D25', 'D26', 'D27', 'D14', 'D12', 'D13', 'GND', 'VIN']
ESP_RIGHT = ['D23', 'D22', 'TX0', 'RX0', 'D21', 'D19', 'D18', 'D5', 'TX2', 'RX2', 'D4', 'D2', 'D15', 'GND', '3V3']


def esp_footprint():
    """ESP32 DOIT DevKit V1 30 pinos: 28,2 x 51,8 mm; fileiras a 25,4 mm; 1o pino a 6,05 mm da borda da antena.

    Frame natural: antena em cima, USB embaixo, origem no centro do contorno.
    """
    w, h = 28.2, 51.8
    pads = []
    for k in range(15):
        y = -h / 2 + 6.05 + k * 2.54
        pads.append((ESP_LEFT[k], -12.7, y, k == 0))
        pads.append((ESP_RIGHT[k], 12.7, y, False))
    extra = (f'  (fp_text user "ANTENA" (at 0 {-h / 2 + 3:.3f} 0) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))))\n'
             f'  (fp_text user "USB" (at 0 {h / 2 - 3:.3f} 0) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))))')
    return kicad_mod('ESP32_DOIT_DevKit_V1_30pin_Socket',
                     'Soquete 2x15 femea para ESP32 DOIT DevKit V1 (30 pinos, fileiras 25,4 mm)',
                     pads, (-w / 2, -h / 2, w / 2, h / 2), extra)


def write_library():
    LIB.mkdir(parents=True, exist_ok=True)
    (LIB / 'WeAct_MiniSTM32H7xx_V1.2_Socket.kicad_mod').write_text(weact_footprint(), encoding='utf-8')
    (LIB / 'ESP32_DOIT_DevKit_V1_30pin_Socket.kicad_mod').write_text(esp_footprint(), encoding='utf-8')
    (OUT / 'fp-lib-table').write_text(
        '(fp_lib_table\n  (version 7)\n'
        '  (lib (name "pedaleira_mvp")(type "KiCad")(uri "${KIPRJMOD}/pedaleira_mvp.pretty")(options "")(descr "Footprints proprios MVP"))\n)\n',
        encoding='utf-8')


def load_fp(fpid):
    lib, name = fpid.split(':')
    path = LIB if lib == 'pedaleira_mvp' else KILIB / f'{lib}.pretty'
    fp = pcbnew.FootprintLoad(str(path), name)
    if fp is None:
        raise RuntimeError(f'footprint nao encontrado: {fpid}')
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def pad_centroid(fp):
    pads = [p for p in fp.Pads() if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    xs = [p.GetPosition().x for p in pads]
    ys = [p.GetPosition().y for p in pads]
    return (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2


def bottom_only(fp):
    """Amplia os pads para no minimo PAD_MIN (CNC).

    Placa sem metalizacao: o pad so e soldavel em B.Cu.  O KiCad 10 mantem pads PTH em
    todas as camadas, entao a exclusividade de B.Cu e garantida no roteamento
    (route_pcb.py: keepout em F.Cu do tamanho de cada pad) e no plano GND de F.Cu
    (sem conexao a pads).  O anel em F.Cu fica como ilha isolada, sem funcao eletrica.
    """
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        sz = p.GetSize(pcbnew.F_Cu)
        if min(sz.x, sz.y) < MM(PAD_MIN):
            p.SetSize(pcbnew.F_Cu, pcbnew.VECTOR2I(max(sz.x, MM(PAD_MIN)), max(sz.y, MM(PAD_MIN))))


def add_rect(board, x0, y0, x1, y1, layer, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(V(x0, y0))
    s.SetEnd(V(x1, y1))
    s.SetLayer(layer)
    s.SetWidth(MM(width))
    board.Add(s)


def add_keepout(board, x0, y0, x1, y1, name):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    z.SetZoneName(name)
    o = z.Outline()
    o.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        o.Append(MM(x), MM(y))
    board.Add(z)


def add_mount_hole(board, x, y, ref):
    fp = load_fp('MountingHole:MountingHole_3.2mm_M3')
    fp.SetReference(ref)
    fp.SetPosition(V(x, y))
    board.Add(fp)


def design_rules(board):
    ds = board.GetDesignSettings()
    ds.m_MinClearance = MM(CLEARANCE)
    ds.m_TrackMinWidth = MM(TRACK)
    ds.m_ViasMinSize = MM(VIA_DIA)
    ds.m_MinThroughDrill = MM(0.7)
    ds.m_HoleClearance = MM(CLEARANCE)
    ds.m_HoleToHoleMin = MM(0.5)
    ds.m_CopperEdgeClearance = MM(EDGE_CLEARANCE)
    ds.m_ViasMinAnnularWidth = MM(0.3)
    ds.m_MinConn = MM(0.3)
    ds.m_MinResolvedSpokes = 1  # pads de GND tambem ligados por trilha


def project_rules():
    """Netclasses gravadas no .kicad_pro (lidas pelo KiCad, DRC e exportacao DSN)."""
    pro = PCB.with_suffix('.kicad_pro')
    data = json.loads(pro.read_text(encoding='utf-8')) if pro.exists() else {}
    base = {'bus_width': 12, 'diff_pair_gap': 0.25, 'diff_pair_via_gap': 0.25, 'diff_pair_width': 0.2,
            'line_style': 0, 'microvia_diameter': 0.3, 'microvia_drill': 0.1, 'pcb_color': 'rgba(0, 0, 0, 0.000)',
            'schematic_color': 'rgba(0, 0, 0, 0.000)', 'wire_width': 6, 'priority': 2147483647,
            'clearance': CLEARANCE, 'track_width': TRACK, 'via_diameter': VIA_DIA, 'via_drill': VIA_DRILL}
    power = dict(base, name='Power', priority=0, track_width=TRACK_POWER)
    default = dict(base, name='Default')
    ns = data.setdefault('net_settings', {})
    ns['classes'] = [default, power]
    ns['meta'] = {'version': 4}
    ns['netclass_patterns'] = [{'netclass': 'Power', 'pattern': n} for n in POWER_NETS]
    ns.setdefault('net_colors', None)
    ns.setdefault('netclass_assignments', None)
    pro.write_text(json.dumps(data, indent=2), encoding='utf-8')


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    write_library()
    model = json.loads((HERE.parent / 'circuito_mvp_revA.json').read_text(encoding='utf-8'))

    board = pcbnew.NewBoard(str(PCB))
    board.SetCopperLayerCount(2)
    design_rules(board)

    nets = {}
    for c in model['components']:
        for n in c['pins'].values():
            if n and n not in nets:
                ni = pcbnew.NETINFO_ITEM(board, n)
                board.Add(ni)
                nets[n] = ni

    missing = [c['ref'] for c in model['components'] if c['ref'] not in PLACE]
    if missing:
        raise SystemExit(f'sem posicao: {missing}')

    for c in model['components']:
        ref = c['ref']
        fpid, padmap = footprint_for(c)
        fp = load_fp(fpid)
        fp.SetReference(ref)
        fp.SetValue(c['value'])
        x, y, rot = PLACE[ref]
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(V(0, 0))
        cx, cy = pad_centroid(fp)
        fp.SetPosition(pcbnew.VECTOR2I(MM(x) - cx, MM(y) - cy))
        if not fpid.startswith("pedaleira_mvp:"):
            bottom_only(fp)  # soquetes dos modulos: pad 1,5 / furo 0,9 para passar trilha entre pinos
        pads = {}
        for p in fp.Pads():
            pads.setdefault(p.GetNumber(), []).append(p)
        for pin, net in c['pins'].items():
            num = padmap.get(pin, pin)
            if num not in pads:
                raise SystemExit(f'{ref}: pad {num} (pino {pin}) inexistente em {fpid}')
            for p in pads[num]:
                if net:
                    p.SetNet(nets[net])
        board.Add(fp)

    x0, y0, x1, y1 = BOARD
    add_rect(board, x0, y0, x1, y1, pcbnew.Edge_Cuts, 0.15)
    for i, (hx, hy) in enumerate(MOUNT_HOLES, 1):
        add_mount_hole(board, hx, hy, f'MH{i}')
    add_keepout(board, *ESP_ANTENNA_KEEPOUT, 'ESP32_antena')

    board.Save(str(PCB))
    project_rules()
    dru = PCB.with_suffix('.kicad_dru')
    if dru.exists():
        dru.unlink()
    print(f'PCB salva: {PCB}')


if __name__ == '__main__':
    build()
