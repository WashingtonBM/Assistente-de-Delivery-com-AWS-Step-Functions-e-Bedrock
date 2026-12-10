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
    st.write("Selecione a quantidade de cada item:")
    menu = ["Pizza", "Hambúrguer", "Sushi", "Salada"]
    colunas = st.columns(2)
    quantidades = {}
    for indice, item in enumerate(menu):
        with colunas[indice % len(colunas)]:
            quantidades[item] = st.number_input(
                item,
                min_value=0,
                max_value=20,
                step=1,
                value=0,
                key=f"quantidade_{indice}",
            )
    enviar = st.form_submit_button("Simular pedido")

if enviar:
    pedido = {
        "cliente": cliente.strip(),
        "itens": [
            {"nome": item, "quantidade": quantidade}
            for item, quantidade in quantidades.items()
            if quantidade > 0
        ],
    }
    try:
        resultado = run_demo(pedido)
    except ValueError as error:
        st.session_state.pop("ultimo_pedido", None)
        st.error(str(error))
    else:
        st.session_state["ultimo_pedido"] = resultado

resultado = st.session_state.get("ultimo_pedido")
if resultado:
    st.subheader("Último pedido simulado")
    pedido_col, pagamento_col, entregador_col = st.columns(3)
    pedido_col.metric("Pedido", resultado["pedido_status"])
    pagamento_col.metric("Pagamento (simulado)", resultado["pagamento"])
    entregador_col.metric("Entregador (simulado)", resultado["entregador"])
    st.write("**Itens:**")
    for item in resultado["itens"]:
        st.write(f"- {item['quantidade']} × {item['nome']}")
    st.info(resultado["mensagem_cliente"])
    with st.expander("Ver dados do pedido"):
        st.json(resultado)
