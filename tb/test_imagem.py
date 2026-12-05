import csv
import os
from pathlib import Path

import cocotb

from codec_tb import g, inicia, processa

def carrega_imagem(caminho):
    import numpy as np
    if caminho:
        from PIL import Image
        img = np.asarray(Image.open(caminho).convert("L"), dtype=np.uint8)
        nome = Path(caminho).stem
    else:
        from skimage import data
        img = data.camera()
        nome = "cameraman"
    h, w = img.shape[0] // 4 * 4, img.shape[1] // 4 * 4
    return nome, img[:h, :w].astype(int).tolist()

def salva_png(matriz, caminho):
    import numpy as np
    from PIL import Image
    Image.fromarray(np.asarray(matriz, dtype=np.uint8)).save(caminho)

def graficos(linhas, pasta, nome):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    qps = [r["qp"] for r in linhas]
    fig, axs = plt.subplots(1, 3, figsize=(14, 4))
    axs[0].plot(qps, [r["psnr_db"] for r in linhas], "o-")
    axs[0].set_ylabel("PSNR (dB)")
    axs[1].plot(qps, [r["bits_por_pixel"] for r in linhas], "o-", color="tab:orange")
    axs[1].set_ylabel("bits/pixel (entropia de Z)")
    axs[2].plot(qps, [100 * r["coef_zero"] for r in linhas], "o-", color="tab:green")
    axs[2].set_ylabel("coeficientes zerados (%)")
    for ax in axs:
        ax.set_xlabel("QP")
        ax.grid(alpha=0.3)
    fig.suptitle(f"{nome}: efeito do QP (resultado do hardware, conferido com o golden model)")
    fig.tight_layout()
    fig.savefig(pasta / "efeito_qp.png", dpi=120)
    plt.close(fig)

@cocotb.test()
async def imagem_completa(dut):
    nome, img = carrega_imagem(os.environ.get("DCTQ_IMAGEM", ""))
    qps = [int(q) for q in os.environ.get("DCTQ_QPS", "0 12 22 28 34 40 51").split()]
    pasta = Path(os.environ.get("DCTQ_RESULTADOS", "resultados")) / nome
    pasta.mkdir(parents=True, exist_ok=True)
    h, w = len(img), len(img[0])
    blocos = g.blocos(img)
    dut._log.info(f"imagem {nome}: {w}x{h}, {len(blocos)} blocos 4x4, QPs {qps}")
    salva_png(img, pasta / "original.png")

    await inicia(dut)
    linhas = []
    for qp in qps:
        res = await processa(dut, blocos, qp)
        rec = g.remonta(res.recs, h, w)
        z_ouro, rec_ouro = g.codec_imagem(img, qp)
        assert res.zs == z_ouro, f"QP={qp}: Z do hardware difere do golden model"
        assert rec == rec_ouro, f"QP={qp}: reconstrucao do hardware difere do golden model"
        linha = {"qp": qp,
                 "psnr_db": round(g.psnr(img, rec), 2),
                 "bits_por_pixel": round(g.bits_por_pixel(res.zs), 3),
                 "coef_zero": round(g.fracao_zeros(res.zs), 4),
                 "ciclos": res.ciclos,
                 "ciclos_por_bloco": round(res.ciclos / len(blocos), 3),
                 "latencia": res.latencia}
        linhas.append(linha)
        salva_png(rec, pasta / f"reconstruida_qp{qp:02d}.png")
        erro = [[min(255, 128 + 4 * (b - a)) if b >= a else max(0, 128 - 4 * (a - b))
                 for a, b in zip(ra, rb)] for ra, rb in zip(img, rec)]
        salva_png(erro, pasta / f"erro_qp{qp:02d}.png")
        dut._log.info(f"QP={qp:2d}: PSNR {linha['psnr_db']:6.2f} dB | {linha['bits_por_pixel']:5.3f} bpp | "
                      f"{100 * linha['coef_zero']:5.1f}% zeros | {res.ciclos} ciclos "
                      f"({linha['ciclos_por_bloco']} por bloco) | hardware == golden")

    with open(pasta / "resultados.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(linhas[0]))
        wr.writeheader()
        wr.writerows(linhas)
    graficos(linhas, pasta, nome)
    dut._log.info(f"resultados em {pasta}")
