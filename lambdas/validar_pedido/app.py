def lambda_handler(event, context):
    itens = event.get("itens")
    if not isinstance(itens, list) or not itens:
        raise ValueError("Pedido inválido: informe ao menos um item.")

    pedido = dict(event)
    pedido["pedido_status"] = "VALIDADO"
    return pedido
