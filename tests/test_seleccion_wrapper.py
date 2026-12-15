# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Selección Wrapper, sin pantalla: cada combinación frente a scikit-learn,
ajustes guardados, casos límite y aplicación manual."""
import unittest

import comun  # noqa: F401  (antes que Orange)

import numpy as np
import scipy.sparse as sp
from AnyQt.QtWidgets import QPushButton
from sklearn.datasets import make_classification, make_regression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.feature_selection import RFE, RFECV, SequentialFeatureSelector
from sklearn.linear_model import LinearRegression, LogisticRegression

from Orange.data import ContinuousVariable, DiscreteVariable, Domain, Table
from Orange.widgets.tests.base import WidgetTest
from orangewidget.tests.utils import simulate

from orangecontrib.orange_gualbe_fs.widgets.owwrapperselection import \
    OWWrapperSelection

RFE_, RFECV_, SFS = range(3)
CLAS, REG = "clasificación", "regresión"

# Lo que debe haber detrás de cada opción, escrito aparte del widget
ESTIMADORES = {
    CLAS: [("Regresión Logística", lambda: LogisticRegression(max_iter=1000)),
           ("Bosque Aleatorio",
            lambda: RandomForestClassifier(n_estimators=100, random_state=0))],
    REG: [("Regresión Lineal", LinearRegression),
          ("Bosque Aleatorio",
           lambda: RandomForestRegressor(n_estimators=100, random_state=0))],
}
METRICAS = {
    CLAS: [("(automática)", None), ("Exactitud (accuracy)", "accuracy"),
           ("F1 (macro)", "f1_macro"),
           ("Exactitud balanceada", "balanced_accuracy")],
    REG: [("(automática)", None), ("R²", "r2"),
          ("Error cuadrático medio (neg.)", "neg_mean_squared_error"),
          ("Error absoluto medio (neg.)", "neg_mean_absolute_error")],
}
DIRECCIONES = ["forward", "backward"]
LINEAL, BOSQUE = range(2)
# Claves que se guardan en el flujo, en el orden de las listas
CLAVES_MODELO = {CLAS: ["logistic", "random_forest"],
                 REG: ["linear", "random_forest"]}
CLAVES_METRICA = {CLAS: ["auto", "accuracy", "f1_macro", "balanced_accuracy"],
                  REG: ["auto", "r2", "neg_mean_squared_error",
                        "neg_mean_absolute_error"]}
AJUSTE = {CLAS: "classification", REG: "regression"}


def modelo(estimador):
    """Ajustes que eligen el mismo modelo para los dos tipos de tabla."""
    return dict(classification_estimator=CLAVES_MODELO[CLAS][estimador],
                regression_estimator=CLAVES_MODELO[REG][estimador])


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


def esperado(datos, tipo, metodo, estimador=0, metrica=0, direccion=0,
             n_features=5, step=1, min_features=1, cv=5, X=None):
    """Nombres de los atributos que elige scikit-learn con esos parámetros.
    Con RFE o SFS, si se piden tantos atributos como hay o más, todos."""
    n = len(datos.domain.attributes)
    modelo = ESTIMADORES[tipo][estimador][1]()
    puntuacion = METRICAS[tipo][metrica][1]
    if metodo != RFECV_ and n_features >= n:
        return [a.name for a in datos.domain.attributes]
    if metodo == RFE_:
        selector = RFE(modelo, n_features_to_select=n_features, step=step)
    elif metodo == RFECV_:
        selector = RFECV(modelo, step=step, cv=cv, scoring=puntuacion,
                         min_features_to_select=min(min_features, n))
    else:
        selector = SequentialFeatureSelector(
            modelo, n_features_to_select=n_features,
            direction=DIRECCIONES[direccion], scoring=puntuacion, cv=cv)
    selector.fit(datos.X if X is None else X, datos.Y)
    return [a.name for a, s in zip(datos.domain.attributes,
                                   selector.get_support()) if s]


class TestSeleccionWrapper(WidgetTest):
    def crea(self, **ajustes):
        self.widget = self.create_widget(OWWrapperSelection,
                                         stored_settings=ajustes)
        return self.widget

    def envia(self, datos):
        self.send_signal(OWWrapperSelection.Inputs.data, datos)
        return self.salida()

    def salida(self):
        return self.get_output(OWWrapperSelection.Outputs.data)

    def nombres(self, salida=None):
        salida = self.salida() if salida is None else salida
        self.assertIsNotNone(salida)
        return [a.name for a in salida.domain.attributes]

    def sin_errores(self):
        self.assertFalse(self.widget.Error.active,
                         [str(e) for e in self.widget.Error.active])

    def elige(self, metodo, estimador, metrica, direccion):
        """Elige cada opción en la interfaz, también la que ya está."""
        w = self.widget
        simulate.combobox_activate_index(w.controls.method_index, metodo)
        simulate.combobox_activate_index(w.estimator_combo, estimador)
        if metodo != RFE_:
            simulate.combobox_activate_index(w.scoring_combo, metrica)
        if metodo == SFS:
            w.direction_group.buttons[direccion].click()

    def comprueba(self, datos, tipo, metodo, estimador, metrica=0,
                  direccion=0, **numeros):
        self.crea(auto_apply=True, **numeros)
        self.envia(datos)
        self.elige(metodo, estimador, metrica, direccion)
        self.sin_errores()
        self.assertEqual(self.widget.estimator_combo.currentText(),
                         ESTIMADORES[tipo][estimador][0])
        if metodo != RFE_:
            self.assertEqual(self.widget.scoring_combo.currentText(),
                             METRICAS[tipo][metrica][0])
        salida = self.salida()
        self.assertIs(salida.domain.class_var, datos.domain.class_var)
        self.assertEqual(len(salida), len(datos))
        self.assertEqual(self.nombres(salida),
                         esperado(datos, tipo, metodo, estimador, metrica,
                                  direccion, **numeros))

    # Cálculo

    def test_rfe(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo)
            for n_features in (1, 3, 5, 6, 20):
                for step in (1, 2, 4):
                    with self.subTest(tipo=tipo, n_features=n_features, step=step):
                        self.comprueba(datos, tipo, RFE_, LINEAL,
                                       n_features=n_features, step=step)
            with self.subTest(tipo=tipo, estimador="bosque"):
                self.comprueba(datos, tipo, RFE_, BOSQUE, n_features=3, step=2)

    def test_rfecv(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo)
            for metrica in range(4):
                for step, min_features, cv in ((1, 1, 2), (2, 3, 5), (1, 20, 3)):
                    with self.subTest(tipo=tipo, metrica=metrica, step=step,
                                      min_features=min_features, cv=cv):
                        self.comprueba(datos, tipo, RFECV_, LINEAL, metrica,
                                       step=step, min_features=min_features,
                                       cv=cv)
            with self.subTest(tipo=tipo, estimador="bosque"):
                self.comprueba(datos, tipo, RFECV_, BOSQUE, 1, step=3, cv=2)

    def test_sfs(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo)
            for direccion in (0, 1):
                for metrica in range(4):
                    for n_features, cv in ((1, 2), (3, 3), (20, 2)):
                        with self.subTest(tipo=tipo, direccion=direccion,
                                          metrica=metrica,
                                          n_features=n_features, cv=cv):
                            self.comprueba(datos, tipo, SFS, LINEAL, metrica,
                                           direccion, n_features=n_features,
                                           cv=cv)
            with self.subTest(tipo=tipo, estimador="bosque"):
                self.comprueba(datos, tipo, SFS, BOSQUE, 2, 0,
                               n_features=2, cv=2)

    # Ajustes guardados

    AJUSTES = dict(method_index=SFS, classification_estimator="random_forest",
                   regression_estimator="random_forest",
                   classification_scoring="f1_macro",
                   regression_scoring="neg_mean_squared_error",
                   direction_index=1, n_features=4, cv=2, step=2,
                   min_features=2, auto_apply=False)

    def marcados(self):
        w = self.widget
        return (w.controls.method_index.currentIndex(),
                w.estimator_combo.currentIndex(),
                w.scoring_combo.currentIndex(),
                [b.isChecked() for b in w.direction_group.buttons].index(True),
                w.n_features, w.cv, w.step, w.min_features)

    def test_ajustes_guardados_con_los_datos_despues(self):
        self.crea(**self.AJUSTES)
        self.assertIsNone(self.salida())
        guardados = (SFS, BOSQUE, 2, 1, 4, 2, 2, 2)
        for tipo in (CLAS, REG, CLAS, None, REG):
            with self.subTest(tipo=tipo):
                datos = tabla(tipo) if tipo else None
                self.envia(datos)
                self.assertEqual(self.widget.method_index, SFS)
                if tipo is None:
                    self.assertIsNone(self.salida())
                    continue
                self.sin_errores()
                self.assertEqual(self.marcados(), guardados)
                self.assertEqual(self.widget.estimator_combo.currentText(),
                                 "Bosque Aleatorio")
                self.assertEqual(self.widget.scoring_combo.currentText(),
                                 METRICAS[tipo][2][0])
                self.assertEqual(self.nombres(), esperado(
                    datos, tipo, SFS, BOSQUE, 2, 1, n_features=4, cv=2))
        guardado = self.widget.settingsHandler.pack_data(self.widget)
        for clave, valor in self.AJUSTES.items():
            self.assertEqual(guardado[clave], valor, clave)

    def test_ajustes_rfecv_guardados(self):
        self.crea(method_index=RFECV_, classification_scoring="balanced_accuracy",
                  regression_scoring="neg_mean_absolute_error",
                  step=2, min_features=2, cv=3)
        for tipo in (REG, CLAS):
            datos = tabla(tipo)
            with self.subTest(tipo=tipo):
                self.envia(datos)
                self.sin_errores()
                self.assertEqual(self.widget.scoring_combo.currentIndex(), 3)
                self.assertEqual(self.nombres(), esperado(
                    datos, tipo, RFECV_, LINEAL, 3, step=2, min_features=2,
                    cv=3))

    def test_ida_y_vuelta_entre_tipos(self):
        # Cada tipo conserva lo que se eligió con él; lo que existe en los dos
        # (el bosque y la métrica automática) pasa también al otro
        for modelo_c, metrica_c in ((LINEAL, 1), (BOSQUE, 2), (LINEAL, 0)):
            for modelo_r, metrica_r in ((LINEAL, 3), (BOSQUE, 1), (BOSQUE, 0)):
                with self.subTest(clas=(modelo_c, metrica_c),
                                  reg=(modelo_r, metrica_r)):
                    # Sin aplicar automáticamente: solo calcula al llegar
                    # cada tabla, que es lo que se comprueba
                    self.crea(method_index=SFS, n_features=1, cv=2)
                    self.envia(tabla(CLAS, atributos=4))
                    self.elige(SFS, modelo_c, metrica_c, 0)
                    self.envia(tabla(REG, atributos=4))
                    # El bosque elegido en clasificación sigue en regresión
                    self.assertEqual(self.widget.estimator_combo.currentText(),
                                     ESTIMADORES[REG][modelo_c][0])
                    self.elige(SFS, modelo_r, metrica_r, 0)
                    final_c = BOSQUE if modelo_r == BOSQUE else modelo_c
                    final_m = 0 if metrica_r == 0 else metrica_c
                    for tipo, est, met in ((CLAS, final_c, final_m),
                                           (REG, modelo_r, metrica_r),
                                           (CLAS, final_c, final_m)):
                        datos = tabla(tipo, atributos=4)
                        self.envia(datos)
                        self.sin_errores()
                        self.assertEqual(
                            self.widget.estimator_combo.currentText(),
                            ESTIMADORES[tipo][est][0])
                        self.assertEqual(self.widget.scoring_combo.currentText(),
                                         METRICAS[tipo][met][0])
                        self.assertEqual(self.nombres(), esperado(
                            datos, tipo, SFS, est, met, n_features=1, cv=2))

    def test_ajustes_de_la_0_1_6(self):
        # Hasta la 0.1.6 se guardaba la posición, que valía para los dos tipos
        for indice_modelo in range(2):
            for indice_metrica in range(4):
                with self.subTest(modelo=indice_modelo, metrica=indice_metrica):
                    self.crea(method_index=RFECV_, estimator_index=indice_modelo,
                              scoring_index=indice_metrica, cv=2, step=2,
                              __version__=1)
                    for tipo in (CLAS, REG):
                        clave = AJUSTE[tipo]
                        self.assertEqual(
                            getattr(self.widget, f"{clave}_estimator"),
                            CLAVES_MODELO[tipo][indice_modelo])
                        self.assertEqual(
                            getattr(self.widget, f"{clave}_scoring"),
                            CLAVES_METRICA[tipo][indice_metrica])
                    for tipo in (REG, CLAS):
                        datos = tabla(tipo)
                        self.envia(datos)
                        self.sin_errores()
                        self.assertEqual(self.nombres(), esperado(
                            datos, tipo, RFECV_, indice_modelo, indice_metrica,
                            cv=2, step=2))
                    guardado = self.widget.settingsHandler.pack_data(self.widget)
                    self.assertNotIn("estimator_index", guardado)
                    self.assertNotIn("scoring_index", guardado)
                    self.assertEqual(guardado["__version__"], 2)

    def test_ajuste_desconocido(self):
        self.crea(classification_estimator="no_existe",
                  regression_scoring="tampoco")
        for tipo in (CLAS, REG):
            datos = tabla(tipo)
            self.envia(datos)
            self.sin_errores()
            self.assertEqual(self.nombres(),
                             esperado(datos, tipo, RFE_, n_features=5))

    def test_una_tabla_estrecha_no_cambia_el_ajuste(self):
        for metodo in (RFE_, RFECV_, SFS):
            with self.subTest(metodo=metodo):
                self.crea(method_index=metodo, n_features=5, min_features=6,
                          cv=2)
                self.envia(tabla(REG, atributos=3))
                self.sin_errores()
                texto = self.widget.info_label.text()
                if metodo == RFECV_:
                    self.assertIn("se usan 3, no los 6 pedidos", texto)
                else:
                    self.assertEqual(self.nombres(), ["x0", "x1", "x2"])
                    self.assertIn("Se piden 5 atributos y la tabla tiene 3: "
                                  "se conservan todos", texto)
                datos = tabla(REG, atributos=8)
                self.envia(datos)
                self.assertEqual(
                    (self.widget.n_features, self.widget.min_features), (5, 6))
                self.assertEqual(self.nombres(), esperado(
                    datos, REG, metodo, n_features=5, min_features=6, cv=2))
                texto = self.widget.info_label.text()
                self.assertNotIn("pedidos", texto)
                self.assertNotIn("se conservan todos", texto)
                if metodo != RFECV_:
                    self.assertEqual(len(self.nombres()), 5)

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
            for columnas in (1, 0):
                parte = datos.transform(Domain(
                    datos.domain.attributes[:columnas], datos.domain.class_var))
                for metodo in (RFE_, RFECV_, SFS):
                    with self.subTest(tipo=tipo, columnas=columnas,
                                      metodo=metodo):
                        self.crea(method_index=metodo, n_features=1, cv=2)
                        self.envia(parte)
                        self.sin_salida_y_con_error(
                            self.widget.Error.too_few_features)
                        self.assertIn(f"la tabla tiene {columnas}",
                                      str(self.widget.Error.too_few_features))

    def test_valores_ausentes(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo).copy()
            with datos.unlocked():
                datos.X[4, 1] = np.nan
            for estimador in (LINEAL, BOSQUE):
                with self.subTest(tipo=tipo, estimador=estimador):
                    self.crea(method_index=RFE_, n_features=3,
                              **modelo(estimador))
                    salida = self.envia(datos)
                    try:
                        nombres = esperado(datos, tipo, RFE_, estimador,
                                           n_features=3)
                    except ValueError:
                        self.sin_salida_y_con_error(
                            self.widget.Error.selection_failed)
                    else:
                        # El bosque de scikit-learn admite valores ausentes
                        self.sin_errores()
                        self.assertEqual(self.nombres(salida), nombres)

    def test_tabla_dispersa(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo).copy()
            with datos.unlocked():
                datos.X[np.abs(datos.X) < 0.5] = 0
                datos.X = sp.csr_matrix(datos.X)
            for metodo in (RFE_, RFECV_, SFS):
                with self.subTest(tipo=tipo, metodo=metodo):
                    self.crea(method_index=metodo, n_features=3, cv=2)
                    self.envia(datos)
                    self.assertTrue(sp.issparse(self.widget.data.X))
                    self.sin_errores()
                    self.assertEqual(
                        self.nombres(),
                        esperado(datos, tipo, metodo, n_features=3, cv=2))

    def test_atributos_discretos(self):
        # Orange los pasa como códigos 0, 1, 2…: el widget calcula con ellos,
        # igual que scikit-learn
        azar = np.random.RandomState(0)
        X = azar.randint(0, 3, size=(60, 4)).astype(float)
        y = X[:, 0] * 2 + azar.normal(size=60)
        datos = Table.from_numpy(Domain(
            [DiscreteVariable(f"d{i}", values=("p", "q", "r")) for i in range(4)],
            ContinuousVariable("y")), X, y)
        self.crea(method_index=RFE_, n_features=2)
        self.envia(datos)
        self.sin_errores()
        self.assertEqual(self.nombres(), esperado(datos, REG, RFE_, n_features=2))

    def test_objetivo_constante(self):
        for tipo in (CLAS, REG):
            for estimador in (LINEAL, BOSQUE):
                for metodo in (RFE_, RFECV_, SFS):
                    datos = tabla(tipo).copy()
                    with datos.unlocked():
                        datos.Y[:] = 0
                        datos.Y[3] = np.nan
                    with self.subTest(tipo=tipo, estimador=estimador,
                                      metodo=metodo):
                        self.crea(method_index=metodo, n_features=3, cv=2,
                                  **modelo(estimador))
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

    def test_sin_aplicar_automaticamente(self):
        datos = tabla(REG)
        self.crea(method_index=RFE_, n_features=4)
        self.assertFalse(self.widget.auto_apply)
        # Los datos nuevos se calculan siempre
        self.envia(datos)
        antes = self.nombres()
        self.assertEqual(antes, esperado(datos, REG, RFE_, n_features=4))
        # Los parámetros esperan al botón
        self.widget.n_features = 2
        self.widget._on_param_changed()
        simulate.combobox_activate_index(self.widget.estimator_combo, BOSQUE)
        self.assertEqual(self.nombres(), antes)
        self.boton_aplicar().click()
        self.assertEqual(self.nombres(),
                         esperado(datos, REG, RFE_, BOSQUE, n_features=2))

    def test_aplicando_automaticamente(self):
        datos = tabla(REG)
        self.crea(method_index=RFE_, n_features=4, auto_apply=True)
        self.envia(datos)
        self.widget.n_features = 2
        self.widget._on_param_changed()
        self.assertEqual(self.nombres(), esperado(datos, REG, RFE_, n_features=2))


if __name__ == "__main__":
    unittest.main()
