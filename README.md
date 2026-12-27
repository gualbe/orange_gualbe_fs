# orange_gualbe_fs

<p align="center">
  <img src="https://raw.githubusercontent.com/gualbe/orange_gualbe_fs/main/assets/banner.svg" alt="orange_gualbe_fs" width="860">
</p>

<p align="center">
  <a href="https://pypi.org/project/orange-gualbe-fs/"><img src="https://img.shields.io/pypi/v/orange-gualbe-fs?label=PyPI&color=blue" alt="PyPI"></a>
  <a href="https://github.com/gualbe/orange_gualbe_fs/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue" alt="License: GPL-3.0-or-later"></a>
  <a href="https://orangedatamining.com/"><img src="https://img.shields.io/badge/Orange3-add--on-F7941D" alt="Orange3 add-on"></a>
  <a href="https://doi.org/10.5281/zenodo.24144443"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.24144443.svg" alt="DOI"></a>
</p>

**[English](#english)** · **[Español](#español)**

## English

Add-on for [Orange Data Mining](https://orangedatamining.com/) that keeps only the most useful attributes
(columns) of a table. It adds the **Selección de Atributos** (feature selection) category, with three widgets that
work alike: they take a table with a target variable and return the same table with only the chosen attributes. They
detect whether the target is categorical or numeric, and offer only the methods and models that are valid for it.

The interface and the help of the widgets are in Spanish only, so their names are given here as they appear in Orange.

### Widgets

| Widget | What it does |
|---|---|
| **Filtro Univariante** (univariate filter) | Scores each attribute on its own and keeps the best: the top *k*, a percentile or those with a low p-value. It uses no model. |
| **Selección Wrapper** (wrapper selection) | Tries subsets of attributes by training a model: RFE, RFECV or sequential selection, forward or backward. |
| **Selección Embebida** (embedded selection) | Uses the importance that a model, trained only once, gives to each attribute. 12 algorithms to choose from. |

### Installation

In Orange: **Options → Add-ons… → Add more…**, type `orange_gualbe_fs`, and restart Orange. Or with `pip`, in the same
Python environment as Orange:

```bash
pip install orange_gualbe_fs
```

It needs Orange 3.32 or later and scikit-learn, which Orange already includes. Tested on macOS with Orange 3.40 and
3.41; not yet on Windows or Linux.

### Example workflows

In Orange, **Help → Example Workflows**: four workflows ready to open, whose titles start with “Selección de Atributos”.
Their notes are in Spanish, and their data come with Orange:

1. The two best measurements of the iris dataset.
2. Why to normalise before choosing with a linear model.
3. What the three methods agree on.
4. Whether selecting was worth it, measured on data set apart.

### User manual

In Orange, **Help → Add-on User Manuals → Selección de Atributos**. It is a practical guide in Spanish, with seven
step-by-step exercises, screenshots and solutions. The help of each widget (F1) is also in Spanish.

- [Manual on the web (Spanish)](https://gualbe.github.io/orange_gualbe_fs/), with a search box and the examples to download
- [Manual in PDF (Spanish)](https://github.com/gualbe/orange_gualbe_fs/blob/main/manual/Manual_orange_gualbe_fs.pdf)

### Typical workflow

<p align="center">
  <img src="https://raw.githubusercontent.com/gualbe/orange_gualbe_fs/main/assets/flujo.svg" alt="Workflow on the Orange canvas: File, Impute, one of the three selection widgets, and its output to Data Table and to Test and Score, together with a logistic regression learner" width="860">
</p>

1. **File** loads the data. The table must have a target variable.
2. **Impute** fills in the missing values, which the scikit-learn functions do not accept. Open it and choose a method:
   as it comes, it does nothing.
3. One of the three widgets returns the table with only the selected attributes. To compare methods, connect
   **Impute** to several of them.
4. **Data Table** shows which columns remain. **Test and Score**, with a model in its *Learner* input, evaluates that
   model on the reduced data.

### Development

How to build, test and publish it: [`DESARROLLO.md`](https://github.com/gualbe/orange_gualbe_fs/blob/main/DESARROLLO.md) (in Spanish). What changed in each version:
[`CHANGELOG.md`](https://github.com/gualbe/orange_gualbe_fs/blob/main/CHANGELOG.md) (in Spanish).

### License and authorship

**Author:** Gualberto Asencio Cortés · Copyright © 2026.

Free software under the [GPL-3.0-or-later](https://github.com/gualbe/orange_gualbe_fs/blob/main/LICENSE), with the additional terms in [`NOTICE`](https://github.com/gualbe/orange_gualbe_fs/blob/main/NOTICE): keep the
attribution to the author, mark modified versions as such, and publish them under another name.

It depends on Orange Data Mining (GPL-3.0 or later, Bioinformatics Laboratory, University of Ljubljana) and
scikit-learn (BSD-3-Clause), which are installed separately. The Orange icons in the diagrams belong to their authors
and are distributed under GPL-3.0 or later as part of Orange.

### Citing

With its general Zenodo DOI, which always leads to the latest version:

> Asencio Cortés, G. (2026). *orange_gualbe_fs: add-on de selección de atributos para Orange Data Mining* [Software].
> Zenodo. https://doi.org/10.5281/zenodo.24144443

The metadata are in [`CITATION.cff`](https://github.com/gualbe/orange_gualbe_fs/blob/main/CITATION.cff); GitHub gives them in APA or BibTeX format with “Cite this
repository”. Each release also has its own DOI on Zenodo.

## Español

Add-on para [Orange Data Mining](https://orangedatamining.com/) que se queda solo con los atributos (columnas) más
útiles de una tabla. Añade la categoría **Selección de Atributos**, con tres widgets que funcionan igual: reciben una
tabla con variable objetivo y devuelven la misma tabla, solo con los atributos elegidos. Detectan si el objetivo es
categórico o numérico y ofrecen únicamente los métodos y modelos válidos para él.

La interfaz y la ayuda de los widgets están en español.

### Widgets

| Widget | Qué hace |
|---|---|
| **Filtro Univariante** | Puntúa cada atributo por separado y conserva los mejores: los *k* primeros, un percentil o los de p-valor bajo. No usa ningún modelo. |
| **Selección Wrapper** | Prueba subconjuntos de atributos entrenando un modelo: RFE, RFECV o selección secuencial, hacia adelante o hacia atrás. |
| **Selección Embebida** | Usa la importancia que un modelo, entrenado una sola vez, da a cada atributo. 12 algoritmos a elegir. |

### Instalación

En Orange: **Options → Add-ons… → Add more…**, escribe `orange_gualbe_fs` y reinicia Orange. O con `pip`, en el mismo
entorno de Python que Orange:

```bash
pip install orange_gualbe_fs
```

Necesita Orange 3.32 o posterior y scikit-learn, que Orange ya incluye. Probado en macOS con Orange 3.40 y 3.41; en
Windows y Linux, todavía no.

### Workflows de ejemplo

En Orange, **Help → Example Workflows**: cuatro flujos listos para abrir, cuyo título empieza por «Selección de
Atributos». Usan datos que ya vienen con Orange:

1. Las dos mejores medidas de iris.
2. Por qué normalizar antes de elegir con un modelo lineal.
3. En qué coinciden los tres métodos.
4. Si ha merecido la pena seleccionar, medido con datos apartados.

### Manual de usuario

En Orange, **Help → Add-on User Manuals → Selección de Atributos**. Es una guía práctica con siete ejercicios paso a
paso, capturas y soluciones. La ayuda de cada widget se abre con F1.

- [Manual en la web](https://gualbe.github.io/orange_gualbe_fs/), con buscador y los ejemplos para descargar
- [Manual en PDF](https://github.com/gualbe/orange_gualbe_fs/blob/main/manual/Manual_orange_gualbe_fs.pdf)

### Flujo de trabajo típico

<p align="center">
  <img src="https://raw.githubusercontent.com/gualbe/orange_gualbe_fs/main/assets/flujo.svg" alt="Flujo en el lienzo de Orange: File, Impute, uno de los tres widgets de selección y su salida hacia Data Table y hacia Test and Score junto con un learner de regresión logística" width="860">
</p>

1. **File** carga los datos. La tabla debe tener una variable objetivo.
2. **Impute** rellena los valores ausentes, que las funciones de scikit-learn no admiten. Ábrelo y elige un método: tal
   como viene no hace nada.
3. Uno de los tres widgets devuelve la tabla con solo los atributos seleccionados. Para comparar métodos, conecta la
   salida de **Impute** a varios de ellos.
4. **Data Table** muestra qué columnas se conservan. **Test and Score**, con un modelo en su entrada *Learner*, evalúa
   ese modelo con los datos ya reducidos.

### Desarrollo

Cómo se construye, se prueba y se publica: [`DESARROLLO.md`](https://github.com/gualbe/orange_gualbe_fs/blob/main/DESARROLLO.md). Qué cambió en cada versión:
[`CHANGELOG.md`](https://github.com/gualbe/orange_gualbe_fs/blob/main/CHANGELOG.md).

### Licencia y autoría

**Autor:** Gualberto Asencio Cortés · Copyright © 2026.

`orange_gualbe_fs` es software libre bajo la licencia
[GPL-3.0-or-later](https://github.com/gualbe/orange_gualbe_fs/blob/main/LICENSE)
(GNU GPL versión 3 o posterior), la misma familia de licencia que Orange, del que
el add-on importa y hereda clases.

Además, al amparo del artículo 7 de la GPL-3, el fichero
[`NOTICE`](https://github.com/gualbe/orange_gualbe_fs/blob/main/NOTICE) añade
unos términos adicionales que se aplican al material del autor:

- **Atribución (7 b):** toda copia o versión modificada, completa o parcial, debe
  conservar el aviso de copyright y la atribución de autoría a Gualberto Asencio
  Cortés en los ficheros fuente, en la documentación y en `NOTICE`.
- **Origen y versiones modificadas (7 c):** no se puede falsear el origen del
  material; las versiones modificadas deben marcarse como distintas del original
  y no pueden presentarse como el add-on original ni como publicadas o
  respaldadas por su autor.
- **Nombres (7 e):** no se concede ningún derecho sobre los nombres
  «orange_gualbe», «Orange Gualbe» ni «Gualbe».

**Forks y versiones derivadas.** Puedes estudiar, modificar y redistribuir el
código en los términos de la GPL-3, pero si distribuyes una versión modificada
debes publicarla con otro nombre de paquete y de proyecto (que no contenga esos
nombres), indicar que es una versión modificada de `orange_gualbe_fs` y no
presentarla como oficial ni como obra del autor.

**Componentes de terceros.** El add-on depende de Orange Data Mining (GPL-3.0 o
posterior, Bioinformatics Laboratory, Universidad de Liubliana) y de
scikit-learn (BSD-3-Clause), que se instalan aparte. Los iconos de Orange que
aparecen en los esquemas de este README pertenecen a sus autores y se
distribuyen bajo GPL-3.0 o posterior como parte de Orange. No se ha copiado
código de Orange ni de otros proyectos.

### Cómo citar

Con su DOI general de Zenodo, que remite siempre a la última versión:

> Asencio Cortés, G. (2026). *orange_gualbe_fs: add-on de selección de atributos para Orange Data Mining* [Software].
> Zenodo. https://doi.org/10.5281/zenodo.24144443

Los metadatos están en [`CITATION.cff`](https://github.com/gualbe/orange_gualbe_fs/blob/main/CITATION.cff); GitHub los da en formato APA o BibTeX con «Cite this
repository». Cada release tiene además su propio DOI en Zenodo.
