import os
import random

import cocotb

from codec_tb import confere, g, inicia, processa

LATENCIA = int(os.environ.get("DCTQ_LATENCIA", 12))
CICLOS_BLOCO = int(os.environ.get("DCTQ_CICLOS_BLOCO", 4))

def blocos_canto():
    lisos = [[[v] * 4 for _ in range(4)] for v in (0, 1, 127, 128, 255)]
    xadrez = [[[255 if (i + j) % 2 else 0 for j in range(4)] for i in range(4)]]
    listras = [[[255 if j % 2 else 0 for j in range(4)] for _ in range(4)],
               [[255 if i % 2 else 0 for _ in range(4)] for i in range(4)]]
    impulsos = []
    for k in range(16):
        b = [[0] * 4 for _ in range(4)]
        b[k // 4][k % 4] = 255
        impulsos.append(b)
    piores = [[[v + 128 for v in r] for r in x] for x in g.piores_casos()]
    return lisos + xadrez + listras + impulsos + piores

def aleatorios(rng, n):
    return [[[rng.randint(0, 255) for _ in range(4)] for _ in range(4)] for _ in range(n)]

@cocotb.test()
async def canto_todos_qps(dut):
    await inicia(dut)
    blocos = blocos_canto()
    erros = 0
    for qp in range(52):
        res = await processa(dut, blocos, qp)
        erros += confere(dut, blocos, qp, res)
    assert erros == 0, f"{erros} blocos errados"
    dut._log.info(f"{len(blocos)} blocos de canto x 52 QPs conferidos, 0 erros")

@cocotb.test()
async def aleatorio_todos_qps(dut):
    await inicia(dut)
    rng = random.Random(11)
    erros = 0
    for qp in range(52):
        blocos = aleatorios(rng, 100)
        res = await processa(dut, blocos, qp)
        erros += confere(dut, blocos, qp, res)
    assert erros == 0, f"{erros} blocos errados"
    dut._log.info("5200 blocos aleatorios (100 por QP) conferidos, 0 erros")

@cocotb.test()
async def aleatorio_com_pausas(dut):
    await inicia(dut)
    blocos = aleatorios(random.Random(5), 2000)
    res = await processa(dut, blocos, 28, p_pausa=0.3)
    assert confere(dut, blocos, 28, res) == 0
    dut._log.info("2000 blocos com pausas conferidos, 0 erros")

@cocotb.test()
async def desempenho(dut):
    await inicia(dut)
    n = 1000
    blocos = aleatorios(random.Random(9), n)
    res = await processa(dut, blocos, 28)
    assert confere(dut, blocos, 28, res) == 0
    esperado = CICLOS_BLOCO * (n - 1) + 3 + LATENCIA
    dut._log.info(f"latencia = {res.latencia} ciclos; {n} blocos em {res.ciclos} ciclos "
                  f"({res.ciclos / n:.3f} ciclos/bloco)")
    assert res.latencia == LATENCIA, f"latencia {res.latencia}, esperada {LATENCIA}"
    assert res.ciclos == esperado, f"{res.ciclos} ciclos, esperado {esperado}"

@cocotb.test()
async def ondas(dut):
    await inicia(dut)
    blocos = blocos_canto()[:3] + aleatorios(random.Random(1), 3)
    res = await processa(dut, blocos, 28)
    assert confere(dut, blocos, 28, res) == 0
