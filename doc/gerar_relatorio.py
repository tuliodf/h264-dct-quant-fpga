#!/usr/bin/env python3
import csv
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

DOC = Path(__file__).resolve().parent
FIG = DOC / "figuras"
EQ = FIG / "eq"
EQ.mkdir(parents=True, exist_ok=True)
FONTE = "Times New Roman"
COL_W = 3.5

doc = Document()
num = {"fig": 0, "tab": 0, "eq": 0, "sec": 0, "sub": 0}
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]

def colunas(secao, n, espaco_in=0.25):
    cols = secao._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        secao._sectPr.append(cols)
    cols.set(qn("w:num"), str(n))
    cols.set(qn("w:space"), str(int(espaco_in * 1440)))

def pagina(secao):
    secao.page_width, secao.page_height = Inches(8.5), Inches(11)
    secao.top_margin, secao.bottom_margin = Inches(0.75), Inches(1.0)
    secao.left_margin = secao.right_margin = Inches(0.625)

pagina(doc.sections[0])
estilo = doc.styles["Normal"]
estilo.font.name = FONTE
estilo.font.size = Pt(10)
estilo.element.rPr.rFonts.set(qn("w:eastAsia"), FONTE)
estilo.paragraph_format.space_before = Pt(0)
estilo.paragraph_format.space_after = Pt(0)
estilo.paragraph_format.line_spacing = 1.0

def runs(par, texto, tamanho=None, negrito=False, italico=False):
    for parte in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\^\{[^}]+\}|_\{[^}]+\})", texto):
        if not parte:
            continue
        b, i, mono = negrito, italico, False
        if parte[:2] in ("^{", "_{"):
            r = par.add_run(parte[2:-1])
            r.bold, r.italic = b, True
            r.font.superscript = parte[0] == "^"
            r.font.subscript = parte[0] == "_"
            if tamanho:
                r.font.size = Pt(tamanho)
            continue
        if parte.startswith("**"):
            parte, b = parte[2:-2], True
        elif parte.startswith("*"):
            parte, i = parte[1:-1], True
        elif parte.startswith("`"):
            parte, mono = parte[1:-1], True
        r = par.add_run(parte)
        r.bold, r.italic = b, i
        if mono:
            r.font.name = "Liberation Mono"
            r.font.size = Pt((tamanho or 10) - 1.5)
        elif tamanho:
            r.font.size = Pt(tamanho)
    return par

def P(texto, recuo=True, alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY, tamanho=None, depois=0):
    par = doc.add_paragraph()
    par.alignment = alinhamento
    if recuo:
        par.paragraph_format.first_line_indent = Inches(0.17)
    par.paragraph_format.space_after = Pt(depois)
    return runs(par, texto, tamanho)

def lista(itens, numerada=False):
    for k, t in enumerate(itens, 1):
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        par.paragraph_format.left_indent = Inches(0.25)
        par.paragraph_format.first_line_indent = Inches(-0.17)
        runs(par, (f"{k}) " if numerada else "•  ") + t)

def secao(titulo):
    num["sec"] += 1
    num["sub"] = 0
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_before = Pt(8)
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.keep_with_next = True
    r = par.add_run(f"{ROMANOS[num['sec'] - 1]}. {titulo}")
    r.font.small_caps = True

def subsecao(titulo):
    num["sub"] += 1
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(4)
    par.paragraph_format.space_after = Pt(2)
    par.paragraph_format.keep_with_next = True
    r = par.add_run(f"{chr(64 + num['sub'])}. {titulo}")
    r.italic = True

def figura(arquivo, legenda, largura=COL_W):
    num["fig"] += 1
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.keep_with_next = True
    par.add_run().add_picture(str(FIG / arquivo), width=Inches(largura))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if largura <= COL_W else WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(3)
    cap.paragraph_format.space_after = Pt(8)
    runs(cap, f"Fig. {num['fig']}.  " + legenda, tamanho=8)
    return num["fig"]

