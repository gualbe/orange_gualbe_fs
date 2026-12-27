#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.
#
# Rehace manual/Manual_orange_gualbe_fs.pdf y la versión web de docs/ (macOS). Hace también el
# Word del que sale el PDF y con el que se compara la web: se queda en este equipo, no se sube.
# Uso: manual/fuentes/generar.sh [carpeta de salida]   (la web, en su subcarpeta docs/)
# Necesita Orange.app, Google Chrome y LibreOffice. Lo intermedio va a $MANUAL_TRABAJO.
set -euo pipefail
cd "$(dirname "$0")"
export MANUAL_TRABAJO="${MANUAL_TRABAJO:-${TMPDIR:-/tmp}/manual_orange_gualbe_fs}"
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
ORANGE=/Applications/Orange.app/Contents/MacOS/python
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
T="$MANUAL_TRABAJO"; mkdir -p "$T/img"

echo "1/5 Entorno"
[ -x "$T/venv/bin/python" ] || python3 -m venv "$T/venv"
"$T/venv/bin/pip" -q --disable-pip-version-check install python-docx pymupdf pillow docutils

echo "2/5 Capturas y resultados de los ejercicios"
# De tres en tres, para no ocupar todo el ordenador
printf '%s\n' 1 2 3 4 4b 5 6 7 8 | ORANGE="$ORANGE" xargs -P 3 -I{} \
    sh -c '"$ORANGE" capturas.py {} > "$MANUAL_TRABAJO/capturas_{}.log" 2>&1 < /dev/null' \
    || { echo "Ha fallado una captura: mira $T/capturas_*.log"; exit 1; }
QT_QPA_PLATFORM=cocoa "$ORANGE" ../../assets/generar_ejemplos.py --imagenes "$T/img" > "$T/ejemplos.log" 2>&1 < /dev/null \
    || { echo "Han fallado los workflows de ejemplo: mira $T/ejemplos.log"; exit 1; }

echo "3/5 Gráficos y esquemas"
"$ORANGE" graficos.py 2> /dev/null
for n in familias univariante wrapper embebida; do
    svg="$PWD/../../assets/$n.svg"
    tam=$(python3 -c "import re,sys; s=open(sys.argv[1]).read()[:600]; print(','.join(re.search(k+r'=\"(\d+)', s).group(1) for k in (' width', ' height')))" "$svg")
    rm -f "$T/img/s_$n.png"
    # Chrome no siempre termina solo tras la captura: se cierra en cuanto existe el fichero
    "$CHROME" --headless=new --user-data-dir="$T/chrome_$n" --no-first-run --disable-gpu --hide-scrollbars \
        --force-device-scale-factor=2.5 --window-size="$tam" --screenshot="$T/img/s_$n.png" "file://$svg" > /dev/null 2>&1 & c=$!
    for _ in $(seq 60); do [ -s "$T/img/s_$n.png" ] && break; sleep .5; done
    sleep .5; kill "$c" 2> /dev/null || true; wait "$c" 2> /dev/null || true
    [ -s "$T/img/s_$n.png" ] || { echo "No se ha podido convertir $n.svg"; exit 1; }
done

echo "4/5 Word y PDF"
"$T/venv/bin/python" manual.py "$@"

echo "5/5 Versión web"
if [ $# -gt 0 ]; then web="$1/docs"; man="$1"; else web=../../docs; man=..; fi
"$T/venv/bin/python" manual_web.py "$web" "$man"
"$T/venv/bin/python" web/comprobar.py "$web" "$man/Manual_orange_gualbe_fs.docx"
