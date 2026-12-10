import json
import os

import boto3


def lambda_handler(event, context):
    cliente = event.get("cliente")
    entregador = event.get("entregador")
    if not cliente or not entregador:
        raise ValueError("Os campos 'cliente' e 'entregador' são obrigatórios.")

    prompt = (
        "Gere uma mensagem amigável e breve para o cliente sobre seu pedido de delivery. "
        f"Cliente: {cliente}. Entregador: {entregador}. "
        "Não invente informações sobre prazo ou localização."
    )
    response = boto3.client("bedrock-runtime").invoke_model(
        modelId=os.environ["BEDROCK_MODEL_ID"],
        contentType="application/json",
        accept="application/json",
        body=json.dumps(
            {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 200,
                "messages": [
                    {
                        "role": "user",
                        "content": [{"type": "text", "text": prompt}],
                    }
                ],
            }
        ),
    )
    result = json.loads(response["body"].read())
    message = result["content"][0]["text"]

    pedido = dict(event)
    pedido["mensagem_cliente"] = message
    return pedido
