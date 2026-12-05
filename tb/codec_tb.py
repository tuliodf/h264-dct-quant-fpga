import random
import sys
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.simtime import get_sim_time
from cocotb.triggers import ReadOnly, RisingEdge

PROJ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJ / "python"))
import golden as g

PERIODO_NS = 10

def ciclo():
    return round(get_sim_time(unit="ns")) // PERIODO_NS

async def inicia(dut):
    cocotb.start_soon(Clock(dut.clk, PERIODO_NS, unit="ns").start())
    dut.rst.value = 1
    dut.in_valid.value = 0
    for _ in range(3):
        await RisingEdge(dut.clk)
    dut.rst.value = 0

async def passa_linhas(dut, linhas, entradas, saidas, timeout=100):
    recebidas = []

    async def monitor():
        parado = 0
        while len(recebidas) < len(linhas):
            await RisingEdge(dut.clk)
            await ReadOnly()
            if int(dut.out_valid.value):
                recebidas.append((int(dut.out_row.value), [p.value.to_signed() for p in saidas]))
                parado = 0
            else:
                parado += 1
                assert parado < timeout, "unidade sem saida"

    mon = cocotb.start_soon(monitor())
    for row, vals in linhas:
        dut.in_row.value = row
        for p, v in zip(entradas, vals):
            p.value = v
        dut.in_valid.value = 1
        await RisingEdge(dut.clk)
    dut.in_valid.value = 0
    await mon
    await RisingEdge(dut.clk)
    return recebidas

class Resultado:
    def __init__(self):
        self.zs, self.recs = [], []
        self.ciclo_primeira_entrada = None
        self.ciclo_primeira_saida = None
        self.ciclo_ultima_saida = None

    @property
    def latencia(self):
        return self.ciclo_primeira_saida - self.ciclo_primeira_entrada

    @property
    def ciclos(self):
        return self.ciclo_ultima_saida - self.ciclo_primeira_entrada

async def processa(dut, blocos, qp, p_pausa=0.0, seed=1, timeout=1000):
    dut.qp.value = qp
    res = Resultado()
    n = len(blocos)
    pix = (dut.p0, dut.p1, dut.p2, dut.p3)

    async def monitor_z():
        atual, prox = [None] * 4, 0
        while len(res.zs) < n:
            await RisingEdge(dut.clk)
            await ReadOnly()
            if int(dut.z_valid.value):
                i = int(dut.z_row.value)
                assert i == prox, f"linha {i} de Z fora de ordem (esperada {prox})"
                prox = (prox + 1) % 4
                atual[i] = [p.value.to_signed() for p in (dut.z0, dut.z1, dut.z2, dut.z3)]
                if i == 3:
                    res.zs.append(atual)
                    atual = [None] * 4

    async def monitor_saida():
        atual, prox, parado = [[0] * 4 for _ in range(4)], 0, 0
        while len(res.recs) < n:
            await RisingEdge(dut.clk)
            await ReadOnly()
            if not int(dut.out_valid.value):
                parado += 1
                assert parado < timeout, f"DUT travado: {timeout} ciclos sem saida"
                continue
            parado = 0
            if res.ciclo_primeira_saida is None:
                res.ciclo_primeira_saida = ciclo()
            j = int(dut.out_col.value)
            assert j == prox, f"coluna {j} fora de ordem (esperada {prox})"
            prox = (prox + 1) % 4
            for r, p in enumerate((dut.o0, dut.o1, dut.o2, dut.o3)):
                atual[r][j] = p.value.to_unsigned()
            if j == 3:
                res.recs.append(atual)
                res.ciclo_ultima_saida = ciclo()
                atual = [[0] * 4 for _ in range(4)]

    mz = cocotb.start_soon(monitor_z())
    ms = cocotb.start_soon(monitor_saida())
    rng = random.Random(seed)
    for b in blocos:
        for c in range(4):
            while rng.random() < p_pausa:
                dut.in_valid.value = 0
                await RisingEdge(dut.clk)
            for r in range(4):
                pix[r].value = b[r][c]
            dut.in_valid.value = 1
            while True:
                await ReadOnly()
                aceita = int(dut.in_ready.value) == 1
                await RisingEdge(dut.clk)
                if aceita:
                    if res.ciclo_primeira_entrada is None:
                        res.ciclo_primeira_entrada = ciclo()
                    break
    dut.in_valid.value = 0
    await mz
    await ms
    await RisingEdge(dut.clk)
    return res

def confere(dut, blocos, qp, res, max_relatos=3):
    erros = 0
    for k, (b, z, rec) in enumerate(zip(blocos, res.zs, res.recs)):
        ze, rece = g.codec_bloco(b, qp)
        if z != ze or rec != rece:
            erros += 1
            if erros <= max_relatos:
                dut._log.error(f"QP={qp} bloco {k}: pixels {b}\n  Z esperado {ze}\n  Z obtido   {z}"
                               f"\n  rec esperada {rece}\n  rec obtida   {rec}")
    return erros
