# DCT inteira 4x4 e quantizacao do H.264 em VHDL, aplicadas a uma imagem

Implementacao em hardware da cadeia do H.264 sobre blocos 4x4 de uma imagem:

```
pixel -> (-128) -> DCT inteira 4x4 -> quantizacao -> desquantizacao -> IDCT inteira 4x4 -> (+128) -> pixel reconstruido
                                           |
                                           +-> coeficientes quantizados Z (para medir compressao)
```

Simulacao so com ferramentas livres: **GHDL** (simulador VHDL), **GTKWave** (formas
de onda) e **cocotb** (testbenches em Python). O golden model em Python e a
referencia bit a bit: os testbenches chamam ele direto e comparam cada bloco.

Baseado na proposta "Implementacao em FPGA da DCT e Quantizacao do H.264"
(INE410141, UFSC).

## Estrutura

```
python/golden.py         golden model bit-exato: DCT, Q, Q^-1, IDCT, imagem, metricas, autotestes
rtl/dct4_1d.vhd          butterfly 1D direto
rtl/idct4_1d.vhd         butterfly 1D inverso (>> 1 aritmetico)
rtl/dct4x4.vhd           DCT 2D: uma linha por ciclo, transposicao ping-pong
rtl/idct4x4.vhd          IDCT 2D com (x + 32) >> 6
rtl/quant4.vhd           quantizacao intra de uma linha por ciclo (4 vias)
rtl/dequant4.vhd         desquantizacao de uma linha por ciclo
rtl/codec4x4.vhd         topo: entrada, transformada, quantizacao, saida e controle
tb/codec_tb.py           clock, reset, drivers e monitores cocotb
tb/test_unidades.py      quant4 e dequant4 isolados, nos 52 QPs
tb/test_codec.py         codec4x4: casos de canto, aleatorios, pausas, latencia e vazao
tb/test_imagem.py        imagem completa por QP; salva imagens, CSV e graficos
tb/run.py                compila com GHDL e roda os testes (usa o runner do cocotb)
rtl_antigo/v1/            variante: transposicao com RAM ping-pong + maquina de estados
rtl_antigo/v2/            variante: dct4x4 com 1 butterfly compartilhado (latencia 8 no dct4x4)
rtl_antigo/v3/            variante: sem ping-pong (1 bloco a cada 8 ciclos); ver rtl_antigo/README.md
ondas/codec4x4.gtkw      sinais organizados para o GTKWave
Makefile                 atalhos
```

## Como rodar

Requisitos: `ghdl`, `gtkwave` e `python3` (`sudo apt install ghdl gtkwave python3-venv`).

```bash
make venv          # uma vez: .venv com cocotb, numpy, scikit-image, pillow, matplotlib
make teste         # golden + quant4/dequant4 + codec4x4 (~20 s)
make imagem        # cameraman em 7 QPs; resultados em resultados/cameraman/ (~2 min)
make ondas         # simula 6 blocos e abre o GTKWave ja com os sinais organizados
```

Outra imagem e outros QPs (a imagem vira tons de cinza e e cortada para multiplo de 4):

```bash
make imagem IMG=~/foto.png QPS="10 28 45"
```

Para simular uma das variantes de `rtl_antigo/`, use `RTL=v1`, `RTL=v2` ou `RTL=v3`
(por exemplo, `make teste RTL=v2`); os resultados da imagem vao para `resultados/rtl_antigo_vN/`.
Sem `.venv`, o Makefile usa o `~/.venvs/geral`.

Sem o `make`: `.venv/bin/python tb/run.py {teste|unidades|codec|imagem|ondas|tudo}`. Com `--rtl v1|v2|v3`
para as variantes. Sem argumento
(como no botao *Run* do VS Code), roda `teste` = unidades + codec.

## Arquitetura do `codec4x4`

| Porta | Direcao | Significado |
|---|---|---|
| `clk`, `rst` | in | clock e reset sincrono ativo em '1' |
| `qp` (6 bits) | in | 0..51; tem de ficar estavel enquanto houver blocos em transito |
| `in_valid`, `in_ready`, `p0..p3` (8 bits) | in/out | **uma coluna** do bloco por transferencia |
| `z_valid`, `z_row`, `z0..z3` (12 bits) | out | linha `z_row` dos coeficientes quantizados |
| `out_valid`, `out_col`, `o0..o3` (8 bits) | out | coluna `out_col` do bloco reconstruido |

**Por que a entrada e por coluna.** A transformada direta e linear, entao entrar com
X^T (as colunas) faz o `dct4x4` entregar Y^T por colunas, ou seja, as **linhas** de Y.
Quantizacao e desquantizacao trabalham linha a linha, e as linhas de W vao direto
para o `idct4x4`, que exige **linhas primeiro** (o `>> 1` da inversa nao comuta).
Assim nao e preciso uma terceira memoria de transposicao. O golden model confere essa
propriedade (`forward(X^T) == forward(X)^T`).

**Nivel DC.** A entrada subtrai 128 de cada pixel (faixa [-128, 127], 9 bits) e a
saida soma 128 e satura em 0..255.

### Larguras de bits

Provadas pelo golden model (`python3 python/golden.py`) com o pior caso construido e
3000 blocos aleatorios em todos os QPs:

