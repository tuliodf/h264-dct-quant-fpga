#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

PROJ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJ / "python"))
import golden as g

FIG = PROJ / "doc" / "figuras"
FIG.mkdir(parents=True, exist_ok=True)
COL = 3.45
DUAS = 7.1

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Nimbus Roman", "Liberation Serif", "Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})

AZUL, LARANJA, VERDE, CINZA = "#1f4e79", "#c55a11", "#2e7d32", "#555555"

def caixa(ax, x, y, w, h, texto, cor="#dce6f2", borda=AZUL, fs=7, negrito=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=cor, ec=borda, lw=0.9))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs,
            fontweight="bold" if negrito else "normal")

def seta(ax, x0, y0, x1, y1, texto="", dy=0.13, cor="black", fs=6.3):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=7,
                                 lw=0.8, color=cor))
    if texto:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, texto, ha="center", va="bottom", fontsize=fs)

def fig_arquitetura():
    fig, ax = plt.subplots(figsize=(DUAS, 1.9))
    ax.set_xlim(-0.2, 17.6)
    ax.set_ylim(-0.35, 3.0)
    ax.axis("off")
    y, h = 1.1, 0.9
    blocos = [(0.0, 1.25, "Entrada\n$p-128$"), (2.75, 1.75, "dct4x4\n(ping-pong)"),
              (6.0, 1.35, "quant4"), (8.85, 1.45, "dequant4"),
              (11.8, 1.75, "idct4x4\n(ping-pong)"), (15.05, 1.45, "Saída\n$+128$, sat.")]
    for x, w, t in blocos:
        caixa(ax, x, y, w, h, t, negrito=True)
    rot = ["coluna de $X^T$\n9 bits", "linha de $Y$\n15 bits", "linha de $Z$\n12 bits",
           "linha de $W$\n16 bits", "coluna de $X'$\n14 bits"]
    for k in range(5):
        x0 = blocos[k][0] + blocos[k][1]
        x1 = blocos[k + 1][0]
        seta(ax, x0 + 0.05, y + h / 2, x1 - 0.05, y + h / 2, rot[k], dy=0.1)
    ax.text(0.62, y + h + 0.55, "coluna de pixels\n4 × 8 bits", ha="center", fontsize=6.3)
    seta(ax, 0.62, y + h + 0.5, 0.62, y + h + 0.03)
    ax.text(15.77, y + h + 0.55, "coluna reconstruída\n4 × 8 bits", ha="center", fontsize=6.3)
    seta(ax, 15.77, y + h + 0.03, 15.77, y + h + 0.5)
    seta(ax, 6.67, y - 0.03, 6.67, 0.25)
    ax.text(6.67, 0.0, "Z (análise: zeros, entropia)", ha="center", va="top", fontsize=6.3, color=LARANJA)
    for x, t in ((2.75 + 0.875, "4 ciclos"), (8.85 + 0.72, "1 ciclo"), (11.8 + 0.875, "5 ciclos"),
                 (15.05 + 0.72, "1 ciclo")):
        ax.text(x, y - 0.12, t, ha="center", va="top", fontsize=6.3, color=CINZA, style="italic")
    ax.text(6.67 - 0.12, y - 0.12, "1 ciclo", ha="right", va="top", fontsize=6.3, color=CINZA,
            style="italic")
    ax.text(0.62, y - 0.12, "latência:", ha="center", va="top", fontsize=6.3, color=CINZA, style="italic")
    ax.add_patch(FancyBboxPatch((2.75, 2.45), 10.8, 0.36, boxstyle="round,pad=0.01,rounding_size=0.05",
                                fc="#f2f2f2", ec=CINZA, lw=0.6, ls="--"))
    ax.text(8.15, 2.63, "controle: in_valid/in_ready, z_row, out_col; QP (6 bits) para quant4 e dequant4",
            ha="center", va="center", fontsize=6.3, color=CINZA)
    fig.savefig(FIG / "arquitetura.png")
    plt.close(fig)

