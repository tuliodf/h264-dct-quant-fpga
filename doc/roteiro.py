DURACAO = "15 a 18 minutos + perguntas"

DICAS = [
    "Fale olhando para a plateia; use o slide como apoio, não como leitura.",
    "Os números em destaque (12 ciclos, 4 ciclos por bloco, 0 divergências, 56,7 MHz) são os que a "
    "banca vai lembrar: repita-os com calma.",
    "Nos slides 4, 5 e 9, aponte na figura enquanto fala (o caminho dos dados, a seta de latência).",
    "Se o tempo apertar, encurte os slides 6 e 8 (larguras e tabela de testes): eles ficam no relatório.",
    "No Impress, use o Console do Apresentador (Apresentação → Opções da apresentação → ativar o "
    "console): estas falas aparecem lá como notas, só para você.",
]

EXEMPLO = {
    "posicao": "pixel (468, 248) do cameraman: a borda clara/escura do casaco",
    "qp": 28,
    "pixels": [[254, 238, 96, 41], [255, 210, 71, 35], [255, 169, 56, 32], [248, 117, 44, 30]],
    "x": [[126, 110, -32, -87], [127, 82, -57, -93], [127, 41, -72, -96], [120, -11, -84, -98]],
    "Y": [[103, 2215, 149, -60], [439, 138, -365, -341], [-15, -61, 7, 62], [72, 19, -50, -33]],
    "Z": [[1, 22, 2, 0], [4, 1, -3, -2], [0, 0, 0, 0], [1, 0, 0, 0]],
    "W": [[256, 7040, 512, 0], [1280, 400, -960, -800], [0, 0, 0, 0], [320, 0, 0, 0]],
    "R": [[130, 104, -37, -90], [120, 71, -54, -100], [125, 31, -64, -95], [115, -2, -81, -105]],
    "rec": [[255, 232, 91, 38], [248, 199, 74, 28], [253, 159, 64, 33], [243, 126, 47, 23]],
    "erro": [[1, -6, -5, -3], [-7, -11, 3, -7], [-2, -10, 8, 1], [-5, 9, 3, -7]],
}

PROCESSO = [
    ("1. Da imagem aos blocos",
     "A imagem é uma matriz de pixels de 8 bits (0 = preto, 255 = branco). Ela é cortada em blocos de "
     "4×4 pixels, em ordem de leitura (da esquerda para a direita, de cima para baixo). A imagem "
     "cameraman, de 512×512, vira 128 × 128 = 16.384 blocos. Cada bloco é processado sozinho, do "
     "mesmo jeito. No exemplo, usamos o bloco na {posicao}: à esquerda o fundo claro (≈ 250), à "
     "direita o casaco escuro (≈ 35)."),
    ("2. Nível DC no zero: x = pixel − 128",
     "Antes da transformada, subtrai-se 128 de cada pixel. Assim os valores ficam centrados no zero, "
     "na faixa [−128, 127], que cabe em 9 bits com sinal. No codec real, o que entra na transformada "
     "é o resíduo (pixel − predição); aqui, sem predição, o “−128” faz esse papel e garante a mesma "
     "faixa de valores. Na saída, soma-se 128 de volta."),
    ("3. A entrada por colunas e o butterfly",
     "O circuito recebe uma COLUNA do bloco por ciclo de clock. A primeira coluna do exemplo é "
     "[126, 127, 127, 120]. O butterfly calcula primeiro somas e diferenças dos pares espelhados: "
     "s0 = 126 + 120 = 246, s1 = 127 + 127 = 254, d0 = 126 − 120 = 6, d1 = 127 − 127 = 0. Depois: "
     "y0 = s0 + s1 = 500, y1 = 2·d0 + d1 = 12, y2 = s0 − s1 = −8, y3 = d0 − 2·d1 = 6. Só somas e um "
     "deslocamento (o “2·” é um fio deslocado). Esse resultado vai para a memória de transposição."),
    ("4. A segunda passada e os coeficientes Y",
     "Depois de 4 colunas, a memória está cheia. Ela é lida na outra direção e passa pelo segundo "
     "butterfly. Como entramos com as colunas, sai uma LINHA de Y por ciclo. O bloco inteiro vira os "
     "16 coeficientes Y. O Y[0][0] = 103 é o DC (média do bloco, deslocada). O maior valor, "
     "Y[0][1] = 2215, mede a variação horizontal lenta: o bloco é claro à esquerda e escuro à "
     "direita, e é exatamente isso que esse coeficiente detecta. Os coeficientes de alta frequência "
     "(canto inferior direito) são pequenos."),
    ("5. Quantização (QP 28)",
     "Com QP = 28: QP mod 6 = 4 e ⌊QP/6⌋ = 4, então qbits = 15 + 4 = 19 e f = 2^19/3 = 174.762. O "
     "passo efetivo (Qstep) é 16. Cada coeficiente usa o MF da sua classe: A (linha e coluna pares) "
     "= 8192, B (ambas ímpares) = 3355, C (o resto) = 5243. Exemplo: Z[0][0] = (103 · 8192 + "
     "174.762) ≫ 19 = 1. O resultado Z tem 8 zeros em 16 posições, e os valores são pequenos (o "
     "maior é 22). É isso que custa poucos bits na codificação de entropia. Esta é a ÚNICA etapa "
     "com perda: o arredondamento joga fora a parte fracionária."),
    ("6. Desquantização",
     "Para reconstruir, W = Z · V ≪ ⌊QP/6⌋, com V da classe: A = 16, B = 25, C = 20, e ≪ 4 "
     "(multiplicar por 16). Exemplo: W[0][0] = 1 · 16 · 16 = 256; W[0][1] = 22 · 20 · 16 = 7040. Os "
     "zeros continuam zero: aquela informação se perdeu."),
    ("7. Transformada inversa e saída",
     "A inversa faz as linhas primeiro e depois as colunas, com deslocamentos de um bit (≫1, a divisão por 2), e divide "
     "por 64 arredondando: (x + 32) ≫ 6. Sai uma coluna por ciclo. Soma-se 128 e satura-se em 0..255 "
     "(valores abaixo de 0 viram 0, acima de 255 viram 255). O bloco reconstruído fica a no máximo 11 "
     "níveis de cinza do original (PSNR de 32,2 dB só neste bloco), e a borda continua no lugar."),
    ("8. O tempo no circuito",
     "Tudo isso acontece em linha de montagem (pipeline): enquanto uma coluna está sendo "
     "transformada, a quantização trabalha na linha anterior, e a inversa em outra. Entra uma coluna "
     "por ciclo e sai uma coluna por ciclo; a primeira coluna reconstruída sai 12 ciclos depois da "
     "primeira que entrou (DCT 4 + quantização 1 + desquantização 1 + IDCT 5 + saída 1). Em regime, "
     "sai um bloco a cada 4 ciclos."),
    ("9. Como sabemos que está certo",
     "O testbench em Python (cocotb) manda os mesmos blocos para o circuito simulado no GHDL e para o "
     "golden model, e compara os 16 valores de Z e os 16 pixels reconstruídos de cada bloco, bit a "
     "bit. Qualquer diferença derruba o teste e mostra posição, esperado e obtido. Foram mais de 130 "
     "mil blocos, em todos os 52 QPs, sem nenhuma divergência."),
]

