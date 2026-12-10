import importlib.util
import os
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]


def load_lambda(name, relative_path):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validar_pedido = load_lambda("validar_pedido", "lambdas/validar_pedido/app.py")
processar_pagamento = load_lambda(
    "processar_pagamento", "lambdas/processar_pagamento/app.py"
)
selecionar_entregador = load_lambda(
    "selecionar_entregador", "lambdas/selecionar_entregador/app.py"
)
gerar_status = load_lambda("gerar_status", "lambdas/gerar_status/app.py")
demo_local = load_lambda("demo_local", "scripts/demo_local.py")


class DeliveryLambdaTests(unittest.TestCase):
    def test_validation_rejects_missing_or_empty_items(self):
        for event in ({}, {"itens": []}, {"itens": "pizza"}):
            with self.subTest(event=event), self.assertRaises(ValueError):
                validar_pedido.lambda_handler(event, None)

    def test_pipeline_preserves_input_and_adds_order_status(self):
        event = {"itens": [{"nome": "Pizza"}]}

        validated = validar_pedido.lambda_handler(event, None)
        paid = processar_pagamento.lambda_handler(validated, None)
        assigned = selecionar_entregador.lambda_handler(paid, None)

        self.assertNotIn("pedido_status", event)
        self.assertEqual(assigned["pedido_status"], "VALIDADO")
        self.assertEqual(assigned["pagamento"], "APROVADO")
        self.assertEqual(assigned["entregador"], "Carlos")

    def test_status_uses_bedrock_and_returns_message_with_order(self):
        class FakeBody:
            def read(self):
                return b'{"content":[{"type":"text","text":"Seu pedido est\\u00e1 a caminho!"}]}'

        invoke_model = Mock(return_value={"body": FakeBody()})
        fake_bedrock = Mock(invoke_model=invoke_model)

        with patch.dict(os.environ, {"BEDROCK_MODEL_ID": "model-id"}):
            with patch.object(gerar_status.boto3, "client", return_value=fake_bedrock):
                result = gerar_status.lambda_handler(
                    {"cliente": "Ana", "entregador": "Carlos"}, None
                )

        self.assertEqual(result["mensagem_cliente"], "Seu pedido está a caminho!")
        self.assertEqual(result["entregador"], "Carlos")
        self.assertEqual(invoke_model.call_args.kwargs["modelId"], "model-id")

    def test_status_rejects_missing_required_fields(self):
        with self.assertRaises(ValueError):
            gerar_status.lambda_handler({"cliente": "Ana"}, None)

    def test_local_demo_runs_without_aws_and_marks_simulated_message(self):
        event = {
            "cliente": "Ana",
            "itens": [{"nome": "Pizza", "quantidade": 1}],
        }

        result = demo_local.run_demo(event)

        self.assertNotIn("pedido_status", event)
        self.assertEqual(result["pagamento"], "APROVADO")
        self.assertEqual(result["entregador"], "Carlos")
        self.assertIn("não foram chamados", result["mensagem_cliente"])


if __name__ == "__main__":
    unittest.main()