def tabela(titulo, cabecalho, linhas, larguras=None, tamanho=8):
    num["tab"] += 1
    t1 = doc.add_paragraph()
    t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t1.paragraph_format.space_before = Pt(6)
    t1.paragraph_format.keep_with_next = True
    t1.add_run(f"TABELA {ROMANOS[num['tab'] - 1]}").font.size = Pt(8)
    t2 = doc.add_paragraph()
    t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t2.paragraph_format.space_after = Pt(3)
    t2.paragraph_format.keep_with_next = True
    r = t2.add_run(titulo.upper())
    r.font.size = Pt(8)
    r.font.small_caps = True
    tab = doc.add_table(rows=1 + len(linhas), cols=len(cabecalho))
    tab.style = "Table Grid"
    tab.alignment = WD_TABLE_ALIGNMENT.CENTER
    tab.autofit = False
    if larguras:
        tblPr = tab._tbl.tblPr
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblPr.append(lay)
        tblW = tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = OxmlElement("w:tblW")
            tblPr.append(tblW)
        tblW.set(qn("w:w"), str(int(sum(larguras) * 1440)))
        tblW.set(qn("w:type"), "dxa")
        for gc, lg in zip(tab._tbl.tblGrid.findall(qn("w:gridCol")), larguras):
            gc.set(qn("w:w"), str(int(lg * 1440)))
    for i, linha in enumerate([cabecalho] + linhas):
        for j, texto in enumerate(linha):
            cel = tab.cell(i, j)
            cel.text = ""
            par = cel.paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER if j else WD_ALIGN_PARAGRAPH.LEFT
            runs(par, str(texto), tamanho=tamanho, negrito=(i == 0))
            if larguras:
                cel.width = Inches(larguras[j])
    fim = doc.add_paragraph()
    fim.paragraph_format.space_after = Pt(6)
    return num["tab"]

def desenha_cf(arq):
    fig, ax = plt.subplots(figsize=(3.2, 0.78))
    ax.set_xlim(0, 32)
    ax.set_ylim(-0.6, 4.6)
    ax.axis("off")
    kw = dict(fontsize=11, math_fontfamily="stix", va="center")
    ax.text(0, 2, r"$C_f=$", ha="left", **kw)
    linhas = [[1, 1, 1, 1], [2, 1, -1, -2], [1, -1, -1, 1], [1, -2, 2, -1]]
    for i, ln in enumerate(linhas):
        for j, v in enumerate(ln):
            ax.text(8.0 + 2.9 * j, 3.6 - 1.2 * i, f"${v}$", ha="right", **kw)
    for x, d in ((5.0, 1), (17.4, -1)):
        ax.plot([x + 0.5 * d, x, x, x + 0.5 * d], [4.35, 4.35, -0.35, -0.35], color="black", lw=0.9)
    ax.text(18.4, 2, r"$,\quad Y=C_f\,X\,C_f^{T}$", ha="left", **kw)
    fig.savefig(arq, dpi=500, bbox_inches="tight", pad_inches=0.02, transparent=True)
    plt.close(fig)

def equacao(latex, altura=0.2):
    num["eq"] += 1
    arq = EQ / f"eq{num['eq']}.png"
    if latex == "MATRIZ_CF":
        desenha_cf(arq)
    else:
        fig = plt.figure(figsize=(0.01, 0.01))
        fig.text(0, 0, f"${latex}$", fontsize=11, math_fontfamily="stix")
        fig.savefig(arq, dpi=500, bbox_inches="tight", pad_inches=0.02, transparent=True)
        plt.close(fig)
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(3)
    par.paragraph_format.space_after = Pt(3)
    tabs = par.paragraph_format.tab_stops
    tabs.add_tab_stop(Inches(COL_W / 2), WD_TAB_ALIGNMENT.CENTER)
    tabs.add_tab_stop(Inches(COL_W), WD_TAB_ALIGNMENT.RIGHT)
    par.add_run("\t")
    par.add_run().add_picture(str(arq), height=Inches(altura))
    par.add_run(f"\t({num['eq']})")
    return num["eq"]

def nova_secao(n_colunas):
    s = doc.add_section(WD_SECTION.CONTINUOUS)
    pagina(s)
    colunas(s, n_colunas)

