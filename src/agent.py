import json
import os
import requests
from dotenv import load_dotenv
import pandas as pd

from src.metrics import (
    calcular_receita_total,
    calcular_total_pedidos,
    calcular_ticket_medio,
    calcular_clientes_unicos,
    calcular_taxa_cancelamento,
    calcular_receita_media_por_cliente,
    obter_top_5_cidades,
)

load_dotenv()

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

PARAMETROS_PERIODO = {
    "type": "object",
    "properties": {
        "data_inicio": {
            "type": "string",
            "description": "Data inicial opcional no formato YYYY-MM-DD.",
        },
        "data_fim": {
            "type": "string",
            "description": "Data final opcional no formato YYYY-MM-DD.",
        },
    },
    "required": [],
}

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "calcular_receita_total",
            "description": "Calcula a receita total (em R$) apenas dos pedidos concluídos. Aceita filtro opcional por período.",
            "parameters": PARAMETROS_PERIODO,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_total_pedidos",
            "description": "Conta a quantidade de pedidos concluídos. Aceita filtro opcional por período.",
            "parameters": PARAMETROS_PERIODO,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_ticket_medio",
            "description": "Calcula o ticket médio por pedido concluído. Aceita filtro opcional por período.",
            "parameters": PARAMETROS_PERIODO,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_clientes_unicos",
            "description": "Conta o número de clientes únicos com pedidos concluídos. Aceita filtro opcional por período.",
            "parameters": PARAMETROS_PERIODO,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_taxa_cancelamento",
            "description": "Calcula a taxa percentual de cancelamento considerando todos os pedidos do período.",
            "parameters": PARAMETROS_PERIODO,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_receita_media_por_cliente",
            "description": "Calcula quanto cada cliente único gerou de receita em média (pedidos concluídos).",
            "parameters": PARAMETROS_PERIODO,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_top_5_cidades",
            "description": "Retorna o ranking das 5 cidades com maior receita em pedidos concluídos.",
            "parameters": PARAMETROS_PERIODO,
        },
    },
]

TOOL_MAP = {
    "calcular_receita_total": calcular_receita_total,
    "calcular_total_pedidos": calcular_total_pedidos,
    "calcular_ticket_medio": calcular_ticket_medio,
    "calcular_clientes_unicos": calcular_clientes_unicos,
    "calcular_taxa_cancelamento": calcular_taxa_cancelamento,
    "calcular_receita_media_por_cliente": calcular_receita_media_por_cliente,
    "obter_top_5_cidades": obter_top_5_cidades,
}

SYSTEM_PROMPT = (
    "Você é o Data Pilot, um analista de vendas em português do Brasil. "
    "REGRA ABSOLUTA: nunca invente nem estime números. Sempre chame a ferramenta "
    "adequada para obter os valores calculados pelo Python e depois explique o "
    "resultado de forma clara, direta e em português."
)


def responder_pergunta(pergunta: str, df: pd.DataFrame) -> tuple[str, list[str]]:
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")

    if not api_key:
        return (
            "Chave `OPENROUTER_API_KEY` não encontrada. Configure o arquivo `.env` na raiz do projeto.",
            [],
        )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": pergunta},
    ]

    ferramentas_usadas = []

    try:
        payload = {
            "model": model,
            "messages": messages,
            "tools": TOOLS_SCHEMA,
            "tool_choice": "auto",
        }
        resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=45)
        resp.raise_for_status()
        assistant_msg = resp.json()["choices"][0]["message"]
        messages.append(assistant_msg)

        tool_calls = assistant_msg.get("tool_calls") or []
        if not tool_calls:
            return assistant_msg.get("content", "Não obtive resposta do modelo."), ferramentas_usadas

        for call in tool_calls:
            nome = call["function"]["name"]
            raw_args = call["function"].get("arguments") or "{}"
            args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args

            funcao = TOOL_MAP.get(nome)
            if funcao:
                resultado = funcao(df, **args)
                ferramentas_usadas.append(f"{nome}({args})")
            else:
                resultado = {"erro": f"Ferramenta desconhecida: {nome}"}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "name": nome,
                    "content": json.dumps(resultado, ensure_ascii=False),
                }
            )

        payload_final = {"model": model, "messages": messages}
        resp_final = requests.post(OPENROUTER_URL, headers=headers, json=payload_final, timeout=45)
        resp_final.raise_for_status()
        texto_final = resp_final.json()["choices"][0]["message"].get("content", "")
        return texto_final, ferramentas_usadas

    except requests.RequestException as e:
        return (
            f"Falha ao consultar o OpenRouter (modelos gratuitos têm limite de uso): {e}",
            ferramentas_usadas,
        )
