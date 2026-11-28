"""Dashboard de análise financeira do Grupo Bimbo — Sprint 3 (redesign)."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st


RAIZ_PROJETO = Path(__file__).resolve().parents[1]
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))

ARQUIVOS_OBRIGATORIOS = [
    "__init__.py", "analise.py", "componentes.py", "data.py", "graficos.py", "metricas.py", "sql.py", "tema.py",
]
_ausentes = [a for a in ARQUIVOS_OBRIGATORIOS if not (Path(__file__).resolve().parent / a).exists()]
if _ausentes:
    st.set_page_config(page_title="Análise financeira — Grupo Bimbo", page_icon="📊", layout="wide")
    st.error("Arquivos ausentes na pasta streamlit_app do repositório: " + ", ".join(_ausentes))
    st.stop()
try:
    import duckdb  # noqa: F401
except ModuleNotFoundError:
    st.set_page_config(page_title="Análise financeira — Grupo Bimbo", page_icon="📊", layout="wide")
    st.error("A dependência duckdb não foi instalada. Inclua requirements.txt (com duckdb) na raiz do repositório ou ao lado do app.py e reinicie o app.")
    st.stop()

from streamlit_app import componentes as ui  # noqa: E402
from streamlit_app.analise import (  # noqa: E402
    COLUNAS_COMPONENTES_PASSIVOS,
    calcular_ponte_passivos,
    formatar_numero,
    medianas_referencia,
    montar_diagnostico,
    obter_linha_periodo,
    preparar_indicadores,
    resumir_blocos_historicos,
)
from streamlit_app.data import DATASETS, criar_conexao, consultar, obter_kpis  # noqa: E402
from streamlit_app.graficos import grafico_barras_contagem, grafico_barras_ponte, grafico_linhas  # noqa: E402
from streamlit_app.metricas import INDICADORES, valor_numerico  # noqa: E402
from streamlit_app.sql import validar_consulta_leitura  # noqa: E402
from streamlit_app.tema import aplicar_tema  # noqa: E402


st.set_page_config(page_title="Análise financeira — Grupo Bimbo", page_icon="📊", layout="wide")
aplicar_tema()


CONSULTAS_EXEMPLO = {
    "Conceitos disponíveis": """SELECT conceito, COUNT(*) AS registros
FROM dados_trimestrais GROUP BY conceito ORDER BY registros DESC, conceito;""",
    "Histórico da receita": """SELECT periodo, valor_milhares_mxn, e_derivado, confianca
FROM dados_trimestrais WHERE conceito = 'revenue' ORDER BY periodo;""",
    "Indicadores da Sprint 3": """SELECT periodo, receita_ttm, margem_operacional_ttm_pct,
       roa_ttm_pct, roe_ttm_pct, liquidez_corrente,
       passivos_sobre_ativos_pct, cobertura_juros_ttm,
       margem_fluxo_caixa_livre_ttm_pct, cobertura_ocf_capex_ttm
FROM indicadores_financeiros ORDER BY ano, trimestre;""",
    "Cobertura por conceito": """SELECT conceito, situacao, COUNT(*) AS periodos
FROM matriz_cobertura GROUP BY conceito, situacao ORDER BY conceito, situacao;""",
    "Conferências de qualidade": """SELECT escopo, situacao, COUNT(*) AS quantidade
