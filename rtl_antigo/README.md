# rtl_antigo: três variantes do RTL do codec4x4

O `rtl/` do projeto usa, no `dct4x4` e no `idct4x4`, uma memória de transposição
**ping-pong de registradores** (2 bancos 4×4). Aqui estão três alternativas com a
**mesma interface** do `codec4x4`. Por isso os testbenches cocotb de `tb/` rodam em
todas sem mudança, só escolhendo o RTL:

```bash
make teste RTL=v1        # ou v2, v3; vale tambem para codec, imagem, ondas e tudo
python tb/run.py codec --rtl v3
```

Cada pasta tem todos os arquivos do codec. Os que não mudaram são cópias do `rtl/`, e o `files.txt` dá a ordem de compilação.

## v1: RAM ping-pong + máquina de estados

| Arquivo | O que faz |
|---|---|
| `ram_sdp.vhd` | RAM 4 palavras, porta dupla simples, leitura registrada (`ramstyle "M9K"`) |
| `pingpong_fsm.vhd` | máquina de estados do ping-pong: `VAZIO`, `UM_CHEIO`, `DOIS_CHEIOS` |
| `transp_ram.vhd` | 2 bancos × 4 RAMs em diagonal + rotacionador, controlados pela FSM |
| `dct4x4.vhd`, `idct4x4.vhd` | butterfly das linhas → `transp_ram` → butterfly das colunas |

* **Máquina de estados.** O estado é quantos bancos estão cheios. Ele sobe quando a
  linha 3 é gravada (`enche`) e desce quando a coluna 3 é lida (`libera`). Em
  `UM_CHEIO`, se `enche` e `libera` acontecem juntos, o estado fica onde está.
  `in_ready = estado /= DOIS_CHEIOS` e `le = estado /= VAZIO`.
* **RAM em diagonal.** Uma RAM só acessa uma palavra por ciclo. Para gravar uma linha e
  ler uma coluna por ciclo, o elemento `(i, j)` vai para a RAM `(i + j) mod 4`, no
  endereço `i`.
* **Mesmo comportamento ciclo a ciclo do original.** A leitura registrada da RAM faz o
  papel do registrador de saída: latência de 12 ciclos e 1 bloco a cada 4 ciclos.

## v2: `dct4x4` com latência 8 (um butterfly compartilhado)

Só o `dct4x4.vhd` muda; o resto é igual ao `rtl/`. O original tem dois butterflies: um
transforma cada linha **enquanto ela chega** e o outro transforma as colunas na saída,
por isso a latência é 4. A v2 tem **um butterfly só**, usado duas vezes, e um banco
4×4. Uma máquina de 3 estados alterna:

```
        gravou a linha 3      transformou a linha 3
CARREGA ----------------> LINHAS ----------------> COLUNAS
   ^                                                  |
   +---------------- emitiu a coluna 3 ---------------+
```

| Estado | Bordas | `in_ready` | O que faz |
|---|---|---|---|
| `CARREGA` | 1–4 | 1 | grava as 4 linhas de X, cruas, no banco |
| `LINHAS` | 5–8 | 0 | lê a linha i, passa pelo butterfly, grava `P1 = X · Cfᵀ` no mesmo lugar |
| `COLUNAS` | 9–12 | 0 | lê a coluna j, passa pelo butterfly, registra em `y0..y3` |

* **Latência de 8 ciclos** no `dct4x4`: a 1ª linha é aceita na borda 1 e a 1ª coluna é
  registrada na borda 9. No codec, a latência fica **16**.
* **1 bloco a cada 12 ciclos**: o banco só recebe o próximo bloco depois de vazio.
* O butterfly único é de 12 bits, porque também serve às colunas. Na passada das
  linhas, o resultado volta a 12 bits sem perda (pico 6 × 256 < 2¹¹).

## v3: sem ping-pong (um banco só)

`dct4x4.vhd` e `idct4x4.vhd` têm um banco 4×4 de registradores e uma máquina de 2
estados:
* `ENCHENDO`: `in_ready = '1'`, grava as 4 linhas;
* `ESVAZIANDO`: `in_ready = '0'`, emite as 4 colunas.

O próximo bloco só entra depois que o anterior saiu todo, então a vazão cai para
**1 bloco a cada 8 ciclos**. A latência do 1º bloco continua 12. O `idct4x4` também tem
um banco só e nunca recusa linha: recebe 4 linhas a cada 8 ciclos e leva 4 para
esvaziar. O `assert` do `codec4x4` confere isso a cada ciclo.

## Resultados

Testes cocotb (`make teste` + `make imagem QPS="0 28 51"`): nas quatro versões, Z e a
imagem reconstruída são **bit a bit iguais** ao golden model em todos os testes, com os
52 QPs, pausas e o cameraman inteiro.

| | original (`rtl/`) | v1 (RAM + FSM) | v2 (1 butterfly) | v3 (sem ping-pong) |
|---|---|---|---|---|
| latência do `dct4x4` | 4 | 4 | **8** | 4 |
| latência do codec | 12 | 12 | **16** | 12 |
| vazão | 4 ciclos/bloco | 4 ciclos/bloco | **12 ciclos/bloco** | 8 ciclos/bloco |
| cameraman 512×512 | 65.547 ciclos | 65.547 ciclos | 196.615 ciclos | 131.079 ciclos |
| elementos lógicos (codec) | 2.623 | 2.393 | 2.460 | 2.070 |
| registradores (codec) | 1.195 | **177** | 1.052 | 733 |
| bits de RAM | 0 | 960 (16 M9K) | 0 | 0 |
| multiplicadores 9 bits | 16 | 16 | 16 | 16 |
| Fmax (Slow 1200 mV 85 °C) | 59,3 MHz | **38,3 MHz** | 58,6 MHz | 61,0 MHz |
| só o `dct4x4`: LEs / registradores | 425 / 401 | – | 373 / 258 | 283 / 230 |

Os números de síntese são do Quartus Prime Lite 21.1, Cyclone IV E EP4CE115F29C7
(DE2-115), com o `codec4x4` como topo, compilado fora do fluxo do projeto.

* **v1** troca 1.018 registradores por 16 blocos M9K, mas perde Fmax. No original a
  coluna sai de um registrador depois do butterfly. Na v1 o registrador é a leitura da
  RAM, então o caminho RAM → rotacionador → butterfly das colunas → multiplicador do
  `quant4` fica todo num ciclo (26 ns). Um registrador na saída do `dct4x4` e do
  `idct4x4` resolveria, ao custo de +1 ciclo de latência em cada um (14 no total).
* **v2** economiza menos do que parece. Compartilhar o butterfly tira 8 somadores, mas
  põe no lugar um multiplexador linha/coluna na entrada dele, a escolha entre X e o
  resultado na escrita do banco, e um butterfly de 12 bits em vez de um de 9. O
  `dct4x4` fica com 373 LEs, contra 283 da v3, que mantém os dois butterflies e só tira
  o segundo banco. E a v2 é a mais lenta por imagem (3× o original). Num bloco 4×4 o
  butterfly é barato demais para compensar compartilhar; isso valeria a pena num
  bloco 8×8 ou com multiplicadores (a DCT real).
* **v3** gasta menos lógica e registradores (um banco em vez de dois por transformada)
  e tem o mesmo Fmax do original, mas leva o dobro do tempo por imagem.
