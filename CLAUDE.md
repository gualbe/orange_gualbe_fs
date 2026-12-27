# orange_gualbe_fs — Selección de Atributos

Add-on de Orange Data Mining con widgets de selección de atributos (feature
selection) basados en `sklearn.feature_selection`. Responde siempre en español de
España. Esta carpeta es la de la sesión de trabajo `fs-mant`; la coordinadora del
grupo vive en `../orange-hub` y te manda las peticiones.

**Es la piloto del grupo**: los cambios comunes a todos los add-ons se hacen y
verifican primero aquí, y luego se propagan a los demás.

Antes de tocar widgets, ayuda o empaquetado lee
`../orange-hub/conocimiento/trampas-orange.md`.

## Identidad

- Distribución y namespace: `orange_gualbe_fs` / `orangecontrib.orange_gualbe_fs`
  (en PyPI normalizado como `orange-gualbe-fs`).
- Categoría: «Selección de Atributos», color `#FFA85C`.
- Dependencias: `Orange3>=3.32.0`, `scikit-learn>=1.0`.
- Repo público https://github.com/gualbe/orange_gualbe_fs (rama `main`, fuente de
  verdad) · PyPI https://pypi.org/project/orange-gualbe-fs/
- Ayuda en castellano (`doc/conf.py`: `language = "es"`).

## Widgets

| Widget | Fichero / clase | Qué hace |
|---|---|---|
| Filtro Univariante | `owunivariateselection.py` / `OWUnivariateSelection` | `SelectKBest`, `SelectPercentile`, `SelectFpr`, `SelectFdr`, `SelectFwe` con `chi2`, `f_classif`, `f_regression`, `r_regression` (solo las compatibles con el tipo de objetivo). `auto_apply=True`. |
| Selección Wrapper | `owwrapperselection.py` / `OWWrapperSelection` | `RFE`, `RFECV`, `SequentialFeatureSelector` con estimador base (logística/lineal o bosque aleatorio) y parámetros por método. `auto_apply=False` a propósito (lento): datos nuevos → `commit.now()`, parámetros → «Apply». |
| Selección Embebida | `owembeddedselection.py` / `OWEmbeddedSelection` | `SelectFromModel` con 8 estimadores de clasificación y 10 de regresión, umbral media/mediana/personalizado y máximo de atributos opcional (`gui.spin(..., checked=...)`). `auto_apply=True`. |

Lógica común en `widgets/utils.py`: `problem_type(data)`, `reduce_domain(data,
mask)`, `constant_target(data)` (objetivo con menos de dos valores: error y sin
salida), `fill_combo(combo, options, key)` y `keys_of(options)` para los
desplegables con opciones `(clave, etiqueta, ...)`, y `clipped_note(what,
requested, used)` para decir en el resultado que la tabla no da para lo pedido.
Todo widget nuevo las reutiliza (`from orangecontrib.orange_gualbe_fs.widgets.utils
import ...`).

Reglas de los ajustes (desde la 0.1.7):

- Los desplegables guardan una **clave estable**, nunca la posición ni el texto, y
  la elección que depende del tipo de tabla se guarda **por tipo**
  (`classification_estimator`, `regression_estimator`, `*_scoring` en Wrapper).
  No cambies las claves de `ESTIMATORS` y `SCORING`: van en los flujos guardados.
- **Una tabla estrecha no toca lo guardado**: nada de `setMaximum` en los spins
  que dependen del número de atributos; el recorte se hace en `commit()` y se
  explica con `clipped_note`.
- Si cambia el formato de un ajuste, sube `settings_version` y migra en
  `migrate_settings` de forma que el flujo antiguo calcule lo mismo que antes.
  `tests/datos/flujo_0_1_6.ows` (generado con `generar_flujo_0_1_6.py` y la 0.1.6
  instalada) lo comprueba con `test_flujos_antiguos.py`.

## Estructura

- `orangecontrib/orange_gualbe_fs/widgets/`: widgets, `utils.py`, `icons/`.
- `orangecontrib/orange_gualbe_fs/tutorials/`: los cuatro workflows de Help → Example
  Workflows. No se editan a mano: se describen en `assets/generar_ejemplos.py` y se
  regeneran con ese script y el Python de **Orange.app 3.40** (guardados con la 3.41 no
  valdrían para la 3.40).
- `manual/`: el PDF y, solo en este equipo, el Word (`*.docx` está en `.gitignore`); en
  `manual/fuentes/`, con qué se hacen (ver «Manual»).
- `docs/`: el manual web, **generado**; GitHub Pages lo sirve desde `main` en
  https://gualbe.github.io/orange_gualbe_fs/ y lo actualiza con cada push. No es `doc/`.
- `doc/`: fuentes Sphinx de la ayuda (`index.rst` + `widgets/*.rst`). El HTML se
  genera en `orangecontrib/orange_gualbe_fs/_help/html` (ignorado en git).
- `README.md` (inglés y español, con las secciones comunes; norma en
  `../orange-hub/conocimiento/presentacion.md`) y `DESARROLLO.md` (cómo se construye, se
  prueba y se publica).
