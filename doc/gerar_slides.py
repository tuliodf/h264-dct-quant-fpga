#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

DOC = Path(__file__).resolve().parent
sys.path.insert(0, str(DOC))
import roteiro

FIG = DOC / "figuras"
HW = list(csv.DictReader(open(DOC.parent / "resultados" / "cameraman" / "resultados.csv")))

AZUL = RGBColor(0x1F, 0x4E, 0x79)
LARANJA = RGBColor(0xC5, 0x5A, 0x11)
VERDE = RGBColor(0x2E, 0x7D, 0x32)
CINZA = RGBColor(0x59, 0x59, 0x59)
CLARO = RGBColor(0xEE, 0xF3, 0xF9)
BRANCO = RGBColor(0xFF, 0xFF, 0xFF)
FONTE = "Liberation Sans"
TITULO_CURTO = "DCT inteira 4×4 e quantização do H.264 em FPGA"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = prs.slide_width, prs.slide_height
VAZIO = prs.slide_layouts[6]
n_slide = [0]

def texto(slide, x, y, w, h, linhas, tam=20, cor=None, negrito=False, alinh=PP_ALIGN.LEFT,
          ancora=MSO_ANCHOR.TOP, espaco=6):
    caixa = slide.shapes.add_textbox(x, y, w, h)
    tf = caixa.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancora
    tf.margin_left = tf.margin_right = Inches(0.05)
    if isinstance(linhas, str):
        linhas = [linhas]
    for k, ln in enumerate(linhas):
        par = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        par.alignment = alinh
        par.space_after = Pt(espaco)
        partes = ln if isinstance(ln, list) else [(ln, {})]
        for t, est in partes:
            r = par.add_run()
            r.text = t
            r.font.name = FONTE
            r.font.size = Pt(est.get("tam", tam))
            r.font.bold = est.get("negrito", negrito)
            r.font.italic = est.get("italico", False)
            r.font.color.rgb = est.get("cor", cor or RGBColor(0x26, 0x26, 0x26))
    return caixa

def topicos(slide, x, y, w, h, itens, tam=20):
    caixa = slide.shapes.add_textbox(x, y, w, h)
    tf = caixa.text_frame
    tf.word_wrap = True
    for k, it in enumerate(itens):
        t, nivel = (it, 0) if isinstance(it, str) else it
        par = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        par.space_after = Pt(8 if nivel == 0 else 4)
        marca = "■  " if nivel == 0 else "–  "
        r0 = par.add_run()
        r0.text = ("      " * nivel) + marca
        r0.font.size = Pt(tam - 6 if nivel == 0 else tam - 4)
        r0.font.color.rgb = LARANJA if nivel == 0 else CINZA
        r0.font.name = FONTE
        for j, pedaco in enumerate(t.split("**")):
            if not pedaco:
                continue
            r = par.add_run()
            r.text = pedaco
            r.font.name = FONTE
            r.font.size = Pt(tam if nivel == 0 else tam - 3)
            r.font.bold = j % 2 == 1
            r.font.color.rgb = AZUL if j % 2 == 1 else RGBColor(0x26, 0x26, 0x26)
    return caixa

def retangulo(slide, x, y, w, h, cor, linha=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = cor
    if linha is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = linha
    s.shadow.inherit = False
    return s

def novo(titulo, secao=""):
    n_slide[0] += 1
    s = prs.slides.add_slide(VAZIO)
    retangulo(s, 0, 0, W, Inches(0.12), AZUL)
    texto(s, Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.85), titulo, tam=32, cor=AZUL, negrito=True)
    retangulo(s, Inches(0.6), Inches(1.15), Inches(1.2), Inches(0.06), LARANJA)
    retangulo(s, 0, H - Inches(0.42), W, Inches(0.42), CLARO)
    texto(s, Inches(0.6), H - Inches(0.4), Inches(9), Inches(0.36), f"{TITULO_CURTO}  ·  Túlio Dias Ferreira",
          tam=11, cor=CINZA, ancora=MSO_ANCHOR.MIDDLE)
    if secao:
        texto(s, W - Inches(5.0), H - Inches(0.4), Inches(3.9), Inches(0.36), secao, tam=11, cor=CINZA,
              alinh=PP_ALIGN.RIGHT, ancora=MSO_ANCHOR.MIDDLE)
    texto(s, W - Inches(1.1), H - Inches(0.4), Inches(0.5), Inches(0.36), str(n_slide[0]), tam=11,
          cor=AZUL, negrito=True, alinh=PP_ALIGN.RIGHT, ancora=MSO_ANCHOR.MIDDLE)
    return s

