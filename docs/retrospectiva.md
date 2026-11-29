# Retrospectiva

> O que decidimos, o que deu mais trabalho e o que faríamos diferente no compilador e na máquina
> virtual da MiniLang.

- [Linha do tempo](#linha-do-tempo)
- [Decisões](#decisões)
- [Dificuldades](#dificuldades)
- [Possíveis melhorias](#possíveis-melhorias)

---

## Linha do tempo

O repositório é o mesmo desde o primeiro trabalho da disciplina, e cada entrega serviu de base para
a seguinte.

| Etapa | O que foi construído |
| :--- | :--- |
| **Trabalho 01** | Analisador léxico. A primeira versão reconhecia com expressões regulares e foi trocada por um lexer manual com cursor, que lê o fonte símbolo a símbolo |
| **Trabalho 02** | Analisador sintático: gramática, parser descendente recursivo, expressões com precedência, comandos e os nós da AST |
| **Atividades** | Extensões `if`, `while` e `for`, blocos, o tipo `bool` e os operadores lógicos |
| **Trabalho final** | Análise semântica, representação intermediária, bytecode, máquina virtual, integração e documentação |

O trabalho final foi dividido em fases, uma para cada etapa da figura do enunciado.

---

## Decisões

### Organização

| Decisão | Motivo |
| :--- | :--- |
| **Uma pasta por etapa** | `lexical`, `syntax`, `semantic`, `ir` e `codegen` seguem a ordem da figura do enunciado, então dá para achar cada parte pelo nome da etapa |
| **`bytecode` como único pacote compartilhado** | O compilador grava o artefato e a VM lê. A VM não importa mais nada do compilador, e um teste confere isso |
| **Classes base em vez de código repetido** | O `Cursor` juntou o `peek`/`advance`/`match` que estava duplicado no lexer e no parser. O `Visitor` é usado pela análise semântica e pelo gerador de RI |
| **Poucos programas de exemplo, completos** | Os casos da seção G ficaram em um teste de aceitação, e `examples/` tem programas inteiros (fatorial, Fibonacci, primos, MDC) |

### Compilador

| Decisão | Motivo |
| :--- | :--- |
| **Lexer direto** | A tabela de classes léxicas do Trabalho 01 fazia sentido lá, onde cada classe precisava da definição formal ao lado. Aqui ela só acrescentava uma volta entre o lexer e as funções de reconhecimento |
| **Anotações nos próprios nós** | A análise semântica grava `symbol`, `type` e `scope` nos nós da AST, em vez de manter tabelas separadas |
| **Tipo `ERRO`** | Uma expressão que já teve erro relatado devolve `ERRO`, e quem recebe não relata de novo. É o que faz `z = y + 1;` dar dois diagnósticos e não três |
| **Um temporário por operação na RI** | Gera mais `STORE` e `LOAD` que o necessário, mas deixa a tradução para bytecode quase mecânica |
| **Duas passagens para os saltos** | A primeira emite as instruções com o rótulo no lugar do destino; a segunda troca os rótulos pelos índices |
| **`for` mantido como extensão** | Ele vira os mesmos rótulos e saltos do `while`, então não precisou de instrução nova na VM |

### Máquina virtual

| Decisão | Motivo |
| :--- | :--- |
| **Bytecode em JSON** | Fácil de ler, de conferir à mão e de escrever direto nos testes da VM |
| **Instrução inválida é erro de execução** | A leitura do artefato só confere a estrutura. Quem acusa um opcode desconhecido é a VM, que sabe o índice da instrução e a posição no fonte |
| **`main.py` não lê `.bc` do disco** | Ele serializa o artefato da compilação atual e entrega direto à VM, então um erro de compilação nunca executa um bytecode antigo |

---

## Dificuldades

A maior parte das dificuldades veio de implementar à mão o que normalmente uma biblioteca resolve.
Isso ajudou a entender o que acontece por baixo de cada etapa, mas deixou a implementação mais
longa e com mais casos de borda para cuidar.

| O que foi feito à mão | No lugar de | Onde complicou |
| :--- | :--- | :--- |
| **Varredura do fonte** | `re`, `split`, `isdigit` | Foi preciso definir o alfabeto e os predicados (`is_digit`, `is_ident_start`), garantir o maior lexema (`<=` antes de `<`, `==` antes de `=`) e só consultar as palavras reservadas depois de ler o identificador inteiro, para `ANDx` continuar sendo identificador |
| **Linha e coluna** | um gerador de lexer | Cada símbolo consumido atualiza a posição, inclusive os descartados. O CRLF tem que contar como uma quebra só, e sem usar `replace` no texto |
| **Parser** | um gerador de parser | A precedência saiu de um método por nível da gramática. A associatividade à esquerda virou um laço, e os níveis de comparação aceitam um operador só: `1 < 2 == true` é válido, `1 < 2 < 3` não |
| **Tabela de símbolos** | - | Sombreamento, blocos irmãos e uso antes da declaração dependem da ordem em que os escopos abrem e fecham. Além disso, um erro não pode gerar outro em cascata |
| **Execução** | `eval`, `exec` | Sem interpretar a AST, tudo teve que virar instrução: os desvios do `if` e do `while` viraram rótulos, e os rótulos viraram índices |
| **Tipos na VM** | os tipos do Python | Em Python `True` é um `int`, então `1 + true` funcionaria sem reclamar. A VM compara com `type()` para manter `int` e `bool` separados |
| **Divisão inteira** | o operador `//` | O `//` arredonda para baixo (`-7 // 2` dá `-4`) e a MiniLang trunca em direção a zero (`-3`). A conta é feita com os valores absolutos e o sinal é ajustado depois |
| **Diagnóstico de execução** | - | Para a divisão por zero apontar a linha e a coluna do fonte, a posição do operador teve que atravessar a RI e o bytecode até o mapa de origem |

Outros pontos que deram trabalho:

- **Testar a VM sozinha.** Para ela não depender do compilador nem nos testes, o bytecode de cada
  caso é escrito à mão.
- **Recursão.** O parser e os percursos da AST são recursivos, e uma expressão muito longa ou muito
  aninhada estourava a pilha do Python. Passou a virar diagnóstico.
- **Fim de linha no repositório.** O exemplo que testa CRLF precisa chegar com CRLF em qualquer
  máquina, sem o git converter.

---

## Possíveis melhorias

| Onde | Melhoria |
| :--- | :--- |
| **Parser** | Continuar a análise depois do primeiro erro sintático, para mostrar mais de um por vez |
| **Geração de código** | Reaproveitar temporários, ou gerar o bytecode sem passar toda expressão pela memória |
| **Bytecode** | Um formato binário, menor que o JSON |
| **Máquina virtual** | Escrever a saída a cada `print`, em vez de só no fim da execução |