| Sinal | Pico | Bits no RTL |
|---|---|---|
| entrada (pixel - 128) | 128 | 9 |
| Y (saida da DCT) | 4590 | 15 |
| Z (quantizado) | 816 | 12 |
| W (desquantizado) | 12800 | 16 |
| residuo reconstruido | 255 | 14 |

O `dequant4` confere em simulacao que W cabe em 16 bits, e o `codec4x4` confere que o
`idct4x4` nunca recusa uma linha (o caminho nao tem como segurar dados).

### Desempenho (medido no `test_codec.desempenho`)

| Medida | Valor |
|---|---|
| Vazao | **1 bloco a cada 4 ciclos** (1000 blocos em 4011 ciclos) |
| Latencia | **12 ciclos** da 1a coluna aceita ate a 1a coluna reconstruida: DCT 4 + quantizacao 1 + desquantizacao 1 + IDCT 5 + saida 1 |
| Imagem 512x512 (16.384 blocos) | 65.547 ciclos = 0,66 ms a 100 MHz |

## Testes (cocotb)

| Modulo | Teste | O que confere |
|---|---|---|
| `quant4`, `dequant4` | `unidade_todos_qps` | 52 QPs x 66 blocos (16 piores casos + 50 aleatorios) contra `golden.quantize` / `golden.dequantize` |
| `codec4x4` | `canto_todos_qps` | lisos, xadrez, listras, 16 impulsos e 16 piores casos, nos 52 QPs |
| | `aleatorio_todos_qps` | 100 blocos aleatorios em cada um dos 52 QPs |
| | `aleatorio_com_pausas` | 2000 blocos com ~30% de pausas em `in_valid` |
| | `desempenho` | latencia = 12 e vazao exata de 4 ciclos por bloco |
| | `imagem_completa` | todos os blocos da imagem, por QP: Z e imagem reconstruida identicos ao golden |

Os monitores exigem linhas e colunas na ordem 0..3 e tem timeout para DUT travado.
Bugs injetados de proposito (por exemplo, trocar a tabela MF da classe B pela da C)
fazem os testes de unidade e os 4 testes do `codec4x4` falharem, com a posicao e o
valor errados no relatorio.

## Resultados: cameraman 512x512

Saida do hardware simulado, identica ao golden model em todos os QPs:

| QP | PSNR | bits/pixel (entropia de Z) | coeficientes zerados |
|---|---|---|---|
| 0 | 66,16 dB | 5,179 | 22,6% |
| 12 | 50,00 dB | 3,199 | 51,7% |
| 22 | 42,12 dB | 1,895 | 68,9% |
| 28 | 37,07 dB | 1,227 | 79,0% |
| 34 | 32,09 dB | 0,662 | 88,0% |
| 40 | 28,27 dB | 0,336 | 92,4% |
| 51 | 20,58 dB | 0,129 | 95,9% |

`make imagem` grava em `resultados/<imagem>/`: `original.png`, `reconstruida_qpNN.png`,
`erro_qpNN.png` (diferenca ampliada 4x em torno do cinza 128), `resultados.csv` e
`efeito_qp.png` (PSNR, bits/pixel e zeros em funcao do QP).

Bits/pixel e a entropia media de Z por posicao (u, v): o custo de um codificador de
entropia ideal, sem CAVLC/CABAC.

## Formas de onda no GTKWave

`make ondas` roda o teste `ondas` (6 blocos, QP 28), grava `sim/ondas/codec4x4.vcd` e
abre o GTKWave com `ondas/codec4x4.gtkw`, que ja traz os sinais agrupados pelo fluxo:
controle, entrada, DCT (com os bits `full`, `wb`, `rb` do ping-pong), quantizacao,
desquantizacao, IDCT e saida, com os coeficientes em decimal com sinal. Para so gerar
o VCD: `.venv/bin/python tb/run.py ondas --sem-gui`.

## Relatorio e apresentacao

`doc/` tem o relatorio no formato de artigo IEEE (duas colunas) e a apresentacao:

```
doc/relatorio.pdf / .odt / .docx    relatorio (5 paginas)
doc/apresentacao.odp / .pdf         slides (14, 16:9) para o LibreOffice Impress, com a fala nas notas
doc/roteiro_apresentacao.pdf / .odt roteiro: fala, termos explicados e perguntas de cada slide,
                                    exemplo numerico do processo e glossario (texto em doc/roteiro.py)
doc/figuras/                        figuras geradas (arquitetura, verificacao, ondas, QP, imagens)
doc/gerar_*.py                      scripts que geram tudo
```

Para regenerar com os numeros atuais: `make imagem` (resultados do hardware) e depois
`make doc` (precisa do LibreOffice; as bibliotecas estao em `doc/requirements.txt`).
Os numeros de recursos e Fmax vem de uma sintese no Quartus Prime 20.1 para a
Cyclone IV E EP4CE115 (DE2-115), feita fora do fluxo do projeto.

## Detalhes do GHDL com cocotb 2.x

O `tb/run.py` usa o runner do cocotb. Com o GHDL: o `--std=08` vai em `build_args` e
em `test_args`; `test_args` tambem leva `--workdir` com a biblioteca compilada; opcoes
de simulacao como `--vcd=` vao em `plusargs`, que ficam depois do nome do topo.