FROM verificacoes_qualidade GROUP BY escopo, situacao ORDER BY escopo, situacao;""",
}

ROTULOS_GRAFICOS = {
    "receita_ttm_milhoes": "Receita TTM (MXN mi)",
    "crescimento_receita_aa_pct": "Receita trimestral a/a (%)",
    "margem_operacional_ttm_pct": "Margem operacional TTM (%)",
    "margem_liquida_ttm_pct": "Margem líquida TTM (%)",
    "roa_ttm_pct": "ROA TTM (%)",
    "roe_ttm_pct": "ROE TTM (%)",
    "liquidez_corrente": "Liquidez corrente",
    "liquidez_seca": "Liquidez seca",
    "capital_giro_milhoes": "Capital de giro (MXN mi)",
    "ciclo_conversao_caixa_dias": "Ciclo de conversão de caixa (dias)",
    "caixa_sobre_ativos_circulantes_pct": "Caixa (%)",
    "contas_receber_sobre_ativos_circulantes_pct": "Contas a receber (%)",
    "estoques_sobre_ativos_circulantes_pct": "Estoques (%)",
    "passivos_sobre_ativos_pct": "Passivos/ativos (%)",
    "passivos_sobre_patrimonio": "Passivos/patrimônio (x)",
    "cobertura_juros_ttm": "Cobertura de juros (x)",
    "margem_ocf_ttm_pct": "Margem FCO TTM (%)",
    "margem_fluxo_caixa_livre_ttm_pct": "Margem FCL TTM (%)",
    "fluxo_caixa_livre_ttm_milhoes": "FCL TTM (MXN mi)",
    "cobertura_ocf_capex_ttm": "FCO/CapEx TTM (x)",
}

PAGINAS_ANALITICAS = [
    "Dashboard analítico",
    "Crescimento e rentabilidade",
    "Liquidez e capital de giro",
    "Solvência e cobertura financeira",
    "Caixa e investimentos",
    "Composição dos passivos",
]
PAGINAS_DADOS = ["Exploração dos dados", "Qualidade e rastreabilidade", "Consulta SQL", "Sobre o projeto"]

DESCRICOES = {
    "Dashboard analítico": "Visão executiva integrada de desempenho, estrutura financeira e caixa.",
    "Crescimento e rentabilidade": "Evolução histórica da receita, margens e retornos.",
    "Liquidez e capital de giro": "Capacidade de pagamento de curto prazo e ciclo de caixa.",
    "Solvência e cobertura financeira": "Estrutura de passivos e cobertura de juros.",
    "Caixa e investimentos": "Geração de caixa operacional, fluxo de caixa livre e CapEx.",
    "Composição dos passivos": "Ponte de variação dos componentes de passivos entre dois trimestres.",
    "Exploração dos dados": "Filtros sobre a série trimestral normalizada.",
    "Qualidade e rastreabilidade": "Cobertura, verificações, anomalias e itens de revisão da extração.",
    "Consulta SQL": "Consultas de leitura sobre as views DuckDB.",
    "Sobre o projeto": "Método, tecnologias e relação contextual com a ODS 8.",
}

FONTE_INDICADORES = "indicadores_financeiros (CSV processado a partir de demonstrativos públicos da BMV)"


# ---------------------------------------------------------------- dados e cache
@st.cache_resource(show_spinner=False)
def carregar_conexao():
    """Mantém uma conexão DuckDB (views sobre CSVs) durante a sessão do servidor."""

    return criar_conexao()


@st.cache_data(show_spinner="Carregando indicadores…")
def carregar_indicadores(_conexao) -> pd.DataFrame:
    dados = consultar(_conexao, "SELECT * FROM indicadores_financeiros ORDER BY ano, trimestre")
    return preparar_indicadores(dados)


@st.cache_data(show_spinner=False)
def carregar_consulta(_conexao, consulta: str) -> pd.DataFrame:
    """Consultas fixas de apoio às páginas (sem parâmetros do usuário)."""

    return consultar(_conexao, consulta)


def tabela_formatada(dados: pd.DataFrame, casas: int = 1) -> pd.DataFrame:
    quadro = dados.copy()
    for coluna in quadro.select_dtypes(include="number").columns:
        casas_coluna = 0 if coluna == "Trimestres" else casas
        quadro[coluna] = quadro[coluna].map(lambda numero: formatar_numero(numero, casas_coluna))
    return quadro


def grafico(dados, colunas, titulo, legenda=None, unidade="", periodo=None, **extra) -> None:
    """Atalho: monta o gráfico padrão dentro da moldura padrão."""

    figura = grafico_linhas(dados, colunas, ROTULOS_GRAFICOS, unidade=unidade, periodo_destaque=periodo, **extra)
    ui.painel_grafico(titulo, figura, legenda)


# ---------------------------------------------------------------- páginas analíticas
def painel_visao_geral(dados, linha, referencia, periodo) -> None:
    ui.secao("Diagnóstico integrado", "Compara o período à mediana da janela de referência; não é nota de crédito.")
    diagnostico = montar_diagnostico(linha, medianas_referencia(referencia))
    ui.cartoes_diagnostico(diagnostico)
    with st.expander("Ver diagnóstico em tabela"):
        st.dataframe(diagnostico, width="stretch", hide_index=True)
    ui.secao("Tendências principais")
    esquerda, direita = st.columns(2)
    with esquerda:
        grafico(dados, ["receita_ttm_milhoes"], "Escala da operação", "Receita em quatro trimestres.", "MXN milhões", periodo)
    with direita:
        grafico(
            dados,
            ["margem_operacional_ttm_pct", "margem_fluxo_caixa_livre_ttm_pct"],
            "Operação e conversão em caixa",
            "Percentuais TTM reduzem a sazonalidade trimestral.",
            "% da receita TTM",
            periodo,
        )
    st.info(
        "Leitura central da Sprint 3: a escala e a geração de caixa não eliminam a pressão observada "
        "na rentabilidade recente, na liquidez de curto prazo e na cobertura de juros."
    )


def painel_crescimento(dados, todos_dados, conexao, periodo) -> None:
    ui.secao("Crescimento e rentabilidade")
    st.markdown("**Medianas por bloco histórico**")
    st.dataframe(tabela_formatada(resumir_blocos_historicos(todos_dados)), width="stretch", hide_index=True)
    esquerda, direita = st.columns(2)
    with esquerda:
        grafico(dados, ["receita_ttm_milhoes"], "Receita TTM", unidade="MXN milhões", periodo=periodo)
        grafico(
            dados,
            ["crescimento_receita_aa_pct"],
            "Crescimento trimestral da receita",
            "Variação nominal do trimestre contra o mesmo trimestre do ano anterior.",
            "% a/a",
            periodo,
        )
    with direita:
        grafico(
            dados,
            ["margem_operacional_ttm_pct", "roa_ttm_pct", "roe_ttm_pct"],
            "Margem e retorno",
            "ROA e ROE usam médias móveis dos saldos quando a janela está disponível.",
            "%",
            periodo,
            marcar_4t2022=True,
        )
    ui.nota_fonte(FONTE_INDICADORES)
    if "2022-Q4" in dados["periodo"].values:
        ui.aviso_metodologico(
            "4T2022 contém efeito extraordinário relevante. A apresentação normaliza o lucro para evitar "
            "interpretar esse pico como melhora recorrente da operação."
        )
        with st.expander("Ver normalização de 4T2022"):
            normalizacao = carregar_consulta(conexao, "SELECT * FROM normalizacao_4t2022").rename(
                columns={
                    "periodo": "Período",
                    "receita_milhares_mxn": "Receita (MXN mil)",
                    "lucro_liquido_reportado_milhares_mxn": "Lucro reportado (MXN mil)",
                    "operacoes_descontinuadas_milhares_mxn": "Operações descontinuadas (MXN mil)",
                    "lucro_sem_operacoes_descontinuadas_milhares_mxn": "Lucro sem operações descontinuadas (MXN mil)",
                    "margem_liquida_reportada_pct": "Margem reportada (%)",
                    "margem_sem_operacoes_descontinuadas_pct": "Margem normalizada (%)",
                    "fonte": "Fonte",
                }
            )
            st.dataframe(tabela_formatada(normalizacao), width="stretch", hide_index=True)


def painel_liquidez(dados, linha, periodo) -> None:
    ui.secao("Liquidez e capital de giro")
    c = st.columns(4)
    itens = [
        ("Liquidez corrente", f"{formatar_numero(valor_numerico(linha, 'liquidez_corrente'), 3)}x"),
        ("Liquidez seca", f"{formatar_numero(valor_numerico(linha, 'liquidez_seca'), 3)}x"),
        ("Capital de giro (MXN mi)", formatar_numero(valor_numerico(linha, "capital_giro_milhoes"))),
        ("Ciclo de caixa", f"{formatar_numero(valor_numerico(linha, 'ciclo_conversao_caixa_dias'))} dias"),
    ]
    for coluna, (rotulo, texto) in zip(c, itens):
        coluna.metric(rotulo, texto, border=True)
    esquerda, direita = st.columns(2)
    with esquerda:
        grafico(dados, ["liquidez_corrente", "liquidez_seca"], "Cobertura de curto prazo",
                "A linha tracejada marca 1,0x, limite usado no diagnóstico.", "x", periodo,
                referencia=1.0, rotulo_referencia="Liquidez = 1,0x")
        grafico(dados, ["capital_giro_milhoes"], "Capital de giro", unidade="MXN milhões", periodo=periodo)
    with direita:
        grafico(
            dados,
            ["caixa_sobre_ativos_circulantes_pct", "contas_receber_sobre_ativos_circulantes_pct", "estoques_sobre_ativos_circulantes_pct"],
            "Composição dos ativos circulantes",
            "As séries exibidas não totalizam 100%: outras contas do ativo circulante compõem o restante.",
            unidade="% dos ativos circulantes",
            periodo=periodo,
        )
        grafico(dados, ["ciclo_conversao_caixa_dias"], "Ciclo de conversão de caixa", unidade="dias", periodo=periodo)
    ui.aviso_metodologico(
        "O ciclo financeiro tem cobertura a partir de 1T2017. A conta usada no prazo de pagamento "
        "inclui outras obrigações além de fornecedores; o indicador é uma aproximação operacional."
    )
    ui.nota_fonte(FONTE_INDICADORES)


def painel_solvencia(dados, linha, periodo) -> None:
    ui.secao("Solvência e cobertura financeira")
    c = st.columns(3)
    c[0].metric("Passivos/ativos", f"{formatar_numero(valor_numerico(linha, 'passivos_sobre_ativos_pct'))}%", border=True)
    c[1].metric("Passivos/patrimônio", f"{formatar_numero(valor_numerico(linha, 'passivos_sobre_patrimonio'), 2)}x", border=True)
    c[2].metric("Cobertura de juros", f"{formatar_numero(valor_numerico(linha, 'cobertura_juros_ttm'), 2)}x", border=True)
    esquerda, direita = st.columns(2)
    with esquerda:
        grafico(dados, ["passivos_sobre_ativos_pct"], "Participação dos passivos nos ativos", unidade="% dos ativos", periodo=periodo)
    with direita:
        grafico(dados, ["cobertura_juros_ttm"], "Cobertura de juros",
                "A linha tracejada marca 3,0x, limite usado no diagnóstico.", "x", periodo,
                referencia=3.0, rotulo_referencia="Cobertura = 3,0x")
    grafico(dados, ["passivos_sobre_patrimonio"], "Alavancagem patrimonial", unidade="x patrimônio", periodo=periodo)
    ui.aviso_metodologico(
        "A série de dívida financeira explicitamente publicada não cobre todo o histórico. O painel usa "
        "passivos totais como medida estrutural, mas não os trata como sinônimo de dívida bancária ou de mercado."
    )
    ui.nota_fonte(FONTE_INDICADORES)


def painel_caixa(dados, linha, periodo) -> None:
    ui.secao("Caixa e investimentos")
    c = st.columns(4)
    c[0].metric("Margem FCO", f"{formatar_numero(valor_numerico(linha, 'margem_ocf_ttm_pct'))}%", border=True)
    c[1].metric("Margem FCL", f"{formatar_numero(valor_numerico(linha, 'margem_fluxo_caixa_livre_ttm_pct'))}%", border=True)
    c[2].metric(
        "Fluxo de caixa livre (MXN mi)",
        formatar_numero(valor_numerico(linha, "fluxo_caixa_livre_ttm_milhoes")),
        border=True,
    )
    c[3].metric("FCO/CapEx", f"{formatar_numero(valor_numerico(linha, 'cobertura_ocf_capex_ttm'), 2)}x", border=True)
    esquerda, direita = st.columns(2)
    with esquerda:
        grafico(dados, ["margem_ocf_ttm_pct", "margem_fluxo_caixa_livre_ttm_pct"], "Margens de caixa", unidade="% da receita TTM", periodo=periodo)
        grafico(dados, ["fluxo_caixa_livre_ttm_milhoes"], "Fluxo de caixa livre TTM", unidade="MXN milhões", periodo=periodo)
    with direita:
        grafico(dados, ["cobertura_ocf_capex_ttm"], "Cobertura dos investimentos",
                "A linha tracejada marca 1,0x: FCO igual ao CapEx.", "x", periodo,
                referencia=1.0, rotulo_referencia="FCO = CapEx")
        grafico(dados, ["cobertura_juros_ttm"], "Cobertura de juros", unidade="x", periodo=periodo)
    if "e_ocf_baixa_confianca" in dados and dados["e_ocf_baixa_confianca"].fillna(False).astype(bool).any():
        ui.aviso_baixa_confianca(
            "O intervalo inclui valores de FCO entre 1T2008 e 2T2009 classificados como baixa confiança. "
            "Use esse trecho apenas como sinal exploratório."
        )
    ui.nota_fonte(FONTE_INDICADORES)


def painel_passivos(dados) -> None:
    ui.secao("Composição dos passivos")
    colunas = [coluna for coluna in COLUNAS_COMPONENTES_PASSIVOS if coluna in dados]
    disponiveis = dados.loc[dados[colunas].notna().any(axis=1)].copy() if colunas else dados.iloc[0:0]
    if len(disponiveis) < 2:
        ui.estado_vazio("Não há dois períodos com componentes suficientes para montar a ponte.")
        return
    periodos = disponiveis["periodo"].tolist()
    rotulos = dict(zip(disponiveis["periodo"], disponiveis["periodo_pt"]))
    esquerda, direita = st.columns(2)
    with esquerda:
        inicial = st.selectbox(
            "Período inicial", periodos[:-1], index=max(0, len(periodos) - 5), format_func=lambda item: rotulos[item]
        )
    finais = [periodo for periodo in periodos if periodo > inicial]
    with direita:
        final = st.selectbox("Período final", finais, index=len(finais) - 1, format_func=lambda item: rotulos[item])
    ponte = calcular_ponte_passivos(disponiveis, inicial, final)
    if ponte.empty:
        ui.estado_vazio("Os períodos escolhidos não têm componentes comparáveis.")
        return
    ui.painel_grafico("Variação por componente", grafico_barras_ponte(ponte), "Vermelho/azul e o rótulo +/− indicam aumento ou redução.")
    st.dataframe(tabela_formatada(ponte), width="stretch", hide_index=True)
    linha_inicial = obter_linha_periodo(disponiveis, inicial)
    linha_final = obter_linha_periodo(disponiveis, final)
    st.info(
        f"No intervalo, a liquidez corrente passou de {formatar_numero(valor_numerico(linha_inicial, 'liquidez_corrente'), 3)}x "
        f"para {formatar_numero(valor_numerico(linha_final, 'liquidez_corrente'), 3)}x. "
        "A ponte explica mudanças nas contas divulgadas, mas não comprova desalavancagem."
    )
    ui.nota_fonte(FONTE_INDICADORES)


METODOLOGIA = """
- A série possui 73 trimestres, de 1T2008 a 2T2026; o relatório anual de 4T2013 não foi tratado como trimestre.
- Indicadores TTM somam quatro trimestres e reduzem sazonalidade, mas não removem inflação ou câmbio.
- FCL é calculado como fluxo de caixa operacional menos CapEx.
- Os dados de FCO entre 1T2008 e 2T2009 têm baixa confiança.
- A dívida financeira explícita tem cobertura parcial; passivos totais não são sinônimo de dívida.
- Variações nos cartões comparam o mesmo trimestre do ano anterior, quando existe na série (p.p. para percentuais).
- O painel apoia análise acadêmica e não constitui recomendação de investimento ou avaliação de crédito.
"""


def pagina_analitica(pagina: str, conexao) -> None:
    todos_dados = carregar_indicadores(conexao)
    anos = todos_dados["ano"].dropna().astype(int)
    ano_minimo, ano_maximo = int(anos.min()), int(anos.max())
    with st.sidebar:
        ui.rotulo_sidebar("Recorte analítico")
        intervalo = st.slider("Intervalo histórico", ano_minimo, ano_maximo, (ano_minimo, ano_maximo))
        dados = todos_dados.loc[todos_dados["ano"].between(*intervalo)].copy()
        periodos = dados["periodo"].tolist()
        if not periodos:
            ui.estado_vazio("Não há trimestres no intervalo escolhido.")
            return
        if pagina != "Composição dos passivos":
            periodo = st.selectbox(
                "Trimestre em leitura",
                list(reversed(periodos)),
                format_func=lambda item: dados.loc[dados["periodo"] == item, "periodo_pt"].iloc[0],
            )
        else:
            periodo = periodos[-1]
        tipo_referencia = st.selectbox(
            "Janela de comparação", ["2021–2026 (apresentação)", "Intervalo selecionado"],
            help="Define o conjunto cujas medianas servem de referência no diagnóstico integrado.",
        )
    linha = obter_linha_periodo(dados, periodo)
    referencia = todos_dados.loc[todos_dados["ano"].between(2021, 2026)] if tipo_referencia.startswith("2021") else dados

    ui.cabecalho(pagina, DESCRICOES[pagina], linha["periodo_pt"])
    if pagina == "Dashboard analítico":
        ui.secao("Retrato do período", "Cartões comparam com o mesmo trimestre do ano anterior; passe o mouse em “i” para a fórmula.")
        ui.faixa_kpis(
            dados, linha,
            [INDICADORES[k] for k in ["receita", "crescimento", "margem_op", "roa", "roe", "liquidez", "margem_fcl"]],
        )
        painel_visao_geral(dados, linha, referencia, periodo)
    elif pagina == "Crescimento e rentabilidade":
        ui.faixa_kpis(dados, linha, [INDICADORES[k] for k in ["receita", "crescimento", "margem_op", "roa", "roe"]], por_linha=5)
        painel_crescimento(dados, todos_dados, conexao, periodo)
    elif pagina == "Liquidez e capital de giro":
        painel_liquidez(dados, linha, periodo)
    elif pagina == "Solvência e cobertura financeira":
        painel_solvencia(dados, linha, periodo)
    elif pagina == "Caixa e investimentos":
        painel_caixa(dados, linha, periodo)
    else:
        painel_passivos(dados)
    with st.expander("Metodologia e limites de interpretação"):
        st.markdown(METODOLOGIA)


# ---------------------------------------------------------------- páginas de dados
def mostrar_kpis_base(conexao) -> None:
    kpis = obter_kpis(conexao)
    c = st.columns(5)
    c[0].metric("Período inicial", kpis["primeiro_periodo"], border=True)
    c[1].metric("Período final", kpis["ultimo_periodo"], border=True)
    c[2].metric("Trimestres", f"{kpis['periodos']:,}".replace(",", "."), border=True)
    c[3].metric("Conceitos", f"{kpis['conceitos']:,}".replace(",", "."), border=True)
    c[4].metric("Registros", f"{kpis['registros']:,}".replace(",", "."), border=True)


def pagina_explorar(conexao) -> None:
    ui.cabecalho("Exploração dos dados", DESCRICOES["Exploração dos dados"])
    mostrar_kpis_base(conexao)
    opcoes = carregar_consulta(
        conexao,
        """SELECT DISTINCT ano, trimestre, demonstracao, conceito, tipo_periodo, e_derivado
        FROM dados_trimestrais ORDER BY ano, trimestre""",
    )
    anos = sorted(opcoes["ano"].dropna().astype(int).unique().tolist())
    demonstracoes = sorted(opcoes["demonstracao"].dropna().astype(str).unique().tolist())
    conceitos = sorted(opcoes["conceito"].dropna().astype(str).unique().tolist())
    tipos_periodo = sorted(opcoes["tipo_periodo"].dropna().astype(str).unique().tolist())
    with st.sidebar:
        ui.rotulo_sidebar("Filtros da exploração")
        anos_selecionados = st.multiselect("Ano", anos)
        trimestres = st.multiselect("Trimestre", [1, 2, 3, 4])
        demonstracoes_selecionadas = st.multiselect("Demonstração", demonstracoes)
        conceitos_selecionados = st.multiselect("Conceito", conceitos)
        tipos_selecionados = st.multiselect("Tipo de período", tipos_periodo)
        origem = st.selectbox("Origem", ["Todos", "Reportado", "Derivado"])
        confianca_minima = st.slider("Confiança mínima", 0.0, 1.0, 0.0, 0.05)
    condicoes = ["1 = 1"]
    parametros: list = []
    filtros = [
        (anos_selecionados, "ano"),
        (trimestres, "trimestre"),
        (demonstracoes_selecionadas, "demonstracao"),
        (conceitos_selecionados, "conceito"),
        (tipos_selecionados, "tipo_periodo"),
    ]
    for selecionados, coluna in filtros:
        if selecionados:
            condicoes.append(f"{coluna} IN (SELECT * FROM UNNEST(?))")
            parametros.append(selecionados)
    if origem == "Reportado":
        condicoes.append("e_derivado = false")
    elif origem == "Derivado":
        condicoes.append("e_derivado = true")
    if confianca_minima > 0:
        condicoes.append("confianca >= ?")
        parametros.append(confianca_minima)
    consulta = f"""SELECT ano, trimestre, periodo, demonstracao, conceito,
        valor_milhares_mxn, unidade, tipo_periodo, e_derivado, confianca,
        metodo, arquivo_fonte, pagina_fonte FROM dados_trimestrais
        WHERE {' AND '.join(condicoes)} ORDER BY ano, trimestre, demonstracao, conceito LIMIT 5000"""
    ui.secao("Registros", "Cada linha mantém método, arquivo e página de origem para rastreabilidade.")
    try:
        dados = consultar(conexao, consulta, parametros)
    except Exception as erro:  # noqa: BLE001 - exibido ao usuário
        st.error(f"Não foi possível aplicar os filtros: {erro}")
        return
    if dados.empty:
        ui.estado_vazio("Nenhum registro corresponde aos filtros escolhidos.")
        return
    st.caption(f"{len(dados):,} registros exibidos (limite visual: 5.000).".replace(",", "."))
    st.dataframe(dados, width="stretch", hide_index=True)


def renderizar_editor_sql(conteudo: str, versao: int) -> str:
    try:
        from streamlit_ace import st_ace

        return st_ace(value=conteudo, language="sql", theme="chrome", height=220, font_size=14, key=f"editor_sql_ace_{versao}") or conteudo
    except ImportError:
        return st.text_area("SQL", value=conteudo, height=220, key=f"editor_sql_textarea_{versao}")


def pagina_sql(conexao) -> None:
    ui.cabecalho("Consulta SQL", DESCRICOES["Consulta SQL"])
    st.write("As consultas passam por validação de leitura e rodam sobre views locais do DuckDB.")
    exemplo = st.selectbox("Consulta de exemplo", list(CONSULTAS_EXEMPLO))
    st.session_state.setdefault("versao_editor_sql", 0)
    st.session_state.setdefault("consulta_sql", CONSULTAS_EXEMPLO[exemplo])
    if st.session_state.get("exemplo_sql") != exemplo or st.button("Restaurar exemplo"):
        st.session_state["exemplo_sql"] = exemplo
        st.session_state["consulta_sql"] = CONSULTAS_EXEMPLO[exemplo]
        st.session_state["versao_editor_sql"] += 1  # nova chave força o editor a recarregar o texto
    consulta = renderizar_editor_sql(st.session_state["consulta_sql"], st.session_state["versao_editor_sql"])
    st.session_state["consulta_sql"] = consulta
    with st.expander("Tabelas disponíveis"):
        st.dataframe(
            pd.DataFrame([{"tabela": nome, "arquivo": str(caminho.relative_to(RAIZ_PROJETO))} for nome, caminho in DATASETS.items()]),
            width="stretch",
            hide_index=True,
        )
    if st.button("Executar", type="primary"):
        autorizada, mensagem = validar_consulta_leitura(consulta)
        if not autorizada:
            st.error(mensagem)
            return
        try:
            resultado = consultar(conexao, consulta)
        except Exception as erro:  # noqa: BLE001
            st.error(f"Erro ao executar SQL: {erro}")
            return
        st.success(mensagem)
        st.dataframe(resultado.head(5000), width="stretch", hide_index=True)
        st.download_button(
            "Baixar resultado CSV",
            data=resultado.to_csv(index=False).encode("utf-8-sig"),
            file_name="resultado_consulta_bimbo.csv",
            mime="text/csv",
        )


def pagina_qualidade(conexao) -> None:
    ui.cabecalho("Qualidade e rastreabilidade", DESCRICOES["Qualidade e rastreabilidade"])
    cobertura = carregar_consulta(
        conexao,
        "SELECT conceito, situacao, COUNT(*) AS periodos FROM matriz_cobertura GROUP BY conceito, situacao ORDER BY conceito, situacao",
    )
    verificacoes = carregar_consulta(
        conexao,
        "SELECT escopo, situacao, COUNT(*) AS quantidade FROM verificacoes_qualidade GROUP BY escopo, situacao ORDER BY escopo, situacao",
    )
    anomalias = carregar_consulta(conexao, "SELECT * FROM anomalias ORDER BY periodo_atual, conceito")
    revisoes = carregar_consulta(conexao, "SELECT * FROM revisao_extracao ORDER BY ano, trimestre, conceito")
    esquerda, direita = st.columns(2)
    with esquerda:
        ui.secao("Cobertura por conceito")
        st.dataframe(cobertura, width="stretch", hide_index=True)
    with direita:
        ui.secao("Status das verificações")
        st.dataframe(verificacoes, width="stretch", hide_index=True)
        if not verificacoes.empty:
            ui.painel_grafico("Verificações por situação", grafico_barras_contagem(verificacoes))
    ui.secao("Anomalias sinalizadas", "Sinalizadores orientam revisão; não corrigem valores automaticamente.")
    st.dataframe(anomalias, width="stretch", hide_index=True) if not anomalias.empty else ui.estado_vazio("Nenhuma anomalia registrada.")
    ui.secao("Itens de revisão da extração")
    st.dataframe(revisoes, width="stretch", hide_index=True) if not revisoes.empty else ui.estado_vazio("Nenhum item de revisão.")


def pagina_sobre() -> None:
    ui.cabecalho("Sobre o projeto", DESCRICOES["Sobre o projeto"])
    st.markdown(
        """
        O dashboard operacionaliza a análise de balanço apresentada na Sprint 3 do Projeto Integrador III.
        A extração parte de demonstrativos públicos do Grupo Bimbo divulgados pela BMV; os dados são
        normalizados em CSV, consultados localmente com DuckDB e apresentados com Streamlit.

        A relação com a ODS 8 — Trabalho Decente e Crescimento Econômico — é contextual: a leitura de
        crescimento, investimento e sustentabilidade financeira ajuda a discutir a capacidade de uma empresa
        manter operações e investimentos no tempo. Ela não altera os critérios financeiros da análise.
        """
    )
    ui.secao("Limitações preservadas")
    st.markdown(METODOLOGIA)
    with st.expander("Arquivos registrados no painel"):
        st.dataframe(
            pd.DataFrame([{"view": nome, "arquivo": str(caminho.relative_to(RAIZ_PROJETO))} for nome, caminho in DATASETS.items()]),
            width="stretch",
            hide_index=True,
        )


# ---------------------------------------------------------------- orquestração
def main() -> None:
    try:
        conexao = carregar_conexao()
    except Exception as erro:  # noqa: BLE001
        st.error(f"Não foi possível carregar a base: {erro}")
        st.info("Copie os CSVs do pipeline para as pastas abaixo e faça o commit no repositório.")
        st.code("\n".join(str(c.relative_to(RAIZ_PROJETO)) for c in DATASETS.values()), language="text")
        st.stop()
    with st.sidebar:
        ui.marca_sidebar()
        ui.rotulo_sidebar("Navegação")
        pagina = st.radio(
            "Navegação", PAGINAS_ANALITICAS + PAGINAS_DADOS, label_visibility="collapsed", key="pagina_atual"
        )

    if pagina in PAGINAS_ANALITICAS:
        pagina_analitica(pagina, conexao)
    elif pagina == "Exploração dos dados":
        pagina_explorar(conexao)
    elif pagina == "Consulta SQL":
        pagina_sql(conexao)
    elif pagina == "Qualidade e rastreabilidade":
        pagina_qualidade(conexao)
    else:
        pagina_sobre()
    ui.rodape()


if __name__ == "__main__":
    main()
