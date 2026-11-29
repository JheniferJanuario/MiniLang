<div align="center">

# MiniLang

**Compilador para bytecode e máquina virtual de pilha**

Trabalho final - análise léxica, sintática e semântica, representação intermediária,
geração de bytecode e execução

</div>

---

| | |
| :--- | :--- |
| **Linguagem de implementação** | Python 3.10 ou superior, só com a biblioteca padrão |
| **Entrada** | arquivo-fonte `.min` da MiniLang estendida |
| **Artefato** | bytecode em JSON (`.bc`) |
| **Testes** | 539, com `pytest` |

## Sumário

- [Visão geral](#visão-geral)
- [Integrantes](#integrantes)
- [Ambiente e dependências](#ambiente-e-dependências)
- [Como usar](#como-usar)
- [Um programa, etapa por etapa](#um-programa-etapa-por-etapa)
- [A linguagem](#a-linguagem)
- [Formato do bytecode](#formato-do-bytecode)
- [Organização do código](#organização-do-código)
- [Testes e exemplos](#testes-e-exemplos)
- [Código reaproveitado](#código-reaproveitado)
- [Limitações](#limitações)

A retrospectiva do desenvolvimento está em [docs/retrospectiva.md](docs/retrospectiva.md).

---

## Visão geral

São dois programas independentes, ligados só pelo arquivo de bytecode:

```mermaid
flowchart LR
    fonte([programa.min])
    saida([saída])

    subgraph compilador [Compilador]
        direction LR
        lexer[Léxico] -->|tokens| parser[Sintático]
        parser -->|AST| semantico[Semântico]
        semantico -->|AST anotada| ri[Gerador de RI]
        ri -->|RI| codegen[Gerador de bytecode]
    end

    subgraph maquina [Máquina virtual]
        direction LR
        leitura[Leitura do artefato] --> execucao[Executor de instruções]
    end

    fonte --> lexer
    codegen --> bc[(programa.bc)]
    bc --> leitura
    execucao --> saida
```

- O **compilador** lê um `.min`, faz as três análises, gera a representação intermediária (RI) e
  traduz para bytecode.
- A **máquina virtual** lê o bytecode e executa. Não precisa do fonte, da AST nem de nenhum módulo
  do compilador.

> [!NOTE]
> A varredura do fonte é feita símbolo a símbolo, sem `re`, `split`, `isdigit` ou gerador de lexer.
> A VM executa instruções de bytecode: não usa `eval` nem `exec`, e não percorre a AST.

## Integrantes

| Integrante | Matrícula |
| :--- | :---: |
| Pedro Taiette Sato Librais | 2000373 |
| Thiago Henrique do Rego | 2002255 |
| Graziella Da Silva Bedani | 1991802 |
| Arthur Travensolo Guasques Morales | 2008838 |
| Leticia de Souza Silva | 1995853 |
| Marcos Gabriel de Paula Martins | 1997254 |
| Jhenifer Gonçalves Januário | 2019023 |

### Contribuições individuais

| Integrante | Contribuição |
| :--- | :--- |
| **Pedro** | Analisador léxico: alfabeto, classes léxicas e o lexer manual com cursor. Organização do projeto em pacotes por etapa, classes base `Cursor` e `Diagnostic` e formato do bytecode. Revisão e integração do código do grupo |
| **Thiago** | Primeiros testes automatizados e o fluxo do `main.py` com os diagnósticos. Suporte a `bool`, operadores lógicos e blocos no lexer e no parser, e o exemplo de erros semânticos |
| **Graziella** | Criação do parser e o catálogo da gramática, com os conjuntos FIRST e FOLLOW e a verificação da condição LL(1) |
| **Arthur** | Nós da AST e o visualizador textual da árvore. Classes base `Node`, `Expression` e `Visitor`, análise semântica (tabela de símbolos, escopos e tipos) e representação intermediária. Integração das etapas, os três comandos, programas de exemplo, testes de aceitação e documentação |
| **Leticia** | Comandos no parser: programa, lista de itens, declaração, atribuição e saída |
| **Marcos** | Esqueleto do parser, com o cursor de tokens e o diagnóstico de erro, e as extensões `if`, `while` e `for`. Gerador de bytecode, com a resolução dos saltos e o mapa de origem, e a máquina virtual de pilha |
| **Jhenifer** | Expressões aritméticas com associatividade à esquerda e os testes de precedência |

## Ambiente e dependências

| | |
| :--- | :--- |
| **Python** | 3.10 ou superior (desenvolvido com 3.12) |
| **Execução** | só a biblioteca padrão: `json`, `argparse`, `os` e `sys` |
| **Testes** | `pytest`, listado em `requirements.txt` |

```console
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

No Windows, o segundo comando é `.venv\Scripts\pip install -r requirements.txt`.
Todos os comandos deste README são executados na raiz do repositório.

## Como usar

### Compilar

```console
$ python compilador.py examples/validos/fatorial.min -o fatorial.bc
```

Grava o bytecode em `fatorial.bc`. Sem `-o`, o arquivo fica ao lado do fonte, com a extensão `.bc`.
Se houver erro de compilação, nenhum arquivo é gravado.

### Executar um bytecode

```console
$ python vm.py fatorial.bc
1
2
6
24
120
720
```

Só precisa do `.bc`. O fonte pode nem estar mais na máquina.

### Compilar e executar de uma vez

```console
$ python main.py examples/validos/fatorial.min
1
2
6
24
120
720
```

> [!NOTE]
> O `main.py` entrega à VM o bytecode da compilação que acabou de fazer e não lê nenhum `.bc` do
> disco. Um erro de compilação nunca executa um bytecode antigo que tenha sobrado na pasta.

### Quando há erro

Os diagnósticos saem na saída de erro, com a fase, a linha e a coluna:

```console
$ python main.py examples/invalidos/semantico.min
[semantica] 8:20: operador '+' exige int e int, encontrado int e bool
[semantica] 9:5: 'total' é int e a expressao atribuida é bool
[semantica] 11:7: 'acima' nao foi declarado
[semantica] 12:5: 'total' ja foi declarado em 1:5

$ python main.py examples/invalidos/execucao.min
0
[execucao] 6:12: divisao por zero (instrucao 8)
```

| Código de saída | Significado |
| :---: | :--- |
| `0` | sucesso |
| `1` | erro de compilação (léxico, sintático ou semântico) |
| `2` | erro de execução |

### Inspecionar as etapas

`compilador.py` e `main.py` aceitam as opções abaixo. No `main.py` as etapas saem na saída de
erro, para não se misturarem com o que o programa imprime.

| Opção | Mostra |
| :--- | :--- |
| `--tokens` | a sequência de tokens |
| `--ast` | a árvore sintática |
| `--simbolos` | a tabela de símbolos e a árvore anotada com símbolo, tipo e posição |
| `--ri` | a representação intermediária |
| `--bytecode` | a listagem do bytecode e os tipos da memória |
| `--tudo` | todas as anteriores |

### Rodar os testes

```console
$ python -m pytest
539 passed
```

## Um programa, etapa por etapa

O exemplo do enunciado, do fonte até a saída. É o conteúdo de `evidencias/`, gerado em uma única
compilação com `--tudo`.

```
int x;
x = 2 + 3 * 4;
print(x);
```

<details>
<summary><b>Tokens</b></summary>

```
KW_INT("int") 1:1
IDENT("x") 1:5
SEMICOLON(";") 1:6
IDENT("x") 2:1
ASSIGN("=") 2:3
INT_LITERAL("2") 2:5
PLUS("+") 2:7
INT_LITERAL("3") 2:9
STAR("*") 2:11
INT_LITERAL("4") 2:13
SEMICOLON(";") 2:14
KW_PRINT("print") 3:1
LPAREN("(") 3:6
IDENT("x") 3:7
RPAREN(")") 3:8
SEMICOLON(";") 3:9
EOF("") 4:1
```

</details>

<details>
<summary><b>AST anotada</b> - símbolo, tipo e posição de cada nó</summary>

```
Programa
|-- Declaracao(int x) [s0, int, 1:5]
|-- Atribuicao(x) [s0, int, 2:1]
|   +-- Binaria(+) [int, 2:7]
|       |-- Inteiro(2) [int, 2:5]
|       +-- Binaria(*) [int, 2:11]
|           |-- Inteiro(3) [int, 2:9]
|           +-- Inteiro(4) [int, 2:13]
+-- Saida [3:1]
    +-- Variavel(x) [s0, int, 3:7]
```

</details>

<details>
<summary><b>Representação intermediária</b></summary>

```
s0 = 0
t1 = 3 * 4
t2 = 2 + t1
s0 = t2
PRINT s0
```

`s0` é o símbolo de `x`; `t1` e `t2` são temporários.

</details>

<details>
<summary><b>Bytecode</b></summary>

```
PUSH_INT 0
STORE 0
PUSH_INT 3
PUSH_INT 4
MUL
STORE 1
PUSH_INT 2
LOAD 1
ADD
STORE 2
LOAD 2
STORE 0
LOAD 0
PRINT
HALT
```

A memória tem três posições do tipo `int`: `s0`, `t1` e `t2`, nessa ordem.

</details>

<details>
<summary><b>Saída da VM</b></summary>

```
14
```

</details>

Para gerar de novo:

```console
python compilador.py examples/validos/exemplo_enunciado.min -o evidencias/programa.bc --tudo > evidencias/etapas.txt
python vm.py evidencias/programa.bc > evidencias/saida.txt
```

## A linguagem

Tipos `int` e `bool`, declarações sem inicializador, atribuição, `print`, blocos, `if`/`else` e
`while`.

```
// Numeros primos ate 30
int n;
n = 2;

while (n <= 30) {
    bool primo;
    int divisor;
    primo = true;
    divisor = 2;

    while (primo AND divisor * divisor <= n) {
        if (n - (n / divisor) * divisor == 0) {
            primo = false;
        }
        divisor = divisor + 1;
    }

    if (primo) {
        print(n);
    }
    n = n + 1;
}
```

Operadores, da menor para a maior precedência:

| Operadores | Operandos | Resultado | Agrupamento |
| :--- | :--- | :---: | :--- |
| `OR` | bool | bool | à esquerda |
| `AND` | bool | bool | à esquerda |
| `==` `!=` | dois int ou dois bool | bool | um por nível |
| `<` `<=` `>` `>=` | int | bool | um por nível |
| `+` `-` | int | int | à esquerda |
| `*` `/` | int | int | à esquerda |

Uma variável começa em `0` ou `false` cada vez que a sua declaração é executada. `AND` e `OR`
sempre avaliam os dois operandos. A divisão inteira trunca em direção a zero.

<details>
<summary><b>Nomes da gramática</b> - enunciado e código</summary>

A gramática completa está no começo de `minilang/compiler/syntax/grammar.py`. Os não-terminais
estão em inglês, como o resto do código:

| Enunciado | Código |
| :--- | :--- |
| `Programa`, `ListaItens`, `Item` | `Program`, `ItemList`, `Item` |
| `Declaracao`, `Atribuicao`, `Saida`, `Bloco` | `Declaration`, `Assignment`, `Output`, `Block` |
| `Se`, `Senao`, `Enquanto` | `If`, `Else`, `While` |
| `Ou`, `E`, `Igual`, `Rel` | `Expression`, `Conjunction`, `Equality`, `Relational` |
| `Soma`, `Termo`, `Fator` | `Addition`, `Term`, `Factor` |

</details>

### Extensão: `for`

Fora do escopo obrigatório, mantivemos o `for` de uma atividade anterior:

```
for (int i; i < 3; i = i + 1) {
    print(i);
}
```

As três partes do cabeçalho são opcionais, e a variável declarada nele só existe dentro do laço.
O `for` é resolvido inteiro no compilador: vira os mesmos rótulos e saltos do `while`, sem
instrução nova na VM.

## Formato do bytecode

O artefato é um arquivo JSON com quatro campos:

| Campo | Conteúdo |
| :--- | :--- |
| `version` | versão do formato. Hoje `1`; a VM recusa qualquer outra |
| `instructions` | lista de instruções, cada uma `{"op": "NOME"}` ou `{"op": "NOME", "arg": valor}` |
| `memory_types` | um tipo (`"int"` ou `"bool"`) por posição de memória |
| `source_map` | uma entrada por instrução: `[linha, coluna]` do fonte, ou `null` |

```json
{
  "version": 1,
  "instructions": [{"op": "PUSH_INT", "arg": 2}, {"op": "PRINT"}, {"op": "HALT"}],
  "memory_types": [],
  "source_map": [[1, 1], [1, 1], null]
}
```

<details open>
<summary><b>Instruções</b></summary>

| Instrução | Argumento | Efeito |
| :--- | :---: | :--- |
| `PUSH_INT` | inteiro | empilha a constante |
| `PUSH_BOOL` | `true` ou `false` | empilha a constante |
| `LOAD` | posição | empilha uma cópia de `memória[posição]` |
| `STORE` | posição | desempilha e grava em `memória[posição]` |
| `ADD` `SUB` `MUL` `DIV` | - | int x int -> int. `DIV` trunca em direção a zero |
| `LT` `LE` `GT` `GE` | - | int x int -> bool |
| `EQ` `NE` | - | dois valores do mesmo tipo -> bool |
| `AND` `OR` | - | bool x bool -> bool |
| `JMP` | índice | a próxima instrução passa a ser a do índice |
| `JMP_FALSE` | índice | desempilha um bool; se for falso, salta |
| `PRINT` | - | desempilha e escreve uma linha |
| `HALT` | - | encerra a execução |

</details>

Nas binárias o operando direito sai primeiro da pilha, e o cálculo é sempre `esquerda op direita`.
Cada símbolo e cada temporário da RI ocupa uma posição de memória.

**Diagnósticos de execução.** A VM informa o índice da instrução e, quando o `source_map` tem, a
linha e a coluna do fonte:

| Diagnóstico | Quando acontece |
| :--- | :--- |
| divisão por zero | `DIV` com divisor `0` |
| instrução inválida | opcode desconhecido, ou argumento de tipo errado |
| posição inválida | posição de memória, destino de salto ou índice de instrução fora do intervalo |
| leitura de posição não escrita | `LOAD` antes de qualquer `STORE` na posição |
| tipos incompatíveis | operando ou valor gravado de tipo diferente do esperado |
| pilha insuficiente | instrução que precisa de mais valores do que a pilha tem |

## Organização do código

Uma pasta por etapa, na ordem da figura do enunciado. Os três comandos da raiz só leem os
argumentos e chamam o que está em `minilang/`.

```
compilador.py   vm.py   main.py
minilang/
|-- files.py                        leitura e gravacao de arquivo de texto
|-- compiler/
|   |-- compiler.py                 roda as fases em ordem (compile_source)
|   |-- inspection.py               as opcoes --tokens, --ast... e a impressao de cada etapa
|   |-- common/
|   |   |-- cursor.py               classe base de Lexer e Parser
|   |   +-- diagnostics.py          Diagnostic: fase, linha, coluna e mensagem
|   |-- lexical/
|   |   |-- alphabet.py             conjuntos de caracteres e os predicados (is_digit...)
|   |   |-- tokens.py               TokenType, Token, palavras reservadas e simbolos
|   |   +-- lexer.py                a varredura
|   |-- syntax/
|   |   |-- grammar.py              a gramatica e os operadores de cada nivel
|   |   |-- syntax_tree.py          Node, Expression e os nos da AST
|   |   |-- visitor.py              classe base de quem percorre a AST
|   |   |-- parser.py               descendente recursivo, um metodo por nao-terminal
|   |   +-- tree_printer.py         impressao da AST, simples ou anotada
|   |-- semantic/
|   |   |-- types.py                Type
|   |   |-- symbols.py              Symbol e Scope
|   |   +-- analyzer.py             vinculos, tipos, escopos e diagnosticos
|   |-- ir/
|   |   |-- instructions.py         operandos e registros da RI
|   |   +-- generator.py            AST anotada -> RI
|   +-- codegen/
|       +-- bytecode_generator.py   RI -> bytecode, com a resolucao dos saltos
|-- bytecode/
|   |-- opcodes.py                  os nomes das instrucoes
|   +-- artifact.py                 o artefato e a leitura e gravacao em JSON
+-- vm/
    |-- machine.py                  a maquina virtual
    |-- errors.py                   o diagnostico de execucao
    +-- runner.py                   executa um artefato e escreve o resultado
```

Três regras mantêm as partes separadas:

| Regra | Como aparece no código |
| :--- | :--- |
| **A VM só conhece o bytecode** | `minilang/vm/` importa apenas `minilang/bytecode/`. Um teste confere que carregar a VM não carrega nada do compilador |
| **Um cursor para o lexer e o parser** | `Cursor` guarda a sequência e o índice, com `peek`, `advance`, `check` e `match`. O `Lexer` anda sobre caracteres e o `Parser` sobre tokens |
| **Um jeito só de percorrer a AST** | `Visitor` tem um método por tipo de nó. O `SemanticAnalyzer` e o `IRGenerator` herdam dele, e cada nó chama o método certo no seu `accept` |

## Testes e exemplos

| Pasta | Testes | O que confere |
| :--- | :---: | :--- |
| `tests/lexical/` | 108 | tokens, posições, CRLF, TAB e símbolos inválidos |
| `tests/syntax/` | 109 | AST, precedência, associatividade e erros sintáticos |
| `tests/semantic/` | 44 | vínculos, tipos, escopos e posição dos diagnósticos |
| `tests/ir/` | 39 | forma textual da RI, rótulos e saltos |
| `tests/codegen/` | 69 | expansão da RI, saltos resolvidos e campos do artefato |
| `tests/bytecode/` | 13 | ida e volta do artefato em JSON |
| `tests/vm/` | 68 | cada instrução e cada diagnóstico, com bytecode escrito à mão |
| `tests/integration/` | 89 | os três comandos, os programas de `examples/` e a seção G do enunciado |

Os programas de `examples/` são executados pelo teste `tests/integration/test_examples.py`, que
compara a saída de cada um com o resultado esperado.

| Pasta | Programas |
| :--- | :--- |
| `examples/validos/` | `exemplo_enunciado`, `expressoes`, `fatorial`, `fibonacci`, `primos`, `mdc`, `escopos` e `extensoes` |
| `examples/fronteira/` | `vazio`, `blocos_vazios`, `formatacao` (CRLF, TAB e nomes como `ANDx`) e `limites` |
| `examples/invalidos/` | `lexico`, `sintatico`, `semantico` e `execucao`, um por fase |

A pasta `evidencias/` guarda `etapas.txt`, `programa.bc` e `saida.txt` de uma mesma compilação do
exemplo do enunciado. Um teste refaz a compilação e a execução e compara com o que está salvo.

## Código reaproveitado

| Origem | O que veio | O que mudou aqui |
| :--- | :--- | :--- |
| **Trabalho 01** - analisador léxico | `alphabet.py`, a contagem de linha e coluna e os métodos `identifier`, `number` e `line_comment` | A tabela de classes léxicas deu lugar a um `scan_token` direto e a dois dicionários em `tokens.py` |
| **Trabalho 02** - analisador sintático | O parser descendente recursivo, com um método por não-terminal e o tratamento de erro por `ParseError`, e os nós da AST com `label()` e `children()` | A comparação foi separada em igualdade e relacional, e os nós ganharam as classes base `Node` e `Expression` |
| **Atividades** | Blocos, `if`, `while` e `for`, e os programas `lexico`, `sintatico` e `semantico` de `examples/invalidos/` | Os exemplos foram renomeados e passaram a ter resultado esperado |
| **Testes** | Os casos de tokens e posições do lexer e os de expressões, programas e erros do parser | Mantidos e ampliados |

São novos neste trabalho as classes base `Cursor` e `Visitor`, a análise semântica, a RI, o gerador
de bytecode, a máquina virtual, os três comandos e os testes de integração.

## Limitações

- O parser para no primeiro erro sintático. Erros léxicos impedem a análise sintática, e qualquer
  erro de compilação impede a geração do bytecode.
- `for` é palavra reservada por causa da extensão, então não pode ser nome de variável.
- Não há operador unário: `-7` se escreve `0 - 7`.
- Não há verificação de overflow. Os inteiros são os do Python, sem limite de 32 bits.
- `AND` e `OR` sempre avaliam os dois operandos, como pede o enunciado.
- A saída do programa é escrita quando a execução termina (ou falha), não a cada `print`.
- A VM para depois de 1.000.000 de instruções, para um laço infinito não travar a execução.
- Aninhamento muito profundo é recusado com diagnóstico em vez de estourar a pilha do Python:
  perto de 75 níveis de parênteses, ou uma expressão com mais de 300 operadores em sequência.
- Cada símbolo inválido gera um diagnóstico léxico próprio: `@@@` produz três.