HW = list(csv.DictReader(open(DOC.parent / "resultados" / "cameraman" / "resultados.csv")))

colunas(doc.sections[0], 1)
par = doc.add_paragraph()
par.alignment = WD_ALIGN_PARAGRAPH.CENTER
par.paragraph_format.space_after = Pt(10)
r = par.add_run("Implementação em FPGA da DCT Inteira 4×4 e da Quantização do H.264 "
                "com Verificação Funcional Baseada em cocotb")
r.font.size = Pt(22)
for texto, tam, ital, depois in (
        ("Túlio Dias Ferreira", 11, False, 4),
        ("INE410141 – Selected Topics in Computer Science: Video Coding", 10, True, 0),
        ("Departamento de Informática e Estatística – Universidade Federal de Santa Catarina (UFSC)", 10, True, 0),
        ("Florianópolis, Brasil", 10, False, 0),
        ("tuliodiasferreira96@gmail.com", 9, False, 12)):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(depois)
    r = par.add_run(texto)
    r.font.size = Pt(tam)
    r.italic = ital

nova_secao(2)

par = doc.add_paragraph()
par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
r = par.add_run("Resumo")
r.bold, r.italic, r.font.size = True, True, Pt(9)
runs(par, "—Este trabalho apresenta a implementação em hardware, em VHDL, de duas etapas da "
          "codificação de vídeo H.264/AVC: a Transformada Inteira 4×4 e a quantização dos "
          "coeficientes, acompanhadas da desquantização e da transformada inversa para "
          "reconstruir a imagem. A arquitetura recebe uma coluna de pixels por ciclo, entrega "
          "um bloco a cada 4 ciclos com latência de 12 ciclos e evita uma memória de "
          "transposição extra explorando a linearidade da transformada direta. As larguras de "
          "bits foram provadas por um modelo de referência bit-exato em Python, e a verificação "
          "funcional foi feita com cocotb e GHDL, comparando bit a bit mais de 130 mil blocos, "
          "inclusive uma imagem completa de 512×512 pixels em sete valores de QP. Sintetizado "
          "para uma Cyclone IV E, o circuito ocupa 2.639 elementos lógicos e opera a até "
          "56,7 MHz, o suficiente para vídeo 1080p a 30 quadros/s.", tamanho=9, negrito=True)
par = doc.add_paragraph()
par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
par.paragraph_format.space_before = Pt(4)
r = par.add_run("Index Terms")
r.bold, r.italic, r.font.size = True, True, Pt(9)
runs(par, "—H.264/AVC, Transformada Inteira, Quantização, FPGA, VHDL, Verificação Funcional, "
          "cocotb.", tamanho=9, negrito=True)

secao("Introdução")
P("A compressão de vídeo é uma das tarefas computacionais mais intensas em sistemas embarcados "
  "e de transmissão. No padrão H.264/AVC [1], [2], cada bloco de resíduo da predição passa "
  "por uma transformada, por uma quantização e por uma codificação de entropia; o "
  "decodificador, e o próprio codificador para manter a predição consistente, aplicam a "
  "desquantização e a transformada inversa. Essas operações se repetem milhões de vezes por "
  "segundo: um quadro Full HD em amostragem 4:2:0 contém 194.400 blocos 4×4.")
P("Implementações em FPGA são atraentes para essa carga por explorarem paralelismo e "
  "*pipeline*, com alta vazão e baixa latência. O H.264 favorece o hardware ao substituir a "
  "DCT real por uma transformada inteira que usa apenas somas, subtrações e deslocamentos [3], "
  "e ao embutir na quantização os fatores de escala que essa aproximação deixa de fora.")
P("A correção de um hardware desse tipo, porém, só é confiável quando comparada bit a bit a "
  "uma referência independente e com dados realistas. Seguindo a linha de trabalhos que "
  "integram o *software* de referência à simulação [4], este trabalho usa um *testbench* "
  "escrito em Python (cocotb [5]) que chama diretamente o modelo de referência, sem arquivos "
  "de estímulos intermediários.")
