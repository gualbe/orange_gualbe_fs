.. _filtro univariante:

Filtro Univariante
===================

Selecciona los atributos más relevantes de una tabla de datos mediante
métodos de filtro univariante.

Descripción
-----------

Este widget evalúa **cada atributo por separado** frente a la variable
objetivo (target) usando una función de puntuación estadística, sin
entrenar ningún modelo predictivo. Es el enfoque más rápido y sencillo de
selección de atributos.

Entradas
--------

- **Data**: una tabla de datos de Orange con una variable objetivo definida.

Salidas
-------

- **Data**: la misma tabla, con solo los atributos seleccionados. La
  variable objetivo y los metadatos se conservan siempre.

1. Método de selección
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Método
     - Qué hace
   * - **SelectKBest**
     - Se queda con los *k* atributos de mayor puntuación.
   * - **SelectPercentile**
     - Se queda con un porcentaje de los atributos con mayor puntuación.
   * - **SelectFpr**
     - Descarta atributos cuyo p-valor supera *alpha* (tasa de falsos
       positivos).
   * - **SelectFdr**
     - Igual que SelectFpr pero controlando la tasa de descubrimientos
       falsos (más estricto con muchos atributos).
   * - **SelectFwe**
     - Igual que SelectFpr pero controlando el error familiar (el más
       conservador de los tres).

2. Función de puntuación (scoring)
-----------------------------------

El widget detecta automáticamente si la variable objetivo es
**categórica** (clasificación) o **numérica** (regresión), y solo deja
activas las funciones compatibles con ese tipo de problema:

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Función
     - Tipo de problema
     - Notas
   * - **chi2**
     - Clasificación
     - Requiere que todos los atributos sean no negativos.
   * - **f_classif**
     - Clasificación
     - ANOVA F entre cada atributo y las clases.
   * - **f_regression**
     - Regresión
     - Correlación lineal (F-test) entre cada atributo y el target.
   * - **r_regression**
     - Regresión
     - Coeficiente de correlación de Pearson, en **valor absoluto**: una
       correlación negativa fuerte puntúa tanto como una positiva igual de
       fuerte. Los atributos constantes puntúan 0.

3. Resultado
------------

El widget envía a su salida la misma tabla de datos, pero con solo los
atributos seleccionados.

Notas importantes
------------------

- Los datos de entrada deben tener una variable objetivo (target) definida.
- Si la tabla tiene menos atributos de los que pides, se usan los que hay y
  el texto de *Resultado* lo dice. Lo que pediste se guarda tal cual: con
  una tabla más ancha se vuelve a usar.
- Si la variable objetivo no tiene al menos dos valores distintos, el widget
  da un error y no envía nada: no hay nada que aprender.
- Si usas **chi2** y tienes valores negativos, normaliza antes los datos
  (en Orange, con **Preprocess** → *Normalize Features* → *Normalize to
  interval [0, 1]*).
- Si hay valores ausentes, rellénalos antes con el widget **Impute** de
  Orange; las funciones de puntuación de scikit-learn no los admiten. Al
  añadirlo no hace nada: viene en *Don't impute*, así que ábrelo y elige
  un método, por ejemplo *Average/Most frequent*. Si vas a apartar datos
  de prueba con **Data Sampler**, pon Impute **antes**, no después:
  también transforma la variable objetivo y **Test and Score** se
  negaría a evaluar (*Test and train datasets have different target
  variables*).
- **r_regression** no calcula p-valores, que necesitan **SelectFpr**,
  **SelectFdr** y **SelectFwe**: con esa combinación el widget muestra un
  error y no envía salida. Úsala con **SelectKBest** o
  **SelectPercentile**, o elige otra función de puntuación.
- Con **SelectKBest** y **SelectPercentile**, **r_regression** elige los
  mismos atributos que **f_regression**, porque F crece con el valor
  absoluto de la correlación. La diferencia es que **f_regression** sí da
  p-valores y vale también para los otros tres métodos.
