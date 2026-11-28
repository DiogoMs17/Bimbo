"""Componentes visuais reutilizáveis (HTML escapado; nenhum conteúdo do usuário é injetado cru)."""

from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from streamlit_app.analise import formatar_numero
from streamlit_app.metricas import Indicador, delta_texto, linha_ano_anterior, valor_numerico

PASTA_ASSETS = Path(__file__).resolve().parent / "assets"
EXTENSOES_LOGO = ("svg", "png", "jpg", "jpeg", "webp")


@lru_cache(maxsize=1)
def _logo_data_uri() -> str | None:
    """Procura assets/logo_bimbo.* e devolve data URI; None se o ativo oficial não estiver no projeto."""

    for extensao in EXTENSOES_LOGO:
        caminho = PASTA_ASSETS / f"logo_bimbo.{extensao}"
        if caminho.exists():
            mime = "image/svg+xml" if extensao == "svg" else f"image/{'jpeg' if extensao == 'jpg' else extensao}"
            return f"data:{mime};base64,{base64.b64encode(caminho.read_bytes()).decode()}"
    return None


def marca_sidebar() -> None:
    logo = _logo_data_uri()
    imagem = f'<img src="{logo}" alt="Grupo Bimbo">' if logo else '<span class="nome">Grupo Bimbo</span>'
    st.markdown(
        f'<div class="sb-marca">{imagem}<div class="sub">Análise de balanço<br>financeiro</div></div>',
        unsafe_allow_html=True,
    )


def rotulo_sidebar(texto: str) -> None:
    st.markdown(f'<div class="sb-rotulo">{escape(texto)}</div>', unsafe_allow_html=True)


def cabecalho(titulo: str, descricao: str, periodo: str | None = None) -> None:
    logo = _logo_data_uri()
    imagem = f'<img src="{logo}" alt="Grupo Bimbo">' if logo else ""
    selo = f'<div class="selo">Período em leitura<b>{escape(periodo)}</b></div>' if periodo else ""
    st.markdown(
        f'<div class="cab">{imagem}<div><h1>{escape(titulo)}</h1><p>{escape(descricao)}</p></div>{selo}</div>',
        unsafe_allow_html=True,
    )


def secao(titulo: str, descricao: str | None = None) -> None:
    sub = f"<p>{escape(descricao)}</p>" if descricao else ""
    st.markdown(f'<div class="secao"><h2>{escape(titulo)}</h2>{sub}</div>', unsafe_allow_html=True)


def card_kpi(indicador: Indicador, valor: float, delta: tuple[str, str] | None, destaque: bool = False) -> None:
    """Card com nome, valor, unidade, variação real (quando existe) e explicação metodológica."""

    if pd.isna(valor):
        texto_valor, unidade = "n/d", ""
    else:
        texto_valor = formatar_numero(valor, indicador.casas)
        unidade = indicador.unidade
    if delta:
        texto, sentido = delta
        seta = {"alta": "▲", "queda": "▼", "estavel": "■"}[sentido]
        rodape = f'<div class="delta {sentido}">{seta} {escape(texto)} <small>vs. ano anterior</small></div>'
    else:
        rodape = '<div class="delta nd"><small>Sem base comparável</small></div>'
    classe = "kpi destaque" if destaque else "kpi"
    st.markdown(
        f'<div class="{classe}"><div class="nome"><span>{escape(indicador.nome)}</span>'
        f'<span class="info" title="{escape(indicador.explicacao, quote=True)}" aria-label="{escape(indicador.explicacao, quote=True)}">i</span></div>'
        f'<div class="valor">{escape(texto_valor)}<span class="unid">{escape(unidade)}</span></div>{rodape}</div>',
        unsafe_allow_html=True,
    )


def faixa_kpis(dados: pd.DataFrame, linha: pd.Series, indicadores: list[Indicador], por_linha: int = 4) -> None:
    """Grade responsiva de KPIs; delta = diferença real contra o mesmo trimestre do ano anterior."""

    anterior = linha_ano_anterior(dados, linha)
    for inicio in range(0, len(indicadores), por_linha):
        grupo = indicadores[inicio : inicio + por_linha]
        colunas = st.columns(por_linha)
        for coluna, indicador in zip(colunas, grupo):
            atual = valor_numerico(linha, indicador.coluna)
            delta = None
            # O crescimento já é uma variação anual; comparar com o ano anterior só se houver dado.
            if anterior is not None:
                delta = delta_texto(atual, valor_numerico(anterior, indicador.coluna), indicador.unidade, indicador.casas)
            with coluna:
                card_kpi(indicador, atual, delta, destaque=indicador.coluna == "receita_ttm_milhoes")


def chip_status(texto: str) -> str:
    """HTML de um indicador de status. Texto sempre presente (não depende só de cor)."""

    t = texto.lower()
    if "sem base" in t:
        classe = "nd"
    elif t.startswith(("acima", "retorno sustentado", "geração cobre", "cobertura mais", "cobertura acima")):
        classe = "ok"
    elif t.startswith(("abaixo", "retorno abaixo", "pressão", "cobertura limitada")):
        classe = "atencao"
    else:
        classe = "neutro"
    simbolo = {"ok": "●", "atencao": "▲", "nd": "○", "neutro": "◆"}[classe]
    return f'<span class="chip {classe}">{simbolo} {escape(texto)}</span>'


def cartoes_diagnostico(diagnostico: pd.DataFrame) -> None:
    """Uma carta por dimensão, mantendo leitura, evidência e ressalva do diagnóstico original."""

    colunas = st.columns(min(3, len(diagnostico)))
    for i, (_, item) in enumerate(diagnostico.iterrows()):
        with colunas[i % len(colunas)]:
            st.markdown(
                f'<div class="diag"><div class="dim">{escape(str(item["Dimensão"]))}</div>'
                f'{chip_status(str(item["Leitura"]))}'
                f'<div class="evid">{escape(str(item["Evidência"]))}</div>'
                f'<div class="ress">Ressalva: {escape(str(item["Ressalva"]))}</div></div>',
                unsafe_allow_html=True,
            )
            st.write("")


def painel_grafico(titulo: str, grafico, legenda: str | None = None) -> None:
    """Moldura padrão de gráfico, com estado vazio quando não há dados."""

    with st.container(border=True):
        st.markdown(f"**{titulo}**")
        if legenda:
            st.caption(legenda)
        if grafico is None:
            estado_vazio("Não há observações suficientes para este gráfico no intervalo escolhido.")
        else:
            st.altair_chart(grafico, width="stretch")


def estado_vazio(mensagem: str) -> None:
    st.info(mensagem, icon=":material/inbox:")


def aviso_metodologico(mensagem: str) -> None:
    st.warning(mensagem, icon=":material/info:")


def aviso_baixa_confianca(mensagem: str) -> None:
    st.warning(mensagem, icon=":material/priority_high:")


def nota_fonte(texto: str) -> None:
    st.markdown(f'<div class="fonte">Fonte: {escape(texto)}</div>', unsafe_allow_html=True)


def rodape() -> None:
    st.markdown(
        '<div class="rodape">Projeto Integrador III · Sprint 3 · Dados públicos da BMV, valores nominais em MXN. '
        "Painel acadêmico: não constitui recomendação de investimento nem avaliação de crédito.</div>",
        unsafe_allow_html=True,
    )