P("As principais contribuições deste trabalho são:")
lista(["uma arquitetura em VHDL da cadeia transformada → quantização → desquantização → "
       "transformada inversa, com vazão de um bloco a cada 4 ciclos;",
       "uma organização da entrada por colunas que dispensa uma memória de transposição entre "
       "a quantização e a transformada inversa;",
       "um modelo de referência bit-exato que prova as larguras de bits em todos os QPs;",
       "um ambiente de verificação com cocotb, GHDL e GTKWave, e a avaliação do efeito do QP "
       "sobre a qualidade e a quantidade de informação em uma imagem real."], numerada=True)
P("O restante do texto está organizado da seguinte forma. A Seção II resume a transformada e "
  "a quantização do H.264. A Seção III descreve a arquitetura proposta, e a Seção IV, a "
  "metodologia de verificação. A Seção V apresenta os resultados, e a Seção VI conclui o "
  "trabalho.")

secao("Transformada e Quantização no H.264")
subsecao("Transformada inteira 4×4")
P("A transformada direta do H.264 aproxima a DCT 4×4 pela matriz inteira *C*_{f}, cujas linhas "
  "são ortogonais e só contêm os valores ±1 e ±2 [3]:")
equacao("MATRIZ_CF", altura=0.62)
P("Por ser separável, a transformada 2D é aplicada como uma transformada 1D sobre as quatro "
  "linhas de *X* seguida de outra sobre as quatro colunas do resultado. Cada transformada 1D é "
  "calculada por um *butterfly* de dois estágios, com oito somadores e dois deslocamentos de "
  "um bit. Como as normas das linhas de *C*_{f} são diferentes (4 e 10), a escala que separa *Y* "
  "da DCT verdadeira é absorvida pela quantização.")
subsecao("Quantização e desquantização")
P("A quantização intra de cada coeficiente evita divisões, multiplicando o módulo por um "
  "fator inteiro *MF* e deslocando o resultado [1]:")
equacao(r"Z=\mathrm{sinal}(Y)\cdot\left[\left(|Y|\cdot MF+f\right)\gg q_{bits}\right]", altura=0.2)
P("em que *q*_{bits} = 15 + ⌊QP/6⌋ e *f* = 2^{qbits}/3 controla o arredondamento. *MF* depende da posição (*i*, *j*) do "
  "coeficiente, dividida em três classes (A: *i* e *j* pares; B: ambos ímpares; C: os demais), "
  "e de QP mod 6. A desquantização reconstrói os coeficientes por")
equacao(r"W=Z\cdot V\ll\lfloor QP/6\rfloor", altura=0.17)
P("com *V* tabelado pelas mesmas classes. O produto *MF*·*V* é praticamente constante por "
  "classe, o que dá ganho unitário à cadeia quantização-desquantização. O QP varia de 0 a 51, "
  "e o passo de quantização dobra a cada incremento de 6.")
subsecao("Transformada inversa")
P("A inversa usa uma matriz com ±1 e ±½, implementada com deslocamentos aritméticos de um bit "
  "(arredondamento para −∞), e termina com a divisão por 64 arredondada, (*x* + 32) ≫ 6. Por "
  "causa desses arredondamentos, a ordem das passadas importa: o padrão exige **linhas "
  "primeiro**, e inverter a ordem altera o resultado em cerca de 15% dos blocos aleatórios.")

nova_secao(1)
f_arq = figura("arquitetura.png",
               "Arquitetura do codec4x4: uma coluna de pixels entra por ciclo, as linhas dos "
               "coeficientes atravessam quantização e desquantização, e uma coluna reconstruída "
               "sai por ciclo. Abaixo de cada bloco, sua contribuição para a latência total de "
               "12 ciclos.", largura=7.0)
nova_secao(2)
secao("Arquitetura Proposta")
P(f"A Fig. {f_arq} mostra a arquitetura, organizada nos módulos de entrada, transformação, "
  "quantização, saída e controle previstos na proposta. Todos os módulos trocam dados por "
  "linhas ou colunas de quatro valores, com sinais de validade, e o handshake "
  "`in_valid`/`in_ready` na entrada permite pausar a fonte sem perda de dados.")
