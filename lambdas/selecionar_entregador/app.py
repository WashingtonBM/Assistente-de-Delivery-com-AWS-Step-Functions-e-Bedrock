def lambda_handler(event, context):
    pedido = dict(event)
    pedido["entregador"] = "Carlos"
    return pedido
