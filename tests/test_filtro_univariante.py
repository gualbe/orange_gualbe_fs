# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Filtro Univariante, sin pantalla: todas las combinaciones de método y
puntuación, y r_regression por valor absoluto."""
import unittest

import comun  # noqa: F401  (antes que Orange)

import numpy as np
import scipy.sparse as sp
from sklearn.feature_selection import (
    SelectFdr, SelectFpr, SelectFwe, SelectKBest, SelectPercentile,
    chi2, f_classif, f_regression,
)

from Orange.data import ContinuousVariable, DiscreteVariable, Domain, Table
from Orange.widgets.tests.base import WidgetTest

from orangecontrib.orange_gualbe_fs.widgets.owunivariateselection import \
    OWUnivariateSelection

# Posiciones de los ajustes guardados: no pueden cambiar entre versiones
K, PERCENTIL, FPR, FDR, FWE = range(5)
CHI2, F_CLASSIF, F_REGRESSION, R_REGRESSION = range(4)

METODOS = {
    K: (SelectKBest, "k", (1, 2, 3, 100)),
    PERCENTIL: (SelectPercentile, "percentile", (1, 25, 60, 100)),
    FPR: (SelectFpr, "alpha", (0.0, 0.01, 0.05, 1.0)),
    FDR: (SelectFdr, "alpha", (0.0, 0.01, 0.05, 1.0)),
    FWE: (SelectFwe, "alpha", (0.0, 0.01, 0.05, 1.0)),
}
CONSTANTES = (3.0, 0.1, 1e6, 0.0, -7.3, 1234.567)
DISPERSAS = (sp.csr_matrix, sp.csc_matrix)


def pearson_abs(x, y):
    """|r| con su definición, sin scikit-learn."""
    if x.min() == x.max() or y.min() == y.max():
        return 0.0
    dx, dy = x - x.mean(), y - y.mean()
    return abs(dx @ dy) / np.sqrt((dx @ dx) * (dy @ dy))


def mejores(tabla, cuantos):
    """Nombres de los `cuantos` atributos de mayor |r|, en el orden de la tabla."""
    r = [pearson_abs(x, tabla.Y) for x in tabla.X.T]
    elegidos = sorted(np.argsort(r)[::-1][:cuantos])
    return [tabla.domain.attributes[i].name for i in elegidos]


def tabla(X, y):
    return Table.from_numpy(
        Domain([ContinuousVariable(f"x{i}") for i in range(X.shape[1])],
               ContinuousVariable("y")), X, y)


def dispersa(datos, formato):
    copia = datos.copy()
    with copia.unlocked():
        copia.X = formato(datos.X)
    return copia


def sintetica(semilla, n=40, atributos=12):
    azar = np.random.RandomState(semilla)
    X = azar.normal(size=(n, atributos))
    X[:, 3] *= -1
    return X, X[:, :4] @ azar.normal(size=4) + azar.normal(size=n)


class TestFiltroUnivariante(WidgetTest):
    def crea(self, **ajustes):
        self.widget = self.create_widget(
            OWUnivariateSelection, stored_settings=ajustes)
        return self.widget

    def salida(self, datos):
        self.send_signal(OWUnivariateSelection.Inputs.data, datos)
        return self.get_output(OWUnivariateSelection.Outputs.data)

    def elige(self, datos, metodo, puntuacion, valor):
        self.crea(method_index=metodo, scoring_index=puntuacion,
                  **{METODOS[metodo][1]: valor})
        salida = self.salida(datos)
        self.assertFalse(self.widget.Error.active)
        self.assertEqual(self.widget.scoring_index, puntuacion)
        self.assertIs(salida.domain.class_var, datos.domain.class_var)
        self.assertEqual(len(salida), len(datos))
        return [a.name for a in salida.domain.attributes]

    # r_regression por valor absoluto

    def test_housing_k(self):
        housing = Table("housing")
        self.assertEqual(set(self.elige(housing, K, R_REGRESSION, 3)),
                         {"LSTAT", "PTRATIO", "RM"})
        for k in range(1, 14):
            with self.subTest(k=k):
                self.assertEqual(self.elige(housing, K, R_REGRESSION, k),
                                 mejores(housing, k))

    def test_housing_percentil(self):
        housing = Table("housing")
        # Cuántos de los 13 atributos corresponden a cada percentil
        for percentil, cuantos in ((1, 1), (10, 2), (20, 3), (30, 4), (40, 5),
                                   (60, 8), (90, 11), (100, 13)):
            with self.subTest(percentil=percentil):
                self.assertEqual(
                    self.elige(housing, PERCENTIL, R_REGRESSION, percentil),
                    mejores(housing, cuantos))

    def test_igual_que_f_regression(self):
        for semilla in range(10):
            datos = tabla(*sintetica(semilla))
            for metodo, valores in ((K, (1, 3, 5, 8)), (PERCENTIL, (10, 35, 70))):
                for valor in valores:
                    with self.subTest(semilla=semilla, metodo=metodo, valor=valor):
                        self.assertEqual(
                            self.elige(datos, metodo, R_REGRESSION, valor),
                            self.elige(datos, metodo, F_REGRESSION, valor))

    def test_columnas_constantes(self):
        for constante in CONSTANTES:
            for semilla in range(5):
                X, y = sintetica(semilla)
                X[:, 5] = constante
                datos = tabla(X, y)
                for formato in (None,) + DISPERSAS:
                    entrada = dispersa(datos, formato) if formato else datos
                    with self.subTest(constante=constante, semilla=semilla,
                                      formato=formato):
                        # Las 11 columnas que varían pasan por delante
                        nombres = self.elige(entrada, K, R_REGRESSION, 11)
                        self.assertNotIn("x5", nombres)
                        self.assertEqual(
                            self.elige(entrada, K, R_REGRESSION, 3),
                            mejores(datos, 3))

    def test_dispersa(self):
        X, y = sintetica(0)
        X[np.abs(X) < 0.5] = 0
        datos = tabla(X, y)
        for formato in DISPERSAS:
            entrada = dispersa(datos, formato)
            self.assertTrue(sp.issparse(entrada.X))
            for k in range(1, 13):
                with self.subTest(formato=formato, k=k):
                    self.assertEqual(self.elige(entrada, K, R_REGRESSION, k),
                                     mejores(datos, k))

    def test_objetivo_constante(self):
        X, _ = sintetica(0)
        for constante in CONSTANTES:
            y = np.full(len(X), constante)
            y[3] = np.nan
            datos = tabla(X, y)
            for formato in (None,) + DISPERSAS:
                entrada = dispersa(datos, formato) if formato else datos
                for metodo in (K, PERCENTIL, FPR):
                    for puntuacion in (F_REGRESSION, R_REGRESSION):
                        with self.subTest(constante=constante, formato=formato,
                                          metodo=metodo, puntuacion=puntuacion):
                            self.crea(method_index=metodo,
                                      scoring_index=puntuacion, k=3)
                            self.assertIsNone(self.salida(entrada))
                            self.assertTrue(
                                self.widget.Error.constant_target.is_shown())
        # Y con una sola clase
        iris = Table("iris")[:50]
        for puntuacion in (CHI2, F_CLASSIF):
            with self.subTest(puntuacion=puntuacion):
                self.crea(scoring_index=puntuacion, k=2)
                self.assertIsNone(self.salida(iris))
                self.assertTrue(self.widget.Error.constant_target.is_shown())
                self.assertIsNotNone(self.salida(Table("iris")))
                self.assertFalse(self.widget.Error.active)

    def test_una_tabla_estrecha_no_cambia_el_ajuste(self):
        self.crea(method_index=K, scoring_index=F_REGRESSION, k=5)
        X, y = sintetica(0)
        self.salida(tabla(X[:, :3], y))
        self.assertIn("Número de atributos: se usan 3, no los 5 pedidos",
                      self.widget.info_label.text())
        datos = tabla(X, y)
        nombres = self.elige(datos, K, F_REGRESSION, 5)
        self.crea(method_index=K, scoring_index=F_REGRESSION, k=5)
        self.salida(tabla(X[:, :3], y))
        self.assertEqual(self.widget.k, 5)
        salida = self.salida(datos)
        self.assertEqual([a.name for a in salida.domain.attributes], nombres)
        self.assertEqual(len(nombres), 5)
        self.assertNotIn("pedidos", self.widget.info_label.text())

    def test_columna_con_gran_desplazamiento(self):
        # Una fecha en segundos que varía poco: sin centrarla, r_regression
        # pierde la precisión y puede dar cualquier valor, también infinito
        for semilla in range(20):
            X, y = sintetica(semilla, n=200)
            X[:, 5] = 1.7e9 + 5 * X[:, 5]
            datos = tabla(X, y)
            for k in (1, 3, 6, 11):
                with self.subTest(semilla=semilla, k=k):
                    self.assertEqual(self.elige(datos, K, R_REGRESSION, k),
                                     mejores(datos, k))

    def test_valores_ausentes(self):
        X, y = sintetica(0)
        X[3, 2] = np.nan
        self.crea(method_index=K, scoring_index=R_REGRESSION, k=3)
        self.assertIsNone(self.salida(tabla(X, y)))
        self.assertTrue(self.widget.Error.selection_failed.is_shown())

    def test_r_regression_sin_p_valores(self):
        housing = Table("housing")
        for metodo in (FPR, FDR, FWE):
            with self.subTest(metodo=metodo):
                self.crea(method_index=metodo, scoring_index=R_REGRESSION)
                self.assertIsNone(self.salida(housing))
                self.assertTrue(self.widget.Error.selection_failed.is_shown())
                self.assertIn("no calcula p-valores",
                              str(self.widget.Error.selection_failed))
                # El error se va al elegir otra puntuación
                self.widget.scoring_group.buttons[F_REGRESSION].click()
                self.assertFalse(self.widget.Error.selection_failed.is_shown())
                self.assertIsNotNone(
                    self.get_output(OWUnivariateSelection.Outputs.data))

    # El resto de combinaciones

    def test_igual_que_sklearn(self):
        azar = np.random.RandomState(0)
        X = azar.uniform(0, 5, size=(60, 8))
        clases = (X[:, 0] + X[:, 1] + azar.normal(size=60) > 5).astype(float)
        clasificacion = Table.from_numpy(
            Domain([ContinuousVariable(f"x{i}") for i in range(8)],
                   DiscreteVariable("clase", values=("a", "b"))), X, clases)
        casos = [(CHI2, chi2, Table("iris")), (CHI2, chi2, clasificacion),
                 (F_CLASSIF, f_classif, Table("iris")),
                 (F_CLASSIF, f_classif, clasificacion),
                 (F_REGRESSION, f_regression, Table("housing")),
                 (F_REGRESSION, f_regression, tabla(*sintetica(0)))]
        for puntuacion, funcion, datos in casos:
            atributos = datos.domain.attributes
            for metodo, (clase, parametro, valores) in METODOS.items():
                for valor in valores:
                    if metodo == K:
                        valor = min(valor, len(atributos))
                    with self.subTest(puntuacion=puntuacion, metodo=metodo,
                                      valor=valor, datos=datos.name):
                        selector = clase(funcion, **{parametro: valor})
                        selector.fit(datos.X, datos.Y)
                        self.assertEqual(
                            self.elige(datos, metodo, puntuacion, valor),
                            [atributos[i].name
                             for i in selector.get_support(True)])

    # Flujos guardados

    def test_ajuste_guardado(self):
        self.crea(scoring_index=3, method_index=0, k=3)
        self.salida(Table("housing"))
        marcados = [b.text() for b in self.widget.scoring_group.buttons
                    if b.isChecked()]
        self.assertEqual(marcados, ["Correlación de Pearson (r_regression)"])
        self.assertEqual(self.widget.scoring_index, 3)
        guardado = self.widget.settingsHandler.pack_data(self.widget)
        self.assertEqual(guardado["scoring_index"], 3)

    def test_orden_de_las_puntuaciones(self):
        self.crea()
        self.assertEqual(
            [b.text() for b in self.widget.scoring_group.buttons],
            ["Chi-cuadrado (chi2)", "ANOVA F (f_classif)",
             "Regresión F (f_regression)",
             "Correlación de Pearson (r_regression)"])


if __name__ == "__main__":
    unittest.main()
