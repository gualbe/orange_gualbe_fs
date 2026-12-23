# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Versión web del manual: lleva a web/ el mismo contenido que manual.py pone en Word.

Uso: manual_web.py [carpeta de la web [carpeta con el Word y el PDF]]
Por defecto, docs/ y manual/ del repo. Lo llama generar.sh, después de manual.py; para tocar
solo la web basta con esto, porque aprovecha las capturas que ya estén en $MANUAL_TRABAJO.
Los textos salen de manual.py, de la ayuda (doc/widgets/*.rst) y de los workflows de ejemplo;
aquí solo está lo propio de la web: la portada y los resúmenes de las tarjetas."""
import os
import sys

import manual
from estilo import IMG
from manual import EJEMPLOS, REPO, VERSION
from web import Sitio
from web.rst import ayuda

ASSETS = os.path.join(REPO, "assets")
ICONOS = os.path.join(REPO, "orangecontrib/orange_gualbe_fs/widgets/icons")
TONOS = dict(comprueba="verde", ojo="rojo", idea="acento", truco="azul", reto="violeta")
WEB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "docs")
MANUAL = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, "manual")
CM = 48     # px de pantalla por cada cm del Word

CONFIG = dict(
    nombre="orange_gualbe_fs", titulo="Selección de Atributos", version=VERSION,
    autor="Gualberto Asencio Cortés", anio=2026,
    licencia="Software libre con licencia [GPL-3.0 o posterior](https://github.com/gualbe/orange_gualbe_fs/blob/main/LICENSE). "
             "Orange Data Mining y sus iconos son del Laboratorio de Bioinformática de la Universidad de Liubliana.",
    acento="#ffa85c", acento_texto="#9a5313", icono=os.path.join(ICONOS, "category.svg"),
    portada=dict(
        titulo="Selección de Atributos en Orange",
        lema="Quédate con las columnas que de verdad ayudan a predecir. Manual práctico del add-on **orange_gualbe_fs**: "
             "tres widgets explicados opción a opción, siete ejercicios paso a paso y cuatro ejemplos listos para abrir.",
        imagen=(os.path.join(IMG, "ventana.png"), "La ventana de Orange con la categoría Selección de Atributos abierta "
                "y un flujo que carga iris, elige dos medidas y las muestra en una tabla y un gráfico"),
        datos=[f"Versión {VERSION}", "Diciembre de 2026", "Gualberto Asencio Cortés"],
        empezar="capítulo 1"),
    descargas=[("Descargar PDF", os.path.join(MANUAL, "Manual_orange_gualbe_fs.pdf")),
               ("Descargar Word", os.path.join(MANUAL, "Manual_orange_gualbe_fs.docx"))],
    enlaces=[("Código en GitHub", "https://github.com/gualbe/orange_gualbe_fs"),
             ("Paquete en PyPI", "https://pypi.org/project/orange-gualbe-fs/")],
    url_publica="https://gualbe.github.io/orange_gualbe_fs/")

CAPITULOS = {
    "1": "Qué es seleccionar atributos, qué aprenderás y cómo usar el manual.",
    "2": "Instala el add-on, sitúate en la ventana de Orange y conoce las partes de un widget.",
    "3": "Las tres familias de selección, cuál te conviene y cómo comprobar que tus datos están listos.",
    "4": "Todas las opciones de cada widget y su ayuda completa.",
    "5": "Siete ejercicios guiados, de menos a más, con datos que ya trae Orange.",
    "6": "Qué significa cada mensaje y qué hacer.",
    "7": "Las respuestas a los siete retos.",
    "8": "Una receta rápida, el glosario y cómo citar el add-on."}

# Widget: (resumen, icono y ayuda, captura de su ventana, ejercicios que lo usan)
WIDGETS = {
    "Filtro Univariante": ("Puntúa cada columna por separado, sin entrenar ningún modelo. El más rápido.",
                           "univariateselection", "univariante", "ejercicio 1, ejercicio 2, ejercicio 3 y ejercicio 7"),
    "Selección Wrapper": ("Entrena un modelo muchas veces y busca el mejor grupo de columnas para él.",
                          "wrapperselection", "wrapper", "ejercicio 4 y ejercicio 7"),
    "Selección Embebida": ("Entrena un modelo una sola vez y se queda con lo que considera importante.",
                           "embeddedselection", "embebida", "ejercicio 5, ejercicio 6 y ejercicio 7")}


class ManualWeb:
    """Lo mismo que estilo.Manual, pero escribe en un Sitio. Las medidas del Word que en la
    web no tienen sentido (cuerpos, saltos de página, anchos de columna) se ignoran."""

    def __init__(self, salida):
        self.s = Sitio(salida, CONFIG)
        self._al_cerrar = None

    # ------------------------------------------------------- páginas
    def h(self, nivel, texto, salto=False):
        propia = nivel == 2 and (texto in WIDGETS or texto.startswith(("Ejercicio ", "Cuatro ejemplos")))
        if nivel == 1 or propia:
            self.cierra()
        if nivel == 1:
            self.s.capitulo(texto, CAPITULOS.get(texto.split(".")[0]))
        elif texto in WIDGETS:
            resumen, fichero, captura, ejercicios = WIDGETS[texto]
            self.s.pagina(texto, resumen, os.path.join(ICONOS, f"ow{fichero}.svg"))
            self._al_cerrar = lambda: self._widget(texto, fichero, captura, ejercicios)
        elif texto.startswith("Cuatro ejemplos"):
            self.s.pagina(texto, "Flujos completos para abrir en Orange, con su captura y para descargar.")
            self._al_cerrar = self._ejemplos
        elif propia:
            self.s.pagina(texto)
        else:
            # en una página propia, que ya se lleva el nivel 2, los de nivel 3 suben uno
            self.s.h(nivel - bool(self.s.pag.padre), texto)

    def cierra(self):
        """Añade a la página que se acaba lo que solo tiene la web."""
        f, self._al_cerrar = self._al_cerrar, None
        if f:
            f()

    def _widget(self, nombre, fichero, captura, ejercicios):
        s = self.s
        s.h(2, "Su ventana")
        s.figura(os.path.join(ASSETS, f"captura_{captura}.png"), f"El widget {nombre} con una selección ya hecha.", numerada=False)
        s.p(f"Para practicar con él: {ejercicios}.")
        s.h(2, "Referencia completa")
        s.p("Es la ayuda que abre **F1** dentro de Orange.")
        ayuda(s, os.path.join(REPO, "doc/widgets", fichero + ".rst"), omite=["3. Resultado" if fichero == "univariateselection" else "4. Resultado"])

    def _ejemplos(self):
        s = self.s
        s.h(2, "Los cuatro, uno a uno")
        s.p("También puedes descargarlos y abrirlos en Orange con **File → Open**. Hace falta tener instalado el add-on.")
        for ruta, titulo, descripcion in EJEMPLOS:
            nombre = os.path.basename(ruta)[:-4]
            s.h(3, titulo, referencia=False)
            s.p(descripcion)
            if nombre == self._en_el_manual:
                s.p("Es el de la captura de arriba.")
            else:
                s.figura(os.path.join(IMG, nombre + ".png"), f"Lienzo del ejemplo {titulo}", numerada=False)
            s.descarga(ruta, "Descargar el workflow")

    # --------------------------------------------------------- texto
    def p(self, texto, donde=None, tam=None, **_):
        if texto[0] == texto[-1] == "`" and texto.count("`") == 2:
            self.s.codigo(texto[1:-1])
        else:
            self.s.p(texto, nota=bool(tam))

    def puntos(self, items, donde=None, **_):
        self.s.puntos(items)

    def pasos(self, items, donde=None, sigue=None):
        lista = sigue or [1]            # como en el Word: la misma lista sigue contando
        lista[0] = self.s.pasos(items, lista[0])
        return lista

    def caja(self, tipo, *parrafos, rotulo=None):
        if rotulo and rotulo.startswith("RETO "):
            parrafos += ("[Ver la solución](capítulo_7)",)
        self.s.caja(TONOS[tipo], rotulo or manual.CAJAS[tipo][0], *parrafos)

    def tabla(self, cabecera, filas, anchos, **_):
        self.s.tabla(cabecera, filas)

    def ficha(self, filas, **_):
        self.s.ficha(filas)
        pagina = self.s.pag
        pagina.resumen = pagina.resumen or dict(filas)["Objetivo"] + "."

    # ------------------------------------------------------ imágenes
    def figura(self, nombre, ancho, pie, alt=None, borde=True):
        if nombre in [os.path.basename(r)[:-4] for r, *_ in EJEMPLOS]:
            self._en_el_manual = nombre
        # los esquemas, en vectorial
        ruta = os.path.join(ASSETS, nombre[2:] + ".svg") if nombre.startswith("s_") else os.path.join(IMG, nombre + ".png")
        self.s.figura(ruta, pie, alt, ancho=None if ruta.endswith(".svg") else ancho * CM, borde=borde)

    def lado(self, izquierda, nombre, ancho, pie, alt=None):
        with self.s.bloque("lado"):
            with self.s.bloque("texto"):
                r = izquierda(None)
            self.figura(nombre, ancho, pie, alt)
        return r


def main():
    m = ManualWeb(WEB)
    manual.contenido(m)
    m.cierra()
    print("web:", m.s.escribe(), len(m.s.paginas) + 1, "páginas,", m.s.nfig, "figuras del manual")


if __name__ == "__main__":
    main()
