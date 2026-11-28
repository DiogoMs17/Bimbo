"""Gráficos Altair padronizados para a série trimestral."""

from __future__ import annotations

import altair as alt
import pandas as pd

from streamlit_app.tema import AZUL, QUEDA, SERIES, TEXTO_SUAVE, TRACADOS


def _com_data(dados: pd.DataFrame) -> pd.DataFrame:
    """Cria data de fechamento do trimestre para eixo temporal (não altera a base)."""

    quadro = dados.copy()
    meses = quadro["trimestre"].astype(float) * 3
    quadro["data"] = pd.to_datetime(
        {"year": quadro["ano"].astype(float), "month": meses, "day": 1}, errors="coerce"
    ) + pd.offsets.MonthEnd(0)
    return quadro


def grafico_linhas(
    dados: pd.DataFrame,
    colunas: list[str],
    rotulos: dict[str, str],
    unidade: str = "",
    periodo_destaque: str | None = None,
    referencia: float | None = None,
    rotulo_referencia: str | None = None,
    altura: int = 300,
    marcar_4t2022: bool = False,
) -> alt.Chart | None:
    """Linha(s) temporais com tooltip, destaque do período e quebra em valores ausentes."""

    presentes = [c for c in colunas if c in dados and pd.to_numeric(dados[c], errors="coerce").notna().any()]
    if not presentes or dados.empty:
        return None
    quadro = _com_data(dados)
    longo = quadro.melt(
        id_vars=["data", "periodo_pt", "periodo"], value_vars=presentes, var_name="coluna", value_name="valor"
    )
    longo["valor"] = pd.to_numeric(longo["valor"], errors="coerce")
    longo["Indicador"] = longo["coluna"].map(rotulos)
    nomes = [rotulos[c] for c in presentes]
    escala = alt.Scale(domain=nomes, range=SERIES[: len(nomes)])
    tracados = alt.Scale(domain=nomes, range=TRACADOS[: len(nomes)])

    base = alt.Chart(longo).encode(
        x=alt.X("data:T", title=None, axis=alt.Axis(format="%Y", labelOverlap=True)),
        y=alt.Y("valor:Q", title=unidade or None, scale=alt.Scale(zero=False, nice=True)),
        color=alt.Color("Indicador:N", scale=escala, title=None),
        strokeDash=alt.StrokeDash("Indicador:N", scale=tracados, legend=None),
    )
    linha = base.mark_line(interpolate="monotone", point=False)
    seletor = alt.selection_point(fields=["data"], nearest=True, on="pointerover", empty=False, clear="pointerout")
    tooltip = [
        alt.Tooltip("periodo_pt:N", title="Período"),
        alt.Tooltip("Indicador:N"),
        alt.Tooltip("valor:Q", title="Valor", format=",.2f"),
    ]
    pontos = (
        base.mark_point(size=60, filled=True)
        .encode(opacity=alt.condition(seletor, alt.value(1), alt.value(0)), tooltip=tooltip)
        .add_params(seletor)
    )
    camadas = [linha, pontos]

    if periodo_destaque:
        alvo = quadro.loc[quadro["periodo"] == periodo_destaque, ["data", "periodo_pt"]]
        if not alvo.empty:
            camadas.append(
                alt.Chart(alvo).mark_rule(color=AZUL, strokeDash=[3, 3], opacity=0.7).encode(
                    x="data:T", tooltip=[alt.Tooltip("periodo_pt:N", title="Período em leitura")]
                )
            )
    if marcar_4t2022:
        alvo = quadro.loc[quadro["periodo"] == "2022-Q4", ["data"]].assign(texto="4T2022 (extraordinário)")
        if not alvo.empty:
            camadas.append(alt.Chart(alvo).mark_rule(color=QUEDA, opacity=0.35).encode(x="data:T"))
            camadas.append(
                alt.Chart(alvo).mark_text(align="left", dx=4, dy=-4, color=TEXTO_SUAVE, fontSize=10, baseline="top")
                .encode(x="data:T", text="texto:N", y=alt.value(2))
            )
    if referencia is not None and not pd.isna(referencia):
        ref = pd.DataFrame({"y": [referencia], "texto": [rotulo_referencia or "Referência"]})
        camadas.append(alt.Chart(ref).mark_rule(color=TEXTO_SUAVE, strokeDash=[2, 4]).encode(
            y="y:Q", tooltip=[alt.Tooltip("texto:N", title="Referência"), alt.Tooltip("y:Q", format=",.2f")]
        ))
    return alt.layer(*camadas).properties(height=altura).configure_view(stroke=None)


def grafico_barras_ponte(ponte: pd.DataFrame) -> alt.Chart:
    """Barras horizontais divergentes da ponte de passivos (sinal também indicado no rótulo)."""

    quadro = ponte.copy()
    quadro["Sentido"] = quadro["Variação (MXN mi)"].apply(lambda v: "Aumento" if v >= 0 else "Redução")
    cores = alt.Scale(domain=["Aumento", "Redução"], range=["#B42318", AZUL])
    barras = (
        alt.Chart(quadro)
        .mark_bar(cornerRadiusEnd=3)
        .encode(
            x=alt.X("Variação (MXN mi):Q", title="Variação (MXN milhões)"),
            y=alt.Y("Componente:N", sort="-x", title=None, axis=alt.Axis(labelLimit=260)),
            color=alt.Color("Sentido:N", scale=cores, title=None),
            tooltip=[
                alt.Tooltip("Componente:N"),
                alt.Tooltip("Saldo inicial (MXN mi):Q", format=",.1f"),
                alt.Tooltip("Saldo final (MXN mi):Q", format=",.1f"),
                alt.Tooltip("Variação (MXN mi):Q", format=",.1f"),
            ],
        )
    )
    rotulos = barras.mark_text(align="left", dx=4, fontSize=11, color=TEXTO_SUAVE).encode(
        text=alt.Text("Variação (MXN mi):Q", format="+,.0f"), color=alt.value(TEXTO_SUAVE)
    )
    zero = alt.Chart(pd.DataFrame({"z": [0]})).mark_rule(color=TEXTO_SUAVE).encode(x="z:Q")
    return (barras + rotulos + zero).properties(height=max(300, len(quadro) * 34))


def grafico_barras_contagem(dados: pd.DataFrame) -> alt.Chart:
    """Contagem de verificações por situação, separada por escopo."""

    return (
        alt.Chart(dados)
        .mark_bar(cornerRadiusEnd=3)
        .encode(
            x=alt.X("situacao:N", title=None),
            xOffset="escopo:N",
            y=alt.Y("quantidade:Q", title="Quantidade"),
            color=alt.Color("escopo:N", title=None),
            tooltip=["escopo", "situacao", "quantidade"],
        )
        .properties(height=280)
    )