- `orangecontrib/orange_gualbe_fs/_manuales.py`: el manual en **Help → Add-on User Manuals**.
- `assets/`: `banner.svg`, la cabecera del README, que dibuja `cabecera.py` con la
  `description` de `pyproject.toml`; y los esquemas y capturas del README y del manual,
  regenerables con `python assets/generar_imagenes.py [--capturas]`. Paleta: filtro azul,
  wrapper violeta, embebida verde; nodos propios en `#FFA85C` con anillo discontinuo.
- `tests/`: un `test_*.py` por widget (`test_filtro_univariante.py`,
  `test_seleccion_wrapper.py`, `test_seleccion_embebida.py`),
  `test_flujos_antiguos.py`, que abre el flujo de la 0.1.6 de `tests/datos/`,
  `test_manuales.py`, que comprueba el menú Help con la ventana real de Orange, y
  `test_ejemplos.py`, que abre los cuatro ejemplos. `comprobar_wheel_ejemplos.py` no lo
  lanza `probar.sh`: comprueba los ejemplos con el wheel instalado aparte.
  Los de los widgets comparan cada combinación con scikit-learn llamado directamente y cubren
  ajustes guardados, ida y vuelta entre clasificación y regresión, tablas
  estrechas y casos límite. `comun.py` aísla los ajustes y usa el código del
  repo: se importa antes que nada de Orange. Cada fichero tarda menos de 1 minuto
  en cada app.

## Manual (PDF y web; el Word, solo en local)

El Word, el PDF y la web salen del mismo texto, `contenido(m)` en `manual/fuentes/manual.py`; la web añade
la ayuda de cada widget y los ejemplos. Los atributos y las puntuaciones salen de ejecutar
los ejercicios en Orange, no están escritos a mano.

```bash
manual/fuentes/generar.sh                  # todo: capturas, Word, PDF y docs/ (1 min)
python3 manual/fuentes/web/comprobar.py    # docs/ frente al Word, enlaces, buscador…
```

- Rehazlo si cambian los widgets, su ayuda, los ejemplos o la versión (`VERSION` en
  `manual.py`). Al rehacer el PDF hay que rehacer `docs/`, que lleva una copia.
- No edites `docs/` ni el Word a mano. El Word no se publica: ni en git, ni en `docs/`, ni
  enlazado. Hace falta para el PDF y para comparar la web.
- `manual/fuentes/web/` es el generador **común a todos los add-ons**: se cambia solo aquí,
  sin nombrar ninguno, y todas las copias deben ser idénticas: tras cambiarlo, rehaz `docs/`,
  pasa `comprobar.py` y avisa a las otras sesiones para que lo copien. Su interfaz está en
  su `LEEME.md`. Lo propio de fs va en `manual/fuentes/manual_web.py`.

## Pruebas

```bash
../orange-hub/scripts/probar.sh .            # humo + tests/test_*.py + ayuda + paquete
../orange-hub/scripts/probar.sh . --rapido   # solo humo y tests, en Orange.app
```

Cada `tests/test_*.py` es un script ejecutable con el Python de Orange que sale con
código distinto de 0 si algo falla. Prueba la matriz completa de combinaciones de
cada widget (método × puntuación × tipo de objetivo), no solo las habituales.

`MANIFEST.in` mete en el sdist `comun.py` y `tests/datos/`; si un test usa otro tipo de
fichero, añádelo ahí.

## Ficheros comunes con los otros add-ons

Iguales en todos salvo el nombre del paquete: `.github/workflows/publish.yml`,
`.gitignore`, `LICENSE`, `assets/ejemplos_lienzo.py`, `assets/cabecera.py`,
`orangecontrib/orange_gualbe_fs/_manuales.py`, `tests/test_manuales.py`,
`tests/comprobar_wheel_ejemplos.py`, `manual/fuentes/web/` (idéntico, sin excepción),
`doc/conf.py` (salvo idioma y estáticos), la estructura de `pyproject.toml` y la
cabecera de `widgets/__init__.py` (`WIDGET_HELP_PATH`). Si un cambio toca uno de
ellos, dilo en el informe a la coordinadora: probablemente haya que propagarlo (skill `orange-propagar`) y actualizar `../orange-hub/plantilla/`.
`../orange-hub/scripts/comparar.sh <ruta>` muestra cuánto difiere.

## Cierre obligatorio de cada mantenimiento

Skill `orange-release`. En resumen: pruebas en verde → `version` en
`pyproject.toml` (parche para correcciones, menor para funciones nuevas) →
sección `## X.Y.Z (AAAA-MM-DD)` en `CHANGELOG.md` → si cambia un widget, su ayuda,
el README (y las imágenes) y el manual → commit en `main` («Descripción (X.Y.Z)») →
`../orange-hub/scripts/publicar.sh .` (push, release `vX.Y.Z`, CI a PyPI e
instalación en Orange.app y Orange-Gualbe.app). Los cambios que solo afectan al
repo (README de GitHub, CLAUDE.md, CHANGELOG, manual) no necesitan versión nueva.

## Pendientes conocidos

- Falta la comprobación visual del usuario en el lienzo de Orange y la del Word en
  Microsoft Word.
