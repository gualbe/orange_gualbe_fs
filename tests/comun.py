# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Lo común a los tests: se importa antes que nada de Orange.

- Usa el código de este repo, aunque la app tenga el add-on instalado.
- Trabaja sin pantalla y con los ajustes de los widgets en una carpeta
  temporal, para no leer ni escribir los del usuario.
"""
import atexit
import os
import shutil
import sys
import tempfile
import warnings

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
warnings.simplefilter("ignore")

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import orangecontrib  # noqa: E402

orangecontrib.__path__ = [os.path.join(REPO, "orangecontrib")] + [
    p for p in orangecontrib.__path__ if not p.startswith(REPO)]

from orangewidget.settings import set_widget_settings_dir_components  # noqa: E402

_AJUSTES = tempfile.mkdtemp(prefix="orange_gualbe_fs_")
atexit.register(shutil.rmtree, _AJUSTES, ignore_errors=True)
set_widget_settings_dir_components(_AJUSTES, "aislado")

import orangecontrib.orange_gualbe_fs as _paquete  # noqa: E402

assert os.path.abspath(_paquete.__file__).startswith(REPO + os.sep), \
    "se está probando una copia instalada"
