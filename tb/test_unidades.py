import random

import cocotb

from codec_tb import g, inicia, passa_linhas

def blocos_y(rng, n):
    ys = [g.forward(x) for x in g.piores_casos()]
    ys += [g.forward([[rng.randint(-128, 127) for _ in range(4)] for _ in range(4)]) for _ in range(n)]
    return ys

def linhas_de(blocos):
    return [(i, b[i]) for b in blocos for i in range(4)]

def blocos_de(linhas):
    for k in range(0, len(linhas), 4):
        assert [r for r, _ in linhas[k:k + 4]] == [0, 1, 2, 3], "linhas fora de ordem"
    return [[v for _, v in linhas[k:k + 4]] for k in range(0, len(linhas), 4)]

@cocotb.test()
async def unidade_todos_qps(dut):
    await inicia(dut)
    rng = random.Random(3)
    quant = dut._name.lower() == "quant4"
    total = erros = 0
    for qp in range(52):
        dut.qp.value = qp
        ys = blocos_y(rng, 50)
        if quant:
            entrada = ys
            esperado = [g.quantize(y, qp) for y in ys]
            ports_in = (dut.y0, dut.y1, dut.y2, dut.y3)
            ports_out = (dut.z0, dut.z1, dut.z2, dut.z3)
        else:
            entrada = [g.quantize(y, qp) for y in ys]
            esperado = [g.dequantize(z, qp) for z in entrada]
            ports_in = (dut.z0, dut.z1, dut.z2, dut.z3)
            ports_out = (dut.w0, dut.w1, dut.w2, dut.w3)
        obtido = blocos_de(await passa_linhas(dut, linhas_de(entrada), ports_in, ports_out))
        for k, (e, o) in enumerate(zip(esperado, obtido)):
            if e != o:
                erros += 1
                if erros <= 3:
                    dut._log.error(f"QP={qp} bloco {k}: esperado {e}, obtido {o}")
        total += len(entrada)
    assert erros == 0, f"{erros} de {total} blocos errados"
    dut._log.info(f"{dut._name}: {total} blocos em 52 QPs conferidos com o golden model, 0 erros")