subsecao("Entrada por colunas")
P("A transformada inversa precisa receber as **linhas** de *W*, mas uma transformada 2D com "
  "memória de transposição entrega naturalmente **colunas** do resultado. Como a transformada "
  "direta é linear, vale *C*_{f} *X*ᵀ *C*_{f}ᵀ = *Y*ᵀ. Assim, alimentando a transformada direta com as "
  "colunas do bloco (as linhas de *X*ᵀ), ela entrega as colunas de *Y*ᵀ, que são exatamente as "
  "linhas de *Y*. Quantização e desquantização processam essas linhas, e as linhas de *W* "
  "seguem direto para a transformada inversa, sem uma terceira memória de transposição. A "
  "saída devolve colunas do bloco reconstruído, coerente com a entrada.")
subsecao("Transformadas")
P("A transformada direta (`dct4x4`) e a inversa (`idct4x4`) usam dois *butterflies* 1D e uma "
  "memória de transposição com dois bancos (*ping-pong*): enquanto um banco é lido por "
  "colunas, o outro é escrito por linhas, o que sustenta um bloco a cada 4 ciclos. Na inversa, "
  "a linha passa pelo *butterfly* antes de ir para a memória, garantindo a ordem "
  "linhas-primeiro exigida pelo padrão.")
subsecao("Quantização, desquantização e saída")
P("Os módulos `quant4` e `dequant4` processam uma linha por ciclo em quatro vias, cada uma "
  "com um multiplicador. A classe de cada via é obtida da paridade do índice da linha e da "
  "posição fixa da via; QP mod 6 e ⌊QP/6⌋ endereçam tabelas constantes de *MF*, *V* e *f*. A "
  "quantização opera sobre o módulo e repõe o sinal depois, como o padrão. Ambos têm latência "
  "de um ciclo. Na saída, soma-se 128 ao resíduo reconstruído e satura-se o resultado em "
  "0..255; a entrada subtrai 128 de cada pixel, centrando o nível DC em zero.")
subsecao("Larguras de bits")
P("As larguras foram dimensionadas a partir do modelo de referência, que percorre os 52 QPs "
  "sobre o pior caso construído de cada coeficiente (pixels em +127 ou −128 conforme o sinal de "
  "*C*_{f}) e 3.000 blocos aleatórios. A Tabela I resume os picos e as larguras adotadas. Em "
  "simulação, o `dequant4` confere que *W* cabe em 16 bits, e o topo confere que a "
  "transformada inversa nunca recusa uma linha, já que o caminho não tem como reter dados.")
tabela("Larguras de bits provadas pelo modelo de referência",
       ["Sinal", "Pico |valor|", "Bits necessários", "Bits no RTL"],
       [["Entrada (pixel − 128)", "128", "8", "9"],
        ["*Y* (transformada)", "4.590", "14", "15"],
        ["*Z* (quantizado)", "816", "11", "12"],
        ["*W* (desquantizado)", "12.800", "15", "16"],
        ["Resíduo reconstruído", "255", "9", "14"]],
       larguras=[1.3, 0.75, 0.8, 0.65])

secao("Metodologia de Verificação")
f_ver = figura("verificacao.png",
               "Fluxo de verificação: o *testbench* em Python (cocotb) gera os estímulos, "
               "dirige o circuito simulado no GHDL pela interface VPI, monta os resultados e os "
               "compara bit a bit com o modelo de referência.")
P(f"A Fig. {f_ver} resume o fluxo. Ele contém: (1) o **modelo de referência** "
  "(`golden.py`), escrito apenas com inteiros e deslocamentos, exatamente como o hardware; "
  "(2) os **estímulos**, gerados no próprio *testbench* a partir de blocos sintéticos ou de "
  "uma imagem; (3) o **driver e os monitores** cocotb, que respeitam o handshake e remontam os "
  "blocos a partir das linhas e colunas de saída; (4) o **circuito sob verificação**, simulado "
  "pelo GHDL [6]; e (5) a **comparação** bit a bit, que aponta posição, valor esperado e valor "
  "obtido de cada erro.")
