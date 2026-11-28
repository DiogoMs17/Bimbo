"""Funções puras (sem Streamlit/Altair) para deltas e metadados dos indicadores."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from streamlit_app.analise import formatar_numero


@dataclass(frozen=True)
class Indicador:
    coluna: str
    nome: str
    unidade: str  # "%", "x", "MXN mi", "dias"
    casas: int
    explicacao: str


INDICADORES = {
    "receita": Indicador(
        "receita_ttm_milhoes", "Receita TTM", "MXN mi", 1,
        "Soma da receita dos últimos quatro trimestres, em milhões de MXN nominais.",
    ),
    "crescimento": Indicador(
        "crescimento_receita_aa_pct", "Receita trimestral — a/a", "%", 1,
        "Variação da receita do trimestre contra o mesmo trimestre do ano anterior, em MXN nominais.",
    ),
    "margem_op": Indicador(
        "margem_operacional_ttm_pct", "Margem operacional", "%", 1,
        "Resultado operacional TTM dividido pela receita TTM.",
    ),
    "roa": Indicador(
        "roa_ttm_pct", "ROA TTM", "%", 1,
        "Lucro líquido TTM sobre ativos (média móvel dos saldos quando disponível).",
    ),
    "roe": Indicador(
        "roe_ttm_pct", "ROE TTM", "%", 1,
        "Lucro líquido TTM sobre patrimônio (média móvel dos saldos quando disponível). "
        "Eventos extraordinários, como 4T2022, podem distorcer o resultado.",
    ),
    "liquidez": Indicador(
        "liquidez_corrente", "Liquidez corrente", "x", 3,
        "Ativo circulante dividido pelo passivo circulante.",
    ),
    "margem_fcl": Indicador(
        "margem_fluxo_caixa_livre_ttm_pct", "Margem FCL", "%", 1,
        "Fluxo de caixa livre TTM (FCO menos CapEx) dividido pela receita TTM.",
    ),
}


def valor_numerico(linha: pd.Series, coluna: str) -> float:
    """Converte um campo da linha em número, devolvendo NaN quando ausente."""

    return pd.to_numeric(pd.Series([linha.get(coluna)]), errors="coerce").iloc[0]


def linha_ano_anterior(dados: pd.DataFrame, linha: pd.Series) -> pd.Series | None:
    """Localiza o mesmo trimestre do ano anterior; None se não existir na série."""

    ano, tri = linha.get("ano"), linha.get("trimestre")
    if pd.isna(ano) or pd.isna(tri):
        return None
    recorte = dados.loc[(dados["ano"] == int(ano) - 1) & (dados["trimestre"] == int(tri))]
    return None if recorte.empty else recorte.iloc[-1]


def delta_texto(atual: float, anterior: float, unidade: str, casas: int) -> tuple[str, str] | None:
    """Descreve a variação real contra o ano anterior. Retorna (texto, sentido) ou None.

    sentido: "alta", "queda" ou "estavel". Não há julgamento de bom/ruim.
    """

    if pd.isna(atual) or pd.isna(anterior):
        return None
    diferenca = float(atual) - float(anterior)
    limite = 0.5 * 10 ** (-casas)
    sentido = "estavel" if abs(diferenca) < limite else ("alta" if diferenca > 0 else "queda")
    sinal = "" if sentido == "estavel" else ("+" if diferenca > 0 else "−")
    magnitude = formatar_numero(abs(diferenca), casas)
    if unidade == "%":
        return f"{sinal}{magnitude} p.p.", sentido
    if unidade == "x":
        return f"{sinal}{magnitude}x", sentido
    if unidade == "MXN mi" and not pd.isna(anterior) and float(anterior) != 0:
        pct = diferenca / abs(float(anterior)) * 100
        return f"{sinal}{formatar_numero(abs(pct), 1)}%", sentido
    return f"{sinal}{magnitude}", sentido