def imagem(slide, arquivo, x, y, w=None, h=None):
    return slide.shapes.add_picture(str(FIG / arquivo), x, y, width=w, height=h)

def numero_grande(slide, x, y, valor, rotulo, cor=AZUL, w=Inches(2.9)):
    retangulo(slide, x, y, w, Inches(1.45), CLARO)
    retangulo(slide, x, y, Inches(0.08), Inches(1.45), cor)
    texto(slide, x + Inches(0.2), y + Inches(0.08), w - Inches(0.3), Inches(0.75), valor, tam=30, cor=cor,
          negrito=True)
    texto(slide, x + Inches(0.2), y + Inches(0.82), w - Inches(0.3), Inches(0.6), rotulo, tam=13, cor=CINZA)

def tabela(slide, x, y, w, linhas, larguras, tam=14, h_linha=Inches(0.42), destaque_ultima=False):
    tab = slide.shapes.add_table(len(linhas), len(linhas[0]), x, y, w, h_linha * len(linhas)).table
    total = sum(larguras)
    for j, lg in enumerate(larguras):
        tab.columns[j].width = Emu(int(w * lg / total))
    for i, ln in enumerate(linhas):
        tab.rows[i].height = h_linha
        for j, v in enumerate(ln):
            cel = tab.cell(i, j)
            cel.fill.solid()
            if i == 0:
                cel.fill.fore_color.rgb = AZUL
            elif destaque_ultima and i == len(linhas) - 1:
                cel.fill.fore_color.rgb = RGBColor(0xFD, 0xE9, 0xD9)
            else:
                cel.fill.fore_color.rgb = BRANCO if i % 2 else CLARO
            cel.vertical_anchor = MSO_ANCHOR.MIDDLE
            cel.margin_top = cel.margin_bottom = Inches(0.03)
            tf = cel.text_frame
            tf.paragraphs[0].alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = tf.paragraphs[0].add_run()
            r.text = str(v)
            r.font.name = FONTE
            r.font.size = Pt(tam)
            r.font.bold = i == 0 or (destaque_ultima and i == len(linhas) - 1)
            r.font.color.rgb = BRANCO if i == 0 else RGBColor(0x26, 0x26, 0x26)
    return tab

n_slide[0] += 1
s = prs.slides.add_slide(VAZIO)
retangulo(s, 0, 0, W, H, AZUL)
retangulo(s, Inches(0.8), Inches(2.95), Inches(1.6), Inches(0.08), LARANJA)
texto(s, Inches(0.8), Inches(1.2), Inches(11.7), Inches(1.7),
      "Implementação em FPGA da DCT Inteira 4×4 e da Quantização do H.264",
      tam=40, cor=BRANCO, negrito=True)
texto(s, Inches(0.8), Inches(3.25), Inches(11.7), Inches(0.9),
      "com verificação funcional baseada em cocotb, GHDL e GTKWave", tam=24, cor=RGBColor(0xDC, 0xE6, 0xF2))
texto(s, Inches(0.8), Inches(5.0), Inches(11.7), Inches(1.6),
      [[("Túlio Dias Ferreira", {"negrito": True, "tam": 22})],
       "INE410141 – Selected Topics in Computer Science: Video Coding",
       "Universidade Federal de Santa Catarina (UFSC) · Florianópolis"],
      tam=16, cor=BRANCO, espaco=4)

