import streamlit as st
import plotly.express as px

from src.data_prep import carregar_dados_limpos
from src.metrics import (
    calcular_receita_total,
    calcular_total_pedidos,
    calcular_ticket_medio,
    calcular_clientes_unicos,
    calcular_taxa_cancelamento,
    calcular_receita_media_por_cliente,
    obter_top_5_cidades,
    obter_receita_mensal,
)
from src.agent import responder_pergunta

st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot — Painel e Agente de Vendas")

df = carregar_dados_limpos()

menu = st.sidebar.radio(
    "Navegação",
    ["Painel de Vendas", "Conversar com os Dados"],
)

if menu == "Painel de Vendas":
    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    categoria_sel = st.sidebar.selectbox("Filtrar por categoria", categorias)

    df_view = df if categoria_sel == "Todas" else df[df["categoria"] == categoria_sel]

    receita = calcular_receita_total(df_view)["receita_total"]
    pedidos = calcular_total_pedidos(df_view)["total_pedidos"]
    ticket = calcular_ticket_medio(df_view)["ticket_medio"]
    clientes = calcular_clientes_unicos(df_view)["clientes_unicos"]
    cancelamento = calcular_taxa_cancelamento(df_view)["taxa_cancelamento_percentual"]
    receita_cliente = calcular_receita_media_por_cliente(df_view)["receita_media_por_cliente"]

    col1, col2, col3 = st.columns(3)
    col1.metric("Receita Total", f"R$ {receita:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    col2.metric("Pedidos Concluídos", f"{pedidos}")
    col3.metric("Ticket Médio", f"R$ {ticket:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

    col4, col5, col6 = st.columns(3)
    col4.metric("Clientes Únicos", f"{clientes}")
    col5.metric("Taxa de Cancelamento", f"{cancelamento:.2f}%")
    col6.metric("Receita Média / Cliente", f"R$ {receita_cliente:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

    st.subheader("Receita por Mês")
    mensal = obter_receita_mensal(df_view)
    fig_mes = px.bar(mensal, x="mes", y="receita", labels={"mes": "Mês", "receita": "Receita (R$)"})
    st.plotly_chart(fig_mes, use_container_width=True)

    st.subheader("Top 5 Cidades que Mais Vendem")
    top_cidades = obter_top_5_cidades(df_view)["top_5_cidades"]
    if top_cidades:
        fig_cidades = px.bar(
            top_cidades,
            x="receita",
            y="cidade",
            orientation="h",
            labels={"receita": "Receita (R$)", "cidade": "Cidade"},
        )
        fig_cidades.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_cidades, use_container_width=True)

else:
    st.subheader("Conversar com os Dados")
    st.caption("O Python calcula as métricas via ferramentas; a IA apenas explica os números.")

    if "historico" not in st.session_state:
        st.session_state.historico = []

    for msg in st.session_state.historico:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("tools"):
                st.caption(f"Ferramenta(s) chamada(s): {', '.join(msg['tools'])}")

    pergunta = st.chat_input("Ex.: Qual a receita total e as 5 cidades que mais vendem?")
    if pergunta:
        st.session_state.historico.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta)

        with st.chat_message("assistant"):
            with st.spinner("Consultando ferramentas..."):
                resposta, tools = responder_pergunta(pergunta, df)
            st.markdown(resposta)
            if tools:
                st.caption(f"Ferramenta(s) chamada(s): {', '.join(tools)}")

        st.session_state.historico.append(
            {"role": "assistant", "content": resposta, "tools": tools}
        )
