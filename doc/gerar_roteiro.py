#!/usr/bin/env python3
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

DOC = Path(__file__).resolve().parent
sys.path.insert(0, str(DOC))
import roteiro as R

AZUL = RGBColor(0x1F, 0x4E, 0x79)
LARANJA = RGBColor(0xC5, 0x5A, 0x11)
CINZA = RGBColor(0x59, 0x59, 0x59)
FONTE = "Liberation Sans"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
st = doc.styles["Normal"]
st.font.name = FONTE
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONTE)
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.12

def par(texto="", tam=None, cor=None, negrito=False, italico=False, alinh=None, depois=None, antes=None):
    p = doc.add_paragraph()
    if alinh is not None:
        p.alignment = alinh
    if depois is not None:
        p.paragraph_format.space_after = Pt(depois)
    if antes is not None:
        p.paragraph_format.space_before = Pt(antes)
    if texto:
        r = p.add_run(texto)
        r.bold, r.italic = negrito, italico
        if tam:
            r.font.size = Pt(tam)
        if cor is not None:
            r.font.color.rgb = cor
    return p

def titulo(texto, nivel):
    tam, cor, antes = {1: (17, AZUL, 16), 2: (13.5, AZUL, 12), 3: (11.5, LARANJA, 8)}[nivel]
    p = par(texto, tam=tam, cor=cor, negrito=True, antes=antes, depois=4)
    p.paragraph_format.keep_with_next = True
    return p

def rotulado(rotulo, texto, cor=LARANJA):
    p = doc.add_paragraph()
    r = p.add_run(rotulo + " ")
    r.bold = True
    r.font.color.rgb = cor
    p.add_run(texto)
    return p

def sombreia(celula, hexcor):
    tcPr = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcor)
    tcPr.append(shd)

def tabela(linhas, larguras_cm, cabecalho=True, tam=9.5, negrito_col0=False):
    t = doc.add_table(rows=len(linhas), cols=len(linhas[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:w"), str(int(sum(larguras_cm) * 567)))
    tblW.set(qn("w:type"), "dxa")
    for gc, lg in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), larguras_cm):
        gc.set(qn("w:w"), str(int(lg * 567)))
    for i, ln in enumerate(linhas):
        for j, v in enumerate(ln):
            c = t.cell(i, j)
            c.width = Cm(larguras_cm[j])
            c.text = ""
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(str(v))
            r.font.size = Pt(tam)
            if cabecalho and i == 0:
                r.bold = True
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                sombreia(c, "1F4E79")
            elif negrito_col0 and j == 0:
                r.bold = True
    par(depois=2)
    return t

def matriz(m):
    return "\n".join("  ".join(f"{v:>5d}" for v in ln) for ln in m)

par("Roteiro da apresentação", tam=24, cor=AZUL, negrito=True, depois=2)
par("Implementação em FPGA da DCT Inteira 4×4 e da Quantização do H.264", tam=13, cor=CINZA, depois=2)
par("Túlio Dias Ferreira · INE410141 – Video Coding · UFSC", tam=10.5, cor=CINZA, depois=10)
rotulado("Duração sugerida:", R.DURACAO + " (14 slides).", cor=AZUL)
rotulado("Arquivo dos slides:", "doc/apresentacao.odp. As falas deste roteiro também estão nas notas "
                                "do apresentador de cada slide.", cor=AZUL)
titulo("Como usar este roteiro", 2)
for d in R.DICAS:
    p = par("•  " + d)
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.first_line_indent = Cm(-0.4)
par("Para cada slide há: o tempo, o que apontar na tela, uma fala sugerida (para adaptar com suas "
    "palavras, não para decorar), todos os termos que aparecem explicados e perguntas prováveis da "
    "banca com respostas. A Parte 1 explica o processo inteiro com um bloco real da imagem; a Parte 3 "
    "é um glossário em ordem alfabética.", antes=4)

titulo("Parte 1 — O processo passo a passo, com um bloco real", 1)
E = R.EXEMPLO
par(f"Para entender o que o circuito faz, acompanhe um bloco de verdade: o {E['posicao']}, com "
    f"QP = {E['qp']}. Todos os números abaixo foram calculados pelo golden model, e o hardware "
    "produz exatamente os mesmos.")
for nome, texto in R.PROCESSO:
    titulo(nome, 3)
    par(texto.format(posicao=E["posicao"]))
    if nome.startswith("2."):
        tabela([["Pixels (0..255)", "x = pixel − 128"], [matriz(E["pixels"]), matriz(E["x"])]],
               [7.5, 7.5], tam=9.5)
    elif nome.startswith("4."):
        tabela([["Y (coeficientes da transformada)"], [matriz(E["Y"])]], [9], tam=9.5)
    elif nome.startswith("5."):
        tabela([["Z (quantizado, QP 28)", "Classe de cada posição"],
                [matriz(E["Z"]), "\n".join("     ".join("A" if (i % 2 == 0 and j % 2 == 0) else "B" if (i % 2 and j % 2)
                                                         else "C" for j in range(4)) for i in range(4))]],
               [7.5, 7.5], tam=9.5)
    elif nome.startswith("6."):
        tabela([["W (desquantizado)"], [matriz(E["W"])]], [9], tam=9.5)
    elif nome.startswith("7."):
        tabela([["Reconstruído (0..255)", "Erro (reconstruído − original)"],
                [matriz(E["rec"]), matriz(E["erro"])]], [7.5, 7.5], tam=9.5)
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    if "  " in r.text and "\n" in r.text:
                        r.font.name = "Liberation Mono"

titulo("Parte 2 — Slide a slide", 1)
for k, s in enumerate(R.SLIDES, 1):
    titulo(f"Slide {k} — {s['titulo']}  ({s['tempo']})", 2)
    rotulado("Mostrar:", s["mostrar"])
    p = par("Fala sugerida", negrito=True, cor=AZUL, antes=4, depois=2)
    p.paragraph_format.keep_with_next = True
    for f in s["fala"]:
        q = par(f"“{f}”" if len(s["fala"]) == 1 else f)
        q.paragraph_format.left_indent = Cm(0.5)
        q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if s["termos"]:
        p = par("Termos deste slide", negrito=True, cor=AZUL, antes=6, depois=2)
        p.paragraph_format.keep_with_next = True
        tabela([["Termo", "O que significa"]] + [[t, d] for t, d in s["termos"]], [4.2, 12.4],
               tam=9.5, negrito_col0=True)
    if s["perguntas"]:
        p = par("Se perguntarem", negrito=True, cor=AZUL, antes=4, depois=2)
        p.paragraph_format.keep_with_next = True
        for perg, resp in s["perguntas"]:
            q = par()
            q.paragraph_format.left_indent = Cm(0.5)
            r = q.add_run(perg + " ")
            r.bold = True
            q.add_run(resp)

titulo("Parte 3 — Glossário", 1)
vistos = {}
for s in R.SLIDES:
    for t, d in s["termos"]:
        vistos.setdefault(t, d)
ordem = sorted(vistos, key=lambda t: t.lower().lstrip("(*⌊≫").replace("é", "e").replace("á", "a"))
tabela([["Termo", "Significado"]] + [[t, vistos[t]] for t in ordem], [4.2, 12.4], tam=9, negrito_col0=True)

saida = DOC / "roteiro_apresentacao.docx"
doc.save(saida)
print("gerado:", saida, "|", len(vistos), "termos no glossario")