s = novo("Motivação e objetivo", "Introdução")
topicos(s, Inches(0.6), Inches(1.55), Inches(7.4), Inches(5.2), [
    "Codificar vídeo repete as mesmas operações **milhões de vezes por segundo**",
    ("1080p a 30 quadros/s em 4:2:0 = 5,8 milhões de blocos 4×4 por segundo", 1),
    "No H.264, cada bloco de resíduo passa por **transformada → quantização → entropia**",
    ("o codificador também reconstrói: desquantização + transformada inversa", 1),
    "FPGA: **paralelismo e pipeline** para alta vazão com baixa latência",
    "**Objetivo:** implementar em VHDL a transformada inteira 4×4 e a quantização, validar "
    "contra uma referência em software e avaliar correção, efeito do QP e desempenho",
], tam=20)
numero_grande(s, Inches(8.6), Inches(1.7), "194.400", "blocos 4×4 em um quadro Full HD 4:2:0")
numero_grande(s, Inches(8.6), Inches(3.4), "52", "valores de QP (0 a 51), todos verificados", cor=LARANJA)
numero_grande(s, Inches(8.6), Inches(5.1), "0", "divergências entre hardware e referência", cor=VERDE)

s = novo("Transformada inteira e quantização do H.264", "Fundamentação")
imagem(s, "eq/eq1.png", Inches(0.8), Inches(1.65), h=Inches(1.25))
topicos(s, Inches(0.6), Inches(3.15), Inches(6.2), Inches(3.6), [
    "Só **±1 e ±2**: somas, subtrações e deslocamentos",
    "Separável: 1D nas **linhas** e depois nas **colunas**",
    ("butterfly de 2 estágios: 8 somadores", 1),
    "A escala que falta para a DCT real vai para a **quantização**",
], tam=19)
retangulo(s, Inches(7.1), Inches(1.6), Inches(5.65), Inches(5.15), CLARO)
texto(s, Inches(7.35), Inches(1.75), Inches(5.2), Inches(0.5), "Quantização (intra)", tam=18, cor=AZUL, negrito=True)
imagem(s, "eq/eq2.png", Inches(7.35), Inches(2.35), h=Inches(0.42))
texto(s, Inches(7.35), Inches(2.9), Inches(5.2), Inches(0.9),
      "qbits = 15 + ⌊QP/6⌋,  f = 2^qbits / 3;  MF por classe de posição (A, B, C) e QP mod 6",
      tam=14, cor=CINZA)
texto(s, Inches(7.35), Inches(3.95), Inches(5.2), Inches(0.5), "Desquantização", tam=18, cor=AZUL, negrito=True)
imagem(s, "eq/eq3.png", Inches(7.35), Inches(4.55), h=Inches(0.38))
texto(s, Inches(7.35), Inches(5.15), Inches(5.2), Inches(1.4),
      ["MF·V ≈ constante por classe → ganho 1 na ida e volta",
       "Inversa: ±1 e ±½, linhas primeiro, (x + 32) ≫ 6"], tam=14, cor=CINZA, espaco=4)

s = novo("Arquitetura do codec4x4", "Arquitetura")
imagem(s, "arquitetura.png", Inches(0.55), Inches(1.5), w=Inches(12.2))
topicos(s, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.4), [
    "Módulos de **entrada, transformação, quantização, saída e controle**, como na proposta",
    "Uma coluna de pixels entra por ciclo; uma coluna reconstruída sai por ciclo; **handshake in_valid/in_ready**",
    "**1 bloco a cada 4 ciclos** e **12 ciclos de latência**; Z exposto para medir a compressão",
], tam=19)