def fig_verificacao():
    fig, ax = plt.subplots(figsize=(COL, 2.05))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.1)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.1, 2.2), 5.3, 3.75, boxstyle="round,pad=0.02,rounding_size=0.1",
                                fc="#fbfbfb", ec=CINZA, lw=0.6, ls="--"))
    ax.text(2.75, 5.68, "Python (cocotb)", ha="center", fontsize=7, color=CINZA, fontweight="bold")
    caixa(ax, 0.4, 4.15, 2.2, 1.15, "Golden model\ngolden.py", cor="#fde9d9", borda=LARANJA)
    caixa(ax, 3.0, 4.15, 2.2, 1.15, "Estímulos\nimagem, blocos", cor="#fde9d9", borda=LARANJA)
    caixa(ax, 0.4, 2.45, 2.2, 1.2, "Comparação\nbit a bit", cor="#e2efda", borda=VERDE)
    caixa(ax, 3.0, 2.45, 2.2, 1.2, "Driver e\nmonitores", cor="#dce6f2")
    caixa(ax, 6.5, 2.45, 3.3, 1.2, "GHDL\nDUV: codec4x4")
    caixa(ax, 6.5, 0.25, 3.3, 1.15, "GTKWave\n(VCD)", cor="#f2f2f2", borda=CINZA)
    seta(ax, 4.1, 4.15, 4.1, 3.65)
    seta(ax, 1.5, 4.15, 1.5, 3.65)
    ax.text(1.62, 3.9, "esperado", ha="left", va="center", fontsize=6.3)
    seta(ax, 3.0, 3.05, 2.6, 3.05)
    seta(ax, 5.2, 3.25, 6.5, 3.25, "VPI", dy=0.05)
    seta(ax, 6.5, 2.85, 5.2, 2.85)
    seta(ax, 8.15, 2.45, 8.15, 1.4)
    ax.text(8.0, 1.92, "ondas", ha="right", va="center", fontsize=6.3)
    seta(ax, 1.5, 2.45, 1.5, 1.45)
    ax.text(1.5, 1.2, "OK / FALHA\n+ métricas", ha="center", va="top", fontsize=6.5, color=VERDE)
    fig.savefig(FIG / "verificacao.png")
    plt.close(fig)

def le_vcd(caminho, nomes):
    ids, scope, valores, t = {}, [], {n: [] for n in nomes}, 0
    with open(caminho) as f:
        for linha in f:
            p = linha.split()
            if not p:
                continue
            if p[0] == "$scope":
                scope.append(p[2])
            elif p[0] == "$upscope":
                scope.pop()
            elif p[0] == "$var":
                nome = ".".join(scope + [p[4].split("[")[0]])
                if nome in nomes:
                    ids.setdefault(p[3], []).append(nome)
            elif linha[0] == "#":
                t = int(linha[1:])
            elif linha[0] in "01UXZ" and linha[1:].strip() in ids:
                for n in ids[linha[1:].strip()]:
                    valores[n].append((t, linha[0]))
            elif linha[0] == "b" and len(p) > 1 and p[1] in ids:
                for n in ids[p[1]]:
                    valores[n].append((t, p[0][1:]))
    return valores

def amostra(eventos, instantes):
    out, k, atual = [], 0, None
    for t in instantes:
        while k < len(eventos) and eventos[k][0] <= t:
            atual = eventos[k][1]
            k += 1
        out.append(atual)
    return out

def para_int(b, com_sinal):
    if b is None or any(c not in "01" for c in b):
        return None
    v = int(b, 2)
    if com_sinal and b[0] == "1" and len(b) > 1:
        v -= 1 << len(b)
    return v

