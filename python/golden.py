#!/usr/bin/env python3
import random

CF = [[1, 1, 1, 1],
      [2, 1, -1, -2],
      [1, -1, -1, 1],
      [1, -2, 2, -1]]

def transpose(m):
    return [list(r) for r in zip(*m)]

def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]

def fwd_1d(x0, x1, x2, x3):
    s0, s1, d0, d1 = x0 + x3, x1 + x2, x0 - x3, x1 - x2
    return s0 + s1, (d0 << 1) + d1, s0 - s1, d0 - (d1 << 1)

def inv_1d(w0, w1, w2, w3):
    e0, e1 = w0 + w2, w0 - w2
    e2, e3 = (w1 >> 1) - w3, w1 + (w3 >> 1)
    return e0 + e3, e1 + e2, e1 - e2, e0 - e3

def forward(x):
    p1 = [list(fwd_1d(*r)) for r in x]
    return transpose([list(fwd_1d(*c)) for c in transpose(p1)])

def inverse(w):
    p1 = [list(inv_1d(*r)) for r in w]
    p2 = transpose([list(inv_1d(*c)) for c in transpose(p1)])
    return [[(v + 32) >> 6 for v in r] for r in p2]

MF = {"A": [13107, 11916, 10082, 9362, 8192, 7282],
      "B": [5243, 4660, 4194, 3647, 3355, 2893],
      "C": [8066, 7490, 6554, 5825, 5243, 4559]}
V = {"A": [10, 11, 13, 14, 16, 18],
     "B": [16, 18, 20, 23, 25, 29],
     "C": [13, 14, 16, 18, 20, 23]}

def classe(i, j):
    if i % 2 == 0 and j % 2 == 0:
        return "A"
    if i % 2 == 1 and j % 2 == 1:
        return "B"
    return "C"

def qbits(qp):
    return 15 + qp // 6

def f_intra(qp):
    return (1 << qbits(qp)) // 3

def quantize(y, qp):
    z = [[0] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(4):
            m = (abs(y[i][j]) * MF[classe(i, j)][qp % 6] + f_intra(qp)) >> qbits(qp)
            z[i][j] = m if y[i][j] >= 0 else -m
    return z

def dequantize(z, qp):
    return [[(z[i][j] * V[classe(i, j)][qp % 6]) << (qp // 6) for j in range(4)] for i in range(4)]

def satura(v):
    return 0 if v < 0 else 255 if v > 255 else v

def codec_bloco(pix, qp):
    x = [[p - 128 for p in r] for r in pix]
    z = quantize(forward(x), qp)
    rec = inverse(dequantize(z, qp))
    return z, [[satura(v + 128) for v in r] for r in rec]

def blocos(img):
    h, w = len(img), len(img[0])
    assert h % 4 == 0 and w % 4 == 0, "dimensoes da imagem tem de ser multiplas de 4"
    return [[img[4 * bi + r][4 * bj:4 * bj + 4] for r in range(4)]
            for bi in range(h // 4) for bj in range(w // 4)]

def remonta(blks, h, w):
    img = [[0] * w for _ in range(h)]
    for k, b in enumerate(blks):
        bi, bj = divmod(k, w // 4)
        for r in range(4):
            img[4 * bi + r][4 * bj:4 * bj + 4] = b[r]
    return img

def codec_imagem(img, qp):
    res = [codec_bloco(b, qp) for b in blocos(img)]
    return [z for z, _ in res], remonta([r for _, r in res], len(img), len(img[0]))

def psnr(a, b):
    import math
    n = sum(len(r) for r in a)
    mse = sum((p - q) ** 2 for ra, rb in zip(a, b) for p, q in zip(ra, rb)) / n
    return math.inf if mse == 0 else 10 * math.log10(255 ** 2 / mse)

def entropia(valores):
    import math
    cont = {}
    for v in valores:
        cont[v] = cont.get(v, 0) + 1
    n = len(valores)
    return -sum(c / n * math.log2(c / n) for c in cont.values())

def bits_por_pixel(zs):
    return sum(entropia([z[u][v] for z in zs]) for u in range(4) for v in range(4)) / 16

def fracao_zeros(zs):
    return sum(v == 0 for z in zs for r in z for v in r) / (16 * len(zs))

def bits_signed(v):
    return (v if v >= 0 else -v - 1).bit_length() + 1

def piores_casos():
    sg = lambda c: 1 if c > 0 else -1
    return [[[127 if sg(CF[u][i] * CF[v][j]) > 0 else -128 for j in range(4)] for i in range(4)]
            for u in range(4) for v in range(4)]

def selftest(n=20000, seed=1):
    rng = random.Random(seed)

    for _ in range(n):
        x = [[rng.randint(-128, 127) for _ in range(4)] for _ in range(4)]
        assert forward(x) == matmul(matmul(CF, x), transpose(CF))
    xr = [[5, 11, 8, 10], [9, 8, 4, 12], [1, 10, 11, 4], [19, 6, 15, 7]]
    assert forward(xr) == [[140, -1, -6, 7], [-19, -39, 7, -92], [22, 17, 8, 31], [-27, -32, -59, -21]]
    print(f"[ok] butterfly == CF.X.CF^T em {n} blocos; exemplo do Richardson reproduzido")

    x = [[rng.randint(-128, 127) for _ in range(4)] for _ in range(4)]
    assert forward(transpose(x)) == transpose(forward(x))
    print("[ok] forward(X^T) == forward(X)^T: entrar por colunas faz Y sair por linhas")

    entradas = piores_casos() + [[[rng.randint(-128, 127) for _ in range(4)] for _ in range(4)]
                                 for _ in range(3000)]
    pico = {"Y": 0, "Z": 0, "W": 0, "R": 0}
    for x in entradas:
        y = forward(x)
        pico["Y"] = max(pico["Y"], max(abs(v) for r in y for v in r))
        for qp in range(52):
            z = quantize(y, qp)
            w = dequantize(z, qp)
            r = inverse(w)
            pico["Z"] = max(pico["Z"], max(abs(v) for row in z for v in row))
            pico["W"] = max(pico["W"], max(abs(v) for row in w for v in row))
            pico["R"] = max(pico["R"], max(abs(v) for row in r for v in row))
    print("[ok] picos (todos os QPs, pior caso construido + 3000 blocos aleatorios):")
    for k, larg in (("Y", 15), ("Z", 12), ("W", 16), ("R", 14)):
        assert bits_signed(pico[k]) <= larg, (k, pico[k])
        print(f"      |{k}| <= {pico[k]:6d} -> {bits_signed(pico[k]):2d} bits (RTL usa {larg})")

    erros = []
    for qp in (0, 12, 24, 36, 51):
        e = 0
        for _ in range(500):
            p = [[rng.randint(0, 255) for _ in range(4)] for _ in range(4)]
            _, rec = codec_bloco(p, qp)
            e = max(e, max(abs(a - b) for ra, rb in zip(p, rec) for a, b in zip(ra, rb)))
        erros.append(e)
    assert erros[0] <= 1 and erros == sorted(erros), erros
    print(f"[ok] erro maximo de reconstrucao para QP 0/12/24/36/51: {erros}")

    img = [[(3 * i + 5 * j) % 256 for j in range(16)] for i in range(8)]
    assert remonta(blocos(img), 8, 16) == img
    print("[ok] blocos() / remonta() preservam a imagem")

if __name__ == "__main__":
    selftest()
