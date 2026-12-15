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
    """Nombres de los atributos que elige scikit-learn con esos parámetros."""
    n = len(datos.domain.attributes)
    modelo = ESTIMADORES[tipo][estimador][1]()
    puntuacion = METRICAS[tipo][metrica][1]
    if metodo == RFE_:
        selector = RFE(modelo, n_features_to_select=min(n_features, max(1, n - 1)),
                       step=step)
    elif metodo == RFECV_:
        selector = RFECV(modelo, step=step, cv=cv, scoring=puntuacion,
                         min_features_to_select=min(min_features, n))
    else:
        selector = SequentialFeatureSelector(
            modelo, n_features_to_select=min(n_features, max(1, n - 1)),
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

    AJUSTES = dict(method_index=SFS, estimator_index=BOSQUE, scoring_index=2,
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
        self.crea(method_index=RFECV_, estimator_index=LINEAL, scoring_index=3,
                  step=2, min_features=2, cv=3)
        for tipo in (REG, CLAS):
            datos = tabla(tipo)
            with self.subTest(tipo=tipo):
                self.envia(datos)
                self.sin_errores()
                self.assertEqual(self.widget.scoring_index, 3)
                self.assertEqual(self.nombres(), esperado(
                    datos, tipo, RFECV_, LINEAL, 3, step=2, min_features=2,
                    cv=3))

    # Un fallo encontrado con estos tests, sin corregir (lo decide el usuario).
    # Al llegar una tabla con menos columnas, el widget recorta n_features y
    # min_features en el propio ajuste, no solo en el cálculo. Si después llega
    # otra con más columnas, sigue con el valor recortado sin avisar.
    # Para reproducirlo: Selección Wrapper con RFE y 5 atributos; enviarle una
    # tabla de 3 columnas (elige 2) y luego una de 8: elige 2, no 5.
    @unittest.expectedFailure
    def test_una_tabla_estrecha_no_cambia_el_ajuste(self):
        self.crea(method_index=RFE_, n_features=5, min_features=6)
        self.envia(tabla(REG, atributos=3))
        self.sin_errores()
        self.assertEqual(len(self.nombres()), 2)
        datos = tabla(REG, atributos=8)
        self.envia(datos)
        self.assertEqual((self.widget.n_features, self.widget.min_features),
                         (5, 6))
        self.assertEqual(self.nombres(),
                         esperado(datos, REG, RFE_, n_features=5))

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
        self.sin_salida_y_con_error(self.widget.Error.selection_failed)

    def test_una_sola_columna(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo)
            datos = datos.transform(Domain(datos.domain.attributes[:1],
                                           datos.domain.class_var))
            for metodo in (RFE_, RFECV_, SFS):
                with self.subTest(tipo=tipo, metodo=metodo):
                    # Los tres métodos de scikit-learn piden dos columnas
                    self.crea(method_index=metodo, cv=2)
                    self.envia(datos)
                    self.sin_salida_y_con_error(
                        self.widget.Error.selection_failed)

    def test_valores_ausentes(self):
        for tipo in (CLAS, REG):
            datos = tabla(tipo).copy()
            with datos.unlocked():
                datos.X[4, 1] = np.nan
            for estimador in (LINEAL, BOSQUE):
                with self.subTest(tipo=tipo, estimador=estimador):
                    self.crea(method_index=RFE_, estimator_index=estimador,
                              n_features=3)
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

    # Un fallo encontrado con estos tests, sin corregir (lo decide el usuario).
    # Con el objetivo constante no hay nada que aprender, pero el widget elige
    # atributos sin avisar: la regresión lineal da todos los coeficientes 0 y
    # RFE se queda con los últimos. Si solo hay una clase, la regresión
    # logística da error, pero el bosque aleatorio también elige sin avisar.
    # Para reproducirlo: una tabla de regresión con y = 3 en todas las filas,
    # Selección Wrapper con RFE: envía atributos y ningún aviso.
    @unittest.expectedFailure
    def test_objetivo_constante(self):
        for tipo, estimador in ((REG, LINEAL), (REG, BOSQUE), (CLAS, BOSQUE)):
            datos = tabla(tipo).copy()
            with datos.unlocked():
                datos.Y[:] = 0
            with self.subTest(tipo=tipo, estimador=estimador):
                self.crea(method_index=RFE_, estimator_index=estimador,
                          n_features=3)
                self.envia(datos)
                self.assertIsNone(self.salida())
                self.assertTrue(self.widget.Error.active)

    def test_objetivo_constante_con_logistica(self):
        datos = tabla(CLAS).copy()
        with datos.unlocked():
            datos.Y[:] = 0
        self.crea(method_index=RFE_, estimator_index=LINEAL)
        self.envia(datos)
        self.sin_salida_y_con_error(self.widget.Error.selection_failed)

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
