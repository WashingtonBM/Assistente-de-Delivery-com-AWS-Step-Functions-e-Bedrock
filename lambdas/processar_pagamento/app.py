def lambda_handler(event, context):
    pedido = dict(event)
    pedido["pagamento"] = "APROVADO"
    return pedido
