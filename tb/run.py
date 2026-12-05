#!/usr/bin/env python3
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from cocotb_tools.runner import get_results, get_runner

PROJ = Path(__file__).resolve().parent.parent
RTL = ["dct4_1d", "idct4_1d", "dct4x4", "idct4x4", "quant4", "dequant4", "codec4x4"]
DESEMPENHO = {"original": (12, 4), "v1": (12, 4), "v2": (16, 12), "v3": (12, 8)}
VERSAO = "original"

def fontes():
    if VERSAO == "original":
        return [PROJ / "rtl" / f"{f}.vhd" for f in RTL]
    d = PROJ / "rtl_antigo" / VERSAO
    linhas = (l.split("#")[0].strip() for l in (d / "files.txt").read_text().splitlines())
    return [d / l for l in linhas if l]

def pasta_resultados():
    return PROJ / "resultados" / ("" if VERSAO == "original" else f"rtl_antigo_{VERSAO}")

QPS_PADRAO = [0, 12, 22, 28, 34, 40, 51]

def roda(toplevel, modulo, testcase=None, env=None, vcd=None):
    build = PROJ / "sim" / VERSAO / toplevel
    lat, cpb = DESEMPENHO[VERSAO]
    env = {"DCTQ_LATENCIA": str(lat), "DCTQ_CICLOS_BLOCO": str(cpb), **(env or {})}
    runner = get_runner("ghdl")
    runner.build(sources=fontes(), hdl_toplevel=toplevel,
                 build_args=["--std=08"], always=True, build_dir=build)
    xml = runner.test(hdl_toplevel=toplevel, test_module=modulo, build_dir=build,
                      test_dir=PROJ / "tb", testcase=testcase,
                      test_args=["--std=08", f"--workdir={build}"],
                      plusargs=[f"--vcd={vcd}"] if vcd else [],
                      extra_env=env, results_xml=str(build / f"{modulo}.xml"))
    return get_results(xml)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("alvo", nargs="?", default="teste",
                    choices=["teste", "unidades", "codec", "imagem", "ondas", "tudo"],
                    help="o que rodar (padrao: teste = unidades + codec)")
    ap.add_argument("--imagem", default="", help="imagem de entrada (padrao: cameraman)")
    ap.add_argument("--qps", type=int, nargs="+", default=QPS_PADRAO)
    ap.add_argument("--sem-gui", action="store_true", help="ondas: so gera o VCD")
    ap.add_argument("--rtl", default="original", choices=list(DESEMPENHO),
                    help="original (rtl/), v1, v2 ou v3 (rtl_antigo/)")
    a = ap.parse_args()
    global VERSAO
    VERSAO = a.rtl
    print(f"RTL: {VERSAO}")

    resumo = []
    if a.alvo in ("teste", "unidades", "tudo"):
        for top in ("quant4", "dequant4"):
            resumo.append((top, *roda(top, "test_unidades")))
    if a.alvo in ("teste", "codec", "tudo"):
        resumo.append(("codec4x4", *roda("codec4x4", "test_codec",
                                         testcase=["canto_todos_qps", "aleatorio_todos_qps",
                                                   "aleatorio_com_pausas", "desempenho"])))
    if a.alvo in ("imagem", "tudo"):
        env = {"DCTQ_IMAGEM": str(Path(a.imagem).resolve()) if a.imagem else "",
               "DCTQ_QPS": " ".join(map(str, a.qps)),
               "DCTQ_RESULTADOS": str(pasta_resultados())}
        resumo.append(("codec4x4 (imagem)", *roda("codec4x4", "test_imagem", env=env)))
    if a.alvo == "ondas":
        vcd = PROJ / "sim" / VERSAO / "ondas" / "codec4x4.vcd"
        vcd.parent.mkdir(parents=True, exist_ok=True)
        resumo.append(("codec4x4 (ondas)", *roda("codec4x4", "test_codec", testcase="ondas", vcd=vcd)))
        print(f"ondas: {vcd}")
        if not a.sem_gui and shutil.which("gtkwave"):
            subprocess.Popen(["gtkwave", str(vcd), str(PROJ / "ondas" / "codec4x4.gtkw")])

    print()
    for nome, testes, falhas in resumo:
        print(f"{'OK   ' if falhas == 0 else 'FALHA'} {nome}: {testes} testes, {falhas} falhas")
    sys.exit(1 if any(f for _, _, f in resumo) else 0)

if __name__ == "__main__":
    main()
