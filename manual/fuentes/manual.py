# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Contenido del manual; lo escribe en Word y PDF en manual/ (o en la carpeta indicada).

El texto está en contenido(m), que solo usa los métodos de estilo.Manual: manual_web.py lo
recorre con otro objeto de la misma forma para escribir la versión web.

Necesita python-docx, pymupdf, Pillow y LibreOffice, y lo que dejan capturas.py y graficos.py.
Los atributos y puntuaciones salen de los resultados, no están escritos a mano."""
import glob, json, os, re, subprocess, sys
import xml.etree.ElementTree as ET
from estilo import *

R = {}
for f in glob.glob(os.path.join(TRABAJO, "res_*.json")):
    R.update(json.load(open(f)))
V = json.load(open(os.path.join(TRABAJO, "valores.json")))
VERSION = "0.3.0"
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _ejemplo(ruta):
    """(ruta, «1. Título», descripción) de un workflow de ejemplo, tal como lo enseña Orange."""
    raiz = ET.parse(ruta).getroot()
    n, titulo = re.fullmatch(r"\D+(\d+): (.+)", raiz.get("title")).groups()
    return ruta, f"{n}. " + re.sub(r"\w", lambda x: x[0].upper(), titulo, count=1), raiz.get("description")


EJEMPLOS = [_ejemplo(f) for f in sorted(glob.glob(os.path.join(REPO, "orangecontrib/orange_gualbe_fs/tutorials/*.ows")))]


def A(clave, fmt="**{}**"):
    """Atributos elegidos en ese caso, en texto."""
    x = [fmt.format(a) for a in R[clave]["attrs"]]
    return x[0] if len(x) == 1 else ", ".join(x[:-1]) + " y " + x[-1]


def res(clave):
    return R[clave]["texto"].split("\n")[0].rstrip(".")


def r2(clave):
    return f"{R[clave]['punt']['R2']:.3f}".replace(".", ",")


def rmse(clave):
    return f"{R[clave]['punt']['RMSE']:.2f}".replace(".", ",")


def coma(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


# comprobaciones de lo que el texto afirma con palabras
assert set(R["e2_fpr"]["attrs"]) >= {"CHAS"} and len(R["e2_fpr"]["attrs"]) == 13
assert set(R["r2_fpr"]["attrs"]) - set(R["r2_fwe"]["attrs"]) == {"rest SBP"}
assert set(R["r3"]["attrs"]) ^ set(R["e3_ok"]["attrs"]) == {"spo 7", "heat 10"}
assert R["r7"]["attrs"] == R["e2_k3"]["attrs"] and R["e2_k3"]["attrs"] == R["e2_r"]["attrs"] == R["e2_p25"]["attrs"]
assert R["r6_crudo"]["attrs"] == R["r6_norm"]["attrs"] == R["e5_media"]["attrs"]
assert set.intersection(*(set(R[k]["attrs"]) for k in ("e4_rfe", "e4_rfecv", "e4_sfs", "r4"))) == {"chest pain", "major vessels colored", "thal"}
assert set(R["e4_rfe"]["attrs"]) - set(R["n4_rfe"]["attrs"]) == {"chest pain"} and set(R["n4_rfe"]["attrs"]) - set(R["e4_rfe"]["attrs"]) == {"ST by exercise"} and R["n4_rfecv"]["attrs"] == R["e4_rfecv"]["attrs"]
assert set(R["e6_norm"]["attrs"]) & {"LSTAT"} and "LSTAT" not in R["e6_crudo"]["attrs"]
assert set(R["e1b"]["attrs"]) == set(R["e1"]["attrs"]) and V["rfecv_n"] == len(R["e4_rfecv"]["attrs"]) == 8


def en_word(paginas):
    """El documento de Word: portada, índice y contenido."""
    m = Manual(paginas)
    d = m.d
    cp = d.core_properties
    cp.title = "Manual de usuario de orange_gualbe_fs"
    cp.subject = "Selección de atributos en Orange Data Mining"
    cp.author = "Gualberto Asencio Cortés"
    cp.language, cp.keywords, cp.comments = "es-ES", "Orange, selección de atributos, manual, ejercicios", ""
    m.cabecera_y_pie(f"Manual de orange_gualbe_fs · versión {VERSION}")

    # ------------------------------------------------------------ portada
    q = d.add_paragraph(); q.paragraph_format.space_before = Pt(80); q.paragraph_format.space_after = Pt(10)
    m._imagen(q, "icono", 3.6, "Icono de la categoría Selección de Atributos", False)
    q = m.p("Selección de Atributos en Orange", tam=16, color=TEXTO, negrita=True, despues=2); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = m.p("`orange_gualbe_fs`", tam=12, color=GRIS, despues=30); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = m.p("Manual de usuario", tam=34, color=OSCURO, negrita=True, despues=6); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = m.p("Guía práctica con siete ejercicios paso a paso", tam=16, color=GRIS, despues=150); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = m.p(f"Versión {VERSION} del add-on · Diciembre de 2026", tam=11, color=TEXTO, despues=4); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = m.p("Gualberto Asencio Cortés", tam=11, color=TEXTO, negrita=True); q.alignment = WD_ALIGN_PARAGRAPH.CENTER

    q = m.p("Índice", tam=22, color=OSCURO, negrita=True, despues=8); q.paragraph_format.page_break_before = True
    ancla = d.add_paragraph()

    contenido(m)

    z = d.settings.element.find(qn("w:zoom"))
    if z is not None:
        z.set(qn("w:percent"), "100")
    m.indice(ancla)
    return m


def contenido(m):
    # ------------------------------------------------------------ 1
    m.h(1, "1. Antes de empezar", True)
    m.p("Muchas tablas tienen más columnas de las necesarias. Algunas no aportan nada, otras repiten lo que ya dice una vecina. **Seleccionar atributos** es quedarse con las columnas que de verdad ayudan a predecir el objetivo. El resultado es un modelo más sencillo, más rápido y más fácil de explicar, a menudo casi igual de bueno.")
    m.caja("idea", f"En el último ejercicio verás un caso real: con **5 de las 13 columnas**, un modelo de precios de vivienda pasa de un R² de {r2('e7_todos')} a {r2('e7_wrapper')}. Casi nada se pierde y sobran ocho columnas.")
    m.h(2, "Qué aprenderás")
    m.puntos(["Instalar el add-on y encontrar sus tres widgets en Orange.",
              "Elegir entre filtro, wrapper y embebida según tu problema.",
              "Preparar los datos para que la selección no falle ni engañe.",
              "Leer el resultado y comprobar si la selección ha merecido la pena."])
    m.h(2, "Cómo usar este manual")
    m.p("Si tienes prisa, instala el add-on (capítulo 2) y haz el ejercicio 1. Los ejercicios van de menos a más y se pueden hacer sueltos. Todos usan datos que ya vienen con Orange, así que no hay que descargar nada.")
    m.p("Encontrarás estos recuadros:", junto=True)
    m.caja("comprueba", "Lo que debes ver en pantalla si todo ha ido bien.")
    m.caja("ojo", "Un error frecuente o un resultado que puede engañar.")
    m.caja("truco", "Un atajo o una forma más cómoda de hacerlo.")
    m.caja("reto", "Una variante para que la resuelvas por tu cuenta. Las soluciones están en el capítulo 7.")
    m.p(f"Los resultados se han obtenido con la versión {VERSION} del add-on en Orange 3.40, y se ha comprobado que se eligen los mismos atributos en la 3.41. Con otras versiones podrían variar un poco. Las capturas son de macOS; en Windows y Linux cambia el aspecto, no el contenido.", tam=9.5, color=GRIS)

    # ------------------------------------------------------------ 2
    m.h(1, "2. Instalación y primer vistazo", True)
    m.h(2, "Instalar desde Orange")
    m.pasos(["Abre Orange y entra en el menú **Options → Add-ons…**",
             "Pulsa **Add more…**, escribe `orange_gualbe_fs` y confirma.",
             "Comprueba que la casilla del add-on está marcada en la lista y pulsa **OK**.",
             "Cierra Orange y vuelve a abrirlo."])
    m.p("Si prefieres la terminal, ejecuta esto en el mismo entorno de Python que usa Orange:", junto=True)
    m.p("`pip install orange_gualbe_fs`")
    m.caja("comprueba", "En el panel izquierdo aparece la categoría **Selección de Atributos**, con tres widgets. Si no la ves, casi siempre es porque falta reiniciar Orange.")
    m.h(2, "La ventana de Orange")
    m.figura("ventana", 15.5, "La ventana de Orange con la categoría del add-on abierta y el flujo del ejercicio 1 montado.")
    m.puntos(["**Panel izquierdo**: los widgets, por categorías. Arrastra uno al lienzo o haz clic en él para añadirlo.",
              "**Lienzo**: la zona blanca donde montas el flujo.",
              "**Enlaces**: arrastra desde el arco derecho de un widget hasta el arco izquierdo del siguiente. Por ahí viajan los datos.",
              "**Doble clic** en un widget: abre su ventana. Doble clic en un enlace: elige qué salida va a qué entrada."])
    m.caja("truco", "Selecciona cualquiera de los tres widgets y pulsa **F1**, o el icono **?** de su barra inferior, para abrir su ayuda en castellano. Este manual se abre desde el menú **Help → Add-on User Manuals → Selección de Atributos**.")
    m.h(2, "Las partes de cualquier widget del add-on")
    m.lado(lambda c: (m.p("Los tres funcionan igual: entra una tabla (*Data*) y sale la misma tabla con menos columnas (*Data*). El objetivo se conserva siempre.", c),
                      m.puntos(["**Datos de entrada**: te dice si el objetivo es categórico (clasificación) o numérico (regresión). Se detecta solo.",
                                "**Opciones** (en el centro): método y parámetros. Las que no valen para tu objetivo salen en gris.",
                                "**Resultado**: cuántos atributos quedan.",
                                "**Barra inferior**: a la izquierda, ayuda e informe. Después, **filas** que entran y salen. Los errores y avisos aparecen aquí."], c),
                      m.p("Fíjate en que la barra cuenta filas, no columnas: tras seleccionar atributos sigue marcando las mismas 150. Para ver qué columnas han quedado, conecta un **Data Table**.", c)),
           "e1_filtro", 6.2, "El widget Filtro Univariante con el conjunto *iris*.")

    m.h(2, "Orange está en inglés: pequeña chuleta")
    m.p("Los tres widgets del add-on están en castellano, pero el resto de Orange no. Estos son los nombres que usarás en los ejercicios:", junto=True)
    m.tabla(["En pantalla", "Qué es", "Dónde está"], [
        ["File", "Carga una tabla de datos", "Data"],
        ["Data Table", "Muestra la tabla fila a fila", "Data"],
        ["Data Sampler", "Reparte las filas en dos grupos", "Transform"],
        ["Impute", "Rellena los valores ausentes", "Transform"],
        ["Preprocess", "Normaliza y transforma columnas", "Transform"],
        ["Scatter Plot", "Dibuja un gráfico de dispersión", "Visualize"],
        ["Linear Regression", "Modelo de regresión lineal", "Model"],
        ["Test and Score", "Mide lo bueno que es un modelo", "Evaluate"],
        ["Apply / Apply Automatically", "Aplicar / aplicar automáticamente", "Pie de cada widget"],
        ["Target · Feature", "Variable objetivo · atributo", "Widget File"]], [5.2, 7.4, 4.4])

    # ------------------------------------------------------------ 3
    m.h(1, "3. Qué método elegir", True)
    m.p("Los tres widgets responden a la misma pregunta (¿qué columnas me quedo?) de tres formas distintas.")
    m.figura("s_familias", 16, "Las tres familias de selección de atributos.", borde=False)
    m.tabla(["Si tu situación es…", "Empieza por", "Por qué"], [
        ["Tienes muchas columnas y quieres una primera criba", "Filtro Univariante", "Es inmediato, aunque haya cientos de columnas"],
        ["Quieres descartar por significación estadística", "Filtro Univariante", "Es el único que trabaja con p-valores"],
        ["Quieres un buen equilibrio entre rapidez y calidad", "Selección Embebida", "Entrena un modelo una sola vez"],
        ["Sospechas relaciones que no son líneas rectas", "Selección Embebida", "Con Bosque Aleatorio las tiene en cuenta"],
        ["Ya sabes qué modelo vas a usar y puedes esperar", "Selección Wrapper", "Busca el mejor grupo para ese modelo"],
        ["No sabes cuántos atributos pedir", "Selección Wrapper", "RFECV decide el número por ti"]], [6.6, 4.2, 6.2])
    m.caja("truco", "Con muchas columnas, combínalos: primero un filtro que deje unas decenas y después un wrapper, que así tarda mucho menos.")
    m.h(2, "Lista de comprobación de los datos", True)
    m.p("Repásala antes de conectar cualquiera de los tres widgets. Evita casi todos los errores.", junto=True)
    m.tabla(["¿Se cumple?", "Si no se cumple"], [
        ["Hay una variable objetivo", "En **File**, busca la columna que quieres predecir y pon *target* en su casilla *Role*"],
        ["El objetivo tiene al menos dos valores distintos", "No hay nada que aprender: revisa los datos o el filtro previo"],
        ["No faltan valores", "Añade **Impute** y elige un método (ejercicio 3)"],
        ["Si usas chi2, no hay valores negativos", "Normaliza a [0, 1] con **Preprocess** (ejercicio 3)"],
        ["Si usas un modelo lineal, las columnas tienen escalas parecidas", "Normaliza con **Preprocess** (ejercicio 6)"]], [7.5, 9.5])
    m.caja("ojo", "Los atributos categóricos se usan por su **número de orden**. En *heart_disease*, los cuatro tipos de *chest pain* valen 0, 1, 2 y 3, como si fueran una escala. Es cómodo, pero si el orden no significa nada, conviértelos antes con el widget **Continuize** y la opción *One-hot encoding*, que crea una columna por valor.")

    # ------------------------------------------------------------ 4
    m.h(1, "4. Los tres widgets, uno a uno", True)
    m.p("Consulta este capítulo cuando tengas dudas sobre una opción. Si prefieres aprender haciendo, salta al ejercicio 1.")
    m.h(2, "Filtro Univariante")
    m.p("Da una nota a cada columna por separado, sin entrenar ningún modelo, y se queda con las mejores. Los cambios se aplican solos.")
    m.figura("s_univariante", 16, "Cómo puntúa y cómo corta el Filtro Univariante.", borde=False)
    m.tabla(["Método de selección", "Qué conserva"], [
        ["K mejores (SelectKBest)", "Las *k* columnas con más nota"],
        ["Mejor percentil (SelectPercentile)", "El porcentaje de columnas que indiques"],
        ["Tasa de falsos positivos (SelectFpr)", "Las que tienen un p-valor menor que *alpha*. El menos estricto de los tres"],
        ["Tasa de descubrimientos falsos (SelectFdr)", "Igual, pero corrige por haber probado muchas columnas"],
        ["Error familiar (SelectFwe)", "Igual, con la corrección más estricta"]], [7, 10])
    m.tabla(["Función de puntuación", "Objetivo", "Ten en cuenta"], [
        ["Chi-cuadrado (chi2)", "Categórico", "No admite valores negativos"],
        ["ANOVA F (f_classif)", "Categórico", "La opción general para clasificación"],
        ["Regresión F (f_regression)", "Numérico", "Vale con los cinco métodos"],
        ["Correlación de Pearson (r_regression)", "Numérico", "Usa el valor absoluto. No da p-valores: solo vale con K mejores y percentil"]], [6.4, 2.8, 7.8])

    m.h(2, "Selección Wrapper", True)
    m.p("Entrena un modelo muchas veces, con distintos grupos de columnas, y se queda con el que mejor funciona. Tiene en cuenta cómo se complementan las columnas, a cambio de tardar más.")
    m.figura("s_wrapper", 16, "Los tres métodos de Selección Wrapper.", borde=False)
    m.tabla(["Parámetro", "Lo usan", "Qué controla"], [
        ["Modelo base", "Todos", "Regresión Logística o Lineal (rápida) o Bosque Aleatorio (más lento)"],
        ["Número de atributos a seleccionar", "RFE, SFS", "Cuántas columnas quedarán"],
        ["Paso", "RFE, RFECV", "Cuántas columnas se quitan en cada vuelta"],
        ["Mínimo de atributos a conservar", "RFECV", "RFECV nunca bajará de ese número"],
        ["Pliegues de validación cruzada (cv)", "RFECV, SFS", "En cuántas partes se dividen los datos para evaluar. Más pliegues, más tiempo"],
        ["Dirección", "SFS", "Hacia adelante añade columnas; hacia atrás las quita"],
        ["Métrica (scoring)", "RFECV, SFS", "Con qué nota se comparan los grupos"]], [5.4, 2.8, 8.8])
    m.caja("ojo", "Este widget **no aplica los cambios solo**: después de tocar un parámetro hay que pulsar **Apply**. Los datos nuevos sí se procesan al llegar.")

    m.h(2, "Selección Embebida", True)
    m.p("Entrena el modelo una sola vez y le pregunta qué importancia ha dado a cada columna. Se quedan las que llegan a un umbral. Los cambios se aplican solos.")
    m.figura("s_embebida", 16, "Cómo decide Selección Embebida y modelos disponibles.", borde=False)
    m.tabla(["Umbral", "Qué conserva", "Cuándo usarlo"], [
        ["Media (mean)", "Lo que llega a la importancia media", "Quieres pocas columnas, las que destacan"],
        ["Mediana (median)", "Más o menos la mitad de las columnas", "Dos o tres columnas acaparan casi toda la importancia"],
        ["Valor personalizado", "Lo que llega al número que escribas", "Ya conoces la escala de importancias del modelo"]], [4, 6.2, 6.8])
    m.p("**Número máximo de atributos** pone un tope adicional: si el umbral deja pasar más, se quedan solo las más importantes. Se activa con su casilla.")
    m.caja("truco", "Los widgets recuerdan tu modelo por separado para clasificación y para regresión. Puedes cambiar de tabla sin perder la configuración.")

    # ------------------------------------------------------------ 5
    m.h(1, "5. Ejercicios paso a paso", True)
    m.p("Cada ejercicio empieza con una ficha, sigue con los pasos y termina con un reto. Esta es la ruta:", junto=True)
    m.tabla(["Ejercicio", "Widget", "Lo que aprenderás"], [
        ["1. Tu primera selección", "Filtro", "Montar un flujo y ver el resultado"],
        ["2. Qué influye en el precio", "Filtro", "Regresión, percentil y p-valores"],
        ["3. Arreglar datos que dan error", "Filtro", "Valores ausentes y negativos"],
        ["4. Dejar que un modelo elija", "Wrapper", "RFE, RFECV y SFS"],
        ["5. Preguntar al bosque", "Embebida", "Importancias, umbrales y límite"],
        ["6. La trampa de las escalas", "Embebida", "Por qué hay que normalizar"],
        ["7. ¿Ha merecido la pena?", "Los tres", "Comparar métodos con datos apartados"]], [6.2, 3, 7.8])
    m.h(2, "Cómo cargar los datos de ejemplo")
    m.lado(lambda c: (m.p("Todos los ejercicios empiezan igual:", c),
        m.pasos(["Añade el widget **File** y ábrelo con doble clic.",
                 "Pulsa **Browse documentation datasets**, abajo.",
                 "Elige el fichero que indique el ejercicio, por ejemplo `iris.tab`.",
                 "Mira la lista de columnas: la que tiene *target* en **Role** es la variable objetivo."], c),
        m.p("Los cuatro conjuntos que usarás:", c),
        m.puntos(["**iris**: 150 flores de tres especies.", "**housing**: 506 zonas de Boston y el precio de sus viviendas.",
                  "**brown-selected**: 186 genes de levadura y 79 medidas.", "**heart_disease**: 303 pacientes de cardiología."], c)),
        "e1_file", 7.6, "El widget File con *iris* cargado.")
    m.caja("ojo", "Al abrirse, un widget puede mostrar los últimos ajustes que usaste, no los de fábrica. Comprueba siempre las opciones que indica cada paso.")

    m.h(2, "Cuatro ejemplos ya montados", True)
    m.p("El add-on trae cuatro flujos listos para abrir. Úsalos para ver un resultado en un minuto, o como punto de partida para tus datos.")
    m.pasos(["En Orange, abre el menú **Help → Example Workflows**.",
             "Elige uno de los que empiezan por **Selección de Atributos** y pulsa **Open**.",
             "Lee las notas del lienzo: dicen qué widget abrir y en qué fijarte. Los datos se cargan solos."])
    m.tabla(["Ejemplo", "Qué enseña", "Para seguir"], [
        [t, d, s] for (_, t, d), s in zip(EJEMPLOS, ("Ejercicio 1", "Ejercicio 6", "Ejercicios 4 y 5", "Ejercicio 7"), strict=True)], [5.4, 8.6, 3])
    m.figura("3-tres-metodos", 16.5, "El tercer ejemplo, tal como se abre: los tres métodos eligen por separado y un diagrama de Venn muestra en qué coinciden.")
    m.caja("truco", "Para probar uno con tus datos, abre **File** y elige tu tabla. Después revisa las opciones de los widgets de selección: el número de atributos y el modelo están pensados para los datos del ejemplo.")

    def ejercicio(n, titulo, objetivo, datos, widgets):
        m.h(2, f"Ejercicio {n}. {titulo}", True)
        m.ficha([["Objetivo", objetivo], ["Datos", datos], ["Widgets", widgets]])

    # --- 1
    ejercicio(1, "Tu primera selección", "Quedarte con las 2 medidas que mejor distinguen tres especies de flores",
              "`iris.tab` · 150 filas · 4 atributos · objetivo categórico (especie)", "File → Filtro Univariante → Data Table y Scatter Plot")
    m.figura("e1_flujo", 10.5, "El flujo del ejercicio 1.")
    n = m.lado(lambda c: m.pasos([
        "Carga `iris.tab` con **File**.",
        "Añade **Filtro Univariante** y conéctalo a **File**.",
        "Ábrelo. En *Datos de entrada* debe poner «clasificación (3 clases)».",
        "En *Método de selección* deja **K mejores** y escribe **2** en *Número de atributos (k)*.",
        "En *Función de puntuación* marca **ANOVA F**.",
        "Conecta la salida a un **Data Table** y a un **Scatter Plot**, y abre los dos."], c),
        "e1_filtro", 6, "La configuración del ejercicio 1.")
    m.caja("comprueba", f"El widget dice «{res('e1')}» y la tabla conserva {A('e1')}, además de la especie.")
    m.figura("e1_tabla", 10.5, "Data Table: de cuatro medidas quedan dos, más la variable objetivo.")
    m.figura("e1_dispersion", 12.5, "Las dos columnas elegidas separan muy bien las tres especies.")
    m.p("Mira el gráfico: *Iris-setosa* queda aislada abajo a la izquierda, y las otras dos solo se tocan en una franja estrecha. Dos columnas bastan para casi todo. Las medidas del sépalo aportaban menos y se han quedado fuera.")
    m.caja("reto", "Cambia *k* a **3**. ¿Qué medida del sépalo entra, la longitud o la anchura?", rotulo="RETO 1")

    # --- 2
    ejercicio(2, "Qué influye en el precio", "Encontrar las columnas más ligadas al precio de la vivienda y entender los p-valores",
              "`housing.tab` · 506 filas · 13 atributos · objetivo numérico (MEDV, precio)", "File → Filtro Univariante → Data Table")
    n = m.lado(lambda c: m.pasos([
        "Carga `housing.tab` y conéctalo a **Filtro Univariante** y este a **Data Table**.",
        "Abre el filtro. Ahora pone «regresión», y *chi2* y *ANOVA F* están en gris: solo valen para clasificación.",
        "Elige **K mejores**, *k* = **3**, y **Regresión F**."], c), "e2_k3", 5.6, "Con un objetivo numérico cambian las funciones disponibles.")
    m.caja("comprueba", f"Quedan {A('e2_k3')}: el número medio de habitaciones, los alumnos por profesor y el porcentaje de población con menos recursos.")
    m.p("¿Por qué esas tres? Esta es la nota que recibe cada columna:", junto=True)
    m.figura("g_f", 11.5, "Puntuación de Regresión F de cada atributo de *housing*. En azul, los tres mejores.", borde=False)
    m.h(3, "Ahora, con porcentaje y con p-valores")
    m.pasos(["Cambia el método a **Mejor percentil** y escribe **25**. El 25 % de 13 columnas son 3: salen las mismas.",
             "Cambia a **Tasa de falsos positivos (SelectFpr)** con *Alpha* = **0,05**."], sigue=n)
    m.caja("ojo", f"Ahora pasan **las 13**. Con 506 filas, hasta la relación más débil es estadísticamente significativa: el p-valor más alto, el de *CHAS*, es {coma(V['p_max'], 5)}. Que algo sea **significativo no quiere decir que sea útil**. Con muchas filas, usa *K mejores* o percentil.")
    m.h(3, "Provoca un error a propósito")
    m.lado(lambda c: (m.pasos(["Sin cambiar el método, marca **Correlación de Pearson**. Aparece un error rojo en la barra inferior.",
                               "Deja el ratón encima del error, o haz clic en él, para leer el mensaje completo.",
                               "Vuelve a **K mejores**. El error desaparece."], c, sigue=n),
                      m.p("La correlación de Pearson no calcula p-valores, así que no puede combinarse con los tres métodos que usan *alpha*. Mientras hay un error, el widget no envía nada a los siguientes.", c)),
           "e2_error", 5.6, "El error se anuncia abajo a la derecha.")
    m.caja("reto", "Carga `heart_disease.tab`, pon un **Impute** antes del filtro (con *Average/Most frequent*) y usa **ANOVA F**. Compara *SelectFpr* y *SelectFwe* con alpha 0,05. ¿Qué atributo se cae con el método más estricto?", rotulo="RETO 2")
    m.p("*housing* es un conjunto histórico, de los años setenta, e incluye una variable (*B*) sobre composición racial. Aquí se usa solo con fines didácticos.", tam=9, color=GRIS)

    # --- 3
    ejercicio(3, "Arreglar datos que dan error", "Resolver los dos errores más habituales: valores ausentes y valores negativos",
              "`brown-selected.tab` · 186 filas · 79 atributos · objetivo categórico (3 clases)", "File → Impute → Preprocess → Filtro Univariante → Data Table")
    n = m.lado(lambda c: _tres(m, c), "e3_nan", 6, "Primer error: faltan valores.")
    m.h(3, "Primer arreglo: rellenar los huecos")
    m.lado(lambda c: (m.pasos(["Pon un **Impute** entre **File** y el filtro.",
                               "Ábrelo y marca **Average/Most frequent**: la media en las columnas numéricas y el valor más repetido en las categóricas."], c, sigue=n),
                      m.p("El error cambia. Ahora dice *Input X must be non-negative*: ya no faltan valores, pero *chi2* no admite negativos.", c)),
           "e3_impute", 8.2, "Impute con el método adecuado.")
    m.caja("ojo", "Recién añadido, **Impute** viene en *Don't impute* («no imputar»), es decir, no hace nada. Conectarlo no basta: hay que elegir un método.")
    m.h(3, "Segundo arreglo: quitar los negativos")
    m.lado(lambda c: m.pasos(["Pon un **Preprocess** entre **Impute** y el filtro.",
                              "En su lista, haz doble clic en **Normalize Features**.",
                              "Marca **Normalize to interval [0, 1]**.",
                              "Vuelve al filtro y conecta su salida a un **Data Table**."], c, sigue=n),
           "e3_preprocess", 9, "Preprocess lleva cada columna al intervalo de 0 a 1.")
    m.figura("e3_flujo3", 16.3, "El flujo completo del ejercicio 3.")
    m.caja("comprueba", f"«{res('e3_ok')}». Son {A('e3_ok', '{}')}. De 79 columnas a 10.")
    m.caja("reto", "Con el mismo flujo, cambia **Chi-cuadrado** por **ANOVA F**. ¿Cuántas de las diez columnas coinciden?", rotulo="RETO 3")

    # --- 4
    ejercicio(4, "Dejar que un modelo elija", "Comparar tres formas de buscar el mejor grupo de columnas para un diagnóstico",
              "`heart_disease.tab` · 303 filas · 13 atributos · objetivo categórico (2 clases)", "File → Impute → Selección Wrapper → Data Table")
    m.figura("e4_flujo", 14, "El flujo del ejercicio 4.")
    n = m.lado(lambda c: _cuatro(m, c), "e4_rfe", 6, "RFE con Regresión Logística y 5 atributos.")
    m.caja("comprueba", f"RFE conserva {A('e4_rfe')}. Ha entrenado el modelo, ha quitado la columna menos importante y ha repetido hasta dejar cinco.")
    m.h(3, "¿Y si no sé cuántas quiero?")
    m.pasos(["Cambia el método a **RFECV**, deja *Mínimo de atributos* = **1** y *cv* = **5**, y pulsa **Apply**."], sigue=n)
    m.figura("g_rfecv", 12, "Aciertos de la regresión logística según el número de columnas, en validación cruzada.", borde=False)
    m.caja("comprueba", f"RFECV se queda con **8**: {A('e4_rfecv', '{}')}. A partir de ocho la curva deja de subir, así que añadir más no compensa.")
    m.h(3, "La búsqueda paso a paso")
    m.lado(lambda c: (m.pasos(["Cambia a **Selección Secuencial (SFS)** con **5** atributos y dirección **Hacia adelante**, y pulsa **Apply**."], c, sigue=n),
                      m.p(f"Ahora salen {A('e4_sfs')}.", c),
                      m.p("No coincide con RFE, y no es un error. RFE mira la importancia que el modelo da a cada columna; SFS mira cuánto mejora el acierto al añadirla.", c),
                      m.p("Lo interesante es lo que se repite: **chest pain**, **major vessels colored** y **thal** aparecen con los tres métodos. Son las apuestas más seguras.", c)),
           "e4_sfs", 5.6, "SFS hacia adelante con 5 atributos.")
    m.caja("ojo", "El tiempo crece deprisa. Con estos datos, la regresión logística responde en unos segundos. SFS con **Bosque Aleatorio** puede tardar un minuto o más, y Orange no responde mientras calcula.")
    m.caja("reto", "Repite SFS con dirección **Hacia atrás**. ¿Salen las mismas cinco columnas?", rotulo="RETO 4")

    # --- 5
    ejercicio(5, "Preguntar al bosque", "Usar las importancias de un Bosque Aleatorio y dominar el umbral",
              "`housing.tab` · 506 filas · 13 atributos · objetivo numérico (precio)", "File → Selección Embebida → Data Table")
    n = m.lado(lambda c: m.pasos(["Carga `housing.tab` y conéctalo a **Selección Embebida** y esta a **Data Table**.",
                                  "En *Modelo base* elige **Bosque Aleatorio**.",
                                  "En *Umbral de selección* deja **Media (mean)**."], c), "e5_media", 5.6, "Bosque Aleatorio con el umbral en la media.")
    m.caja("comprueba", f"«{res('e5_media')}». Son {A('e5_media')}.")
    m.p("Solo dos, y el gráfico explica por qué: entre las dos acaparan el 81 % de la importancia y suben mucho la media.", junto=True)
    m.figura("g_rf", 11.5, "Importancia de cada atributo según el Bosque Aleatorio. En verde, lo que supera la media.", borde=False)
    assert round(100 * (V["rf"]["RM"] + V["rf"]["LSTAT"])) == 81
    m.h(3, "Abrir la mano, con un tope")
    m.lado(lambda c: (m.pasos(["Cambia el umbral a **Mediana (median)**. Pasan 7 de 13: la columna central y las seis que tiene por encima.",
                               "Marca **Número máximo de atributos** y escribe **5**."], c, sigue=n),
                      m.p(f"Ahora quedan {A('e5_limite')}: las cinco más importantes de las siete.", c),
                      m.pasos(["Desmarca el límite y prueba con **Valor personalizado** = **0,9**. No queda ninguna columna y aparece un aviso amarillo."], c, sigue=n)),
           "e5_limite", 5.6, "Mediana con un máximo de 5 atributos.")
    m.caja("ojo", "En el bosque, las importancias suman 1, así que con 13 columnas la media es 1/13 ≈ 0,077. Un umbral de 0,9 es inalcanzable. Uno de 0,05 dejaría " + A("e5_005") + ". En los modelos lineales la escala es otra: la de sus coeficientes.")
    m.caja("reto", "Vuelve a la **media** y cambia el modelo a **Gradient Boosting**. ¿Qué columna nueva entra?", rotulo="RETO 5")

    # --- 6
    ejercicio(6, "La trampa de las escalas", "Ver cómo las unidades de medida pueden falsear una selección con modelos lineales",
              "`housing.tab` · 506 filas · 13 atributos · objetivo numérico (precio)", "File → Selección Embebida, con y sin Preprocess")
    m.figura("e6_flujo", 14.5, "Dos ramas con la misma selección. Solo cambia la normalización.")
    m.pasos(["Carga `housing.tab` y conéctalo a una **Selección Embebida** y esta a un **Data Table**.",
             "Elige **Regresión Lineal** y umbral **Media**.",
             "Monta la segunda rama: de **File** a **Preprocess**, de ahí a otra **Selección Embebida** con la misma configuración, y a otro **Data Table**.",
             "En **Preprocess** añade **Normalize Features** y deja **Standardize to μ=0, σ²=1**.",
             "Compara las dos tablas."])
    m.caja("truco", "Para distinguir los widgets repetidos, selecciona uno y pulsa **F2**: podrás cambiarle el nombre, como en la figura.")
    m.tabla(["Rama", "Quedan", "Atributos"], [["Sin normalizar", "3 de 13", A("e6_crudo", "{}")], ["Normalizada", "7 de 13", A("e6_norm", "{}")]], [4, 2.6, 10.4])
    m.figura("g_escalas", 15.5, "Tamaño del coeficiente de cada atributo. En verde, lo que supera la media (línea discontinua).", borde=False)
    m.caja("idea", f"*LSTAT* era la mejor columna del ejercicio 2 y aquí ha desaparecido. *NOX* se mide en décimas (de 0,4 a 0,9) y necesita un coeficiente enorme para notarse: {coma(V['crudo']['NOX'])}. *LSTAT* va de 2 a 38 y le basta con {coma(V['crudo']['LSTAT'])}. El widget compara coeficientes, así que sin normalizar **premia a las columnas de números pequeños**. Al igualar las escalas, *LSTAT* pasa a ser la primera.")
    m.caja("ojo", "Normaliza siempre que uses un modelo lineal (Regresión Logística o Lineal, SVM, Ridge, Lasso, ElasticNet o SGD) en **Selección Embebida**, o con RFE y RFECV en **Selección Wrapper**. En el ejercicio 4 no lo hicimos, para ir paso a paso. Si añades allí **Preprocess**, RFE cambia *chest pain* por *ST by exercise*, y RFECV elige las mismas ocho.")
    m.caja("reto", "Cambia el modelo a **Bosque Aleatorio** en las dos ramas. ¿Sigue habiendo diferencias?", rotulo="RETO 6")

    # --- 7
    ejercicio(7, "¿Ha merecido la pena?", "Comparar los tres widgets midiendo el error con datos que no han visto",
              "`housing.tab` · 506 filas · 13 atributos · objetivo numérico (precio)", "Data Sampler, los tres widgets de selección, Linear Regression y Test and Score")
    m.p("Para saber si una selección es buena hay que probarla con filas que **no hayan intervenido en ella**. Apartarás el 30 % antes de empezar y no lo tocarás hasta el final.")
    m.h(3, "Primero, la referencia: con las 13 columnas")
    m.figura("e7_flujo1", 14, "Flujo de referencia, sin selección.")
    n = m.lado(lambda c: m.pasos([
        "Carga `housing.tab` y conéctalo a **Data Sampler**.",
        "Deja **Fixed proportion of data** en **70 %** y marcada la casilla **Replicable (deterministic) sampling**. Pulsa **Sample Data**. Abajo debe poner 355 | 151.",
        "Añade **Linear Regression** y **Test and Score**, y conéctalos.",
        "Conecta **Data Sampler** con **Test and Score**. Haz doble clic en el enlace y une *Data Sample* con *Data* y *Remaining Data* con *Test Data*.",
        "En **Test and Score** marca **Test on test data** y apunta el valor de **R2**."], c),
        "e7_sampler", 4.6, "70 % para elegir y entrenar; 30 % para probar.")
    m.caja("comprueba", f"R2 = **{r2('e7_todos')}** con las 13 columnas. Es la marca que hay que igualar con menos. (R², el coeficiente de determinación, es mejor cuanto más se acerca a 1.)")
    m.h(3, "Ahora, con cada método")
    m.figura("e7_flujo2", 13.5, "El widget de selección, entre Data Sampler y Test and Score.")
    m.pasos(["Conecta **Data Sampler** a **Filtro Univariante** y este a **Test and Score**. El enlace nuevo sustituye al de *Data*. Si no fuera así, borra a mano el de *Data Sample* con *Data*. El de *Test Data* no se toca.",
             "En el filtro elige **K mejores**, *k* = **5**, **Regresión F**. Apunta R2.",
             "Repite con **Selección Wrapper**: **SFS**, Regresión Lineal, **5** atributos, hacia adelante, y **Apply**. Apunta R2.",
             "Repite con **Selección Embebida**: **Bosque Aleatorio**, **Mediana** y máximo de **5**. Apunta R2."], sigue=n)
    m.figura("e7_test", 13, "Test and Score con las columnas elegidas por Selección Wrapper.")
    m.tabla(["Selección", "Atributos elegidos", "R²", "Error (RMSE)"], [
        [t, a, r2(k), rmse(k)] for t, a, k in (
            ("Ninguna", "Los 13", "e7_todos"), ("Wrapper (SFS)", A("e7_wrapper", "{}"), "e7_wrapper"),
            ("Filtro (K mejores)", A("e7_filtro", "{}"), "e7_filtro"), ("Embebida (bosque)", A("e7_embebida", "{}"), "e7_embebida"))], [4, 7.6, 2.2, 3.2])
    m.figura("g_r2", 11.5, "R² con datos apartados. Entre paréntesis, el número de columnas.", borde=False)
    m.p("**Qué concluir.** Con 5 columnas el wrapper casi iguala a las 13. Tiene sentido: buscó el mejor grupo *para una regresión lineal*, que es justo el modelo que evaluamos. El bosque eligió columnas útiles *para un bosque*, y a la regresión lineal le sirven algo menos. Elige con un modelo parecido al que vayas a usar.")
    m.caja("ojo", "**No selecciones con todos los datos y evalúes después con validación cruzada.** La selección ya habría visto las filas de prueba y la nota saldría inflada. Primero se aparta, luego se selecciona.",
           "**Si faltan valores**, pon **Impute** antes de **Data Sampler**, no después. Detrás, Impute también transforma el objetivo y Test and Score se niega a evaluar (*Test and train datasets have different target variables*).",
           "**Un solo reparto no es definitivo.** Diferencias pequeñas, de dos o tres centésimas, pueden deberse al azar. Desmarca *Replicable*, pulsa varias veces **Sample Data** y mira si el orden se mantiene.")
    m.caja("reto", "Baja el wrapper a **3** atributos. ¿Cuánto R² se pierde? ¿Te suenan las tres columnas?", rotulo="RETO 7")

    # ------------------------------------------------------------ 6
    m.h(1, "6. Solución de problemas", True)
    m.p("Los errores (rojo) y los avisos (amarillo) salen en la barra inferior del widget. Deja el ratón encima para leerlos enteros. Mientras hay un error, el widget no envía nada.")
    m.h(2, "Mensajes")
    m.tabla(["Mensaje", "Qué pasa", "Qué hacer"], [
        ["Los datos no tienen una variable objetivo (target)", "Ninguna columna está marcada como objetivo", "En **File**, pon *target* en la columna *Role* y pulsa **Apply**"],
        ["Input X contains NaN", "Faltan valores", "**Impute** con un método elegido (ejercicio 3)"],
        ["Input X must be non-negative", "*chi2* con valores negativos", "Normaliza a [0, 1] o usa **ANOVA F** (ejercicio 3)"],
        ["r_regression no calcula p-valores…", "Correlación de Pearson con un método que usa *alpha*", "Usa **K mejores**, percentil o **Regresión F** (ejercicio 2)"],
        ["La variable objetivo no tiene al menos dos valores distintos…", "El objetivo es constante", "Revisa si un filtro previo ha dejado una sola clase"],
        ["Hacen falta al menos 2 atributos para elegir entre ellos…", "Selección Wrapper con una tabla de una sola columna", "Comprueba qué columnas llegan con un **Data Table**"],
        ["Ningún atributo cumple el criterio de selección elegido", "El umbral es demasiado exigente", "Baja el umbral, sube *alpha* o usa **K mejores**"]], [5.6, 5, 6.4], tam=9)
    m.h(2, "Situaciones habituales")
    m.tabla(["Situación", "Explicación"], [
        ["Cambio un parámetro y no pasa nada", "En **Selección Wrapper** hay que pulsar **Apply**. En los otros dos, mira si está marcada la casilla **Apply Automatically**"],
        ["Orange se queda parado", "Selección Wrapper está calculando. La próxima vez reduce los pliegues, usa el modelo lineal o pasa antes un filtro"],
        ["He pedido 10 atributos y salen menos", "La tabla no tiene más. El widget lo dice en *Resultado* y guarda tu 10 para tablas más anchas"],
        ["Una función de puntuación está en gris", "No vale para tu tipo de objetivo"],
        ["Mi objetivo es numérico, pero son categorías (0, 1, 2)", "Cambia su tipo a *categorical* en **File**. Si no, se tratará como regresión"],
        ["Cada método elige columnas distintas", "Es normal: miden cosas distintas. Fíjate en las que se repiten y compáralos como en el ejercicio 7"],
        ["No aparece la categoría en Orange", "Cierra Orange del todo y vuelve a abrirlo"]], [6.2, 10.8], tam=9.5)

    # ------------------------------------------------------------ 7
    m.h(1, "7. Soluciones de los retos", True)
    m.tabla(["Reto", "Solución"], [
        ["1", "La **longitud** del sépalo (*sepal length*). La anchura (*sepal width*) es la que menos ayuda a distinguir las especies."],
        ["2", "Se cae **rest SBP**, la tensión arterial en reposo. *SelectFpr* deja 11 atributos y *SelectFwe*, 10. Era la relación más débil de las once."],
        ["3", "Coinciden **nueve de diez**. ANOVA cambia *spo 7* por *heat 10*. Además, con ANOVA no hacía falta normalizar, porque admite negativos."],
        ["4", f"No. Hacia atrás salen {A('r4', '{}')}. Entran *exerc ind ang* y *ST by exercise* en lugar de *cholesterol* y *max HR*. Se repiten las tres de siempre."],
        ["5", "Entra **DIS**, la distancia a los centros de empleo. Quedan " + A("r5", "{}") + "."],
        ["6", "No: en las dos ramas quedan **RM y LSTAT**. Los árboles solo preguntan si un valor es mayor o menor que otro, y eso no cambia al normalizar."],
        ["7", f"Con 3 columnas R² baja a **{r2('r7')}**, solo {coma(R['e7_todos']['punt']['R2'] - R['r7']['punt']['R2'], 3)} menos que con las 13. Son {A('r7', '{}')}: las mismas del ejercicio 2."]], [1.6, 15.4], tam=10)

    # ------------------------------------------------------------ 8
    m.h(1, "8. Para tener a mano", True)
    m.h(2, "Receta rápida")
    m.pasos(["Comprueba el objetivo y los valores ausentes en **File**. Si faltan, **Impute**.",
             "Aparta datos de prueba con **Data Sampler**.",
             "Si vas a usar un modelo lineal, normaliza con **Preprocess**.",
             "Empieza por **Filtro Univariante** con *K mejores*. Tendrás una referencia en segundos.",
             "Prueba **Selección Embebida** y, si puedes esperar, **Selección Wrapper**.",
             "Compara con **Test and Score** y quédate con la opción más sencilla que funcione igual de bien."])
    m.h(2, "Glosario")
    m.tabla(["Término", "Significado"], [
        ["Atributo", "Columna que se usa para predecir. Orange la llama *feature*"],
        ["Objetivo", "Columna que se quiere predecir. En Orange, *target*"],
        ["Clasificación · Regresión", "Predecir una categoría · predecir un número"],
        ["p-valor", "Probabilidad de ver una relación así de fuerte por puro azar. Cuanto más pequeño, menos parece casualidad"],
        ["alpha", "El p-valor máximo que aceptas. Lo habitual es 0,05"],
        ["Validación cruzada", "Repartir los datos en partes y evaluar cada una con un modelo entrenado en las demás"],
        ["Normalizar", "Llevar todas las columnas a una escala común"],
        ["Imputar", "Rellenar los valores que faltan"],
        ["R²", "Parte de la variación del objetivo que explica el modelo. 1 es perfecto; 0, lo mismo que decir siempre la media"],
        ["RMSE", "Error típico de la predicción, en las unidades del objetivo"]], [4.6, 12.4])
    m.h(2, "Más información, licencia y cita")
    m.puntos(["Ayuda dentro de Orange: **F1** con el widget seleccionado.",
              "Este manual, desde Orange: menú **Help → Add-on User Manuals → Selección de Atributos**. Se abre la versión web, así que hace falta conexión.",
              "Código, novedades y avisos de errores: https://github.com/gualbe/orange_gualbe_fs",
              "Paquete en PyPI: https://pypi.org/project/orange-gualbe-fs/"])
    m.p(f"`orange_gualbe_fs` es software libre con licencia GPL-3.0 o posterior. Copyright © 2026 Gualberto Asencio Cortés. Usa Orange Data Mining (Universidad de Liubliana) y scikit-learn. Las capturas muestran la interfaz de Orange, cuyos iconos pertenecen a sus autores.", junto=True)
    m.p("Si lo usas en un trabajo académico, puedes citarlo así:", junto=True)
    m.p(f"Asencio Cortés, G. (2026). *orange_gualbe_fs: add-on de selección de atributos para Orange Data Mining* (versión {VERSION}) [Software]. Zenodo. https://doi.org/10.5281/zenodo.24144443")


def _tres(m, c):
    n = m.pasos(["Carga `brown-selected.tab` y conéctalo **directamente** a **Filtro Univariante**.",
                 "Elige **K mejores**, *k* = **10**, y **Chi-cuadrado**."], c)
    m.p("Sale el primer error. El mensaje completo, en inglés, empieza así: *Input X contains NaN*. **NaN** significa «aquí falta un valor». En esta tabla falta el 1,5 % de los datos, y eso basta para que no se pueda calcular.", c)
    return n


def _cuatro(m, c):
    return m.pasos(["Carga `heart_disease.tab` y conéctalo a **Impute**, con **Average/Most frequent**.",
                    "Conecta **Impute** a **Selección Wrapper** y este a **Data Table**.",
                    "Elige **Eliminación Recursiva (RFE)**, **Regresión Logística** y **5** atributos.",
                    "Pulsa **Apply**. Sin eso, los cambios no se aplican."], c)


def a_pdf(docx, carpeta):
    subprocess.run(["/Applications/LibreOffice.app/Contents/MacOS/soffice", "--headless",
                    f"-env:UserInstallation=file://{TRABAJO}/lo", "--convert-to",
                    'pdf:writer_pdf_Export:{"UseTaggedPDF":{"type":"boolean","value":"true"},"ExportBookmarks":{"type":"boolean","value":"true"},"Quality":{"type":"long","value":"92"},"MaxImageResolution":{"type":"long","value":"300"},"ReduceImageResolution":{"type":"boolean","value":"true"}}',
                    "--outdir", carpeta, docx], check=True, capture_output=True, timeout=110)


def main():
    import pymupdf
    salida = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(salida, exist_ok=True)
    docx = os.path.join(salida, "Manual_orange_gualbe_fs.docx")
    paginas = {}
    for vuelta in range(3):
        m = en_word(paginas)
        m.d.save(docx)
        a_pdf(docx, salida)
        pdf = pymupdf.open(docx[:-5] + ".pdf")
        nuevas = {t: p for _, t, p in pdf.get_toc()}
        print("vuelta", vuelta, "páginas", len(pdf), "figuras", m.nfig)
        if nuevas == paginas:
            break
        paginas = nuevas


if __name__ == "__main__":
    main()