def fig_ondas():
    vcd = PROJ / "sim" / "ondas" / "codec4x4.vcd"
    if not vcd.exists():
        print("  (sem VCD: rode 'make ondas' antes; figura de ondas pulada)")
        return
    sinais = [("in_valid", "codec4x4.in_valid", "bit"), ("p0", "codec4x4.p0", "u"),
              ("y_valid", "codec4x4.y_valid", "bit"), ("y_row", "codec4x4.y_row", "u"),
              ("y0", "codec4x4.y0", "s"), ("z_valid", "codec4x4.z_valid", "bit"),
              ("z0", "codec4x4.z0", "s"), ("w_valid", "codec4x4.w_valid", "bit"),
              ("out_valid", "codec4x4.out_valid", "bit"), ("out_col", "codec4x4.out_col", "u"),
              ("o0", "codec4x4.o0", "u")]
    val = le_vcd(vcd, [s[1] for s in sinais])
    T = 10_000_000
    t0 = next(t for t, v in val["codec4x4.in_valid"] if v == "1")
    n = 34
    inst = [t0 + k * T + T // 2 for k in range(n)]
    fig, axs = plt.subplots(len(sinais), 1, figsize=(DUAS, 3.15), sharex=True)
    for ax, (rotulo, nome, tipo) in zip(axs, sinais):
        vs = amostra(val[nome], inst)
        xs = np.arange(n + 1)
        if tipo == "bit":
            ys = [1 if v == "1" else 0 for v in vs]
            ax.fill_between(xs[:-1], ys, step="post", alpha=0.25, color=AZUL)
            ax.step(xs, ys + [ys[-1]], where="post", color=AZUL, lw=0.8)
            ax.set_ylim(-0.25, 1.35)
        else:
            nums = [para_int(v, tipo == "s") for v in vs]
            k = 0
            while k < n:
                j = k
                while j + 1 < n and nums[j + 1] == nums[k]:
                    j += 1
                ax.plot([k, j + 1], [0.15, 0.15], color=AZUL, lw=0.7)
                ax.plot([k, j + 1], [0.85, 0.85], color=AZUL, lw=0.7)
                ax.plot([k, k], [0.15, 0.85], color=AZUL, lw=0.7)
                if nums[k] is not None:
                    txt = str(nums[k])
                    fs = 5.6 if len(txt) * 0.62 <= (j + 1 - k) + 0.6 else 4.2
                    ax.text((k + j + 1) / 2, 0.5, txt, ha="center", va="center", fontsize=fs)
                k = j + 1
            ax.set_ylim(-0.05, 1.05)
        ax.set_yticks([])
        ax.set_ylabel(rotulo, rotation=0, ha="right", va="center", fontsize=6.8)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        for k in range(n + 1):
            ax.axvline(k, color="#dddddd", lw=0.3, zorder=0)
    axs[-1].set_xlabel("ciclo de clock (a partir da primeira coluna aceita)")
    axs[-1].set_xticks(range(0, n + 1, 2))
    i_out = [s[0] for s in sinais].index("out_valid")
    axs[i_out].annotate("", xy=(13, 0.5), xytext=(1, 0.5),
                        arrowprops=dict(arrowstyle="<->", lw=0.8, color=LARANJA))
    axs[i_out].text(7, 0.62, "latência: 12 ciclos", ha="center", va="bottom", fontsize=6.3, color=LARANJA)
    fig.savefig(FIG / "ondas.png")
    plt.close(fig)

def carrega_cameraman():
    from skimage import data
    return data.camera().astype(int).tolist()

def varredura_qp(img):
    linhas = []
    for qp in range(52):
        zs, rec = g.codec_imagem(img, qp)
        linhas.append((qp, g.psnr(img, rec), g.bits_por_pixel(zs), g.fracao_zeros(zs)))
    with open(FIG / "varredura_qp.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["qp", "psnr_db", "bits_por_pixel", "coef_zero"])
        w.writerows([(q, round(p, 3), round(b, 4), round(z, 4)) for q, p, b, z in linhas])
    return linhas

def le_hw():
    caminho = PROJ / "resultados" / "cameraman" / "resultados.csv"
    if not caminho.exists():
        return []
    with open(caminho) as f:
        return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]

def fig_qp(linhas, hw):
    qp = [r[0] for r in linhas]
    fig, ax1 = plt.subplots(figsize=(COL, 2.0))
    ax1.plot(qp, [r[1] for r in linhas], color=AZUL, lw=1.1, label="PSNR (golden)")
    ax1.set_xlabel("QP")
    ax1.set_ylabel("PSNR (dB)", color=AZUL)
    ax1.tick_params(axis="y", colors=AZUL)
    ax2 = ax1.twinx()
    ax2.plot(qp, [r[2] for r in linhas], color=LARANJA, lw=1.1, ls="--", label="bits/pixel (golden)")
    ax2.set_ylabel("bits/pixel (entropia de Z)", color=LARANJA)
    ax2.tick_params(axis="y", colors=LARANJA)
    if hw:
        ax1.plot([r["qp"] for r in hw], [r["psnr_db"] for r in hw], "o", ms=3.5, color=AZUL,
                 mfc="white", label="PSNR (hardware)")
        ax2.plot([r["qp"] for r in hw], [r["bits_por_pixel"] for r in hw], "s", ms=3.2, color=LARANJA,
                 mfc="white", label="bits/pixel (hardware)")
    ax1.grid(alpha=0.3, lw=0.4)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper right", frameon=True, fontsize=6, ncol=1)
    ax1.set_xlim(0, 51)
    fig.savefig(FIG / "efeito_qp.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(COL, 1.6))
    ax.plot(qp, [100 * r[3] for r in linhas], color=VERDE, lw=1.1)
    if hw:
        ax.plot([r["qp"] for r in hw], [100 * r["coef_zero"] for r in hw], "o", ms=3.5,
                color=VERDE, mfc="white")
    ax.set_xlabel("QP")
    ax.set_ylabel("coeficientes nulos (%)")
    ax.grid(alpha=0.3, lw=0.4)
    ax.set_xlim(0, 51)
    fig.savefig(FIG / "zeros_qp.png")
    plt.close(fig)

def fig_imagens(img):
    qps = [22, 34, 51]
    recs = {qp: g.codec_imagem(img, qp)[1] for qp in qps}
    fig, axs = plt.subplots(1, 5, figsize=(DUAS, 1.62))
    a = np.asarray(img)
    paineis = [(a, "original")] + [(np.asarray(recs[q]), f"QP {q}: {g.psnr(img, recs[q]):.1f} dB") for q in qps]
    for ax, (m, t) in zip(axs, paineis):
        ax.imshow(m[60:316, 150:406], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_title(t, fontsize=7)
        ax.axis("off")
    erro = np.asarray(recs[34]) - a
    axs[4].imshow(erro[60:316, 150:406], cmap="RdBu_r", vmin=-40, vmax=40, interpolation="nearest")
    axs[4].set_title("erro, QP 34 (±40)", fontsize=7)
    axs[4].axis("off")
    fig.savefig(FIG / "imagens.png")
    plt.close(fig)
    for q in [0] + qps:
        rec = recs.get(q) or g.codec_imagem(img, q)[1]
        fig, ax = plt.subplots(figsize=(3, 3))
        ax.imshow(np.asarray(rec), cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.axis("off")
        fig.savefig(FIG / f"slide_qp{q:02d}.png", dpi=170)
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(3, 3))
    ax.imshow(a, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    ax.axis("off")
    fig.savefig(FIG / "slide_original.png", dpi=170)
    plt.close(fig)

def main():
    print("figuras em", FIG)
    fig_arquitetura()
    fig_verificacao()
    fig_ondas()
    img = carrega_cameraman()
    print("  varredura dos 52 QPs no golden model...")
    linhas = varredura_qp(img)
    fig_qp(linhas, le_hw())
    fig_imagens(img)
    print("  ok")

if __name__ == "__main__":
    main()
