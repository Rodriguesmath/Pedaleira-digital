# Pacote Formal de Entrega — Pedaleira Digital (`PED-DIGITAL`)

**Instituição:** Instituto Federal da Paraíba (IFPB)  
**Disciplina:** Técnicas de Prototipagem  
**Projeto:** Pedaleira Digital de Efeitos para Instrumentos Musicais (`PED-DIGITAL`)  
**Equipe:** Arthur Ramalho Souza Alves, Isabelle Lavínia dos Anjos Confessor, João Paulo Carneiro Fialho, Rodrigues Matheus Lima  

---

## Estrutura dos Entregáveis Obrigatórios

1. **Documento de Requisitos (Obrigatório)**
   - [`01_Documento_Requisitos/01_Documento_Requisitos_IFPB.pdf`](01_Documento_Requisitos/01_Documento_Requisitos_IFPB.pdf) (versões editáveis: [`01_Documento_Requisitos_IFPB.md`](01_Documento_Requisitos/01_Documento_Requisitos_IFPB.md), [`01_Documento_Requisitos_IFPB.html`](01_Documento_Requisitos/01_Documento_Requisitos_IFPB.html))

2. **Projeto Conceitual Completo em Padrão ABNT (Obrigatório)**
   - [`02_Projeto_Conceitual_ABNT/02_Projeto_Conceitual_ABNT_Pedaleira_Digital.pdf`](02_Projeto_Conceitual_ABNT/02_Projeto_Conceitual_ABNT_Pedaleira_Digital.pdf)
   - [`02_Projeto_Conceitual_ABNT/02_Projeto_Conceitual_ABNT_Overleaf.zip`](02_Projeto_Conceitual_ABNT/02_Projeto_Conceitual_ABNT_Overleaf.zip) (fonte LaTeX `abnTeX2` em `02_Projeto_Conceitual_ABNT/latex_abnt/` atualizado com a seção e imagens 3D da PCB do protótipo)

3. **Esquemáticos Elétricos (Obrigatório)**
   - [`03_Esquematicos_Eletricos/Esquematico_Eletrico_Prototipo_7_Folhas.pdf`](03_Esquematicos_Eletricos/Esquematico_Eletrico_Prototipo_7_Folhas.pdf) (7 folhas KiCad A4, 0 violações ERC)
   - [`03_Esquematicos_Eletricos/Esquematico_Eletrico_Prototipo_Unificado.pdf`](03_Esquematicos_Eletricos/Esquematico_Eletrico_Prototipo_Unificado.pdf) (prancha unificada A1 do protótipo)

4. **Modelo 3D do Gabinete e PCB (Obrigatório)**
   - [`04_Modelo_3D_Gabinete_e_PCB/Especificacao_Mecanica_3D.md`](04_Modelo_3D_Gabinete_e_PCB/Especificacao_Mecanica_3D.md)
   - Renders do Gabinete: `Vista_01_Isometrica_Externa.png`, `Vista_02_Explodida_Interna.png`, `Vista_03_Painel_Superior.png`, `Vista_04_Conectores_Laterais.png`
   - Prévias 3D da PCB do Protótipo: `PCB_Prototipo_Vista_Superior_3D.png`, `PCB_Prototipo_Vista_Inferior_3D.png`
   - Malhas STL: `Gabinete_3D_Pedaleira_Digital_Imprimivel.stl`, `Montagem_3D_Case_e_PCB_Prototipo.stl`, `Vista_Explodida_3D_Case_e_PCB_Prototipo.stl`

5. **Simulações Elétricas (SPICE) e Funcionais (DSP) (Obrigatório)**
   - [`05_Simulacoes_Eletricas_e_DSP/Relatorio_Simulacoes_SPICE_e_DSP.md`](05_Simulacoes_Eletricas_e_DSP/Relatorio_Simulacoes_SPICE_e_DSP.md)
   - Gráficos: `Simulacao_01_Clamp_Ativo_ADC_SPICE.png` a `Simulacao_07_Buffer_HiZ_Captador_Guitarra.png`
   - Vídeo demonstrativo de integridade elétrica e DSP: [`05_Simulacoes_Eletricas_e_DSP/Video_Integridade_Eletrica_Prototipo.mp4`](05_Simulacoes_Eletricas_e_DSP/Video_Integridade_Eletrica_Prototipo.mp4) (`1280×720`, `40 s`, 5 etapas)
