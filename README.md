# Data Pilot — Painel de Vendas e Agente de IA

Aplicação em Python que combina um painel interativo (**Streamlit + Plotly**) com um chat em linguagem natural conectado ao **OpenRouter** via *tool calling* (sem framework de agentes).

**Regra principal:** o Python calcula todas as métricas; o modelo de linguagem apenas escolhe qual ferramenta chamar e explica o resultado em português.

## Dados
- `data/sales.csv`: base bruta de vendas (500 pedidos entre `2025-01-01` e `2025-12-31`).
- `data/sales_clean.csv`: base limpa gerada por `src/data_prep.py` (datas convertidas, status padronizado, duplicados removidos e coluna `receita` criada), salva com `;` como separador e `,` como decimal.

## Como Instalar e Rodar

```bash
git clone https://github.com/dmnqaires/data-pilot.git
cd data-pilot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edite o .env e adicione sua OPENROUTER_API_KEY
python -m src.data_prep
streamlit run app.py
```

## Ferramentas Disponíveis para o Agente
| Ferramenta | Descrição | Parâmetros |
| :--- | :--- | :--- |
| `calcular_receita_total` | Soma a receita de pedidos concluídos | `data_inicio`, `data_fim` (opcionais) |
| `calcular_total_pedidos` | Conta pedidos concluídos | `data_inicio`, `data_fim` (opcionais) |
| `calcular_ticket_medio` | Calcula o ticket médio por pedido concluído | `data_inicio`, `data_fim` (opcionais) |
| `calcular_clientes_unicos` | Conta clientes únicos com pedidos concluídos | `data_inicio`, `data_fim` (opcionais) |
| `calcular_taxa_cancelamento` | Percentual de pedidos cancelados | `data_inicio`, `data_fim` (opcionais) |
| `calcular_receita_media_por_cliente` | **Melhoria:** receita média por cliente único | `data_inicio`, `data_fim` (opcionais) |
| `obter_top_5_cidades` | **Melhoria:** top 5 cidades por receita | `data_inicio`, `data_fim` (opcionais) |

## Melhorias Implementadas
- Nova métrica: **receita média por cliente** (no painel e no chat).
- Novo gráfico: **Top 5 cidades que mais vendem** (no painel e via ferramenta no chat).
- Filtro opcional por **período de datas** (`data_inicio` e `data_fim`) em todas as ferramentas.

## Capturas de Tela

### Painel de Vendas
![Painel de Vendas](docs/print-data-pilot-painel.PNG)

### Conversa com os Dados
![Conversa com os Dados](docs/print-data-pilot-chat.PNG)
