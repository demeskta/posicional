"""Gera um arquivo sintético a partir do layout de exemplo.

    python exemplos/gerar_massa.py 500 > retorno.txt

Existe porque quem trabalha com arquivo de banco não pode versionar arquivo de
verdade: ele tem nome, documento e valor de gente real. Massa sintética que
respeita o layout resolve — dá para desenvolver, testar e demonstrar sem
carregar dado de ninguém.
"""

from __future__ import annotations

import random
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from posicional import carregar_layout, escrever_linha  # noqa: E402

NOMES = ["MARIA SOUZA", "JOAO PEREIRA", "ANA LIMA", "CARLOS ANTUNES", "BEATRIZ ROCHA"]


def main() -> None:
    quantidade = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    layout = carregar_layout(Path(__file__).parent / "cobranca_retorno.json")
    hoje = date.today()

    for i in range(1, quantidade + 1):
        valor = Decimal(random.randrange(5_000, 500_000)) / 100
        pago = valor if random.random() > 0.2 else Decimal("0.00")
        print(
            escrever_linha(
                layout,
                {
                    "agencia": random.randrange(1, 9999),
                    "conta": random.randrange(1, 10**9),
                    "nosso_numero": f"{i:015d}",
                    "documento": f"DOC{i:06d}",
                    "nome_sacado": random.choice(NOMES),
                    "valor_titulo": valor,
                    "valor_pago": pago,
                    "data_ocorrencia": hoje - timedelta(days=random.randrange(0, 30)),
                },
            )
        )


if __name__ == "__main__":
    main()
