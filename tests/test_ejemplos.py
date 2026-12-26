# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Los workflows de Help → Example Workflows, abiertos con los widgets de verdad.

La primera parte vale para cualquier add-on del grupo; ``comprueba_contenido`` contrasta
lo que dicen las notas de estos ejemplos con lo que calculan.
"""
import os
import sys
from xml.etree import ElementTree

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
if not os.path.isdir(ASSETS):
    print("SALTADO: necesita assets/, que está en el repositorio y no en el sdist")
    sys.exit(0)
sys.path.insert(0, ASSETS)

import ejemplos_lienzo as lienzo  # noqa: E402  (antes que nada de Orange)
from generar_ejemplos import EJEMPLOS  # noqa: E402

from orangecanvas.preview.scanner import preview_parse, scheme_svg_thumbnail  # noqa: E402
from orangecanvas.registry import set_global_registry  # noqa: E402

MAXIMO = 15         # segundos para abrir cada uno, con margen para un ordenador ocupado
fallos = 0


def check(bien, texto):
    global fallos
    print("  ✔" if bien else "  FAIL", texto, flush=True)
    fallos += not bien


def atributos(esquema, titulo):
    """Los atributos de la tabla que envía un nodo."""
    (tabla, *_) = [v for enlace in esquema.links if enlace.source_node.title == titulo
                   for v in esquema.signal_manager.link_contents(enlace).values()]
    return [a.name for a in tabla.domain.attributes]


def nodo(esquema, titulo):
    (n,) = [n for n in esquema.nodes if n.title == titulo]
    return esquema.widget_for_node(n)


# ------------------------------------------------------- común a los add-ons
set_global_registry(lienzo.REGISTRO)
ficheros = sorted(f for f in os.listdir(lienzo.CARPETA) if f.endswith(".ows"))
check(len(ficheros) >= 3, f"hay al menos tres ejemplos ({len(ficheros)})")
check(ficheros == sorted(e["fichero"] for e in EJEMPLOS), "son los del generador")
usados, titulos, abiertos = set(), set(), {}
for ejemplo in EJEMPLOS:
    print(ejemplo["fichero"])
    ruta = os.path.join(lienzo.CARPETA, ejemplo["fichero"])
    arbol = ElementTree.parse(ruta)
    titulo, descripcion, _ = preview_parse(ruta)
    check(titulo == ejemplo["titulo"] and descripcion == ejemplo["descripcion"],
          "título y descripción")
    titulos.add(titulo)
    check(len(arbol.findall(".//annotations/text")) == len(ejemplo["notas"]) > 0, "notas")
    miniatura = scheme_svg_thumbnail(ruta)
    check(miniatura.count("<path") > len(ejemplo["nodos"]), "Orange le genera la miniatura")
    personales = lienzo.rutas_personales(ruta)
    check(not personales, f"sin rutas personales {personales or ''}")

    esquema, errores, segundos = lienzo.abre(ruta)
    check(not errores, f"se carga entero {errores or ''}")
    check((len(esquema.nodes), len(esquema.links))
          == (len(ejemplo["nodos"]), len(ejemplo["enlaces"])), "están los nodos y los enlaces")
    check(all(e.enabled for e in esquema.links), "enlaces activos")
    problemas = lienzo.revisa(esquema, ejemplo.get("avisos", ()), ejemplo.get("vacios", ()))
    check(not problemas, f"salidas con datos y sin errores {problemas or ''}")
    faltan = {n.title: lienzo.ajustes_que_faltan(esquema).get(n.title)
              for n in esquema.nodes if lienzo.es_propio(n)}
    check(not any(faltan.values()), f"fija todos los ajustes del add-on {faltan if any(faltan.values()) else ''}")
    enviados = [id(v) for e in esquema.links
                for v in esquema.signal_manager.link_contents(e).values()]
    lienzo.espera(esquema, calma=1)
    check(enviados == [id(v) for e in esquema.links
                       for v in esquema.signal_manager.link_contents(e).values()],
          "al dar por abierto el flujo ya había acabado todo el cálculo")
    check(segundos < MAXIMO, f"se abre en {segundos:.1f} s")
    usados |= {n.description.qualified_name for n in esquema.nodes if lienzo.es_propio(n)}
    abiertos[ejemplo["fichero"]] = esquema
propios = {w.qualified_name for w in lienzo.REGISTRO.widgets()
           if w.qualified_name.startswith(f"orangecontrib.{lienzo.PAQUETE}.")}
check(usados == propios, f"entre todos usan todos los widgets {propios - usados or ''}")
check(len(titulos) == len(EJEMPLOS), "títulos distintos")


# ---------------------------------------------------------- lo de este add-on
def comprueba_contenido():
    print("Lo que dicen las notas")
    iris, normalizar, metodos, comparar = (abiertos[e["fichero"]] for e in EJEMPLOS)
    check(atributos(iris, "Filtro Univariante") == ["petal length", "petal width"],
          "1: quedan el largo y el ancho del pétalo")
    grafico = nodo(iris, "Scatter Plot")
    check({grafico.attr_x.name, grafico.attr_y.name} == {"petal length", "petal width"},
          "1: y son los ejes del gráfico")

    cruda = atributos(normalizar, "Embebida (sin normalizar)")
    normal = atributos(normalizar, "Embebida (normalizada)")
    check(len(cruda) == 3 and "LSTAT" not in cruda, "2: sin normalizar, 3 columnas sin LSTAT")
    check(len(normal) == 7 and "LSTAT" in normal, "2: normalizada, 7 con LSTAT")
    from Orange.regression import LinearRegressionLearner
    (tabla,) = [v for e in normalizar.links if e.source_node.title == "Normalizar"
                for v in normalizar.signal_manager.link_contents(e).values()]
    coeficientes = abs(LinearRegressionLearner(preprocessors=[])(tabla).coefficients)
    check(tabla.domain.attributes[coeficientes.argmax()].name == "LSTAT",
          "2: LSTAT es la más importante")

    grupos = [set(atributos(metodos, t)) for t in
              ("Filtro Univariante", "Selección Wrapper", "Selección Embebida")]
    comunes = set.intersection(*grupos)
    check([len(g) for g in grupos] == [5, 5, 5] and len(comunes) == 3,
          f"3: 5 atributos cada uno y 3 en común {sorted(comunes)}")
    check(set(atributos(metodos, "Venn Diagram")) == comunes, "3: que son los de la tabla")
    circulos = nodo(metodos, "Venn Diagram").vennwidget.items()
    x, y = zip(*((p.x(), p.y()) for p in (
        c.mapToParent(c.boundingRect().center()) for c in circulos)))
    orden = [{a.name for a in d.table.domain.attributes}
             for d in nodo(metodos, "Venn Diagram").data.values()]
    check(orden == grupos and x[0] < x[2] < x[1] and y[2] > max(y[:2]),
          "3: filtro a la izquierda, wrapper a la derecha y embebida abajo")

    from AnyQt.QtCore import Qt
    modelo = nodo(comparar, "Predictions").score_table.model
    cabecera = [modelo.headerData(j, Qt.Orientation.Horizontal)
                for j in range(modelo.columnCount())]
    r2 = {modelo.data(modelo.index(i, 0)): float(modelo.data(modelo.index(i, cabecera.index("R2"))))
          for i in range(modelo.rowCount())}
    check(set(r2) == {"Las 13", "Filtro", "Wrapper", "Embebida"}, f"4: cuatro modelos {r2}")
    check(max(r2, key=r2.get) == "Las 13" and 0 < r2["Las 13"] - r2["Wrapper"] < 0.01
          and r2["Wrapper"] == max(v for k, v in r2.items() if k != "Las 13"),
          "4: el wrapper casi iguala a las 13 columnas")
    datos = {e.source_channel.name: set(next(iter(comparar.signal_manager.link_contents(e).values())).ids)
             for e in comparar.links if e.source_node.title == "Apartar el 30 %"}
    check(not datos["Data Sample"] & datos["Remaining Data"],
          "4: las filas de la nota no intervienen en la selección")
    check(all(e.source_channel.name == "Data Sample" for e in comparar.links
              if e.source_node.title == "Apartar el 30 %"
              and e.sink_node.title != "Predictions"),
          "4: selectores y modelos solo reciben la muestra")


comprueba_contenido()
print("OK" if not fallos else f"FAIL: {fallos}", flush=True)
lienzo.termina(1 if fallos else 0)