P("Diferentemente da abordagem tradicional, em que os estímulos e as respostas esperadas são "
  "gravados em arquivos e depois lidos pelo *testbench* HDL [4], aqui o *testbench* chama o "
  "modelo de referência diretamente. Assim, não há arquivos intermediários, e qualquer "
  "imagem pode ser usada como estímulo. O modelo de referência também foi validado contra o "
  "produto de matrizes e contra o exemplo numérico publicado em [1].")
tabela("Testes de verificação funcional",
       ["Teste", "Estímulos", "Blocos"],
       [["`quant4`, 52 QPs", "16 piores casos + 50 aleatórios por QP", "3.432"],
        ["`dequant4`, 52 QPs", "idem, já quantizados", "3.432"],
        ["Casos de canto", "lisos, xadrez, listras, impulsos, piores casos × 52 QPs", "2.080"],
        ["Aleatórios", "100 blocos por QP × 52 QPs", "5.200"],
        ["Pausas", "~30% de ciclos sem `in_valid`", "2.000"],
        ["Desempenho", "entrada contínua: latência e vazão", "1.000"],
        ["Imagem completa", "512×512 em 7 QPs", "114.688"]],
       larguras=[1.0, 1.9, 0.6], tamanho=7.5)
P("A Tabela II lista os testes. Os monitores exigem que linhas e colunas cheguem na ordem "
  "0, 1, 2, 3 e derrubam o teste se o circuito ficar parado por mais de 1.000 ciclos. O teste "
  "de desempenho confere a latência e o número exato de ciclos, de modo que uma regressão de "
  "desempenho também é detectada. Para verificar que os testes detectam erros, foi injetada "
  "uma falha no RTL (a tabela *MF* da classe B trocada pela da classe C): os testes de "
  "unidade e os quatro testes do `codec4x4` falharam, com o relatório apontando as posições "
  "afetadas.")
nova_secao(1)
f_ondas = figura("ondas.png",
                 "Formas de onda da simulação (QP 28), extraídas do VCD gerado pelo GHDL: as "
                 "colunas de pixels entram em sequência, as linhas de *Y*, *Z* e *W* avançam "
                 "um estágio por ciclo, e a primeira coluna reconstruída sai 12 ciclos após a "
                 "primeira coluna aceita.", largura=7.0)
nova_secao(2)
P(f"A simulação também gera um arquivo VCD, aberto no GTKWave [7] com uma configuração que "
  f"agrupa os sinais pela ordem do fluxo. A Fig. {f_ondas} mostra um trecho: o "
  "*ping-pong* mantém um bloco a cada 4 ciclos em regime, e os índices `y_row` e `out_col` "
  "percorrem 0 a 3 sem lacunas.")

secao("Resultados")
subsecao("Correção numérica")
P("Todos os testes da Tabela II passaram. Em particular, para a imagem *cameraman* [8] "
  "(512×512 pixels, 16.384 blocos), os coeficientes quantizados e a imagem reconstruída "
  "produzidos pelo hardware simulado foram **idênticos** aos do modelo de referência nos sete "
  "QPs avaliados (0, 12, 22, 28, 34, 40 e 51), e o circuito foi verificado bloco a bloco em "
  "todos os 52 QPs. No total, mais de 130 mil blocos foram comparados sem nenhuma divergência.")
subsecao("Efeito do QP")
tabela("Efeito do QP na imagem cameraman (saída do hardware)",
       ["QP", "PSNR (dB)", "Bits/pixel", "Coef. nulos"],
       [[r["qp"], f"{float(r['psnr_db']):.2f}".replace(".", ","),
         f"{float(r['bits_por_pixel']):.3f}".replace(".", ","),
         f"{100 * float(r['coef_zero']):.1f}%".replace(".", ",")] for r in HW],
       larguras=[0.5, 0.95, 0.95, 0.95])