SLIDES = [
    {
        "titulo": "Capa",
        "tempo": "30 s",
        "mostrar": "Só o título.",
        "fala": [
            "Bom dia. Meu nome é Túlio, e vou apresentar a implementação em FPGA de duas etapas do "
            "codificador de vídeo H.264: a transformada inteira 4×4 e a quantização.",
            "Além do hardware, vou mostrar como ele foi verificado: com testbenches em Python, usando "
            "cocotb, simulação no GHDL e formas de onda no GTKWave, comparando tudo com uma "
            "referência em software.",
        ],
        "termos": [
            ("FPGA", "Field-Programmable Gate Array: chip com blocos lógicos e ligações configuráveis. "
                     "Você descreve um circuito, e a ferramenta o “monta” dentro do chip. Diferente de "
                     "um processador, o FPGA executa o circuito em hardware, com muitas operações em "
                     "paralelo."),
            ("DCT", "Discrete Cosine Transform (transformada discreta do cosseno). Reescreve um bloco "
                    "de pixels como uma soma de padrões de frequência (do liso ao mais detalhado). Em "
                    "imagens naturais, quase toda a informação fica em poucos coeficientes, o que "
                    "permite comprimir."),
            ("DCT inteira 4×4", "A versão do H.264: uma aproximação da DCT que usa só números "
                                "inteiros (±1 e ±2), aplicada a blocos de 4×4 pixels. Evita "
                                "multiplicações e garante que todo decodificador obtenha exatamente "
                                "o mesmo resultado."),
            ("H.264 / AVC", "Padrão de compressão de vídeo (ITU-T H.264, também chamado MPEG-4 AVC), "
                            "usado em Blu-ray, streaming e videoconferência."),
            ("Quantização", "Divide os coeficientes por um passo e arredonda. É onde a compressão "
                            "acontece de fato, e a única etapa que perde informação."),
            ("Verificação funcional", "Checar, por simulação, se o circuito faz o que deveria, "
                                      "comparando suas saídas com uma referência."),
            ("cocotb", "Biblioteca para escrever testbenches em Python; controla o simulador e lê e "
                       "escreve os sinais do circuito."),
            ("GHDL", "Simulador de VHDL livre."),
            ("GTKWave", "Visualizador de formas de onda livre: mostra como cada sinal muda ao longo "
                        "do tempo."),
        ],
        "perguntas": [],
    },
    {
        "titulo": "Motivação e objetivo",
        "tempo": "1 min 30 s",
        "mostrar": "Os três números da direita, um de cada vez.",
        "fala": [
            "Codificar vídeo é repetir as mesmas contas muitas vezes. Um quadro Full HD, no formato "
            "4:2:0 usado em vídeo, tem 194.400 blocos de 4×4 pixels. A 30 quadros por segundo, são "
            "5,8 milhões de blocos por segundo passando pela transformada.",
            "No H.264, cada bloco de resíduo passa por transformada, quantização e codificação de "
            "entropia. E o codificador também precisa reconstruir o bloco, com a desquantização e a "
            "transformada inversa, para usar como referência na predição dos próximos blocos.",
            "Um FPGA é atraente para isso porque permite paralelismo e pipeline: várias contas ao "
            "mesmo tempo, e várias etapas trabalhando em blocos diferentes, como numa linha de "
            "montagem.",
            "O objetivo foi implementar em VHDL a transformada e a quantização, validar contra uma "
            "referência em software e avaliar correção, efeito do QP e desempenho. Adiantando o "
            "resultado: os 52 valores de QP foram verificados, sem nenhuma divergência.",
        ],
        "termos": [
            ("Quadro (frame)", "Uma imagem do vídeo. 30 quadros/s = 30 imagens por segundo."),
            ("Full HD / 1080p", "Resolução de 1920 × 1080 pixels."),
            ("4:2:0", "Formato de cor do vídeo: a luminância (brilho, Y) tem resolução cheia, e as "
                      "duas crominâncias (cor, Cb e Cr) têm metade da resolução na horizontal e na "
                      "vertical. Daí 1920×1080/16 = 129.600 blocos de brilho + 2 × 32.400 de cor = "
                      "194.400 blocos."),
            ("Bloco 4×4", "Pedaço de 4 × 4 = 16 pixels, a unidade da transformada do H.264."),
            ("Resíduo", "Diferença entre o bloco real e a predição dele (feita a partir de blocos "
                        "vizinhos ou do quadro anterior). Codifica-se só o que a predição errou."),
            ("Transformada", "Mudança de representação: de pixels para coeficientes de frequência. "
                             "Não perde nada; só reorganiza a informação."),
            ("Codificação de entropia", "Etapa final que transforma os coeficientes em bits, "
                                        "gastando menos bits nos valores frequentes (principalmente "
                                        "o zero). No H.264: CAVLC ou CABAC."),
            ("Desquantização / transformada inversa", "O caminho de volta: reconstroem o bloco a "
                                                      "partir dos coeficientes quantizados."),
            ("Por que o codificador reconstrói", "A predição do decodificador usa blocos "
                                                 "reconstruídos (com as perdas). Se o codificador "
                                                 "usasse os originais, os dois divergiriam e o erro "
                                                 "se acumularia (drift)."),
            ("Paralelismo", "Fazer várias operações ao mesmo tempo, em circuitos separados."),
            ("Pipeline", "Linha de montagem: o trabalho é dividido em estágios, e cada estágio "
                         "processa um dado diferente a cada ciclo."),
            ("Vazão (throughput)", "Quantos blocos o circuito completa por unidade de tempo."),
            ("Latência", "Quanto tempo um dado leva da entrada até a saída."),
            ("VHDL", "Linguagem de descrição de hardware, usada para descrever o circuito."),
            ("QP (Quantization Parameter)", "Parâmetro de 0 a 51 que controla a quantização: QP "
                                            "alto = passo grande = mais compressão e menos "
                                            "qualidade. O passo dobra a cada +6 no QP."),
            ("Referência em software", "Programa que calcula o resultado esperado; aqui é o golden "
                                       "model em Python."),
        ],
        "perguntas": [
            ("Por que 4×4 e não 8×8, como no JPEG?",
             "O H.264 usa 4×4 como transformada básica: blocos pequenos se adaptam melhor a "
             "resíduos de predição, que já são pequenos e cheios de bordas, e reduzem o efeito de "
             "anéis (ringing). O perfil High acrescenta a 8×8, que fica como trabalho futuro."),
        ],
    },
    {
        "titulo": "Transformada inteira e quantização do H.264",
        "tempo": "2 min",
        "mostrar": "A matriz à esquerda; depois as duas fórmulas da direita.",
        "fala": [
            "À esquerda, a transformada. A DCT real usa cossenos, números irracionais. O H.264 "
            "substitui por esta matriz Cf, que só tem ±1 e ±2. O bloco transformado é "
            "Y = Cf · X · Cf transposta.",
            "Multiplicar por 1 ou por 2 em hardware é só soma e deslocamento de um bit, sem "
            "multiplicador. E a transformada é separável: aplica-se uma transformada 1D nas linhas e "
            "outra nas colunas, cada uma feita por um butterfly de dois estágios com 8 somadores.",
            "Essa matriz não é exatamente a DCT: as linhas têm tamanhos diferentes. O H.264 não "
            "corrige isso na transformada; a escala que falta vai para dentro da quantização.",
            "À direita, a quantização intra. Para não dividir, multiplica-se o módulo do "
            "coeficiente por um fator inteiro MF, soma-se f para arredondar e desloca-se qbits bits "
            "para a direita. MF depende da posição do coeficiente, em três classes A, B e C, e do "
            "QP módulo 6.",
            "A desquantização multiplica por V e desloca à esquerda. O padrão escolheu MF e V de "
            "modo que o produto MF·V seja quase constante, o que dá ganho 1 na ida e volta. A "
            "inversa usa ±1 e ±½, obrigatoriamente linhas primeiro, e termina dividindo por 64 com "
            "arredondamento.",
        ],
        "termos": [
            ("Cf", "Matriz da transformada direta do H.264 (f de forward): linhas [1 1 1 1], "
                   "[2 1 −1 −2], [1 −1 −1 1], [1 −2 2 −1]."),
            ("Y = Cf·X·Cfᵀ", "Transformada 2D: multiplicar à esquerda transforma as colunas, à "
                             "direita (pela transposta) transforma as linhas. X é o bloco de "
                             "entrada, Y o bloco de coeficientes."),
            ("Transposta (ᵀ)", "Trocar linhas por colunas de uma matriz."),
            ("Deslocamento (shift)", "Mover os bits para a esquerda (×2 por posição) ou para a "
                                     "direita (÷2). Em hardware, é só ligar o fio uma posição ao "
                                     "lado: custo zero."),
            ("Separável", "A transformada 2D pode ser feita como 1D nas linhas e depois 1D nas "
                          "colunas. Reduz as contas e permite reutilizar o mesmo bloco 1D."),
            ("Butterfly (borboleta)", "Estrutura que calcula a transformada 1D com somas e "
                                      "diferenças de pares espelhados (x0 com x3, x1 com x2). O "
                                      "desenho dos cruzamentos lembra asas de borboleta."),
            ("Somador", "Circuito que soma (ou subtrai) dois números."),
            ("DCT real / escala", "A DCT de verdade é ortonormal (todas as linhas com tamanho 1). Na "
                                  "matriz inteira, as linhas têm normas 4 e 10; esse fator de escala "
                                  "é corrigido na quantização, sem custo extra."),
            ("Intra / inter", "Intra: bloco predito a partir do mesmo quadro. Inter: a partir de "
                              "outro quadro. Mudam o arredondamento (f = 1/3 ou 1/6 do passo)."),
            ("MF", "Multiplication Factor: fator inteiro que substitui a divisão pelo passo de "
                   "quantização, já incluindo a escala da transformada."),
            ("qbits", "Quantos bits deslocar à direita: 15 + ⌊QP/6⌋."),
            ("f", "Valor somado antes do deslocamento para arredondar: 2^qbits/3 no intra. Um f "
                  "menor que meio cria uma “zona morta” maior em volta do zero, zerando mais "
                  "coeficientes pequenos."),
            ("⌊ ⌋ (piso)", "Parte inteira de uma divisão, arredondando para baixo."),
            ("Classes A, B, C", "Tipos de posição no bloco 4×4: A = linha e coluna pares; B = as "
                                "duas ímpares; C = o resto. Cada classe tem sua escala, e por isso "
                                "seu MF e V."),
            ("QP mod 6", "Resto da divisão do QP por 6. As tabelas têm 6 valores; a cada 6 QPs só "
                         "muda o deslocamento (o passo dobra)."),
            ("V", "Fator da desquantização, também por classe e QP mod 6."),
            ("MF·V ≈ constante / ganho 1", "O que a quantização encolhe, a desquantização devolve "
                                           "na mesma proporção: sem a perda do arredondamento, o "
                                           "bloco voltaria igual."),
            ("Inversa ±1 e ±½", "A matriz inversa usa metades, feitas com deslocamento de 1 bit à "
                                "direita (≫1)."),
            ("Linhas primeiro", "Na inversa, a ordem importa: o ≫1 arredonda, e arredondar em "
                                "ordens diferentes dá resultados diferentes (em ~15% dos blocos). O "
                                "padrão manda fazer as linhas primeiro."),
            ("(x + 32) ≫ 6", "Divide por 64 arredondando para o inteiro mais próximo."),
            ("≫ / ≪", "Deslocamento de bits à direita / à esquerda."),
        ],
        "perguntas": [
            ("Por que não usar a DCT real com ponto fixo?",
             "Custaria multiplicadores e, pior, cada decodificador arredondaria de um jeito. Como o "
             "quadro seguinte é predito do anterior, o erro se acumularia (drift). Com inteiros "
             "exatos, todos os decodificadores obtêm os mesmos bits."),
        ],
    },
    {
        "titulo": "Arquitetura do codec4x4",
        "tempo": "1 min 30 s",
        "mostrar": "Percorra a figura da esquerda para a direita, com o dedo ou o ponteiro.",
        "fala": [
            "Esta é a arquitetura, organizada nos módulos que a proposta previa: entrada, "
            "transformação, quantização, saída e controle.",
            "Entra uma coluna de 4 pixels por ciclo. A entrada subtrai 128. A transformada direta, "
            "dct4x4, entrega uma linha de coeficientes por ciclo. Ela passa pela quantização, quant4, "
            "e pela desquantização, dequant4, e entra na transformada inversa, idct4x4. Na saída, "
            "soma-se 128 de novo e satura-se o resultado.",
            "Sobre cada seta está a largura do dado: 9 bits na entrada, 15 depois da transformada, "
            "12 depois da quantização, 16 depois da desquantização e 14 depois da inversa. Embaixo "
            "de cada bloco, quantos ciclos ele leva: no total, 12 ciclos de latência.",
            "A entrada tem handshake: in_valid diz que há dado, in_ready diz que o circuito pode "
            "receber. E os coeficientes quantizados Z também saem, para medirmos a compressão. Em "
            "regime, o circuito termina um bloco a cada 4 ciclos.",
        ],
        "termos": [
            ("codec4x4", "Nome do módulo de topo do projeto: a cadeia inteira de um bloco 4×4."),
            ("Módulo", "Bloco de hardware com entradas e saídas definidas (entity em VHDL)."),
            ("Ciclo de clock", "Um período do relógio do circuito; os registradores atualizam a cada "
                               "borda de subida."),
            ("Handshake in_valid / in_ready", "Protocolo de entrada: o dado é transferido no ciclo "
                                              "em que os dois estão em 1. Permite que a fonte pause "
                                              "sem perder dados."),
            ("p − 128 / +128, sat.", "Nível DC no zero na entrada; volta e saturação em 0..255 na "
                                     "saída."),
            ("Saturação", "Limitar o valor à faixa válida: abaixo de 0 vira 0, acima de 255 vira 255."),
            ("dct4x4 / idct4x4", "Transformada direta e inversa 2D."),
            ("quant4 / dequant4", "Quantização e desquantização de uma linha (4 valores) por ciclo."),
            ("Ping-pong", "Dois bancos de memória: enquanto um é lido, o outro é escrito. Mantém um "
                          "bloco a cada 4 ciclos sem parar."),
            ("Z exposto", "Os coeficientes quantizados saem do circuito, para medir zeros e "
                          "entropia, que é o que a codificação de entropia usaria."),
            ("Bits (largura)", "Quantos bits cada fio tem; define a faixa de valores que cabe nele."),
            ("Controle", "Sinais que coordenam o fluxo: validade, índices de linha e coluna, QP."),
        ],
        "perguntas": [
            ("E se a saída não puder receber?",
             "Nesta versão, a saída não tem sinal de “pronto” (out_ready): quem recebe precisa "
             "aceitar uma coluna por ciclo. Para uma interface com contrapressão, seria preciso um "
             "FIFO na saída."),
        ],
    },
    {
        "titulo": "Ideia-chave: entrar com as colunas",
        "tempo": "1 min 30 s",
        "mostrar": "A coluna de caixas à direita, de cima para baixo.",
        "fala": [
            "Esta é a principal decisão de projeto. A transformada inversa exige receber as linhas "
            "primeiro, porque o deslocamento de um bit (a divisão por 2) arredonda e a ordem muda o resultado.",
            "Só que uma transformada 2D com memória de transposição naturalmente entrega colunas do "
            "resultado. O caminho óbvio seria pôr uma terceira memória de transposição entre a "
            "quantização e a inversa.",
            "A saída foi usar a linearidade da transformada direta: transformar o bloco transposto "
            "dá o resultado transposto. Então, se entrarmos com as colunas de X, a transformada "
            "entrega as linhas de Y.",
            "A quantização e a desquantização trabalham linha a linha, e as linhas de W seguem "
            "direto para a inversa, na ordem certa. Resultado: não precisamos da terceira memória, "
            "e a saída volta em colunas, coerente com a entrada.",
        ],
        "termos": [
            ("Transposição", "Gravar por linha e ler por coluna (ou vice-versa)."),
            ("Memória de transposição", "Os registradores que guardam o resultado da primeira "
                                        "passada da transformada para lê-lo na outra direção."),
            ("Linear", "Uma operação em que transformar a soma é somar as transformadas, sem "
                       "arredondamentos. A direta é linear; a inversa não (por causa do ≫1)."),
            ("Xᵀ, Yᵀ", "O bloco de entrada e o de coeficientes, transpostos. Cf·Xᵀ·Cfᵀ = Yᵀ."),
            ("W", "Coeficientes desquantizados, a entrada da inversa."),
            ("X'", "O bloco reconstruído (resíduo), saída da inversa."),
        ],
        "perguntas": [
            ("Isso funcionaria com a inversa no lugar da direta?",
             "Não: a inversa tem arredondamentos (≫1), então não é linear, e trocar a ordem "
             "muda o resultado. O truque só vale do lado da transformada direta."),
            ("Quanto se economiza?",
             "Uma memória de transposição da inversa tem 2 bancos × 16 posições × 18 bits = 576 "
             "registradores, além da lógica de controle."),
        ],
    },
    {
        "titulo": "Larguras de bits provadas pelo modelo de referência",
        "tempo": "1 min",
        "mostrar": "A tabela, linha a linha; depois os tópicos da direita.",
        "fala": [
            "Em hardware, cada fio tem um número fixo de bits. Se um valor não couber, ele dá a "
            "volta e o resultado fica errado sem aviso.",
            "Por isso as larguras foram provadas pelo golden model, percorrendo os 52 QPs. E não "
            "só com blocos aleatórios: com o pior caso construído de cada coeficiente, com os "
            "pixels nos extremos e o sinal escolhido para que todas as parcelas se somem.",
            "A tabela mostra o maior valor encontrado em cada ponto, quantos bits ele exige e "
            "quantos o RTL usa: sempre com folga.",
            "Além disso, a própria simulação confere duas coisas em tempo real: que W cabe em 16 "
            "bits e que a transformada inversa nunca recusa uma linha.",
        ],
        "termos": [
            ("Largura de bits", "Quantos bits um sinal tem. Com sinal (complemento de 2), n bits "
                                "guardam de −2^(n−1) a 2^(n−1) − 1; por exemplo, 9 bits vão de "
                                "−256 a 255."),
            ("Pico |valor|", "O maior valor absoluto observado naquele ponto do circuito."),
            ("Estouro (overflow)", "Quando o valor não cabe nos bits disponíveis e “dá a volta” "
                                   "(por exemplo, 255 + 255 em 9 bits vira −2)."),
            ("Pior caso construído", "Bloco escolhido de propósito para levar um coeficiente ao "
                                     "máximo. Blocos aleatórios quase nunca chegam lá."),
            ("Golden model / modelo de referência", "Programa em Python que faz exatamente as "
                                                    "mesmas contas do hardware, só com inteiros, "
                                                    "e dá o resultado esperado."),
            ("RTL (Register Transfer Level)", "A descrição do circuito em VHDL, no nível de "
                                              "registradores e operações entre eles."),
        ],
        "perguntas": [],
    },
    {
        "titulo": "Verificação funcional com cocotb",
        "tempo": "1 min 30 s",
        "mostrar": "A figura, seguindo as setas.",
        "fala": [
            "Para verificar, usei cocotb, em que o testbench é escrito em Python. Ele controla o "
            "simulador GHDL pela interface VPI: escreve nas entradas, espera bordas do clock e lê "
            "as saídas.",
            "A diferença importante: o testbench chama o golden model diretamente. Não há arquivos "
            "de estímulos e respostas gravados antes; qualquer bloco ou imagem pode ser testado na "
            "hora.",
            "O driver envia os dados respeitando o handshake, e os monitores remontam os blocos a "
            "partir das linhas e colunas que saem. Depois, a comparação é bit a bit: se algo "
            "diferir, o relatório mostra a posição, o valor esperado e o obtido.",
            "A simulação também grava as formas de onda em VCD, que abrimos no GTKWave.",
        ],
        "termos": [
            ("Testbench", "Ambiente que gera estímulos para o circuito e confere as respostas. Não "
                          "vira hardware."),
            ("VPI", "Verilog Procedural Interface: interface padrão para programas externos "
                    "acessarem um simulador. O GHDL a oferece, e o cocotb a usa."),
            ("DUV / DUT", "Design Under Verification / Test: o circuito sendo testado (aqui, o "
                          "codec4x4)."),
            ("Estímulos", "Os dados de entrada aplicados ao circuito."),
            ("Driver", "Parte do testbench que coloca os dados nas entradas, seguindo o protocolo."),
            ("Monitor", "Parte do testbench que observa as saídas e reconstrói os resultados."),
            ("Bit a bit", "Igualdade exata, sem tolerância."),
            ("VCD", "Value Change Dump: arquivo de texto com todas as mudanças de valor dos sinais "
                    "durante a simulação."),
        ],
        "perguntas": [
            ("Como garantir que o golden model está certo?",
             "Ele foi conferido contra o produto de matrizes (20.000 blocos) e contra o exemplo "
             "numérico publicado no livro do Richardson. A mesma inversa foi comparada com o código "
             "do FFmpeg no projeto anterior, com 40.000 blocos e 0 divergências."),
        ],
    },
    {
        "titulo": "Testes e cobertura",
        "tempo": "1 min",
        "mostrar": "A tabela; depois o quadro laranja.",
        "fala": [
            "Estes são os testes. As unidades de quantização e desquantização foram testadas "
            "sozinhas, em todos os 52 QPs. O circuito completo passou por casos de canto, como "
            "blocos lisos, xadrez, listras e impulsos, por blocos aleatórios em todos os QPs, por "
            "pausas na entrada, por um teste de desempenho e pela imagem completa em 7 QPs.",
            "No total, mais de 130 mil blocos comparados bit a bit, sem nenhuma divergência.",
            "Mas um teste que nunca falha pode não testar nada. Por isso injetei uma falha: troquei "
            "a tabela MF da classe B pela da classe C. Os testes de unidade e os quatro testes do "
            "codec falharam, apontando as posições erradas. Ou seja, os testes de fato pegam erros.",
        ],
        "termos": [
            ("Cobertura", "Quanto das situações possíveis os testes exercitam."),
            ("Casos de canto", "Entradas extremas ou especiais, onde bugs costumam aparecer: tudo 0, "
                               "tudo 255, alternâncias, impulsos (um pixel aceso), piores casos."),
            ("Aleatórios (com semente)", "Blocos sorteados, mas sempre os mesmos a cada execução "
                                         "(semente fixa), para que uma falha possa ser repetida."),
            ("Pausas", "Ciclos em que a entrada não manda dado; testa se o circuito espera sem "
                       "avançar sozinho."),
            ("Teste de desempenho", "Confere a latência (12 ciclos) e o número exato de ciclos, para "
                                    "detectar regressões de velocidade."),
            ("Divergência", "Diferença entre hardware e referência."),
            ("Injeção de falha", "Estragar o circuito de propósito para ver se os testes percebem."),
        ],
        "perguntas": [],
    },
    {
        "titulo": "Formas de onda (GHDL → VCD)",
        "tempo": "1 min",
        "mostrar": "Linha in_valid, depois os *_valid descendo, e a seta laranja.",
        "fala": [
            "Aqui está o circuito funcionando, nas formas de onda da simulação. No alto, as colunas "
            "de pixels entrando, uma por ciclo.",
            "Descendo, as linhas de Y, Z e W aparecem, cada uma um ciclo depois da anterior, e os "
            "índices de linha percorrem 0, 1, 2, 3.",
            "A seta laranja mostra a latência: a primeira coluna reconstruída sai 12 ciclos depois "
            "da primeira que entrou. A partir daí, sai uma coluna por ciclo, sem lacunas.",
        ],
        "termos": [
            ("Forma de onda", "Gráfico do valor de cada sinal ao longo do tempo."),
            ("*_valid", "Sinal de 1 bit que diz que o dado ao lado é válido naquele ciclo."),
            ("y_row / out_col", "Índice da linha de Y que está saindo e da coluna reconstruída."),
            ("Regime", "Depois que a linha de montagem encheu: o ritmo estável de um bloco a cada 4 "
                       "ciclos."),
        ],
        "perguntas": [],
    },
    {
        "titulo": "Efeito do QP na imagem cameraman",
        "tempo": "1 min 30 s",
        "mostrar": "As duas curvas; depois três linhas da tabela (QP 0, 28, 51).",
        "fala": [
            "Com o circuito validado, passamos uma imagem real, a cameraman, de 512 por 512 pixels, "
            "em 7 valores de QP.",
            "A curva azul é a qualidade, medida pela PSNR: cai de 66 dB no QP 0 para 21 dB no QP 51. "
            "A laranja é a quantidade de informação, em bits por pixel: cai de 5,2 para 0,13. Ao "
            "mesmo tempo, a fração de coeficientes zerados sobe de 23% para 96%.",
            "Na faixa usada em vídeo, de QP 22 a 34, a qualidade fica entre 42 e 32 dB, com 4 a 11 "
            "vezes menos informação que os 8 bits por pixel da imagem original.",
            "As linhas vêm do golden model em todos os QPs, e os pontos, do hardware: eles caem "
            "exatamente sobre as linhas, porque o resultado é idêntico.",
        ],
        "termos": [
            ("cameraman", "Imagem de teste clássica em processamento de imagens, em tons de cinza, "
                          "512 × 512."),
            ("PSNR", "Peak Signal-to-Noise Ratio: 10 · log10(255² / MSE), em dB. Quanto maior, mais "
                     "fiel. Acima de 40 dB é quase imperceptível; 30–35 dB é qualidade típica de "
                     "vídeo; abaixo de 25 dB os defeitos são evidentes. Cada +6 dB corresponde a "
                     "metade do erro."),
            ("MSE", "Erro quadrático médio: a média dos quadrados das diferenças entre original e "
                    "reconstruída."),
            ("dB (decibel)", "Escala logarítmica usada para razões."),
            ("bits/pixel (entropia de Z)", "Estimativa de quantos bits um codificador de entropia "
                                           "ideal gastaria por pixel, calculada pela entropia dos "
                                           "valores de Z em cada posição. A imagem original tem 8."),
            ("Entropia", "Medida da quantidade mínima de informação: −Σ p·log2(p). Valores que se "
                         "repetem muito (como o zero) custam pouco."),
            ("Coeficientes nulos", "Fração de Z que vale zero. Zeros são baratíssimos para "
                                   "codificar."),
        ],
        "perguntas": [
            ("Por que estimar com entropia e não com o CAVLC real?",
             "A entropia é o limite teórico de um codificador ideal e dá uma comparação justa entre "
             "QPs. O CAVLC real fica como trabalho futuro."),
        ],
    },
    {
        "titulo": "Imagens reconstruídas pelo hardware",
        "tempo": "1 min",
        "mostrar": "As quatro imagens, da esquerda para a direita.",
        "fala": [
            "Estas são as imagens reconstruídas pelo hardware. Em QP 22 é difícil ver diferença. "
            "Em QP 34 as perdas aparecem nas bordas e nas texturas finas, como a grama.",
            "Em QP 51 aparecem os quadradinhos de 4×4, o chamado blocking: muitos blocos ficaram só "
            "com o coeficiente DC, ou seja, viraram blocos lisos. O H.264 atenua isso com o filtro "
            "de deblocking, que fica depois da transformada inversa e não fez parte deste trabalho.",
        ],
        "termos": [
            ("Blocking", "Defeito em que os blocos 4×4 ficam visíveis, porque cada bloco perdeu "
                         "seus detalhes de forma independente."),
            ("Filtro de deblocking", "Filtro do H.264 que suaviza as fronteiras entre blocos depois "
                                     "da reconstrução."),
            ("Coeficiente DC", "Y[0][0], proporcional à média do bloco. Os demais são os AC "
                               "(detalhes)."),
            ("Bordas e texturas finas", "Regiões de alta frequência, que mais dependem dos "
                                        "coeficientes que a quantização zera."),
        ],
        "perguntas": [],
    },
    {
        "titulo": "Desempenho e recursos",
        "tempo": "1 min 30 s",
        "mostrar": "A última linha da tabela; depois os três números da direita.",
        "fala": [
            "Para medir frequência e recursos, sintetizei o circuito no Quartus para a Cyclone IV "
            "da placa DE2-115.",
            "O codec inteiro usa 2.639 elementos lógicos, cerca de 2% do chip, 1.249 registradores "
            "e 16 multiplicadores embutidos. A frequência máxima é de 56,7 MHz, no modelo mais "
            "pessimista de temperatura.",
            "O caminho crítico está na quantização: a multiplicação, a soma de f e o deslocamento "
            "acontecem num único ciclo. As transformadas sozinhas chegam a 133 e 101 MHz.",
            "Mesmo assim, a 56,7 MHz são 14,2 milhões de blocos por segundo: 2,4 vezes o que um "
            "vídeo 1080p a 30 quadros por segundo precisa.",
        ],
        "termos": [
            ("Cyclone IV E / DE2-115", "Família de FPGAs da Intel (EP4CE115) e a placa didática que "
                                       "a usa."),
            ("Quartus", "Ferramenta da Intel que sintetiza o VHDL, posiciona e roteia no chip e "
                        "calcula o timing."),
            ("Síntese", "Transformar a descrição VHDL em portas e registradores do FPGA."),
            ("Elemento lógico (LE)", "A célula básica da Cyclone IV: uma tabela de 4 entradas (LUT) "
                                     "mais um registrador."),
            ("Registrador", "Flip-flop que guarda um bit entre bordas de clock."),
            ("Multiplicador embutido de 9 bits", "Bloco de multiplicação dedicado do chip; dois "
                                                 "formam um de 18×18."),
            ("Fmax", "Maior frequência de clock em que o circuito funciona sem erro de timing."),
            ("Modelo lento, 85 °C", "Condição mais pessimista (chip lento, quente, tensão baixa) "
                                    "usada na análise de timing."),
            ("Caminho crítico", "O caminho de lógica mais lento entre dois registradores; define a "
                                "Fmax."),
            ("— na tabela", "quant4 e dequant4 isolados não têm caminho entre dois registradores "
                            "internos (a entrada não é registrada), então não há Fmax próprio."),
            ("M/s", "Milhões por segundo."),
        ],
        "perguntas": [
            ("Como subir a Fmax?",
             "Dividindo a quantização em dois estágios de pipeline: multiplicar num ciclo e "
             "deslocar no seguinte. A latência sobe 1 ciclo e a vazão continua a mesma."),
            ("Por que usar o Quartus se o projeto é só GHDL e GTKWave?",
             "A proposta pede frequência e recursos, que só a síntese dá. Foi uma medição "
             "complementar, fora do fluxo de simulação."),
        ],
    },
    {
        "titulo": "Conclusões e trabalhos futuros",
        "tempo": "1 min",
        "mostrar": "As duas colunas.",
        "fala": [
            "Para concluir: a cadeia completa foi implementada em VHDL, com um bloco a cada 4 "
            "ciclos e 12 ciclos de latência. A entrada por colunas eliminou uma memória de "
            "transposição. A verificação com cocotb, chamando o golden model, comparou mais de 130 "
            "mil blocos sem divergências, e a falha injetada foi detectada. E o efeito do QP foi "
            "medido numa imagem real.",
            "Como próximos passos: o pipeline na quantização para subir a frequência; as "
            "transformadas de Hadamard dos DCs e a 8×8 do perfil High; a codificação de entropia "
            "CAVLC para medir a taxa real; a validação na placa; e a estimativa de energia a partir "
            "da atividade de chaveamento da simulação.",
        ],
        "termos": [
            ("Hadamard dos DCs", "Transformada extra do H.264 aplicada aos 16 coeficientes DC de um "
                                 "macrobloco intra 16×16 (e aos 4 DCs de cada croma), com só ±1."),
            ("Transformada 8×8 / perfil High", "Transformada maior, de um perfil mais avançado do "
                                               "H.264."),
            ("CAVLC", "Context-Adaptive Variable-Length Coding: a codificação de entropia mais "
                      "simples do H.264."),
            ("Atividade de chaveamento", "Quantas vezes os sinais mudam de valor; determina a "
                                         "potência dinâmica do circuito."),
        ],
        "perguntas": [],
    },
    {
        "titulo": "Encerramento",
        "tempo": "15 s",
        "mostrar": "—",
        "fala": [
            "Obrigado. Todo o projeto é reproduzível com quatro comandos: make venv, make teste, "
            "make imagem e make ondas, usando só ferramentas livres. Fico à disposição para "
            "perguntas.",
        ],
        "termos": [
            ("make", "Ferramenta que executa sequências de comandos definidas no Makefile do "
                     "projeto."),
        ],
        "perguntas": [
            ("Qual foi a maior dificuldade?",
             "Garantir a ordem dos dados entre a transformada direta e a inversa sem uma memória "
             "extra, resolvida pela entrada por colunas; e garantir que os testes realmente "
             "detectam erros, o que motivou a injeção de falhas."),
        ],
    },
]

def nota(i):
    s = SLIDES[i]
    partes = [f"[{s['tempo']}] Mostrar: {s['mostrar']}", ""] + s["fala"]
    if s["termos"]:
        partes += ["", "Termos: " + "; ".join(t for t, _ in s["termos"])]
    return "\n".join(partes)
