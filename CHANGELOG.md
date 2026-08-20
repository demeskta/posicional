# Changelog

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e o versionamento é [SemVer](https://semver.org/lang/pt-BR/).

## [0.1.0] — 2026-08-20

Primeira versão.

### Adicionado

- `Layout` e `Campo` com validação na construção: campo fora da largura declarada, campos
  sobrepostos, nome duplicado e decimal sem casas param antes de qualquer leitura.
- Notação 1-based via `Campo.de_posicao_1`, para transcrever especificação de banco sem
  converter índice na cabeça.
- Leitura com `ler` e `ler_linha`, tipos `texto`, `num`, `decimal` e `data`.
- Escrita com `escrever` e `escrever_linha`, incluindo geração de massa sintética.
- Roteamento de header, detalhe e trailer por discriminador.
- Erros com coordenada: `ErroDeCampo` e `LarguraIncorreta` reportam linha e campo.
- `Layout.lacunas`, que aponta os trechos da linha sem campo mapeado.
