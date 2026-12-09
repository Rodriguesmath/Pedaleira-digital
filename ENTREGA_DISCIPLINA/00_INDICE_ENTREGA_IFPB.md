# Pacote Formal de Entrega — Pedaleira Digital de Efeitos Configuráveis para Instrumentos Musicais (`PED-DIGITAL`)

**Instituição:** Instituto Federal da Paraíba (IFPB) — Campus Campina Grande  
**Disciplina:** Técnicas de Prototipagem (Turma 2026.2)  
**Projeto:** Pedaleira Digital de Efeitos Configuráveis para Instrumentos Musicais (`PED-DIGITAL`)  
**Versão:** `v1.2.0` — Protótipo / MVP Rev. A (BOM: 92 componentes; Custo unitário estimado: R$ 427,50)  
**Equipe:** Arthur Ramalho Souza Alves, Isabelle Lavínia dos Anjos Confessor, João Paulo Carneiro Fialho, Rodrigues Matheus Lima  

---

## Estrutura dos Entregáveis Obrigatórios (`v1.2.0` — Protótipo / MVP Rev. A)

1. **Documento de Requisitos (Obrigatório)**
   - [`01_Documento_Requisitos/01_Documento_Requisitos_IFPB.pdf`](01_Documento_Requisitos/01_Documento_Requisitos_IFPB.pdf) (versões editáveis: [`01_Documento_Requisitos_IFPB.md`](01_Documento_Requisitos/01_Documento_Requisitos_IFPB.md), [`01_Documento_Requisitos_IFPB.html`](01_Documento_Requisitos/01_Documento_Requisitos_IFPB.html))
   - Consolida identificação, problema, público-alvo, requisitos funcionais (`RF01..RF07`) e não funcionais (`RNF01..RNF06`) do protótipo `PED-DIGITAL` (`v1.2.0`).

2. **Projeto Conceitual Completo em Padrão ABNT (Obrigatório)**
   - [`02_Projeto_Conceitual_ABNT/02_Projeto_Conceitual_ABNT_Pedaleira_Digital.pdf`](02_Projeto_Conceitual_ABNT/02_Projeto_Conceitual_ABNT_Pedaleira_Digital.pdf)
   - [`02_Projeto_Conceitual_ABNT/02_Projeto_Conceitual_ABNT_Overleaf.zip`](02_Projeto_Conceitual_ABNT/02_Projeto_Conceitual_ABNT_Overleaf.zip) (fonte LaTeX `abnTeX2` em [`02_Projeto_Conceitual_ABNT/latex_abnt/main.tex`](02_Projeto_Conceitual_ABNT/latex_abnt/main.tex), revisão `v1.2.0`, contendo arquitetura `STM32H723VG` + `CS4272` + `ESP32`, BOM de 92 componentes, orçamento de R$ 427,50, PCB CNC `145 × 95 mm`, gabinete 3D e 7 simulações).

3. **Esquemáticos Elétricos (Obrigatório)**
   - [`03_Esquematicos_Eletricos/Esquematico_Eletrico_Prototipo_7_Folhas.pdf`](03_Esquematicos_Eletricos/Esquematico_Eletrico_Prototipo_7_Folhas.pdf) (7 folhas KiCad 10 A4 do Protótipo / MVP Rev. A, 92 componentes, 0 violações ERC)
   - [`03_Esquematicos_Eletricos/Esquematico_Eletrico_Prototipo_Unificado.pdf`](03_Esquematicos_Eletricos/Esquematico_Eletrico_Prototipo_Unificado.pdf) (prancha A1 unificada do protótipo `v1.2.0`)

4. **Modelo 3D do Gabinete e PCB (Obrigatório)**
   - [`04_Modelo_3D_Gabinete_e_PCB/Especificacao_Mecanica_3D.md`](04_Modelo_3D_Gabinete_e_PCB/Especificacao_Mecanica_3D.md) (especificação mecânica `v1.2.0` do gabinete `180.0 × 120.0 × 55.0 mm` e da PCB CNC dupla face `145 × 95 mm`, 75 vias, 0 DRC, 250 pinos, *standoffs* `±64, ±38 mm`)
   - Renders do Gabinete: `Vista_01_Isometrica_Externa.png`, `Vista_02_Explodida_Interna.png`, `Vista_03_Painel_Superior.png`, `Vista_04_Conectores_Laterais.png`
   - Prévias 3D da PCB CNC do Protótipo (`145 × 95 mm`): `PCB_Prototipo_Vista_Superior_3D.png`, `PCB_Prototipo_Vista_Inferior_3D.png`
   - Malhas STL: `Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`, `Montagem_3D_Case_e_PCB_Prototipo.stl`, `Vista_Explodida_3D_Case_e_PCB_Prototipo.stl`

5. **Simulações Elétricas (SPICE) e Funcionais (DSP) (Obrigatório)**
   - [`05_Simulacoes_Eletricas_e_DSP/Relatorio_Simulacoes_SPICE_e_DSP.md`](05_Simulacoes_Eletricas_e_DSP/Relatorio_Simulacoes_SPICE_e_DSP.md) (relatório `v1.2.0` alinhado à Tabela 11 de `main.tex`: clamp ativo do ADC, Bode `TL072`, regulação `CW7805` e referências, buffer Hi-Z `1 MΩ`, *Overdrive* + EQ 3 bandas, *Crossfade* anti-pop e `DspDelay` em `48 kHz`)
   - Gráficos: `Simulacao_01_Clamp_Ativo_ADC_SPICE.png` a `Simulacao_07_Buffer_HiZ_Captador_Guitarra.png`
   - Vídeo demonstrativo de integridade elétrica e DSP: [`05_Simulacoes_Eletricas_e_DSP/Video_Integridade_Eletrica_Prototipo.mp4`](05_Simulacoes_Eletricas_e_DSP/Video_Integridade_Eletrica_Prototipo.mp4) (`1280×720`, `40 s`, 5 etapas)
