import pandas as pd


def _filtrar_periodo(
    df: pd.DataFrame, data_inicio: str | None = None, data_fim: str | None = None
) -> pd.DataFrame:
    filtrado = df.copy()
    if data_inicio:
        filtrado = filtrado[filtrado["data"] >= pd.to_datetime(data_inicio)]
    if data_fim:
        filtrado = filtrado[filtrado["data"] <= pd.to_datetime(data_fim)]
    return filtrado


def _concluidos(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluido"]


def calcular_receita_total(
    df: pd.DataFrame, data_inicio: str | None = None, data_fim: str | None = None
) -> dict:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    return {"receita_total": round(float(base["receita"].sum()), 2)}


def calcular_total_pedidos(
    df: pd.DataFrame, data_inicio: str | None = None, data_fim: str | None = None
) -> dict:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    return {"total_pedidos": int(base["pedido_id"].nunique())}


def calcular_ticket_medio(
    df: pd.DataFrame, data_inicio: str | None = None, data_fim: str | None = None
) -> dict:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    pedidos = base["pedido_id"].nunique()
    ticket = float(base["receita"].sum() / pedidos) if pedidos > 0 else 0.0
    return {"ticket_medio": round(ticket, 2)}


def calcular_clientes_unicos(
    df: pd.DataFrame, data_inicio: str | None = None, data_fim: str | None = None
) -> dict:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    return {"clientes_unicos": int(base["cliente_id"].nunique())}


def calcular_taxa_cancelamento(
    df: pd.DataFrame, data_inicio: str | None = None, data_fim: str | None = None
) -> dict:
    base = _filtrar_periodo(df, data_inicio, data_fim)
    total = base["pedido_id"].nunique()
    cancelados = base[base["status"] == "cancelado"]["pedido_id"].nunique()
    taxa = (cancelados / total * 100) if total > 0 else 0.0
    return {
        "taxa_cancelamento_percentual": round(float(taxa), 2),
        "pedidos_cancelados": int(cancelados),
        "total_pedidos_todos_status": int(total),
    }


# Melhoria 1: Receita média por cliente
def calcular_receita_media_por_cliente(
    df: pd.DataFrame, data_inicio: str | None = None, data_fim: str | None = None
) -> dict:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    clientes = base["cliente_id"].nunique()
    valor = float(base["receita"].sum() / clientes) if clientes > 0 else 0.0
    return {"receita_media_por_cliente": round(valor, 2), "clientes_unicos": int(clientes)}


# Melhoria 2: Top 5 cidades que mais vendem
def obter_top_5_cidades(
    df: pd.DataFrame, data_inicio: str | None = None, data_fim: str | None = None
) -> dict:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    top = (
        base.groupby("cidade", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
        .head(5)
    )
    top["receita"] = top["receita"].round(2)
    return {"top_5_cidades": top.to_dict(orient="records")}


def obter_receita_mensal(df: pd.DataFrame) -> pd.DataFrame:
    base = _concluidos(df).copy()
    base["mes"] = base["data"].dt.to_period("M").astype(str)
    return (
        base.groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
    )
