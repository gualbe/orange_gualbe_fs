# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

from AnyQt.QtWidgets import QApplication

from sklearn.feature_selection import RFE, RFECV, SequentialFeatureSelector
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from Orange.data import Table
from Orange.widgets import gui
from Orange.widgets.settings import Setting
from Orange.widgets.widget import OWWidget, Input, Output, Msg
from Orange.widgets.utils.widgetpreview import WidgetPreview

from orangecontrib.orange_gualbe_fs.widgets.utils import (
    problem_type, reduce_domain, constant_target, keys_of, fill_combo,
    clipped_note,
)

RFE_METHOD, RFECV_METHOD, SFS_METHOD = range(3)
METHOD_LABELS = [
    "Eliminación Recursiva (RFE)",
    "Eliminación Recursiva con Validación Cruzada (RFECV)",
    "Selección Secuencial (SFS)",
]

# (clave, etiqueta visible, fabrica del estimador de sklearn) por tipo de
# problema. La clave es lo que se guarda en el flujo: no la cambies. Las que
# se repiten en los dos tipos se conservan al pasar de una tabla de un tipo a
# otra del otro.
ESTIMATORS = {
    "classification": [
        ("logistic", "Regresión Logística",
         lambda: LogisticRegression(max_iter=1000)),
        ("random_forest", "Bosque Aleatorio",
         lambda: RandomForestClassifier(n_estimators=100, random_state=0)),
    ],
    "regression": [
        ("linear", "Regresión Lineal", lambda: LinearRegression()),
        ("random_forest", "Bosque Aleatorio",
         lambda: RandomForestRegressor(n_estimators=100, random_state=0)),
    ],
}

# (clave, etiqueta visible, valor de "scoring" de sklearn) por tipo de problema
SCORING = {
    "classification": [
        ("auto", "(automática)", None),
        ("accuracy", "Exactitud (accuracy)", "accuracy"),
        ("f1_macro", "F1 (macro)", "f1_macro"),
        ("balanced_accuracy", "Exactitud balanceada", "balanced_accuracy"),
    ],
    "regression": [
        ("auto", "(automática)", None),
        ("r2", "R²", "r2"),
        ("neg_mean_squared_error", "Error cuadrático medio (neg.)",
         "neg_mean_squared_error"),
        ("neg_mean_absolute_error", "Error absoluto medio (neg.)",
         "neg_mean_absolute_error"),
    ],
}
PROBLEM_TYPES = ("classification", "regression")
# Ajuste por tipo de tabla -> (opciones, ajuste de la 0.1.6 con la posición)
CHOICES = {"estimator": (ESTIMATORS, "estimator_index"),
           "scoring": (SCORING, "scoring_index")}

DIRECTIONS = [
    ("Hacia adelante (forward)", "forward"),
    ("Hacia atrás (backward)", "backward"),
]


