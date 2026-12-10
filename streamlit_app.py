import sys
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from scripts.demo_local import run_demo


st.set_page_config(page_title="Assistente de Delivery", page_icon="🍕")
st.title("Assistente de Delivery")
st.caption("Demonstração local — não requer conta AWS.")
st.info(
    "Esta tela simula o fluxo. Não chama AWS Step Functions ou Amazon Bedrock; "
    "pagamento e seleção do entregador também são simulados."
)

with st.form("pedido"):
    cliente = st.text_input("Nome do cliente")
    itens_escolhidos = st.multiselect(
        "Itens do pedido",
        ["Pizza", "Hambúrguer", "Sushi", "Salada"],
    )
    quantidade = st.number_input("Quantidade de cada item", min_value=1, max_value=20)
    enviar = st.form_submit_button("Simular pedido")

if enviar:
    pedido = {
        "cliente": cliente.strip(),
        "itens": [
            {"nome": item, "quantidade": int(quantidade)}
            for item in itens_escolhidos
        ],
    }
    try:
        resultado = run_demo(pedido)
    except ValueError as error:
        st.error(str(error))
    else:
        st.success(f"Pedido {resultado['pedido_status'].lower()}!")
        st.write(f"**Pagamento:** {resultado['pagamento']}")
        st.write(f"**Entregador:** {resultado['entregador']}")
        st.info(resultado["mensagem_cliente"])
        with st.expander("Ver dados do pedido"):
            st.json(resultado)
