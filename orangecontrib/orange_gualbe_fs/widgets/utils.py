# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

import numpy as np

from Orange.data import Domain


def problem_type(data):
    """Devuelve "classification", "regression" o None segun el target de data."""
    if data is None or data.domain.class_var is None:
        return None
    class_var = data.domain.class_var
    if class_var.is_discrete:
        return "classification"
    if class_var.is_continuous:
        return "regression"
    return None


def reduce_domain(data, mask):
    """Proyecta data a los atributos marcados en mask (booleanos), conservando
    la variable objetivo y los metadatos. Devuelve (tabla_reducida, atributos_seleccionados)."""
    selected = [attr for attr, keep in zip(data.domain.attributes, mask) if keep]
    new_domain = Domain(selected, data.domain.class_var, data.domain.metas)
    return data.transform(new_domain), selected


def constant_target(data):
    """True si la variable objetivo tiene menos de dos valores distintos (sin
    contar los ausentes): con ella no hay nada que aprender."""
    y = data.Y if data.Y.ndim == 1 else data.Y[:, 0]
    y = y[~np.isnan(y)]
    return len(y) == 0 or np.min(y) == np.max(y)


def keys_of(options):
    """Claves de una lista de opciones (clave, etiqueta, ...)."""
    return [option[0] for option in options]


def fill_combo(combo, options, key):
    """Pone en el QComboBox las etiquetas de `options` (clave, etiqueta, ...) y
    marca la opción de clave `key`, o la primera si no está. Devuelve la clave
    marcada (None si no hay opciones)."""
    combo.clear()
    combo.addItems([option[1] for option in options])
    combo.setEnabled(bool(options))
    if not options:
        return None
    keys = keys_of(options)
    index = keys.index(key) if key in keys else 0
    combo.setCurrentIndex(index)
    return keys[index]


def clipped_note(what, requested, used):
    """Texto que explica que se ha usado menos de lo pedido porque la tabla no
    tiene tantos atributos ("" si no hay recorte)."""
    if used >= requested:
        return ""
    return (f"{what}: se usan {used}, no los {requested} pedidos, porque la "
            f"tabla no tiene más atributos.")