s = novo("Ideia-chave: entrar com as colunas", "Arquitetura")
topicos(s, Inches(0.6), Inches(1.55), Inches(6.6), Inches(5.3), [
    "A transformada inversa exige **linhas primeiro** (o ≫1 arredonda)",
    "Uma transformada 2D com transposição entrega **colunas** do resultado",
    "Mas a transformada direta é **linear**: Cf · Xᵀ · Cfᵀ = Yᵀ",
    "Entrando com as **colunas de X**, ela entrega as **linhas de Y**",
    "Quantização e desquantização trabalham linha a linha, e as linhas de W seguem **direto** para a inversa",
    "**Resultado:** sem uma terceira memória de transposição",
], tam=19)
retangulo(s, Inches(7.6), Inches(1.6), Inches(5.15), Inches(5.15), CLARO)
fluxo = [("coluna c de X", CINZA), ("dct4x4", AZUL), ("linha i de Y", CINZA), ("quant4 → dequant4", AZUL),
         ("linha i de W", CINZA), ("idct4x4 (linhas primeiro)", AZUL), ("coluna j de X'", CINZA)]
for k, (t, cor) in enumerate(fluxo):
    y = Inches(1.8 + 0.7 * k)
    if cor == AZUL:
        c = retangulo(s, Inches(8.3), y, Inches(3.75), Inches(0.5), RGBColor(0xDC, 0xE6, 0xF2), linha=AZUL)
        texto(s, Inches(8.3), y, Inches(3.75), Inches(0.5), t, tam=16, cor=AZUL, negrito=True,
              alinh=PP_ALIGN.CENTER, ancora=MSO_ANCHOR.MIDDLE)
    else:
        texto(s, Inches(8.3), y, Inches(3.75), Inches(0.5), t + "  ↓", tam=15, cor=cor,
              alinh=PP_ALIGN.CENTER, ancora=MSO_ANCHOR.MIDDLE)

s = novo("Larguras de bits provadas pelo modelo de referência", "Arquitetura")
tabela(s, Inches(0.6), Inches(1.65), Inches(7.2), [
    ["Sinal", "Pico |valor|", "Bits necessários", "Bits no RTL"],
    ["Entrada (pixel − 128)", "128", "8", "9"],
    ["Y (transformada)", "4.590", "14", "15"],
    ["Z (quantizado)", "816", "11", "12"],
    ["W (desquantizado)", "12.800", "15", "16"],
    ["Resíduo reconstruído", "255", "9", "14"]], [2.6, 1.5, 1.6, 1.3], tam=16, h_linha=Inches(0.55))
topicos(s, Inches(8.2), Inches(1.6), Inches(4.6), Inches(5.2), [
    "Golden model percorre os **52 QPs**",
    "Usa o **pior caso construído** de cada coeficiente, não só aleatórios",
    ("pixels em +127 ou −128 conforme o sinal de Cf", 1),
    "A simulação **confere** em tempo real:",
    ("W cabe em 16 bits", 1),
    ("a IDCT nunca recusa uma linha", 1),
], tam=18)

s = novo("Verificação funcional com cocotb", "Verificação")
imagem(s, "verificacao.png", Inches(0.6), Inches(1.55), h=Inches(4.0))
topicos(s, Inches(7.3), Inches(1.55), Inches(5.5), Inches(5.3), [
    "Testbench em **Python (cocotb)** dirige o **GHDL** pela interface VPI",
    "Chama o **golden model direto**: sem arquivos de estímulos no meio",
    "Driver respeita o handshake; monitores remontam os blocos",
    "Comparação **bit a bit**: posição, esperado e obtido",
    "Ondas em **VCD** para o **GTKWave**",
], tam=18)

s = novo("Testes e cobertura", "Verificação")
tabela(s, Inches(0.6), Inches(1.6), Inches(8.3), [
    ["Teste", "Estímulos", "Blocos"],
    ["quant4, 52 QPs", "16 piores casos + 50 aleatórios por QP", "3.432"],
    ["dequant4, 52 QPs", "idem, já quantizados", "3.432"],
    ["Casos de canto", "lisos, xadrez, listras, impulsos × 52 QPs", "2.080"],
    ["Aleatórios", "100 blocos por QP × 52 QPs", "5.200"],
    ["Pausas", "~30% dos ciclos sem in_valid", "2.000"],
    ["Desempenho", "latência = 12 e 4 ciclos/bloco", "1.000"],
    ["Imagem completa", "512×512 em 7 QPs", "114.688"]], [1.9, 4.6, 1.3], tam=15, h_linha=Inches(0.52))
