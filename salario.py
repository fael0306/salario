import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path

# Constantes para colunas e configuração
COL_PERIODO = "Período"
COL_PERIODO_DT = "Período_dt"
COL_NOMINAL = "Salário mínimo nominal"
COL_NECESSARIO = "Salário mínimo necessário"
COL_PERC = "perc"
DATA_CORTE = pd.Timestamp("2023-01-01")
DATA_INICIO = "2019-01-01"
ARQUIVO = Path(r"C:\Users\rafael.balbino\Downloads\salario-main\salario-main\salarionominalnecessario.csv")

def carregar_dados(caminho: Path) -> pd.DataFrame:
    """Carrega os dados do CSV, limpando espaços nos nomes das colunas."""
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    df = pd.read_csv(caminho, sep=",", encoding="latin_1")
    df.columns = df.columns.str.strip()
    return df

def preprocessar(df: pd.DataFrame) -> pd.DataFrame:
    """Converte datas, colunas numéricas, calcula percentual e remove nulos."""
    # Converter período para datetime
    df[COL_PERIODO_DT] = pd.to_datetime(
        df[COL_PERIODO].astype(str).str.strip(),
        format="%b-%y",
        errors="coerce"
    )
    # Converter colunas numéricas
    cols_num = [COL_NOMINAL, COL_NECESSARIO]
    df[cols_num] = df[cols_num].apply(pd.to_numeric, errors="coerce")
    # Calcular percentual
    df[COL_PERC] = df[COL_NOMINAL] / df[COL_NECESSARIO]
    # Remover linhas sem data ou percentual
    df = df.dropna(subset=[COL_PERIODO_DT, COL_PERC])
    return df

def filtrar_desde(df: pd.DataFrame, data_inicio: str) -> pd.DataFrame:
    """Filtra dados a partir de uma data (inclusive)."""
    return df[df[COL_PERIODO_DT] >= data_inicio].sort_values(COL_PERIODO_DT)

def plotar_serie(df: pd.DataFrame, corte: pd.Timestamp = DATA_CORTE):
    """Gera o gráfico da evolução percentual com linha de corte."""
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(df[COL_PERIODO_DT], df[COL_PERC], linewidth=2)

    # Rótulos e título
    ax.set_xlabel("Período")
    ax.set_ylabel("Percentual do necessário possuído pelo mínimo")
    ax.set_title("Salário mínimo nominal / necessário (desde 2019)")
    ax.grid(True, alpha=0.3)

    # Formatação do eixo X (datas)
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    # Linha vertical de corte (fase)
    ax.axvline(corte, color="red", linestyle="--", linewidth=2, alpha=0.8)
    ax.text(corte, ax.get_ylim()[1], "Jan/2023", color="red",
            rotation=90, va="top", ha="right", fontsize=9)

    plt.tight_layout()
    plt.show()

def main():
    """Pipeline principal: carga, processamento, filtragem e plotagem."""
    df = carregar_dados(ARQUIVO)
    df = preprocessar(df)
    df_2019 = filtrar_desde(df, DATA_INICIO)

    print("Período plotado:", df_2019[COL_PERIODO_DT].min().date(), "→", df_2019[COL_PERIODO_DT].max().date())
    print("Linhas no recorte:", len(df_2019))

    plotar_serie(df_2019)

if __name__ == "__main__":
    main()
