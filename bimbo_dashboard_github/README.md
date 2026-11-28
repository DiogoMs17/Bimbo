# Dashboard de análise financeira — Grupo Bimbo

Aplicação da Sprint 3 (Projeto Integrador III) redesenhada como painel executivo. Usa os CSVs do pipeline, registra views locais no DuckDB e não altera os dados de origem.

## Execução

Na raiz do projeto (Python 3.10+):

```powershell
python -m pip install -r requirements.txt
python -m streamlit run .\streamlit_app\app.py
```

Se `python` apontar para o atalho da Microsoft Store, use o caminho completo do interpretador instalado.
Requisitos: Streamlit ≥ 1.50 (usa `width="stretch"` e `st.metric(border=True)`).

## Logotipo oficial

Coloque o arquivo oficial em `streamlit_app/assets/logo_bimbo.svg` (ou `.png`, `.jpg`, `.webp`). Ele aparece na barra lateral e no cabeçalho. Sem o arquivo, o painel exibe apenas o nome em texto; nenhum logotipo é redesenhado.

## Estrutura

| Arquivo | Papel |
|---|---|
| `streamlit_app/app.py` | Navegação, páginas e orquestração |
| `streamlit_app/tema.py` | Paleta, CSS global, tema Altair |
| `streamlit_app/componentes.py` | Cabeçalho, seções, cards de KPI, status, avisos, estados vazios, rodapé |
| `streamlit_app/graficos.py` | Gráficos Altair padronizados |
| `streamlit_app/metricas.py` | Metadados dos KPIs e cálculo de variação (funções puras) |
| `streamlit_app/analise.py`, `data.py`, `sql.py` | Regras de negócio, acesso DuckDB e validação SQL (preservados) |
| `.streamlit/config.toml` | Tema base do Streamlit |

## Páginas

Dashboard analítico · Crescimento e rentabilidade · Liquidez e capital de giro · Solvência e cobertura financeira · Caixa e investimentos · Composição dos passivos · Exploração dos dados · Qualidade e rastreabilidade · Consulta SQL · Sobre o projeto.

Controles analíticos na barra lateral: intervalo histórico, trimestre em leitura e janela de comparação. A ponte de passivos aceita dois períodos.

## Variações nos cartões

Cada variação é a diferença real contra o mesmo trimestre do ano anterior (p.p. para percentuais, % para receita); sem dado comparável, o cartão informa isso. Não há julgamento de bom ou ruim nos deltas.

## Views DuckDB

`dados_trimestrais`, `dados_reportados`, `dados_extraidos`, `dados_derivados`, `matriz_cobertura`, `anomalias`, `verificacoes_qualidade`, `revisao_extracao`, `indicadores_financeiros`, `resumo_periodos`, `resumo_ttm_sprint3`, `ponte_liquidez`, `reconciliacao_liquidez`, `normalizacao_4t2022`, `eventos_relevantes`.

## Limitações preservadas

- 4T2013 permanece fora da série trimestral (documento anual);
- FCO de 1T2008 a 2T2009 tem baixa confiança;
- a dívida financeira explícita não cobre todo o histórico; passivos totais não são dívida;
- valores nominais em MXN não isolam inflação e câmbio;
- projeto acadêmico, sem recomendação de investimento ou avaliação de crédito.

## Divergências para revisão

- O texto de metodologia fixa "73 trimestres, 1T2008–2T2026"; não é calculado a partir dos dados.
- `validar_consulta_leitura` é uma validação lexical; a conexão DuckDB em memória não é aberta como somente leitura. Mantido como estava.
- As linhas de referência 1,0x (liquidez, FCO/CapEx) e 3,0x (cobertura de juros) são os limiares já usados em `montar_diagnostico`.
- O cartão de Receita TTM mostra a variação da própria receita TTM contra o ano anterior (2T2026: −0,9%), enquanto `crescimento_receita_aa_pct` na base é −0,1%; o diagnóstico original rotula esse último como "Receita TTM a/a". Mantido como está; vale confirmar a definição da coluna.
