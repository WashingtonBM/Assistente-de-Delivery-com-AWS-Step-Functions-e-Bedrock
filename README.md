# Assistente de Delivery com AWS Step Functions e Amazon Bedrock

Projeto demonstrativo de um fluxo de delivery orquestrado por AWS Step Functions. Funções AWS Lambda validam o pedido, simulam o pagamento e a seleção do entregador; uma última função usa o Amazon Bedrock para gerar uma mensagem ao cliente.

> **Aviso:** pagamento e seleção de entregador são simulações. Não use este projeto para processar pagamentos ou pedidos reais.

## Fluxo

`ValidarPedido → ProcessarPagamento → SelecionarEntregador → GerarStatus`

O fluxo recebe um JSON com `itens` e `cliente`. Um exemplo de entrada:

```json
{
  "cliente": "Ana",
  "itens": [
    { "nome": "Pizza", "quantidade": 1 }
  ]
}
```

O resultado contém os dados do pedido, o pagamento simulado, o entregador atribuído e `mensagem_cliente`, gerada pelo modelo configurado no Bedrock.

## Estrutura

```text
.
├── docs/arquitetura.md
├── lambdas/
│   ├── gerar_status/app.py
│   ├── processar_pagamento/app.py
│   ├── selecionar_entregador/app.py
│   └── validar_pedido/app.py
├── prompts/
│   ├── mensagem_cliente.txt
│   └── resumo_pedido.txt
├── scripts/demo_local.py
├── stepfunctions/delivery-workflow.asl.json
├── streamlit_app.py
├── template.yaml
├── requirements.txt
└── tests/
```

## Executar os testes

Requer Python 3.10+:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Demonstração sem conta AWS

Para executar uma simulação local do fluxo com o pedido de exemplo:

```bash
python scripts/demo_local.py
```

O script executa as funções locais de validação, pagamento simulado e seleção do entregador. A mensagem final é fixa e identificada como simulação: **não chama AWS Step Functions nem Amazon Bedrock**. Isso permite demonstrar a lógica do projeto sem credenciais ou custos AWS, mas não substitui capturas de uma execução real na Console.

Para abrir a interface gráfica local:

```bash
streamlit run streamlit_app.py
```

Informe o nome do cliente, escolha a quantidade de cada item e clique em **Simular pedido**. A tela mantém o último resultado visível, mostra cada etapa simulada e permite expandir os dados do pedido.

## Implantar na AWS

Pré-requisitos: AWS CLI configurada, AWS SAM CLI instalado e acesso à AWS. Na região escolhida, verifique também se o modelo Amazon Bedrock configurado está disponível e habilitado para sua conta.

```bash
sam validate --lint
sam build
sam deploy --guided
```

O parâmetro `BedrockModelId` permite escolher um modelo disponível na região. O padrão é `anthropic.claude-3-5-sonnet-20240620-v1:0`; confira o catálogo e a disponibilidade atuais do Bedrock antes da implantação.

Após a implantação, inicie uma execução da máquina de estados pela AWS Console ou pela AWS CLI, usando o ARN retornado como `DeliveryStateMachineArn`:

```bash
aws stepfunctions start-execution \
  --state-machine-arn "<DeliveryStateMachineArn>" \
  --input '{"cliente":"Ana","itens":[{"nome":"Pizza","quantidade":1}]}'
```

## Entrega do projeto

Para demonstrar a solução, apresente o repositório, a estrutura dos arquivos, uma execução do fluxo no Step Functions e a configuração/acesso ao modelo no Amazon Bedrock. O README documenta a arquitetura e como reproduzir os testes e a implantação.
