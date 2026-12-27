# Desarrollo de orange_gualbe_fs

## Entorno

```bash
git clone https://github.com/gualbe/orange_gualbe_fs.git
cd orange_gualbe_fs
python -m venv .venv && source .venv/bin/activate
pip install Orange3 PyQt5 sphinx
pip install -e .
python -m Orange.canvas
```

## Pruebas

Cada `tests/test_*.py` se ejecuta con el Python de Orange y sale con un código distinto de 0 si algo falla:

```bash
python tests/test_filtro_univariante.py
```

## Cabecera e imágenes

La cabecera del README, `assets/banner.svg`, sale de la descripción de `pyproject.toml` y del icono y el color de la
categoría:

```bash
python3 assets/cabecera.py
```

Los esquemas y las capturas de los widgets, que usan el README y el manual, también están en `assets/`:

```bash
python assets/generar_imagenes.py --capturas
```

## Workflows de ejemplo

Se describen en `assets/generar_ejemplos.py`, que los monta con los widgets reales y los guarda en
`orangecontrib/orange_gualbe_fs/tutorials/`:

```bash
python assets/generar_ejemplos.py
```

## Ayuda de los widgets

La ayuda (F1 o el icono «?») se genera con [Sphinx](https://www.sphinx-doc.org/) desde `doc/`, dentro del propio
paquete, para que funcione también instalada desde PyPI:

```bash
python -m sphinx -b html doc orangecontrib/orange_gualbe_fs/_help/html
```

Cada widget tiene su página `doc/widgets/<nombre>.rst`, que empieza con una etiqueta igual al nombre del widget en
minúsculas (por ejemplo, `.. _filtro univariante:`). Así la encuentra Orange. La carpeta `_help/` es generada y no se
versiona. El workflow de publicación la reconstruye en cada release.

## Manual de usuario

El PDF (`manual/`) y la versión web (`docs/`, que publica GitHub Pages) salen de los mismos textos con
`manual/fuentes/generar.sh`, que repite las capturas y los cálculos en Orange; no se editan a mano. Funciona en macOS,
con Orange, Google Chrome y LibreOffice instalados. El guion hace también un Word, que se queda en el equipo donde se
genera: no se sube. [`manual/fuentes/web/LEEME.md`](manual/fuentes/web/LEEME.md) explica cómo se hace la web. No
confundas `docs/` con `doc/`, la ayuda de los widgets.

En Orange, el manual se abre desde **Help → Add-on User Manuals** (`orangecontrib/orange_gualbe_fs/_manuales.py`).

## Mantenimiento y publicación en PyPI

Este repositorio es la **fuente de verdad** del add-on: todo cambio se hace aquí (commit y `git push` a `main`), y cada
versión publicada en [PyPI](https://pypi.org/project/orange-gualbe-fs/) corresponde a un estado de `main` cuyo `version`
en `pyproject.toml` es el mismo número.

La publicación en PyPI es automática mediante [Trusted Publishing](https://docs.pypi.org/trusted-publishers/). Al
publicar una release en GitHub, el workflow `.github/workflows/publish.yml` genera la ayuda, construye el paquete, lo
sube a PyPI sin tokens y adjunta los ficheros a la release. Así GitHub y PyPI no pueden quedar desincronizados.

1. Sube `version` en `pyproject.toml` y haz commit y push a `main`.
2. Crea la release con una etiqueta `v` + la misma versión:

   ```bash
   gh release create vX.Y.Z --title "vX.Y.Z" --notes "Cambios de esta versión"
   ```

El workflow rechaza la publicación si la etiqueta no coincide con la versión de `pyproject.toml`. Para validar la
construcción sin publicar, lánzalo a mano desde la pestaña *Actions* o con `gh workflow run publish.yml`.

Como plan B, si GitHub Actions no estuviera disponible, se puede construir (`python -m build`, tras regenerar la ayuda
como se explica arriba) y subir a mano con `twine upload dist/*`.
