# Arquitetura

## Componentes

- **AWS Step Functions** coordena as tarefas em sequência e passa a saída de cada etapa como entrada da próxima.
- **AWS Lambda** implementa validação, pagamento simulado, seleção simulada de entregador e geração de mensagem.
- **Amazon Bedrock Runtime** recebe a solicitação de geração de texto na etapa final.

## Sequência

1. `ValidarPedido` exige uma lista não vazia em `itens` e marca o pedido como `VALIDADO`.
2. `ProcessarPagamento` marca o pagamento como `APROVADO` (simulação).
3. `SelecionarEntregador` atribui `Carlos` (simulação).
4. `GerarStatus` chama o modelo Bedrock e adiciona `mensagem_cliente` ao pedido.

As chamadas a Lambda usam a integração otimizada `arn:aws:states:::lambda:invoke`; `OutputPath` remove o envelope da resposta para que cada etapa receba o objeto do pedido.

## Segurança e limitações

O template concede à máquina de estados permissão para invocar somente as quatro funções criadas pelo projeto. A função de geração recebe permissão `bedrock:InvokeModel` para o modelo indicado pelo parâmetro `BedrockModelId`. A execução requer credenciais AWS e um modelo habilitado na região escolhida. Nenhuma credencial deve ser armazenada no repositório.

Este exemplo não integra gateway de pagamento, banco de dados, notificações ou despacho real. O identificador do modelo pode exigir ajuste conforme a disponibilidade e o acesso da conta AWS.