f_qp = figura("efeito_qp.png",
              "PSNR e custo estimado (entropia dos coeficientes quantizados) em função do QP. "
              "As curvas vêm do modelo de referência nos 52 QPs; os marcadores, do hardware "
              "simulado.")
P(f"A Tabela III e a Fig. {f_qp} mostram o compromisso entre qualidade e quantidade de "
  "informação. A qualidade é medida pela PSNR entre a imagem original e a reconstruída; a "
  "quantidade de informação, pela entropia média dos coeficientes quantizados por posição "
  "(*u*, *v*), que estima o custo de um codificador de entropia ideal. De QP 0 a 51, a PSNR "
  "cai de 66,2 dB para 20,6 dB, enquanto o custo cai de 5,18 para 0,13 bit/pixel e a fração "
  "de coeficientes nulos sobe de 23% para 96%. Na faixa de 22 a 34, típica de vídeo, a "
  "qualidade fica entre 42 e 32 dB com 1,9 a 0,7 bit/pixel, uma redução de 4 a 11 vezes em "
  "relação aos 8 bits/pixel da imagem original.")
nova_secao(1)
f_img = figura("imagens.png",
               "Recorte da imagem original e das reconstruções pelo hardware em QP 22, 34 e 51, e "
               "o mapa de erro em QP 34. Em QP 51 surgem os blocos 4×4 característicos "
               "(*blocking*), que o H.264 atenua com o filtro de *deblocking*.", largura=7.0)
nova_secao(2)
P(f"A Fig. {f_img} ilustra o efeito visual: até QP 34 as perdas se concentram nas bordas e "
  "texturas finas, e em QP 51 muitos blocos ficam reduzidos ao coeficiente DC.")
subsecao("Desempenho e recursos")
P("O circuito foi sintetizado no Quartus Prime 20.1 para a Cyclone IV E EP4CE115F29C7 "
  "(placa DE2-115), com restrição de *clock* e análise de *timing* no modelo mais pessimista "
  "(*Slow 1200 mV 85 °C*). A Tabela IV apresenta os resultados do topo e dos módulos isolados.")
tabela("Recursos e frequência na Cyclone IV E (Quartus 20.1)",
       ["Módulo", "Elem. lógicos", "Registr.", "Mult. 9 bits", "Fmax (MHz)"],
       [["`dct4x4`", "612", "455", "0", "133,1"],
        ["`quant4`", "758", "51", "8", "—"],
        ["`dequant4`", "295", "67", "8", "—"],
        ["`idct4x4`", "963", "643", "0", "101,3"],
        ["**codec4x4**", "**2.639**", "**1.249**", "**16**", "**56,7**"]],
       larguras=[0.9, 0.7, 0.6, 0.7, 0.6], tamanho=7.5)
P("O topo ocupa 2,3% dos elementos lógicos e 3% dos multiplicadores do dispositivo. A latência "
  "é de 12 ciclos e a vazão, de exatamente 4 ciclos por bloco (1.000 blocos em 4.011 ciclos; a "
  "imagem de 512×512 em 65.547 ciclos). A 56,7 MHz, isso corresponde a 14,2 milhões de blocos "
  "por segundo, ou 1,16 ms para a imagem de teste, e a uma folga de 2,4 vezes sobre os 5,8 "
  "milhões de blocos por segundo de um vídeo 1080p a 30 quadros/s em 4:2:0.")
P("Os módulos `quant4` e `dequant4` não têm caminhos internos entre registradores quando "
  "isolados, por isso não têm Fmax próprio na Tabela IV. No topo, o caminho crítico vai da "
  "saída registrada da transformada direta até o registrador do `quant4`, atravessando o "
  "multiplicador |*Y*|·*MF*, a soma de *f* e o deslocamento variável em um único ciclo. É ele "
  "que limita o circuito a 56,7 MHz, bem abaixo dos 133 e 101 MHz das transformadas isoladas.")

