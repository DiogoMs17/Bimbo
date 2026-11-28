"""Conferências dos indicadores exibidos no dashboard financeiro."""

from __future__ import annotations

import unittest
import sys
from pathlib import Path

import pandas as pd

RAIZ_DASHBOARD = Path(__file__).resolve().parents[1]
if str(RAIZ_DASHBOARD) not in sys.path:
    sys.path.insert(0, str(RAIZ_DASHBOARD))

from streamlit_app.analise import preparar_indicadores
from streamlit_app.data import criar_conexao, consultar


class TesteConsistenciaDashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.conexao = criar_conexao()
        cls.dados = preparar_indicadores(
            consultar(cls.conexao, "SELECT * FROM indicadores_financeiros ORDER BY ano, trimestre")
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.conexao.close()

    def test_serie_tem_73_trimestres_sem_4t2013(self) -> None:
        self.assertEqual(len(self.dados), 73)
        self.assertNotIn("2013-Q4", self.dados["periodo"].tolist())

    def test_liquidez_e_capital_de_giro_fecham_com_os_saldos(self) -> None:
        linha = self.dados.loc[self.dados["periodo"] == "2026-Q2"].iloc[0]
        self.assertAlmostEqual(linha["liquidez_corrente"], linha["ativos_circulantes"] / linha["passivos_circulantes"])
        self.assertAlmostEqual(
            linha["liquidez_seca"],
            (linha["ativos_circulantes"] - linha["estoques"]) / linha["passivos_circulantes"],
        )
        self.assertAlmostEqual(linha["capital_giro"], linha["ativos_circulantes"] - linha["passivos_circulantes"])

    def test_ciclo_de_caixa_fecha_com_seus_prazos(self) -> None:
        validos = self.dados.dropna(subset=["ciclo_conversao_caixa_dias"])
        calculado = (
            validos["prazo_medio_recebimento_dias"]
            + validos["prazo_medio_estoque_dias"]
            - validos["prazo_medio_pagamento_dias"]
        )
        pd.testing.assert_series_equal(
            validos["ciclo_conversao_caixa_dias"].reset_index(drop=True),
            calculado.reset_index(drop=True),
            check_names=False,
        )

    def test_crescimento_trimestral_e_ttm_sao_medidas_distintas(self) -> None:
        atual = self.dados.loc[self.dados["periodo"] == "2026-Q2"].iloc[0]
        anterior = self.dados.loc[self.dados["periodo"] == "2025-Q2"].iloc[0]
        crescimento_trimestral = (atual["receita"] / anterior["receita"] - 1) * 100
        crescimento_ttm = (atual["receita_ttm"] / anterior["receita_ttm"] - 1) * 100
        self.assertAlmostEqual(atual["crescimento_receita_aa_pct"], crescimento_trimestral)
        self.assertAlmostEqual(crescimento_trimestral, -0.106058, places=5)
        self.assertAlmostEqual(crescimento_ttm, -0.881740, places=5)

    def test_composicao_exibida_deixa_parcela_para_outros_ativos(self) -> None:
        soma = self.dados[
            [
                "caixa_sobre_ativos_circulantes_pct",
                "contas_receber_sobre_ativos_circulantes_pct",
                "estoques_sobre_ativos_circulantes_pct",
            ]
        ].sum(axis=1)
        self.assertTrue((soma < 100).all())
        self.assertTrue((soma > 0).all())


if __name__ == "__main__":
    unittest.main()