numero_grande(s, Inches(9.4), Inches(1.65), "> 130 mil", "blocos comparados bit a bit, 0 divergências", cor=VERDE,
              w=Inches(3.35))
retangulo(s, Inches(9.4), Inches(3.45), Inches(3.35), Inches(3.3), RGBColor(0xFD, 0xE9, 0xD9))
texto(s, Inches(9.6), Inches(3.55), Inches(3.0), Inches(3.1),
      [[("Os testes pegam erros?", {"negrito": True, "cor": LARANJA, "tam": 17})],
       "Falha injetada: tabela MF da classe B trocada pela da C",
       [("→ unidades e os 4 testes do codec4x4 falham", {"negrito": True})],
       "com a posição e o valor errados no relatório"], tam=15, espaco=6)

s = novo("Formas de onda (GHDL → VCD)", "Verificação")
imagem(s, "ondas.png", Inches(1.65), Inches(1.4), w=Inches(10.0))
texto(s, Inches(0.6), Inches(6.4), Inches(12.1), Inches(0.55),
      "Colunas entram em sequência; Y, Z e W avançam um estágio por ciclo; a 1ª coluna reconstruída sai após 12 ciclos.",
      tam=15, cor=CINZA)

s = novo("Efeito do QP na imagem cameraman (512×512)", "Resultados")
imagem(s, "efeito_qp.png", Inches(0.5), Inches(1.5), w=Inches(7.1))
linhas = [["QP", "PSNR (dB)", "bits/pixel", "nulos"]]
for r in HW:
    linhas.append([r["qp"], f"{float(r['psnr_db']):.2f}".replace(".", ","),
                   f"{float(r['bits_por_pixel']):.3f}".replace(".", ","),
                   f"{100 * float(r['coef_zero']):.0f}%"])
tabela(s, Inches(7.95), Inches(1.6), Inches(4.8), linhas, [0.8, 1.4, 1.4, 1.1], tam=15, h_linha=Inches(0.5))
texto(s, Inches(7.95), Inches(5.75), Inches(4.8), Inches(1.1),
      "Saída do hardware, idêntica ao golden model em todos os QPs avaliados. QP 22–34: 4 a 11× menos que 8 bits/pixel.",
      tam=14, cor=CINZA)

s = novo("Imagens reconstruídas pelo hardware", "Resultados")
psnr = {int(r["qp"]): float(r["psnr_db"]) for r in HW}
br = lambda v: f"{v:.1f}".replace(".", ",")
paineis = [("slide_original.png", "Original"), ("slide_qp22.png", f"QP 22 · {br(psnr[22])} dB"),
           ("slide_qp34.png", f"QP 34 · {br(psnr[34])} dB"), ("slide_qp51.png", f"QP 51 · {br(psnr[51])} dB")]
for k, (arq, rot) in enumerate(paineis):
    x = Inches(0.55 + 3.12 * k)
    imagem(s, arq, x, Inches(1.6), w=Inches(2.95))
    texto(s, x, Inches(4.65), Inches(2.95), Inches(0.5), rot, tam=17, cor=AZUL, negrito=True, alinh=PP_ALIGN.CENTER)
topicos(s, Inches(0.6), Inches(5.3), Inches(12.1), Inches(1.6), [
    "Até QP 34 as perdas ficam nas bordas e texturas finas",
    "Em QP 51 aparecem os blocos 4×4 (**blocking**), que o H.264 atenua com o filtro de deblocking",
], tam=17)