secao("Conclusões e Trabalhos Futuros")
P("Este trabalho apresentou uma implementação em VHDL da Transformada Inteira 4×4 e da "
  "quantização do H.264, junto com a desquantização e a transformada inversa, aplicada a "
  "imagens reais. A entrada por colunas eliminou uma memória de transposição, e o circuito "
  "processa um bloco a cada 4 ciclos com 12 ciclos de latência. A verificação com cocotb, "
  "chamando diretamente um modelo de referência bit-exato, comparou mais de 130 mil blocos "
  "sem divergências, e a falha injetada foi detectada, o que dá confiança aos testes.")
P("A análise de *timing* mostrou que a quantização em um único ciclo limita a frequência. "
  "Como trabalhos futuros, propõe-se: (i) dividir o `quant4` em dois estágios de *pipeline* "
  "(multiplicação e deslocamento), mantendo a vazão; (ii) incluir as transformadas de "
  "Hadamard dos coeficientes DC e a transformada 8×8 do perfil High; (iii) acrescentar a "
  "codificação de entropia (CAVLC) para medir a taxa real; (iv) validar o circuito na placa "
  "DE2-115; e (v) usar a atividade de chaveamento obtida da simulação com imagens reais para "
  "estimar a energia, na linha de [4].")

par = doc.add_paragraph()
par.alignment = WD_ALIGN_PARAGRAPH.CENTER
par.paragraph_format.space_before = Pt(8)
par.paragraph_format.space_after = Pt(4)
par.paragraph_format.keep_with_next = True
par.add_run("Uso de Inteligência Artificial").font.small_caps = True
P("O assistente Claude (Anthropic) foi usado como apoio no código VHDL, nos testes e na "
  "redação deste relatório. Todo o conteúdo foi revisado pelo autor, que validou os "
  "resultados por simulação e síntese e assume a responsabilidade pelo trabalho.")

par = doc.add_paragraph()
par.alignment = WD_ALIGN_PARAGRAPH.CENTER
par.paragraph_format.space_before = Pt(8)
par.paragraph_format.space_after = Pt(4)
par.add_run("Referências").font.small_caps = True
refs = [
    "I. E. Richardson, *The H.264 Advanced Video Compression Standard*, 2nd ed. Chichester, "
    "UK: John Wiley & Sons, 2010.",
    "T. Wiegand, G. J. Sullivan, G. Bjøntegaard, and A. Luthra, “Overview of the H.264/AVC "
    "video coding standard,” *IEEE Trans. Circuits Syst. Video Technol.*, vol. 13, no. 7, "
    "pp. 560–576, Jul. 2003.",
    "H. S. Malvar, A. Hallapuro, M. Karczewicz, and L. Kerofsky, “Low-complexity transform "
    "and quantization in H.264/AVC,” *IEEE Trans. Circuits Syst. Video Technol.*, vol. 13, "
    "no. 7, pp. 598–603, Jul. 2003.",
    "B. Bonotto, L. H. Cancellier, M. Monteiro, I. Seidel, and J. L. Güntzel, “A named-pipe "
    "library for simulation-based switching activity estimation,” Embedded Computing Lab, "
    "UFSC, Florianópolis, Brazil.",
    "cocotb contributors, “cocotb: a coroutine-based cosimulation library for writing "
    "testbenches in Python.” [Online]. Available: https://www.cocotb.org",
    "T. Gingold, “GHDL: an open-source analyzer, compiler and simulator for VHDL.” [Online]. "
    "Available: https://github.com/ghdl/ghdl",
    "GTKWave, “GTKWave: a fully featured GTK+ based wave viewer.” [Online]. Available: "
    "https://gtkwave.sourceforge.net",
    "S. van der Walt *et al.*, “scikit-image: image processing in Python,” *PeerJ*, vol. 2, "
    "p. e453, 2014.",
    "ITU-T, “Recommendation H.264: Advanced video coding for generic audiovisual services,” "
    "International Telecommunication Union, Geneva.",
]
for k, ref in enumerate(refs, 1):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.left_indent = Inches(0.28)
    par.paragraph_format.first_line_indent = Inches(-0.28)
    runs(par, f"[{k}]  {ref}", tamanho=8)

nova_secao(1)

saida = DOC / "relatorio.docx"
doc.save(saida)
print("gerado:", saida)
