# posicional

[![CI](https://github.com/demeskta/posicional/actions/workflows/ci.yml/badge.svg)](https://github.com/demeskta/posicional/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)](./LICENSE)

Leitura e escrita de **arquivos de largura fixa** — CNAB, retorno de processadora, extrato de
folha, integração com mainframe — a partir de um layout declarativo.

Sem dependências. Python 3.10+.

## O problema

Arquivo posicional é o formato que o sistema financeiro brasileiro não abandonou. Cada linha tem
largura fixa e cada campo mora numa faixa de posições:

```
1000042MARIA SILVA    000001234520260820
│└─┬──┘└──────┬──────┘└────┬───┘└──┬───┘
│  │          │            │       └── vencimento, posições 33-40, AAAAMMDD
│  │          │            └────────── valor, posições 23-32, 2 decimais implícitos
│  │          └─────────────────────── nome, posições 8-22
│  └────────────────────────────────── código, posições 2-7
└───────────────────────────────────── tipo de registro
```

O parser que quase todo mundo escreve na primeira vez é este:

```python
codigo = int(linha[1:7])
nome = linha[7:22].strip()
valor = int(linha[22:32]) / 100
```

Funciona — até o dia em que a instituição publica a versão 7 da especificação e move um campo três
posições para a direita. Aí começa a caçada por fatias de string espalhadas pelo código, e cada uma
que passar despercebida vira dado errado em produção, silenciosamente.

## A ideia

**Layout é dado, não código.** As posições ficam num JSON. Mudou a especificação, você edita o
JSON e roda os testes.

```python
from posicional import carregar_layout, ler

layout = carregar_layout("exemplos/cobranca_retorno.json")

for _, registro in ler("retorno.txt", layout):
    print(registro["nome_sacado"], registro["valor_pago"])
```

O layout em JSON, na notação 1-based e inclusiva das especificações de banco:

```json
{
  "nome": "detalhe_cobranca",
  "largura": 120,
  "base_1": true,
  "discriminador": [0, 1],
  "valor_discriminador": "1",
  "campos": [
    { "nome": "agencia",      "de": 2,   "ate": 6,   "tipo": "num", "obrigatorio": true },
    { "nome": "nome_sacado",  "de": 49,  "ate": 88,  "tipo": "texto", "sensivel": true },
    { "nome": "valor_pago",   "de": 102, "ate": 112, "tipo": "decimal", "decimais": 2 },
    { "nome": "data_ocorrencia", "de": 113, "ate": 120, "tipo": "data", "formato_data": "%d%m%Y" }
  ]
}
```

## O que a biblioteca resolve

**Valida o layout antes de encostar no arquivo.** Campo que estoura a largura declarada, campos que
se sobrepõem, nome duplicado, decimal sem casas — tudo isso é erro de digitação na hora de converter
a especificação, e todos param na construção do `Layout`. Descobrir agora é infinitamente melhor do
que descobrir com dado trocado depois.

**Dinheiro em `Decimal`, nunca em `float`.** As últimas N casas são a parte decimal, por convenção
do formato. `float` rende diferença de centavo na conciliação — e conciliação com diferença de
centavo custa um dia de trabalho de alguém.

**Erro com coordenada.** Toda falha diz linha e campo:

```
ErroDeCampo: linha 517, campo 'agencia': esperava apenas dígitos (valor bruto: '00AB4')
```

**Roteia por discriminador.** Arquivo com header, detalhe e trailer é o caso normal, não a exceção.
Passe uma lista de layouts e cada linha vai para o seu.

**Escreve, além de ler.** A mesma definição gera arquivo — o que serve para envio e, principalmente,
para gerar massa sintética.

## Massa sintética

```bash
python exemplos/gerar_massa.py 500 > retorno.txt
```

Quem trabalha com arquivo de banco não pode versionar arquivo de verdade: ele tem nome, documento e
valor de gente real. Poder fabricar um arquivo que respeita o layout é o que permite desenvolver,
testar e demonstrar sem carregar dado de ninguém. O campo `sensivel` no layout marca o que nunca
deve aparecer em log ou relatório.

## Detalhes que custaram um teste cada

- **Data zerada vira `None`.** `00000000` é como praticamente todo layout diz "sem data".
- **`latin-1` por padrão.** É o que sai de mainframe brasileiro; UTF-8 quebra em cedilha.
- **Linha vazia é pulada, largura errada é erro.** Filler no fim do arquivo é normal; linha truncada
  no transporte não é.
- **O discriminador é escrito por último.** O tipo de registro costuma ser também um campo declarado;
  se o chamador não informar esse valor, o campo vazio apagaria a marca e a linha sairia sem rota.
- **Lacunas são visíveis.** `layout.lacunas` mostra os trechos que nenhum campo cobre — normalmente
  filler, às vezes um campo que você esqueceu de mapear.

## Testes

```bash
python -m venv .venv && ./.venv/Scripts/pip install -e ".[dev]"
python -m pytest
```

## Licença

MIT — veja [LICENSE](./LICENSE).
