# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Selección Embebida, sin pantalla: cada estimador y umbral frente a
scikit-learn, ajustes guardados, casos límite y aplicación manual."""
import unittest

import comun  # noqa: F401  (antes que Orange)

import numpy as np
import scipy.sparse as sp
from AnyQt.QtWidgets import QPushButton
from sklearn.datasets import make_classification, make_regression
from sklearn.ensemble import (
    AdaBoostClassifier, AdaBoostRegressor, ExtraTreesClassifier,
    ExtraTreesRegressor, GradientBoostingClassifier, GradientBoostingRegressor,
    RandomForestClassifier, RandomForestRegressor,
)
from sklearn.feature_selection import SelectFromModel
from sklearn.linear_model import (
    ElasticNet, Lasso, LinearRegression, LogisticRegression, Ridge,
    SGDClassifier, SGDRegressor,
)
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from Orange.data import ContinuousVariable, DiscreteVariable, Domain, Table
from Orange.widgets.tests.base import WidgetTest
from orangewidget.tests.utils import simulate

from orangecontrib.orange_gualbe_fs.widgets.owembeddedselection import \
    OWEmbeddedSelection

CLAS, REG = "clasificación", "regresión"
MEDIA, MEDIANA, PERSONALIZADO = range(3)

# Lo que debe haber detrás de cada opción, escrito aparte del widget
ESTIMADORES = {
    CLAS: [
        ("Regresión Logística", lambda: LogisticRegression(max_iter=1000)),
        ("SVM Lineal", lambda: LinearSVC(max_iter=5000)),
        ("Descenso de Gradiente Estocástico (SGD)",
         lambda: SGDClassifier(random_state=0)),
        ("Árbol de Decisión", lambda: DecisionTreeClassifier(random_state=0)),
        ("Bosque Aleatorio",
         lambda: RandomForestClassifier(n_estimators=100, random_state=0)),
        ("Extra Trees",
         lambda: ExtraTreesClassifier(n_estimators=100, random_state=0)),
        ("Potenciación del Gradiente (Gradient Boosting)",
         lambda: GradientBoostingClassifier(random_state=0)),
        ("AdaBoost", lambda: AdaBoostClassifier(random_state=0)),
    ],
    REG: [
        ("Regresión Lineal", LinearRegression),
        ("Ridge", Ridge),
        ("Lasso", Lasso),
        ("ElasticNet", ElasticNet),
        ("Descenso de Gradiente Estocástico (SGD)",
         lambda: SGDRegressor(random_state=0)),
        ("Árbol de Decisión", lambda: DecisionTreeRegressor(random_state=0)),
        ("Bosque Aleatorio",
         lambda: RandomForestRegressor(n_estimators=100, random_state=0)),
        ("Extra Trees",
         lambda: ExtraTreesRegressor(n_estimators=100, random_state=0)),
        ("Potenciación del Gradiente (Gradient Boosting)",
         lambda: GradientBoostingRegressor(random_state=0)),
        ("AdaBoost", lambda: AdaBoostRegressor(random_state=0)),
    ],
}
UMBRALES = {MEDIA: "mean", MEDIANA: "median"}
# Claves que se guardan en el flujo, en el orden de las listas
CLAVES = {
    CLAS: ["logistic", "linear_svc", "sgd", "decision_tree", "random_forest",
           "extra_trees", "gradient_boosting", "adaboost"],
    REG: ["linear", "ridge", "lasso", "elastic_net", "sgd", "decision_tree",
          "random_forest", "extra_trees", "gradient_boosting", "adaboost"],
}
AJUSTE = {CLAS: "classification_estimator", REG: "regression_estimator"}


def modelo(tipo, indice):
    """Ajuste que elige el modelo de esa posición para ese tipo de tabla."""
    return {AJUSTE[tipo]: CLAVES[tipo][indice]}


def tabla(tipo, n=60, atributos=6, semilla=0):
    if tipo == CLAS:
        X, y = make_classification(n_samples=n, n_features=atributos,
                                   n_informative=3, n_redundant=1,
                                   n_classes=3, n_clusters_per_class=1,
                                   random_state=semilla)
        clase = DiscreteVariable("clase", values=("a", "b", "c"))
    else:
        X, y = make_regression(n_samples=n, n_features=atributos,
                               n_informative=3, noise=5, random_state=semilla)
        clase = ContinuousVariable("y")
    return Table.from_numpy(
        Domain([ContinuousVariable(f"x{i}") for i in range(atributos)], clase),
        X, y.astype(float))


def esperado(datos, tipo, estimador=0, modo=MEDIA, valor=0.0, maximo=None,
             X=None):
    """Nombres de los atributos que elige scikit-learn con esos parámetros."""
    n = len(datos.domain.attributes)
    selector = SelectFromModel(
        ESTIMADORES[tipo][estimador][1](),
        threshold=UMBRALES.get(modo, valor),
        max_features=None if maximo is None else min(maximo, n))
    selector.fit(datos.X if X is None else X, datos.Y)
    return [a.name for a, s in zip(datos.domain.attributes,
                                   selector.get_support()) if s]


class TestSeleccionEmbebida(WidgetTest):
    def crea(self, **ajustes):
        self.widget = self.create_widget(OWEmbeddedSelection,
                                         stored_settings=ajustes)
        return self.widget

    def envia(self, datos):
        self.send_signal(OWEmbeddedSelection.Inputs.data, datos)
        return self.salida()

    def salida(self):
        return self.get_output(OWEmbeddedSelection.Outputs.data)

    def nombres(self, salida=None):
        salida = self.salida() if salida is None else salida
        self.assertIsNotNone(salida)
        return [a.name for a in salida.domain.attributes]

    def sin_errores(self):
        self.assertFalse(self.widget.Error.active,
                         [str(e) for e in self.widget.Error.active])

    def casilla(self):
        return self.widget.max_features_spin.cbox

    def elige(self, estimador, modo, valor, maximo):
        """Elige cada opción en la interfaz, también la que ya está."""
        w = self.widget
        simulate.combobox_activate_index(w.estimator_combo, estimador)
        simulate.combobox_activate_index(w.controls.threshold_mode, modo)
        if modo == PERSONALIZADO:
            w.threshold_value = valor
            w._on_param_changed()
        if (maximo is not None) != self.casilla().isChecked():
            self.casilla().click()
        if maximo is not None:
            w.max_features = maximo
            w._on_param_changed()

    def comprueba(self, datos, tipo, estimador, modo=MEDIA, valor=0.0,
                  maximo=None):
        self.crea(auto_apply=True)
        self.envia(datos)
        self.elige(estimador, modo, valor, maximo)
        self.sin_errores()
        self.assertEqual(self.widget.estimator_combo.currentText(),
                         ESTIMADORES[tipo][estimador][0])
        salida = self.salida()
        self.assertIs(salida.domain.class_var, datos.domain.class_var)
        self.assertEqual(len(salida), len(datos))
        self.assertEqual(self.nombres(salida),
                         esperado(datos, tipo, estimador, modo, valor, maximo))

    # Cálculo

    def test_cada_estimador_y_umbral(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo)
            for estimador in range(len(ESTIMADORES[tipo])):
                casos = [(MEDIA, 0.0, None), (MEDIANA, 0.0, None),
                         (PERSONALIZADO, 0.0, None), (PERSONALIZADO, 0.05, None),
                         (PERSONALIZADO, 0.5, None), (MEDIA, 0.0, 2),
                         (MEDIANA, 0.0, 100), (PERSONALIZADO, 0.0, 1)]
                for modo, valor, maximo in casos:
                    with self.subTest(tipo=tipo, estimador=estimador, modo=modo,
                                      valor=valor, maximo=maximo):
                        self.comprueba(datos, tipo, estimador, modo, valor,
                                       maximo)

    def test_ningun_atributo_supera_el_umbral(self):
        datos = tabla(REG)
        self.crea(**modelo(REG, 1), threshold_mode=PERSONALIZADO,
                  threshold_value=999.0)
        salida = self.envia(datos)
        self.assertEqual(self.nombres(salida), [])
        self.assertTrue(self.widget.Warning.no_features_selected.is_shown())

    # Ajustes guardados

    def marcados(self):
        w = self.widget
        return (w.estimator_combo.currentIndex(),
                w.controls.threshold_mode.currentIndex(),
                w.threshold_value, self.casilla().isChecked(),
                w.max_features_spin.isEnabled(), w.max_features)

    def test_ajustes_guardados_con_los_datos_despues(self):
        ajustes = dict(classification_estimator="extra_trees",
                       regression_estimator="decision_tree",
                       threshold_mode=PERSONALIZADO,
                       threshold_value=0.12, limit_max_features=True,
                       max_features=3, auto_apply=False)
        self.crea(**ajustes)
        self.assertIsNone(self.salida())
        for tipo in (CLAS, REG, CLAS, None, CLAS):
            with self.subTest(tipo=tipo):
                datos = tabla(tipo) if tipo else None
                self.envia(datos)
                if tipo is None:
                    self.assertIsNone(self.salida())
                    continue
                self.sin_errores()
                self.assertEqual(self.marcados(), (5, PERSONALIZADO, 0.12,
                                                   True, True, 3))
                self.assertEqual(self.nombres(), esperado(
                    datos, tipo, 5, PERSONALIZADO, 0.12, 3))
        guardado = self.widget.settingsHandler.pack_data(self.widget)
        for clave, valor in ajustes.items():
            self.assertEqual(guardado[clave], valor, clave)

    def test_ajuste_guardado_de_regresion(self):
        self.crea(**modelo(REG, 9), threshold_mode=MEDIANA)
        datos = tabla(REG)
        self.envia(datos)
        self.sin_errores()
        self.assertEqual(self.widget.estimator_combo.currentText(), "AdaBoost")
        self.assertEqual(self.nombres(), esperado(datos, REG, 9, MEDIANA))

    def test_ida_y_vuelta_entre_tipos(self):
        # Cada tipo conserva el modelo que se eligió con él; si el elegido
        # existe en los dos tipos, pasa también al otro
        clas, reg = ESTIMADORES[CLAS], ESTIMADORES[REG]
        nombres_reg = [nombre for nombre, _ in reg]
        datos = {CLAS: tabla(CLAS, atributos=4), REG: tabla(REG, atributos=4)}
        for i_clas in range(len(clas)):
            for i_reg in range(len(reg)):
                with self.subTest(clas=clas[i_clas][0], reg=reg[i_reg][0]):
                    self.crea(threshold_mode=MEDIANA)
                    self.envia(datos[CLAS])
                    simulate.combobox_activate_index(
                        self.widget.estimator_combo, i_clas)
                    self.envia(datos[REG])
                    nombre_clas = clas[i_clas][0]
                    if nombre_clas in nombres_reg:
                        self.assertEqual(
                            self.widget.estimator_combo.currentText(),
                            nombre_clas)
                    simulate.combobox_activate_index(
                        self.widget.estimator_combo, i_reg)
                    final_clas = i_clas
                    nombres_clas = [nombre for nombre, _ in clas]
                    if reg[i_reg][0] in nombres_clas:
                        final_clas = nombres_clas.index(reg[i_reg][0])
                    for tipo, indice in ((CLAS, final_clas), (REG, i_reg),
                                         (CLAS, final_clas)):
                        self.envia(datos[tipo])
                        self.sin_errores()
                        self.assertEqual(
                            self.widget.estimator_combo.currentText(),
                            ESTIMADORES[tipo][indice][0])
                        self.assertEqual(self.nombres(), esperado(
                            datos[tipo], tipo, indice, MEDIANA))

    def test_ajustes_de_la_0_1_6(self):
        # Hasta la 0.1.6 se guardaba la posición, que valía para los dos tipos
        # de tabla, y una que no existía en clasificación (8 o 9) pasaba a 0
        datos = {CLAS: tabla(CLAS, atributos=4), REG: tabla(REG, atributos=4)}
        for indice in range(10):
            with self.subTest(indice=indice):
                self.crea(estimator_index=indice, __version__=1)
                clave_clas = CLAVES[CLAS][indice if indice < 8 else 0]
                self.assertEqual(self.widget.classification_estimator,
                                 clave_clas)
                self.assertEqual(self.widget.regression_estimator,
                                 CLAVES[REG][indice])
                for tipo, posicion in ((REG, indice),
                                       (CLAS, indice if indice < 8 else 0)):
                    self.envia(datos[tipo])
                    self.sin_errores()
                    self.assertEqual(self.nombres(), esperado(
                        datos[tipo], tipo, posicion))
                guardado = self.widget.settingsHandler.pack_data(self.widget)
                self.assertNotIn("estimator_index", guardado)
                self.assertEqual(guardado["__version__"], 2)

    def test_ajuste_desconocido(self):
        self.crea(classification_estimator="no_existe",
                  regression_estimator="tampoco")
        for tipo in (CLAS, REG):
            datos = tabla(tipo)
            self.envia(datos)
            self.sin_errores()
            self.assertEqual(self.widget.estimator_combo.currentIndex(), 0)
            self.assertEqual(self.nombres(), esperado(datos, tipo))

    def test_una_tabla_estrecha_no_cambia_el_ajuste(self):
        self.crea(threshold_mode=PERSONALIZADO, threshold_value=0.0,
                  limit_max_features=True, max_features=5)
        self.envia(tabla(REG, atributos=3))
        self.assertEqual(len(self.nombres()), 3)
        self.assertIn("Máximo de atributos: se usan 3, no los 5 pedidos",
                      self.widget.info_label.text())
        datos = tabla(REG, atributos=8)
        self.envia(datos)
        self.assertEqual(self.widget.max_features, 5)
        self.assertEqual(self.nombres(),
                         esperado(datos, REG, 0, PERSONALIZADO, 0.0, 5))
        self.assertEqual(len(self.nombres()), 5)
        self.assertNotIn("pedidos", self.widget.info_label.text())

    # Casos límite

    def sin_salida_y_con_error(self, error):
        self.assertIsNone(self.salida())
        self.assertTrue(error.is_shown())
        self.assertTrue(str(error))

    def test_sin_objetivo(self):
        datos = tabla(REG)
        self.crea()
        self.envia(datos.transform(Domain(datos.domain.attributes)))
        self.sin_salida_y_con_error(self.widget.Error.no_class)
        self.envia(datos)
        self.assertFalse(self.widget.Error.no_class.is_shown())
        self.assertIsNotNone(self.salida())

    def test_sin_datos(self):
        self.crea()
        self.envia(tabla(CLAS))
        self.assertIsNotNone(self.salida())
        self.envia(None)
        self.assertIsNone(self.salida())
        self.sin_errores()

    def test_tabla_vacia(self):
        self.crea()
        self.envia(tabla(CLAS)[:0])
        self.sin_salida_y_con_error(self.widget.Error.constant_target)

    def test_una_sola_columna(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo)
            datos = datos.transform(Domain(datos.domain.attributes[:1],
                                           datos.domain.class_var))
            for estimador in range(len(ESTIMADORES[tipo])):
                with self.subTest(tipo=tipo, estimador=estimador):
                    self.crea(**modelo(tipo, estimador),
                              limit_max_features=True, max_features=4)
                    self.envia(datos)
                    self.sin_errores()
                    self.assertEqual(self.nombres(),
                                     esperado(datos, tipo, estimador, maximo=4))

    def test_valores_ausentes(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo).copy()
            with datos.unlocked():
                datos.X[4, 1] = np.nan
            for estimador in range(len(ESTIMADORES[tipo])):
                with self.subTest(tipo=tipo, estimador=estimador):
                    self.crea(**modelo(tipo, estimador))
                    salida = self.envia(datos)
                    try:
                        nombres = esperado(datos, tipo, estimador)
                    except ValueError:
                        self.sin_salida_y_con_error(
                            self.widget.Error.selection_failed)
                    else:
                        # Algunos árboles de scikit-learn admiten ausentes
                        self.sin_errores()
                        self.assertEqual(self.nombres(salida), nombres)

    def test_tabla_dispersa(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo).copy()
            with datos.unlocked():
                datos.X[np.abs(datos.X) < 0.5] = 0
                datos.X = sp.csr_matrix(datos.X)
            for estimador in range(len(ESTIMADORES[tipo])):
                with self.subTest(tipo=tipo, estimador=estimador):
                    # Frente a scikit-learn con la misma matriz dispersa: SGD
                    # no da lo mismo con ella que con la densa
                    self.crea(**modelo(tipo, estimador))
                    self.envia(datos)
                    self.assertTrue(sp.issparse(self.widget.data.X))
                    self.sin_errores()
                    self.assertEqual(self.nombres(),
                                     esperado(datos, tipo, estimador))

    def test_atributos_discretos(self):
        # Orange los pasa como códigos 0, 1, 2…: el widget calcula con ellos,
        # igual que scikit-learn
        azar = np.random.RandomState(0)
        X = azar.randint(0, 3, size=(60, 4)).astype(float)
        y = X[:, 0] * 2 + azar.normal(size=60)
        datos = Table.from_numpy(Domain(
            [DiscreteVariable(f"d{i}", values=("p", "q", "r")) for i in range(4)],
            ContinuousVariable("y")), X, y)
        self.crea(**modelo(REG, 6))
        self.envia(datos)
        self.sin_errores()
        self.assertEqual(self.nombres(), esperado(datos, REG, 6))

    def test_objetivo_constante(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo).copy()
            with datos.unlocked():
                datos.Y[:] = 0
                datos.Y[3] = np.nan
            for estimador in range(len(ESTIMADORES[tipo])):
                with self.subTest(tipo=tipo, estimador=estimador):
                    self.crea(**modelo(tipo, estimador))
                    self.envia(datos)
                    self.sin_salida_y_con_error(
                        self.widget.Error.constant_target)
                    # Y se va con una tabla buena
                    self.envia(tabla(tipo))
                    self.sin_errores()
                    self.assertIsNotNone(self.salida())

    # Aplicación manual

    def boton_aplicar(self):
        botones = self.widget.buttonsArea.findChildren(QPushButton)
        self.assertEqual(len(botones), 1)
        return botones[0]

    def test_aplica_automaticamente_por_defecto(self):
        datos = tabla(REG)
        self.crea()
        self.assertTrue(self.widget.auto_apply)
        self.envia(datos)
        simulate.combobox_activate_index(self.widget.estimator_combo, 6)
        self.assertEqual(self.nombres(), esperado(datos, REG, 6))

    def test_sin_aplicar_automaticamente(self):
        datos = tabla(REG)
        self.crea(auto_apply=False)
        # Los datos nuevos se calculan siempre
        self.envia(datos)
        antes = self.nombres()
        self.assertEqual(antes, esperado(datos, REG))
        # Los parámetros esperan al botón
        simulate.combobox_activate_index(self.widget.estimator_combo, 6)
        simulate.combobox_activate_index(self.widget.controls.threshold_mode,
                                         MEDIANA)
        self.casilla().click()
        self.widget.max_features = 2
        self.widget._on_param_changed()
        self.assertEqual(self.nombres(), antes)
        self.boton_aplicar().click()
        self.assertEqual(self.nombres(),
                         esperado(datos, REG, 6, MEDIANA, maximo=2))


if __name__ == "__main__":
    unittest.main()
