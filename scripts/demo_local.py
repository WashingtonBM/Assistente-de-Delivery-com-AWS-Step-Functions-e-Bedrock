import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lambdas.processar_pagamento.app import lambda_handler as processar_pagamento
from lambdas.selecionar_entregador.app import lambda_handler as selecionar_entregador
from lambdas.validar_pedido.app import lambda_handler as validar_pedido


def run_demo(event):
    pedido = validar_pedido(event, None)
    pedido = processar_pagamento(pedido, None)
    pedido = selecionar_entregador(pedido, None)

    cliente = pedido.get("cliente")
    if not cliente:
        raise ValueError("O campo 'cliente' é obrigatório para gerar a mensagem.")

    pedido["mensagem_cliente"] = (
        "[SIMULAÇÃO LOCAL: Step Functions e Bedrock não foram chamados] "
        f"Olá, {cliente}! Seu pedido foi validado, o pagamento foi simulado "
        f"como aprovado e {pedido['entregador']} foi selecionado para a entrega."
    )
    return pedido


def main():
    exemplo = {
        "cliente": "Ana",
        "itens": [{"nome": "Pizza", "quantidade": 1}],
    }
    resultado = run_demo(exemplo)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
