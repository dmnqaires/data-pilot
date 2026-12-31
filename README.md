# Data Pilot — Painel de Vendas e Agente de IA

Aplicação em Python que combina um painel interativo (**Streamlit + Plotly**) com um chat em linguagem natural conectado ao **OpenRouter** via *tool calling* (sem framework de agentes).

**Regra principal:** o Python calcula todas as métricas; o modelo de linguagem apenas escolhe qual ferramenta chamar e explica o resultado em português.

## Dados
- `data/sales.csv`: base bruta de vendas (500 pedidos entre `2025-01-01` e `2025-12-31`).
- `data/sales_clean.csv`: base limpa gerada por `src/data_prep.py` (datas convertidas, status padronizado, duplicados removidos e coluna `receita` criada), salva com `;` como separador e `,` como decimal.

## Como Instalar e Rodar

```bash
git clone [https://github.com/dmnqaires/data-pilot.git](https://github.com/dmnqaires/data-pilot.git)
cd data-pilot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Editar o .env e adicionar sua OPENROUTER_API_KEY
python -m src.data_prep
streamlit run app.py
