# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Genera los workflows de ejemplo de Help → Example Workflows.

Uso, con el Python de Orange.app (3.40; con la 3.41 no valdrían para la anterior):
    python assets/generar_ejemplos.py [--imagenes CARPETA]

``--imagenes`` guarda además una captura del lienzo de cada uno (en macOS, con
``QT_QPA_PLATFORM=cocoa`` para que salga con la letra del sistema).
"""
import os
import sys

from ejemplos_lienzo import abre, datos_de_orange, dibuja, genera

FILTRO, WRAPPER, EMBEBIDA = "OWUnivariateSelection", "OWWrapperSelection", "OWEmbeddedSelection"
ESTANDARIZAR = {"storedsettings": {"name": "", "preprocessors": [
    ("orange.preprocess.scale", {"method": 2})]}}     # media 0 y desviación 1
IMPUTAR = {"_default_method_index": 2}                      # media o valor más frecuente

EJEMPLOS = [
    dict(
        fichero="1-filtro-iris.ows",
        titulo="Selección de Atributos 1: las dos mejores medidas de iris",
        descripcion="Filtro Univariante puntúa las cuatro medidas de unas flores y se queda "
                    "con las dos que mejor distinguen su especie.",
        nodos={
            "datos": ("OWFile", None, (100, 200), datos_de_orange("iris.tab")),
            "filtro": (FILTRO, None, (290, 200), dict(method_index=0, scoring_index=1, k=2)),
            "tabla": ("OWTable", None, (480, 130), {}),
            "grafico": ("OWScatterPlot", None, (480, 270), {}),
        },
        enlaces=[("datos", "Data", "filtro", "Data"),
                 ("filtro", "Data", "tabla", "Data"),
                 ("filtro", "Data", "grafico", "Data")],
        notas=[(180, 20, 240, 90,
                "Abre Filtro Univariante: puntúa cada medida por separado con ANOVA F y "
                "conserva las 2 mejores de 4."),
               (560, 215, 220, 110,
                "Con solo el largo y el ancho del pétalo, las tres especies ya casi no "
                "se mezclan.")]),
    dict(
        fichero="2-embebida-normalizar.ows",
        titulo="Selección de Atributos 2: por qué normalizar antes de elegir",
        descripcion="Selección Embebida con la misma regresión lineal elige columnas distintas "
                    "del precio de la vivienda según se normalicen o no los datos.",
        nodos={
            "datos": ("OWFile", None, (100, 200), datos_de_orange("housing.tab")),
            "escala": ("OWPreprocess", "Normalizar", (290, 270), ESTANDARIZAR),
            "cruda": (EMBEBIDA, "Embebida (sin normalizar)", (480, 130),
                      dict(regression_estimator="linear", threshold_mode=0)),
            "normal": (EMBEBIDA, "Embebida (normalizada)", (480, 270),
                       dict(regression_estimator="linear", threshold_mode=0)),
            "t1": ("OWTable", "Sin normalizar", (670, 130), {}),
            "t2": ("OWTable", "Normalizada", (670, 270), {}),
        },
        enlaces=[("datos", "Data", "cruda", "Data"),
                 ("datos", "Data", "escala", "Data"),
                 ("escala", "Preprocessed Data", "normal", "Data"),
                 ("cruda", "Data", "t1", "Data"),
                 ("normal", "Data", "t2", "Data")],
        notas=[(60, 20, 330, 90,
                "Un modelo lineal elige por el tamaño de sus coeficientes, y ese tamaño "
                "depende de las unidades de cada columna."),
               (750, 75, 230, 110,
                "Quedan 3 columnas. Falta LSTAT, una de las más ligadas al precio: sus "
                "números son grandes y su coeficiente, pequeño."),
               (750, 230, 230, 90,
                "En la misma escala, LSTAT pasa a ser la más importante de las 7 "
                "elegidas.")]),
    dict(
        fichero="3-tres-metodos.ows",
        titulo="Selección de Atributos 3: en qué coinciden los tres métodos",
        descripcion="Filtro, wrapper y embebida eligen atributos de los mismos pacientes "
                    "cardíacos, y un diagrama de Venn muestra los que se repiten.",
        nodos={
            "datos": ("OWFile", None, (80, 230), datos_de_orange("heart_disease.tab")),
            "huecos": ("OWImpute", "Rellenar huecos", (230, 230), IMPUTAR),
            "escala": ("OWPreprocess", "Normalizar", (380, 230), ESTANDARIZAR),
            "filtro": (FILTRO, None, (560, 110), dict(method_index=0, scoring_index=1, k=5)),
            "wrapper": (WRAPPER, None, (560, 230),
                        dict(method_index=0, classification_estimator="logistic",
                             n_features=5)),
            "embebida": (EMBEBIDA, None, (560, 350),
                         dict(classification_estimator="random_forest", threshold_mode=1,
                              limit_max_features=True, max_features=5)),
            "venn": ("OWVennDiagram", None, (740, 230), dict(rowwise=False, selection=[7])),
            "tabla": ("OWTable", "En los tres", (890, 230), {}),
        },
        enlaces=[("datos", "Data", "huecos", "Data"),
                 ("huecos", "Data", "escala", "Data"),
                 ("escala", "Preprocessed Data", "filtro", "Data"),
                 ("escala", "Preprocessed Data", "wrapper", "Data"),
                 ("escala", "Preprocessed Data", "embebida", "Data"),
                 ("filtro", "Data", "venn", "Data"),
                 ("wrapper", "Data", "venn", "Data"),
                 ("embebida", "Data", "venn", "Data"),
                 ("venn", "Selected Data", "tabla", "Data")],
        notas=[(60, 60, 370, 90,
                "Cada método se queda con 5 de 13 atributos. Antes hay que rellenar los "
                "valores ausentes y poner las columnas en la misma escala."),
               (690, 40, 300, 130,
                "Abre Venn Diagram. Izquierda, filtro; derecha, wrapper; abajo, embebida. "
                "En el centro están los 3 atributos en los que coinciden. Pulsa otra zona "
                "para ver los suyos."),
               (690, 300, 300, 90,
                "Su aviso amarillo («renamed») es de Orange y no afecta: sale siempre que "
                "las tablas llevan variable objetivo.")],
        avisos=["renamed to avoid duplicates"]),
    dict(
        fichero="4-comparar-con-datos-apartados.ows",
        titulo="Selección de Atributos 4: ¿ha merecido la pena seleccionar?",
        descripcion="Compara tres selecciones de 5 columnas con usar las 13, midiendo el error "
                    "en viviendas que no intervinieron ni en la selección ni en el modelo.",
        nodos={
            "datos": ("OWFile", None, (80, 290), datos_de_orange("housing.tab")),
            "reparto": ("OWDataSampler", "Apartar el 30 %", (240, 290),
                        dict(sampling_type=0, sampleSizePercentage=70, use_seed=True)),
            "filtro": (FILTRO, None, (430, 210), dict(method_index=0, scoring_index=2, k=5)),
            "wrapper": (WRAPPER, None, (430, 320),
                        dict(method_index=2, regression_estimator="linear", n_features=5,
                             direction_index=0)),
            "embebida": (EMBEBIDA, None, (430, 430),
                         dict(regression_estimator="random_forest", threshold_mode=1,
                              limit_max_features=True, max_features=5)),
            "m0": ("OWLinearRegression", "Las 13 columnas", (610, 100),
                   dict(learner_name="Las 13")),
            "m1": ("OWLinearRegression", "Con el filtro", (610, 210),
                   dict(learner_name="Filtro")),
            "m2": ("OWLinearRegression", "Con el wrapper", (610, 320),
                   dict(learner_name="Wrapper")),
            "m3": ("OWLinearRegression", "Con la embebida", (610, 430),
                   dict(learner_name="Embebida")),
            "nota": ("OWPredictions", None, (820, 290), {}),
        },
        enlaces=[("datos", "Data", "reparto", "Data"),
                 ("reparto", "Data Sample", "m0", "Data"),
                 ("reparto", "Data Sample", "filtro", "Data"),
                 ("reparto", "Data Sample", "wrapper", "Data"),
                 ("reparto", "Data Sample", "embebida", "Data"),
                 ("filtro", "Data", "m1", "Data"),
                 ("wrapper", "Data", "m2", "Data"),
                 ("embebida", "Data", "m3", "Data"),
                 ("m0", "Model", "nota", "Predictors"),
                 ("m1", "Model", "nota", "Predictors"),
                 ("m2", "Model", "nota", "Predictors"),
                 ("m3", "Model", "nota", "Predictors"),
                 ("reparto", "Remaining Data", "nota", "Data")],
        notas=[(60, 60, 330, 110,
                "Primero se aparta el 30 % de las filas. La selección y los modelos solo "
                "ven el resto: si vieran todas, el resultado saldría inflado."),
               (720, 60, 270, 90,
                "Abre Predictions y mira R2 en la tabla de abajo: con 5 columnas, el "
                "wrapper casi iguala a las 13."),
               (60, 400, 280, 110,
                "Es un solo reparto. Para probar otros, abre «Apartar el 30 %», desmarca "
                "Replicable y pulsa Sample Data.")]),
]


def main():
    imagenes = sys.argv[sys.argv.index("--imagenes") + 1] if "--imagenes" in sys.argv else None
    for ejemplo in EJEMPLOS:
        ruta = genera(ejemplo)
        print(os.path.basename(ruta), os.path.getsize(ruta), "bytes")
        if imagenes:
            esquema, _, segundos = abre(ruta)
            dibuja(esquema, os.path.join(imagenes, ejemplo["fichero"][:-4] + ".png"))
            print(f"  abierto en {segundos:.1f} s")
    sys.stdout.flush()
    os._exit(0)         # sin destruir el lienzo, que a veces cierra Python con un fallo


if __name__ == "__main__":
    main()