s = novo("Desempenho e recursos (Cyclone IV E, Quartus 20.1)", "Resultados")
tabela(s, Inches(0.6), Inches(1.6), Inches(7.6), [
    ["Módulo", "Elem. lógicos", "Registr.", "Mult. 9 bits", "Fmax (MHz)"],
    ["dct4x4", "612", "455", "0", "133,1"],
    ["quant4", "758", "51", "8", "—"],
    ["dequant4", "295", "67", "8", "—"],
    ["idct4x4", "963", "643", "0", "101,3"],
    ["codec4x4", "2.639", "1.249", "16", "56,7"]], [1.6, 1.6, 1.3, 1.4, 1.4], tam=15,
    h_linha=Inches(0.52), destaque_ultima=True)
texto(s, Inches(0.6), Inches(4.95), Inches(7.6), Inches(1.9),
      [[("Caminho crítico: ", {"negrito": True, "cor": LARANJA}),
        ("saída da DCT → |Y|·MF + f → deslocamento variável → registrador do quant4, tudo em um ciclo", {})]],
      tam=15)
numero_grande(s, Inches(8.7), Inches(1.6), "56,7 MHz", "Fmax do topo (modelo lento, 85 °C)")
numero_grande(s, Inches(8.7), Inches(3.2), "14,2 M/s", "blocos 4×4 por segundo no Fmax", cor=LARANJA)
numero_grande(s, Inches(8.7), Inches(4.8), "2,4×", "folga sobre 1080p a 30 quadros/s (4:2:0)", cor=VERDE)

s = novo("Conclusões e trabalhos futuros", "Conclusões")
texto(s, Inches(0.6), Inches(1.5), Inches(6.0), Inches(0.5), "Conclusões", tam=22, cor=AZUL, negrito=True)
topicos(s, Inches(0.6), Inches(2.1), Inches(6.0), Inches(4.8), [
    "Cadeia completa em VHDL: **1 bloco / 4 ciclos**, latência de **12 ciclos**",
    "Entrada por colunas eliminou uma memória de transposição",
    "Verificação com cocotb chamando o golden: **>130 mil blocos, 0 divergências**",
    "Efeito do QP medido em imagem real: **66 → 21 dB** e **5,2 → 0,13 bit/pixel**",
], tam=18)
texto(s, Inches(7.0), Inches(1.5), Inches(5.8), Inches(0.5), "Trabalhos futuros", tam=22, cor=LARANJA, negrito=True)
topicos(s, Inches(7.0), Inches(2.1), Inches(5.8), Inches(4.8), [
    "**Pipeline no quant4** (multiplicação | deslocamento) para subir a Fmax",
    "Hadamard dos DCs e transformada 8×8 (perfil High)",
    "Codificação de entropia (CAVLC) para medir a taxa real",
    "Validação na placa DE2-115",
    "Estimativa de energia a partir da atividade de chaveamento",
], tam=18)

n_slide[0] += 1
s = prs.slides.add_slide(VAZIO)
retangulo(s, 0, 0, W, H, AZUL)
texto(s, Inches(0.8), Inches(2.2), Inches(11.7), Inches(1.2), "Obrigado!", tam=48, cor=BRANCO, negrito=True)
retangulo(s, Inches(0.8), Inches(3.35), Inches(1.6), Inches(0.08), LARANJA)
texto(s, Inches(0.8), Inches(3.7), Inches(11.7), Inches(2.6),
      ["Perguntas?", "",
       [("Para reproduzir:  ", {"negrito": True}), ("make venv · make teste · make imagem · make ondas", {})],
       "Ferramentas: GHDL, GTKWave, cocotb, Python"],
      tam=20, cor=RGBColor(0xDC, 0xE6, 0xF2), espaco=6)

assert len(prs.slides) == len(roteiro.SLIDES), "roteiro e slides com numeros diferentes"
for i, sl in enumerate(prs.slides):
    sl.notes_slide.notes_text_frame.text = roteiro.nota(i)

saida = DOC / "apresentacao.pptx"
prs.save(saida)
print("gerado:", saida, "|", n_slide[0], "slides")
