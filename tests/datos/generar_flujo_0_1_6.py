# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Genera flujo_0_1_6.ows y flujo_0_1_6.json con la 0.1.6 INSTALADA.

No es un test: deja constancia de cómo se hicieron los ficheros. Cada nodo
guarda los ajustes tal y como los guardaba la 0.1.6 después de calcular con su
tabla, y el JSON, los atributos que elegía con ella. test_flujos_antiguos.py
comprueba que las versiones nuevas eligen lo mismo.

Uso, desde una carpeta que no sea el repo y con la 0.1.6 instalada:

    PYTHONNOUSERSITE=1 /Applications/Orange.app/Contents/MacOS/python \\
        <repo>/tests/datos/generar_flujo_0_1_6.py <repo>/tests/datos
"""
import json
import os
import sys
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from orangewidget.settings import set_widget_settings_dir_components

set_widget_settings_dir_components(tempfile.mkdtemp(), "aislado")

import importlib.metadata

assert importlib.metadata.version("orange_gualbe_fs") == "0.1.6"

from AnyQt.QtWidgets import QApplication
from orangecanvas.registry import WidgetRegistry
from orangecanvas.scheme import Scheme, SchemeNode
from orangecanvas.scheme.readwrite import scheme_to_ows_stream
from orangewidget.workflow.discovery import WidgetDiscovery
from orangewidget.tests.base import DummySignalManager

from Orange.data import Table
from orangecontrib.orange_gualbe_fs.widgets.owembeddedselection import \
    OWEmbeddedSelection
from orangecontrib.orange_gualbe_fs.widgets.owunivariateselection import \
    OWUnivariateSelection
from orangecontrib.orange_gualbe_fs.widgets.owwrapperselection import \
    OWWrapperSelection

app = QApplication([])

# (título del nodo, widget, tabla, ajustes elegidos por el usuario)
NODOS = [
    ("E1", OWEmbeddedSelection, "iris", dict(estimator_index=4)),
    ("E2", OWEmbeddedSelection, "housing", dict(estimator_index=4)),
    ("E3", OWEmbeddedSelection, "housing", dict(estimator_index=9)),
    ("E4", OWEmbeddedSelection, "iris", dict(estimator_index=9)),
    ("E5", OWEmbeddedSelection, "housing",
     dict(estimator_index=2, threshold_mode=2, threshold_value=0.01,
          limit_max_features=True, max_features=3)),
    ("E6", OWEmbeddedSelection, "iris",
     dict(estimator_index=1, limit_max_features=True, max_features=20,
          threshold_mode=2, threshold_value=0.0)),
    ("W1", OWWrapperSelection, "iris",
     dict(method_index=2, estimator_index=1, scoring_index=2,
          direction_index=1, n_features=2, cv=3)),
    ("W2", OWWrapperSelection, "housing",
     dict(method_index=2, estimator_index=0, scoring_index=2,
          direction_index=1, n_features=5, cv=3)),
    ("W3", OWWrapperSelection, "housing",
     dict(method_index=1, estimator_index=0, scoring_index=3, step=2,
          min_features=2, cv=3)),
    ("W4", OWWrapperSelection, "iris",
     dict(method_index=1, estimator_index=1, scoring_index=1, step=1,
          min_features=20, cv=2)),
    ("W5", OWWrapperSelection, "iris", dict(method_index=0, n_features=20)),
    ("U1", OWUnivariateSelection, "iris", dict(scoring_index=1, k=20)),
    ("U2", OWUnivariateSelection, "housing", dict(scoring_index=3, k=3)),
]

destino = sys.argv[1]
registro = WidgetRegistry()
WidgetDiscovery(registro).process_category_package(
    "orangecontrib.orange_gualbe_fs.widgets")
descripciones = {d.qualified_name.rsplit(".", 1)[-1]: d
                 for d in registro.widgets()}

esquema = Scheme(title="Flujo guardado con orange_gualbe_fs 0.1.6")
senales = DummySignalManager()
esperado = {}
for i, (titulo, clase, tabla, ajustes) in enumerate(NODOS):
    widget = clase.__new__(clase, signal_manager=senales,
                           stored_settings=dict(ajustes))
    widget.__init__()
    widget.set_data(Table(tabla))
    salida = senales.get_output(widget, "Data")
    propiedades = widget.settingsHandler.pack_data(widget)
    for clave in ("savedWidgetGeometry", "controlAreaVisible"):
        propiedades.pop(clave, None)
    esquema.add_node(SchemeNode(
        descripciones[clase.__name__], title=titulo,
        position=(100 + 150 * (i % 5), 100 + 150 * (i // 5)),
        properties=propiedades))
    esperado[titulo] = {
        "tabla": tabla,
        "atributos": [a.name for a in salida.domain.attributes],
        "texto": widget.info_label.text(),
    }

with open(os.path.join(destino, "flujo_0_1_6.ows"), "wb") as f:
    scheme_to_ows_stream(esquema, f, pretty=True, pickle_fallback=False)
with open(os.path.join(destino, "flujo_0_1_6.json"), "w", encoding="utf-8") as f:
    json.dump(esperado, f, ensure_ascii=False, indent=1)
