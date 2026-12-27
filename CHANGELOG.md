# Cambios

Cada versión se publica a la vez en GitHub (release `vX.Y.Z`) y en
[PyPI](https://pypi.org/project/orange-gualbe-fs/).

## 0.3.0 (2026-12-27)

- Nuevo: el manual de usuario se abre desde Orange, en **Help → Add-on User
  Manuals → Selección de Atributos**. En ese submenú aparecen los manuales de
  todos los add-ons `orange_gualbe` instalados que ya incluyan esta novedad.
- La página del add-on en GitHub y en PyPI está ahora en inglés y en español. El
  detalle de cada widget está en su ayuda (F1) y en el manual.
- Ayuda de la **Selección Wrapper**: dice qué métricas se pueden elegir.
- El manual se publica en PDF y en la web; ya no en Word.
- Los tres widgets no cambian: no hay que repetir nada.

## 0.2.1 (2026-12-26)

- El paquete con el código fuente (`.tar.gz`) lleva todo lo que necesitan sus
  pruebas, que ya se pueden pasar sin descargar el repositorio. La de los
  workflows de ejemplo se salta y lo dice.
- Los widgets, su ayuda y los ejemplos no cambian: no hay que repetir nada.

## 0.2.0 (2026-12-23)

- Nuevo: cuatro workflows de ejemplo en **Help → Example Workflows**, con datos
  que ya trae Orange y notas que dicen qué mirar:
  1. las dos mejores medidas de iris, con el **Filtro Univariante**;
  2. por qué normalizar antes de elegir con un modelo lineal, con la
     **Selección Embebida**;
  3. en qué coinciden los tres métodos, con un diagrama de Venn;
  4. si ha merecido la pena seleccionar, comparando los tres métodos con datos
     apartados.
- Ayuda de los tres widgets: explica que **Impute** no hace nada hasta elegir un
  método y que debe ir antes de **Data Sampler**, no después.
- Manual de usuario actualizado, con un apartado sobre los ejemplos, y nueva
  [versión web](https://gualbe.github.io/orange_gualbe_fs/) con buscador.

## 0.1.7 (2026-12-15)

- Corregido: la **Selección Embebida** cambiaba de modelo sin avisar al pasar
  de una tabla de clasificación a una de regresión, o al revés. Por ejemplo, con
  «Bosque Aleatorio» elegido con iris, al llegar housing calculaba con SGD; y
  «AdaBoost» de regresión pasaba a «Regresión Lineal» tras recibir una tabla de
  clasificación. Ahora el modelo se recuerda por separado para cada tipo, y el
  que existe en los dos se conserva al cambiar.
  - **Qué repetir**: los flujos con este widget que hayan recibido tablas de
    los dos tipos. Se reconoce porque el modelo que muestra el desplegable no
    es el que elegiste.
  - Los flujos guardados con versiones anteriores se abren con el mismo modelo
    con el que calculaban.
- Corregido: los tres widgets cambiaban lo que pediste al recibir una tabla con
  menos atributos: *k* en el **Filtro Univariante**, el número y el mínimo de
  atributos en la **Selección Wrapper** y el máximo en la **Selección
  Embebida**. Con la siguiente tabla, más ancha, seguían con el valor
  recortado. Ahora lo que pides no cambia; con una tabla más estrecha se usan
  los atributos que hay y el texto de resultado lo dice.
  - **Qué repetir**: cualquiera de los tres widgets que haya recibido una
    tabla con menos atributos que el número pedido. Se reconoce porque ese
    número aparece más bajo de lo que pusiste.
- Corregido: con una variable objetivo constante (un solo valor, o una sola
  clase), los tres widgets elegían atributos sin sentido y sin avisar. Ahora dan
  un error y no envían nada.
- **Selección Wrapper**:
  - Con RFE o SFS, si se piden tantos atributos como tiene la tabla o más, se
    conservan todos y el texto de resultado lo dice. Antes se quedaba con uno
    menos.
  - Con menos de 2 atributos da un error claro en español.
  - La métrica también se recuerda por separado para clasificación y para
    regresión.

## 0.1.6 (2026-12-14)

- **Filtro Univariante**: `r_regression` ordena ahora los atributos por el valor
  absoluto de la correlación, así que una correlación negativa fuerte ya no se
  descarta. En `housing`, con los 3 mejores, elige LSTAT, PTRATIO y RM (antes B,
  RM y ZN).
  - **Atención**: los flujos guardados que usen `r_regression` con *K mejores* o
    *Percentil* pueden elegir otros atributos al abrirlos con esta versión.
  - La ayuda (F1) explica en qué se diferencia de `f_regression`.
- Corregido: en el **Filtro Univariante**, con `r_regression`, una columna
  constante podía salir elegida (hasta la 0.1.5). Ahora puntúa 0.
- Corregido: en el **Filtro Univariante**, `r_regression` perdía la precisión con
  columnas que varían muy poco respecto a su valor, como una fecha con pocos
  segundos de diferencia entre filas.
- Corregida una tilde en la descripción del paquete.

## 0.1.5 (2026-11-11)

- Metadatos para Zenodo (`.zenodo.json`): cada release se archiva con DOI.
- Sin cambios funcionales en los widgets.

## 0.1.4 (2026-11-11)

- Autoría y licencia reforzadas, sin cambiar de licencia (sigue siendo
  GPL-3.0-or-later):
  - Cabecera SPDX con el copyright de Gualberto Asencio Cortés en todos los
    ficheros `.py`.
  - Nuevo fichero `NOTICE` con la autoría, la licencia y los términos adicionales
    del artículo 7 de la GPL-3 (atribución, marcado de las versiones modificadas
    y nombres «orange_gualbe», «Orange Gualbe» y «Gualbe» reservados), y los
    componentes de terceros.
  - Nuevo fichero `CITATION.cff` para citar el add-on.
  - El paquete declara la licencia con la sintaxis SPDX (PEP 639) e incluye
    `LICENSE` y `NOTICE` en el wheel y en el sdist; el autor figura con su
    nombre completo.
  - README: la sección «Licencia» pasa a «Licencia y autoría», con la política
    de nombres para forks y cómo citar.
  - Ayuda (F1): página «Licencia y autoría» y copyright del autor en el pie.
- Sin cambios funcionales en los widgets.

## 0.1.3 (2026-11-06)

- Página inicial renovada (GitHub y PyPI): banner, insignias, comparación visual
  de las tres familias de selección, flujo típico en el lienzo de Orange, un
  esquema y una captura real por widget, y tablas de parámetros.
- Corregido: en el **Filtro Univariante**, `r_regression` combinada con
  SelectFpr, SelectFdr o SelectFwe (que necesitan p-valores) lanzaba una
  excepción sin tratar. Ahora el widget muestra un error claro y no envía salida.
  La ayuda (F1) documenta esta limitación y que `r_regression` puntúa con signo.

## 0.1.2 (2026-11-06)

- La publicación en PyPI pasa a ser automática con Trusted Publishing: cada
  release de GitHub construye el paquete, lo sube a PyPI y adjunta los ficheros a
  la release.
- Sin cambios funcionales en los widgets.

## 0.1.1 (2026-11-06)

- Los metadatos del paquete enlazan a este repositorio (`Homepage`, `Repository`
  e `Issues`) y se añade el fichero `LICENSE` (GPL-3.0-or-later).
- Sin cambios funcionales respecto a la 0.1.0.

## 0.1.0 (2026-11-06)

Primera versión, con tres widgets de selección de atributos y ayuda nativa de
Orange en castellano (tecla F1):

- **Filtro Univariante** (SelectKBest, SelectPercentile, SelectFpr, SelectFdr y
  SelectFwe).
- **Selección Wrapper** (RFE, RFECV y SequentialFeatureSelector).
- **Selección Embebida** (SelectFromModel con 18 estimadores de clasificación y
  regresión).