class OWWrapperSelection(OWWidget):
    name = "Selección Wrapper"
    description = ("Selecciona atributos mediante métodos wrapper (RFE, "
                    "RFECV, Selección Secuencial) evaluando un modelo "
                    "predictivo.")
    icon = "icons/owwrapperselection.svg"
    priority = 110
    keywords = "feature selection, seleccion de atributos, wrapper, rfe, rfecv, sfs"
    want_main_area = False
    resizing_enabled = False

    class Inputs:
        data = Input("Data", Table)

    class Outputs:
        data = Output("Data", Table)

    method_index = Setting(RFE_METHOD)
    settings_version = 2
    # Modelo y métrica elegidos para cada tipo de tabla (claves de ESTIMATORS
    # y SCORING)
    classification_estimator = Setting("logistic")
    regression_estimator = Setting("linear")
    classification_scoring = Setting("auto")
    regression_scoring = Setting("auto")
    n_features = Setting(5)
    step = Setting(1)
    min_features = Setting(1)
    cv = Setting(5)
    direction_index = Setting(0)
    auto_apply = Setting(False)

    class Error(OWWidget.Error):
        no_class = Msg("Los datos no tienen una variable objetivo (target).")
        selection_failed = Msg("No se pudo aplicar la selección: {}")
        constant_target = Msg(
            "La variable objetivo no tiene al menos dos valores distintos: "
            "no hay nada que aprender.")
        too_few_features = Msg(
            "Hacen falta al menos 2 atributos para elegir entre ellos, y la "
            "tabla tiene {}.")

    class Warning(OWWidget.Warning):
        no_features_selected = Msg(
            "Ningún atributo cumple el criterio de selección elegido.")

    def __init__(self):
        super().__init__()
        self.data = None

        box = gui.vBox(self.controlArea, "Datos de entrada")
        self.problem_type_label = gui.widgetLabel(box, "Sin datos de entrada.")

        method_box = gui.vBox(self.controlArea, "Método wrapper")
        gui.comboBox(
            method_box, self, "method_index",
            items=METHOD_LABELS,
            callback=self._on_method_changed)

        estimator_box = gui.vBox(self.controlArea, "Modelo base (estimador)")
        self.estimator_combo = gui.comboBox(estimator_box, self, None)
        self.estimator_combo.activated[int].connect(
            lambda index: self._on_choice("estimator", index))

        params_box = gui.vBox(self.controlArea, "Parámetros")
        self.n_features_box = gui.spin(
            params_box, self, "n_features", minv=1, maxv=10000, step=1,
            label="Número de atributos a seleccionar:", controlWidth=80,
            callback=self._on_param_changed)
        self.step_box = gui.spin(
            params_box, self, "step", minv=1, maxv=1000, step=1,
            label="Paso (atributos eliminados por iteración):",
            controlWidth=80, callback=self._on_param_changed)
        self.min_features_box = gui.spin(
            params_box, self, "min_features", minv=1, maxv=10000, step=1,
            label="Mínimo de atributos a conservar:", controlWidth=80,
            callback=self._on_param_changed)
        self.cv_box = gui.spin(
            params_box, self, "cv", minv=2, maxv=20, step=1,
            label="Pliegues de validación cruzada (cv):", controlWidth=80,
            callback=self._on_param_changed)
        self.direction_group = gui.radioButtons(
            params_box, self, "direction_index",
            btnLabels=[d[0] for d in DIRECTIONS], label="Dirección:",
            callback=self._on_param_changed)
        self.scoring_combo = gui.comboBox(
            params_box, self, None, label="Métrica (scoring):")
        self.scoring_combo.activated[int].connect(
            lambda index: self._on_choice("scoring", index))

        info_box = gui.vBox(self.controlArea, "Resultado")
        self.info_label = gui.widgetLabel(info_box, "Ningún dato procesado todavía.")
        self.info_label.setWordWrap(True)

        gui.auto_apply(self.buttonsArea, self)

        self._update_param_visibility()
        self._update_domain_dependent_controls()

    @classmethod
    def migrate_settings(cls, settings, version):
        if version < 2:
            # Hasta la 0.1.6 se guardaba solo la posición en la lista del tipo
            # de tabla que llegara (y una que no existía pasaba a la 0). Se
            # traduce a cada tipo con esas reglas: el flujo calcula lo mismo.
            for name, (options, old) in CHOICES.items():
                if old not in settings:
                    continue
                index = settings.pop(old)
                for ptype in PROBLEM_TYPES:
                    keys = keys_of(options[ptype])
                    ok = isinstance(index, int) and 0 <= index < len(keys)
                    settings[f"{ptype}_{name}"] = keys[index if ok else 0]

    def _on_choice(self, name, index):
        ptype = problem_type(self.data)
        if ptype is None:
            return
        options = CHOICES[name][0]
        key = options[ptype][index][0]
        setattr(self, f"{ptype}_{name}", key)
        # La misma opción, si existe, también para el otro tipo de tabla
        for other in PROBLEM_TYPES:
            if other != ptype and key in keys_of(options[other]):
                setattr(self, f"{other}_{name}", key)
        self.commit.deferred()

    def _chosen(self, name, ptype):
        """(clave, etiqueta, valor) de la opción elegida para el tipo."""
        options = CHOICES[name][0][ptype]
        key = getattr(self, f"{ptype}_{name}")
        return dict(zip(keys_of(options), options)).get(key, options[0])

    def _on_method_changed(self):
        self._update_param_visibility()
        self.commit.deferred()

    def _on_param_changed(self):
        self.commit.deferred()

    def _update_param_visibility(self):
        m = self.method_index
        self.n_features_box.box.setVisible(m in (RFE_METHOD, SFS_METHOD))
        self.step_box.box.setVisible(m in (RFE_METHOD, RFECV_METHOD))
        self.min_features_box.box.setVisible(m == RFECV_METHOD)
        self.cv_box.box.setVisible(m in (RFECV_METHOD, SFS_METHOD))
        self.direction_group.setVisible(m == SFS_METHOD)
        self.scoring_combo.box.setVisible(m in (RFECV_METHOD, SFS_METHOD))

    def _update_domain_dependent_controls(self):
        self.Error.no_class.clear()
        ptype = problem_type(self.data)

        if self.data is None:
            self.problem_type_label.setText("Sin datos de entrada.")
        elif ptype is None:
            self.problem_type_label.setText(
                "Datos sin variable objetivo compatible.")
            self.Error.no_class()
        elif ptype == "classification":
            n_classes = len(self.data.domain.class_var.values)
            self.problem_type_label.setText(
                f"Target categórico detectado: clasificación "
                f"({n_classes} clases).")
        else:
            self.problem_type_label.setText(
                "Target numérico detectado: regresión.")

        for name, combo in (("estimator", self.estimator_combo),
                            ("scoring", self.scoring_combo)):
            fill_combo(combo, CHOICES[name][0].get(ptype, []),
                       ptype and self._chosen(name, ptype)[0])

    @Inputs.data
    def set_data(self, data):
        self.data = data
        self._update_domain_dependent_controls()
        self.commit.now()

    def _make_selector(self, ptype, n_attrs):
        """Devuelve (selector, nota). El selector es None si se piden tantos
        atributos como hay o más: entonces se conservan todos. Los valores
        guardados no cambian; solo se recortan aquí, para calcular."""
        estimator = self._chosen("estimator", ptype)[2]()

        if self.method_index in (RFE_METHOD, SFS_METHOD) \
                and self.n_features >= n_attrs:
            return None, (f"Se piden {self.n_features} atributos y la tabla "
                          f"tiene {n_attrs}: se conservan todos.")

        if self.method_index == RFE_METHOD:
            return RFE(estimator, n_features_to_select=self.n_features,
                       step=self.step), ""

        scoring = self._chosen("scoring", ptype)[2]
        if self.method_index == RFECV_METHOD:
            min_features = min(self.min_features, n_attrs)
            return RFECV(
                estimator,
                step=self.step,
                min_features_to_select=min_features,
                cv=self.cv,
                scoring=scoring), clipped_note(
                    "Mínimo de atributos", self.min_features, min_features)

        _, direction = DIRECTIONS[self.direction_index]
        return SequentialFeatureSelector(
            estimator,
            n_features_to_select=self.n_features,
            direction=direction,
            scoring=scoring,
            cv=self.cv), ""

    def _fail(self, error, *args):
        error(*args)
        self.info_label.setText("Ningún dato procesado todavía.")
        self.Outputs.data.send(None)

    @gui.deferred
    def commit(self):
        self.Error.selection_failed.clear()
        self.Error.constant_target.clear()
        self.Error.too_few_features.clear()
        self.Warning.no_features_selected.clear()

        ptype = problem_type(self.data)
        if self.data is None or ptype is None:
            self.info_label.setText("Ningún dato procesado todavía.")
            self.Outputs.data.send(None)
            return

        n_attrs = len(self.data.domain.attributes)
        if n_attrs < 2:
            self._fail(self.Error.too_few_features, n_attrs)
            return
        if constant_target(self.data):
            self._fail(self.Error.constant_target)
            return

        selector, note = self._make_selector(ptype, n_attrs)

        if selector is None:
            mask = [True] * n_attrs
        else:
            self.info_label.setText("Calculando (puede tardar unos segundos)...")
            QApplication.processEvents()
            try:
                selector.fit(self.data.X, self.data.Y)
            except ValueError as ex:
                self._fail(self.Error.selection_failed, str(ex))
                return
            mask = selector.get_support()

        reduced, selected = reduce_domain(self.data, mask)

        if not selected:
            self.Warning.no_features_selected()

        self.info_label.setText(
            f"{len(selected)} de {n_attrs} atributos seleccionados."
            + (f"\n{note}" if note else ""))
        self.Outputs.data.send(reduced)

    def send_report(self):
        ptype = problem_type(self.data)
        estimator_label = self._chosen("estimator", ptype)[1] if ptype else "—"
        self.report_items("Configuración", [
            ("Método", METHOD_LABELS[self.method_index]),
            ("Estimador", estimator_label),
        ])


if __name__ == "__main__":  # pragma: no cover
    WidgetPreview(OWWrapperSelection).run(Table("iris"))
