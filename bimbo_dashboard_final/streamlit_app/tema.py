"""Identidade visual: paleta, CSS global e tema Altair."""

from __future__ import annotations

import altair as alt
import streamlit as st


AZUL = "#0B3A8F"
AZUL_ESCURO = "#082B6B"
AZUL_CLARO = "#E8EEF9"
TEXTO = "#1B2437"
TEXTO_SUAVE = "#5A6479"
BORDA = "#DDE2EC"
SUPERFICIE = "#F3F5F9"
ALTA = "#0B7A4B"
QUEDA = "#B42318"
ALERTA = "#B26A00"

# Paleta categórica distinguível por daltonismo; cada série também varia no traçado.
SERIES = ["#0B3A8F", "#D9730D", "#0E8F8A", "#7A5AA6", "#6B7280"]
TRACADOS = [[1, 0], [6, 3], [2, 2], [8, 3, 2, 3], [1, 0]]

FONTE = "Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

CSS = f"""
<style>
:root {{ --azul:{AZUL}; --azul-claro:{AZUL_CLARO}; --texto:{TEXTO}; --suave:{TEXTO_SUAVE};
        --borda:{BORDA}; --sup:{SUPERFICIE}; --alta:{ALTA}; --queda:{QUEDA}; --alerta:{ALERTA}; }}
html, body, [class*="css"] {{ font-family:{FONTE}; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
  background:#F7F9FC !important; color:var(--texto);
}}
[data-testid="stMainBlockContainer"], .block-container {{
  padding-top:1.2rem !important; padding-bottom:2rem !important;
  padding-left:clamp(1rem, 2.2vw, 3rem) !important;
  padding-right:clamp(1rem, 2.2vw, 3rem) !important;
  max-width:none !important; width:100% !important;
}}
header[data-testid="stHeader"] {{ background:transparent; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background:{SUPERFICIE}; border-right:1px solid var(--borda); }}
section[data-testid="stSidebar"] .block-container {{ padding-top:1rem; }}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [role="radiogroup"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] small {{ color:var(--texto) !important; }}
.sb-marca {{ display:flex; align-items:center; gap:.6rem; padding:.2rem 0 .8rem 0;
            border-bottom:1px solid var(--borda); margin-bottom:.8rem; }}
.sb-marca img {{ max-height:38px; max-width:140px; }}
.sb-marca .nome {{ font-weight:800; color:var(--azul); font-size:1.15rem; letter-spacing:.02em; }}
.sb-marca .sub {{ color:var(--suave); font-size:.74rem; line-height:1.2; }}
.sb-rotulo {{ text-transform:uppercase; letter-spacing:.08em; font-size:.68rem; font-weight:700;
             color:var(--suave); margin:.9rem 0 .3rem 0; }}

/* Cabeçalho institucional */
.cab {{ display:flex; align-items:center; gap:1rem; padding:1rem 1.25rem; margin-bottom:1rem;
       background:linear-gradient(0deg,{AZUL},{AZUL}); color:#fff; border-radius:12px; }}
.cab img {{ max-height:46px; background:#fff; border-radius:8px; padding:6px 10px; }}
.cab h1 {{ font-size:1.55rem; margin:0; padding:0; color:#fff; line-height:1.2; }}
.cab p {{ margin:.15rem 0 0 0; color:#D6E0F5; font-size:.9rem; }}
.cab .selo {{ margin-left:auto; text-align:right; font-size:.78rem; color:#D6E0F5; }}
.cab .selo b {{ display:block; color:#fff; font-size:1.05rem; }}

/* Cabeçalho de seção */
.secao {{ margin:1.4rem 0 .6rem 0; padding-left:.75rem; border-left:4px solid var(--azul); }}
.secao h2 {{ font-size:1.2rem; margin:0; padding:0; color:var(--texto); }}
.secao p {{ margin:.15rem 0 0 0; color:var(--suave); font-size:.88rem; }}

/* Card de KPI */
.kpi {{ background:#fff; border:1px solid var(--borda); border-radius:12px; padding:.85rem 1rem;
       box-shadow:0 1px 2px rgba(16,24,40,.05); height:100%; min-height:128px; }}
.kpi .nome {{ color:var(--suave); font-size:.78rem; font-weight:600; text-transform:uppercase;
             letter-spacing:.04em; display:flex; justify-content:space-between; gap:.4rem; }}
.kpi .info {{ cursor:help; color:var(--azul); font-weight:700; border:1px solid var(--azul);
             border-radius:50%; width:1.05rem; height:1.05rem; line-height:1rem; text-align:center;
             font-size:.68rem; flex:0 0 auto; }}
.kpi .valor {{ font-size:1.75rem; font-weight:800; color:var(--texto); margin-top:.35rem; line-height:1.1; }}
.kpi .unid {{ font-size:.85rem; font-weight:600; color:var(--suave); margin-left:.25rem; }}
.kpi .delta {{ margin-top:.45rem; font-size:.8rem; font-weight:600; }}
.kpi .delta.alta {{ color:var(--alta); }} .kpi .delta.queda {{ color:var(--queda); }}
.kpi .delta.estavel, .kpi .delta.nd {{ color:var(--suave); }}
.kpi .delta small {{ color:var(--suave); font-weight:500; }}
.kpi.destaque {{ border-top:4px solid var(--azul); }}

/* Status */
.chip {{ display:inline-block; padding:.12rem .6rem; border-radius:999px; font-size:.78rem; font-weight:700;
        border:1px solid; white-space:nowrap; }}
.chip.neutro {{ color:{AZUL}; background:{AZUL_CLARO}; border-color:#B9C8E8; }}
.chip.atencao {{ color:#8A5300; background:#FFF4E0; border-color:#F2D29B; }}
.chip.ok {{ color:#075E3A; background:#E6F5EE; border-color:#A9DBC3; }}
.chip.nd {{ color:var(--suave); background:var(--sup); border-color:var(--borda); }}

/* Diagnóstico */
.diag {{ background:#fff; border:1px solid var(--borda); border-radius:12px; padding:.8rem 1rem; height:100%; }}
.diag .dim {{ font-weight:800; color:var(--texto); margin-bottom:.35rem; }}
.diag .evid {{ font-size:.86rem; margin:.45rem 0 .3rem 0; color:var(--texto); }}
.diag .ress {{ font-size:.78rem; color:var(--suave); }}

/* Rodapé / fonte */
.rodape {{ margin-top:2rem; padding-top:.8rem; border-top:1px solid var(--borda); color:var(--suave);
          font-size:.76rem; text-align:center; }}
.fonte {{ color:var(--suave); font-size:.76rem; margin:.2rem 0 .6rem 0; }}

/* Controles nativos */
div[data-testid="stDataFrame"] {{ border:1px solid var(--borda); border-radius:10px; overflow:hidden; }}
div[data-testid="stExpander"] {{ border:1px solid var(--borda); border-radius:10px; }}
button[kind="primary"] {{ background:var(--azul); border-color:var(--azul); }}
:focus-visible {{ outline:3px solid #7FA2E6 !important; outline-offset:2px; }}

@media (max-width: 900px) {{
  .cab {{ flex-wrap:wrap; }} .cab .selo {{ margin-left:0; text-align:left; }}
  .kpi .valor {{ font-size:1.45rem; }}
  [data-testid="stMainBlockContainer"], .block-container {{ padding-left:1rem !important; padding-right:1rem !important; }}
}}
</style>
"""


def aplicar_tema() -> None:
    """Injeta CSS e registra o tema Altair padrão."""

    st.markdown(CSS, unsafe_allow_html=True)

    def _tema():
        return {
            "config": {
                "background": "#FFFFFF",
                "view": {"stroke": "transparent"},
                "font": "Inter, Segoe UI, Roboto, Arial, sans-serif",
                "axis": {
                    "labelColor": TEXTO_SUAVE, "titleColor": TEXTO_SUAVE, "labelFontSize": 11,
                    "titleFontSize": 11, "titleFontWeight": 600, "gridColor": "#E9EDF4",
                    "domainColor": BORDA, "tickColor": BORDA,
                },
                "legend": {"labelColor": TEXTO, "titleColor": TEXTO_SUAVE, "orient": "bottom",
                           "labelFontSize": 11, "symbolType": "stroke", "symbolStrokeWidth": 3},
                "range": {"category": SERIES},
                "line": {"strokeWidth": 2.4},
            }
        }

    if hasattr(alt, "theme"):  # Altair >= 5.5
        alt.theme.register("bimbo", enable=True)(_tema)
    else:
        alt.themes.register("bimbo", _tema)
        alt.themes.enable("bimbo")
