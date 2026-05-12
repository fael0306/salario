import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path
from typing import Optional, Tuple


class Config:
    """Agrupa constantes de colunas, datas e caminho do arquivo."""
    COLUNAS = {
        "PERIODO": "Período",
        "PERIODO_DT": "Período_dt",
        "NOMINAL": "Salário mínimo nominal",
        "NECESSARIO": "Salário mínimo necessário",
        "PERC": "perc",
    }
    DATAS = {
        "CORTE": pd.Timestamp("2023-01-01"),
        "INICIO": "2019-01-01",
    }
    ARQUIVO = Path(r"C:\Users\rafael.balbino\Downloads\salario-main\salario-main\salarionominalnecessario.csv")


def carregar_dados(caminho: Path) -> pd.DataFrame:
    """Carrega os dados do CSV, limpando espaços nos nomes das colunas.

    Args:
        caminho: Path para o arquivo CSV.

    Returns:
        DataFrame com os dados carregados.

    Raises:
        FileNotFoundError: Se o arquivo não existir.
    """
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    return (
        pd.read_csv(caminho, sep=",", encoding="latin_1")
        .rename(columns=lambda x: x.strip())
    )


def _validar_dados(df: pd.DataFrame) -> pd.DataFrame:
    """Validação interna: garante que o DataFrame não está vazio."""
    if df.empty:
        raise ValueError("Dados processados estão vazios após limpeza")
    return df


def preprocessar(df: pd.DataFrame) -> pd.DataFrame:
    """Converte datas, colunas numéricas, calcula percentual e remove nulos.

    Args:
        df: DataFrame com os dados brutos.

    Returns:
        DataFrame processado com tipos corretos e cálculos realizados.
    """
    df = df.copy()

    # Converter período para datetime
    df[Config.COLUNAS["PERIODO_DT"]] = pd.to_datetime(
        df[Config.COLUNAS["PERIODO"]].astype(str).str.strip(),
        format="%b-%y",
        errors="coerce",
    )

    # Converter colunas numéricas
    for col in (Config.COLUNAS["NOMINAL"], Config.COLUNAS["NECESSARIO"]):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Calcular percentual
    df[Config.COLUNAS["PERC"]] = (
        df[Config.COLUNAS["NOMINAL"]] / df[Config.COLUNAS["NECESSARIO"]]
    )

    # Limpeza, ordenação e validação
    return (
        df.dropna(subset=[Config.COLUNAS["PERIODO_DT"], Config.COLUNAS["PERC"]])
        .reset_index(drop=True)
        .sort_values(Config.COLUNAS["PERIODO_DT"])
        .pipe(_validar_dados)
    )


def filtrar_periodo(
    df: pd.DataFrame,
    data_inicio: str,
    data_fim: Optional[str] = None,
) -> pd.DataFrame:
    """Filtra dados dentro de um intervalo de datas.

    Args:
        df: DataFrame processado.
        data_inicio: Data inicial no formato YYYY-MM-DD (inclusive).
        data_fim: Data final no formato YYYY-MM-DD (inclusive). Opcional.

    Returns:
        DataFrame filtrado e ordenado por data.
    """
    mask = df[Config.COLUNAS["PERIODO_DT"]] >= data_inicio
    if data_fim is not None:
        mask &= df[Config.COLUNAS["PERIODO_DT"]] <= data_fim
    return df[mask].sort_values(Config.COLUNAS["PERIODO_DT"])


def plotar_serie(
    df: pd.DataFrame,
    corte: Optional[pd.Timestamp] = None,
    figsize: Tuple[int, int] = (12, 5),
    intervalo_eixo_x: int = 2,
    rotacao_labels_x: int = 45,
    ha_labels_x: str = "right",
) -> plt.Figure:
    """Gera gráfico da evolução percentual, com linha de corte opcional.

    Args:
        df: DataFrame contendo as colunas PERIODO_DT e PERC.
        corte: Data da linha vertical de referência.
        figsize: Tamanho da figura (largura, altura).
        intervalo_eixo_x: Intervalo entre ticks no eixo X (em meses).
        rotacao_labels_x: Rotação dos labels do eixo X.
        ha_labels_x: Alinhamento horizontal dos labels.

    Returns:
        Objeto Figure do matplotlib.
    """
    fig, ax = plt.subplots(figsize=figsize)

    # Série principal
    ax.plot(
        df[Config.COLUNAS["PERIODO_DT"]],
        df[Config.COLUNAS["PERC"]],
        linewidth=2,
        label="Percentual",
    )

    # Rótulos e grid
    ax.set(
        xlabel="Período",
        ylabel="Percentual do necessário possuído pelo mínimo",
        title="Salário mínimo nominal / necessário (desde 2019)",
    )
    ax.grid(True, alpha=0.3)

    # Formatação do eixo X
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=intervalo_eixo_x))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
    plt.setp(
        ax.get_xticklabels(),
        rotation=rotacao_labels_x,
        ha=ha_labels_x,
    )

    # Linha vertical de corte
    if corte is not None and corte in df[Config.COLUNAS["PERIODO_DT"]].values:
        y_min, y_max = ax.get_ylim()
        ax.axvline(
            x=corte,
            label=f"Referência ({corte.strftime('%b/%Y')})",
            color="red",
            linestyle="--",
            linewidth=2,
            alpha=0.8,
        )
        ax.text(
            corte,
            y_max,
            f"{corte.strftime('%b/%Y')}",
            color="red",
            rotation=90,
            va="top",
            ha="right",
            fontsize=10,
        )

    plt.tight_layout()
    return fig


def gerar_relatorio(df: pd.DataFrame) -> None:
    """Imprime informações sobre os dados que serão plotados."""
    periodo_min = df[Config.COLUNAS["PERIODO_DT"]].iloc[0]
    periodo_max = df[Config.COLUNAS["PERIODO_DT"]].iloc[-1]

    print(f"\n{' Relatório ':-^50}")
    print(f"Período plotado: {periodo_min.date()} → {periodo_max.date()}")
    print(f"Linhas no recorte: {len(df)}")

    colunas_stats = [
        Config.COLUNAS["NOMINAL"],
        Config.COLUNAS["NECESSARIO"],
        Config.COLUNAS["PERC"],
    ]
    stats = df[colunas_stats].agg(["min", "max", "mean"])
    print("\nEstatísticas descritivas:")
    print(stats)


def main() -> None:
    """Pipeline principal: carga, processamento, filtragem, relatório e plotagem."""
    try:
        # 1. Carregar
        dados = carregar_dados(Config.ARQUIVO)

        # 2. Processar
        dados_proc = preprocessar(dados)

        # 3. Filtrar
        dados_filt = filtrar_periodo(dados_proc, Config.DATAS["INICIO"])

        # 4. Relatório
        gerar_relatorio(dados_filt)

        # 5. Plotar e salvar
        fig = plotar_serie(dados_filt, corte=Config.DATAS["CORTE"])
        caminho_saida = Config.ARQUIVO.parent / "output.png"
        fig.savefig(caminho_saida, dpi=150, bbox_inches="tight")
        print(f"\nGráfico salvo em: {caminho_saida}")

    except FileNotFoundError as erro:
        print(f"Erro: {erro}")
    except ValueError as erro:
        print(f"Erro: {erro}")
    except Exception as erro:
        print(f"Erro inesperado: {erro}")


if __name__ == "__main__":
    main()