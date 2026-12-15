# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Un flujo guardado con la 0.1.6 se abre y calcula lo mismo que entonces.

datos/flujo_0_1_6.ows y datos/flujo_0_1_6.json se generaron con la 0.1.6
instalada (datos/generar_flujo_0_1_6.py): cada nodo guarda los ajustes como los
guardaba aquella versión tras calcular con su tabla, y el JSON, lo que elegía.
"""
import importlib
import json
import os
import unittest

import comun  # noqa: F401  (antes que Orange)

from orangecanvas.scheme.readwrite import loads, parse_ows_stream

from Orange.data import Table
from Orange.widgets.tests.base import WidgetTest

DATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")


def nodos():
    with open(os.path.join(DATOS, "flujo_0_1_6.ows"), "rb") as f:
        esquema = parse_ows_stream(f)
    with open(os.path.join(DATOS, "flujo_0_1_6.json"), encoding="utf-8") as f:
        esperado = json.load(f)
    for nodo in esquema.nodes:
        modulo, clase = nodo.qualified_name.rsplit(".", 1)
        yield (nodo.title, getattr(importlib.import_module(modulo), clase),
               loads(nodo.data.data, nodo.data.format), esperado[nodo.title])


class TestFlujosAntiguos(WidgetTest):
    def test_flujo_de_la_0_1_6(self):
        vistos = 0
        for titulo, clase, ajustes, esperado in nodos():
            with self.subTest(nodo=titulo):
                self.assertEqual(ajustes["__version__"], 1)
                self.widget = self.create_widget(clase, stored_settings=ajustes)
                self.send_signal(clase.Inputs.data, Table(esperado["tabla"]))
                salida = self.get_output(clase.Outputs.data)
                self.assertFalse(self.widget.Error.active)
                self.assertEqual([a.name for a in salida.domain.attributes],
                                 esperado["atributos"])
                guardado = self.widget.settingsHandler.pack_data(self.widget)
                self.assertEqual(guardado["__version__"],
                                 clase.settings_version)
                vistos += 1
        self.assertEqual(vistos, 13)


if __name__ == "__main__":
    unittest.main()
