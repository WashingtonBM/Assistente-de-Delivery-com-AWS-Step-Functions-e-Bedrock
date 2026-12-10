import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


class StreamlitAppTests(unittest.TestCase):
    def test_submitted_order_uses_individual_item_quantities(self):
        app = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()
        app.text_input[0].set_value("Ana")
        for item, quantity in (("Pizza", 2), ("Hambúrguer", 1)):
            widget = next(
                field for field in app.number_input if field.label == item
            )
            widget.set_value(quantity)
        app.button[0].click().run()

        self.assertFalse(app.exception)
        result = app.session_state["ultimo_pedido"]
        self.assertEqual(
            result["itens"],
            [
                {"nome": "Pizza", "quantidade": 2},
                {"nome": "Hambúrguer", "quantidade": 1},
            ],
        )
        self.assertIn("não foram chamados", result["mensagem_cliente"])


if __name__ == "__main__":
    unittest.main()
