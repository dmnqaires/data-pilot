from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/sales.csv")
CLEAN_PATH = Path("data/sales_clean.csv")


def limpar_dados(raw_path: Path = RAW_PATH, clean_path: Path = CLEAN_PATH) -> pd.DataFrame:
    df = pd.read_csv(raw_path)

    # Normaliza nomes das colunas
    df.columns = [c.strip().lower() for c in df.columns]

    # Remove duplicados
    df = df.drop_duplicates().copy()

    # Converte datas
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.dropna(subset=["data"])

    # Padroniza status (ex.: CONCLUIDO / Concluido -> concluido)
    df["status"] = df["status"].astype(str).str.strip().str.lower()

    # Garante tipos numéricos e cria a coluna de receita
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0)
    df["receita"] = df["quantidade"] * df["preco_unitario"]

    # Salva com ';' como separador e ',' como decimal
    clean_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_path, sep=";", decimal=",", index=False)
    return df


def carregar_dados_limpos(clean_path: Path = CLEAN_PATH) -> pd.DataFrame:
    df = pd.read_csv(clean_path, sep=";", decimal=",")
    df["data"] = pd.to_datetime(df["data"])
    return df


if __name__ == "__main__":
    dados = limpar_dados()
    print(f"Arquivo salvo em {CLEAN_PATH} com {len(dados)} linhas.")
