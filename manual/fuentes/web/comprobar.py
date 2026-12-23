# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of the orange_gualbe_* add-ons. See the LICENSE and NOTICE files for details.

"""Revisa un manual web ya generado y lo compara con el Word.

Uso: comprobar.py [docs] [manual.docx]     (por defecto, los del repo en que está)
Solo necesita la biblioteca estándar. Sale con 1 si encuentra algún problema.

- Enlaces y anclas internos, siempre a un fichero (nunca a una carpeta) y sin rutas absolutas.
- Imágenes: existen, llevan texto alternativo y dimensiones, y no sobra ninguna.
- Ningún recurso externo cargado, ninguna conexión desde los scripts, ninguna ruta personal.
- Cada página: idioma, título, descripción, un solo h1, títulos en orden, ids sin repetir.
- Todo el texto del Word está en la web: títulos, párrafos, celdas y pies de figura.
- El buscador (el de verdad, con JavaScriptCore en macOS) encuentra cada título y una
  palabra propia de cada página.
- Las descargas son iguales a los ficheros del repo.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(AQUI)))
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
VACIAS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BLOQUES = {"p", "li", "td", "th", "div", "h1", "h2", "h3", "h4", "dt", "dd", "figcaption", "pre", "ul", "ol", "br", "tr"}
PERSONAL = re.compile(r"/Users/|/home/\w|[A-Z]:\\+Users|file://|/private/|/var/folders", re.I)
problemas = []


def falla(donde, que):
    problemas.append(f"{donde}: {que}")


def llano(t):
    """Sin espacios: el Word y el HTML los reparten de forma distinta."""
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", t))


class Pagina(HTMLParser):
    def __init__(self, ruta):
        super().__init__()
        self.ids, self.enlaces, self.recursos, self.imagenes = Counter(), [], [], []
        self.titulos, self.pies, self.texto, self.meta = [], [], [], {}
        self.pila, self.scripts, self.idioma, self.title = [], [], None, ""
        self.en_articulo, self.tablas = 0, 0
        with open(ruta, encoding="utf-8") as f:
            self.fuente = f.read()
        self.feed(self.fuente)
        if self.pila:
            falla(ruta, f"etiquetas sin cerrar: {[t for t, _ in self.pila]}")

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VACIAS:
            self.pila.append((tag, a))
        if "id" in a:
            self.ids[a["id"]] += 1
        if tag == "article":
            self.en_articulo += 1
        if tag == "html":
            self.idioma = a.get("lang")
        if tag == "meta" and "name" in a:
            self.meta[a["name"]] = a.get("content", "")
        if tag == "a":
            self.enlaces.append((a.get("href"), a))
        if tag == "img":
            self.imagenes.append((a, any(t == "a" and "ampliar" in (x.get("class") or "") for t, x in self.pila)))
        if tag == "link" and a.get("rel") not in ("canonical",):
            self.recursos.append(a.get("href"))
        if tag in ("script", "img", "iframe", "source", "video", "audio", "embed", "track") and a.get("src"):
            self.recursos.append(a["src"])
        for k in ("srcset", "poster", "data", "background"):
            if a.get(k):
                self.recursos.append(a[k])
        if tag == "script" and not a.get("src"):
            self.scripts.append("")
        if tag in ("h1", "h2", "h3", "h4", "h5") and self.en_articulo:
            self.titulos.append([int(tag[1]), ""])
        if tag == "figcaption":
            self.pies.append("")
        if tag == "table" and self.en_articulo:
            self.tablas += 1
        if tag in BLOQUES:
            self.texto.append("\n")

    def handle_endtag(self, tag):
        if tag in VACIAS:
            return
        if not self.pila or self.pila[-1][0] != tag:
            falla(self.title or "?", f"</{tag}> fuera de sitio (línea {self.getpos()[0]})")
            return
        self.pila.pop()
        if tag == "article":
            self.en_articulo -= 1

    def handle_data(self, d):
        t = [x for x, _ in self.pila]
        if t and t[-1] == "title":
            self.title += d
        if t and t[-1] == "script":
            self.scripts.append(d)
        if any(t == "a" and x.get("class") == "ancla" for t, x in self.pila):
            return
        if self.en_articulo:
            self.texto.append(d)
            if any(x in ("h1", "h2", "h3", "h4", "h5") for x in t):
                self.titulos[-1][1] += d
        if "figcaption" in t:
            self.pies[-1] += d


# ----------------------------------------------------------------- páginas
def revisa_paginas(docs):
    paginas = {}
    for r in sorted(glob.glob(os.path.join(docs, "**", "*.html"), recursive=True)):
        paginas[os.path.relpath(r, docs)] = Pagina(r)
    if "index.html" not in paginas:
        sys.exit(f"No hay ningún manual web en {docs}")
    usados = set()
    for n, p in paginas.items():
        base = os.path.dirname(os.path.join(docs, n))
        if p.idioma != "es":
            falla(n, f"idioma {p.idioma!r}")
        for k in ("description", "viewport"):
            if not p.meta.get(k):
                falla(n, f"falta <meta name={k}>")
        if [x for x, _ in p.titulos].count(1) != 1:
            falla(n, "debe tener un solo h1")
        for (a, t), (b, u) in zip(p.titulos, p.titulos[1:]):
            if b > a + 1:
                falla(n, f"de h{a} «{t.strip()}» se salta a h{b} «{u.strip()}»")
        for i, v in p.ids.items():
            if v > 1:
                falla(n, f"id repetido: {i}")
        if any(x.strip() for x in p.scripts):
            falla(n, "lleva un script incrustado")
        if re.search(r"[\0\1\2]", p.fuente):
            falla(n, "ha quedado una marca de enlace sin resolver")
        for x in re.findall(r"\*\*[^*\n<]+\*\*|(?<![\w`])__\w[^_\n<]*__", "".join(p.texto)):
            falla(n, f"marcas sin convertir: {x}")

        for href, a in p.enlaces:
            if not href:
                falla(n, "enlace sin destino")
                continue
            u = urlsplit(href)
            if u.scheme in ("http", "https"):
                continue
            if u.scheme or u.netloc or u.path.startswith("/"):
                falla(n, f"enlace que no es relativo: {href}")
                continue
            destino = os.path.normpath(os.path.join(base, unquote(u.path))) if u.path else os.path.join(docs, n)
            otro = os.path.relpath(destino, docs)
            if not os.path.isfile(destino):
                falla(n, f"enlace roto o a una carpeta: {href}")
            elif otro.startswith(".."):
                falla(n, f"enlace fuera del manual: {href}")
            else:
                usados.add(otro)
                if u.fragment and unquote(u.fragment) not in (paginas[otro].ids if otro in paginas else ()):
                    falla(n, f"ancla que no existe: {href}")
        for r in p.recursos:
            if r.startswith("data:"):
                continue
            u = urlsplit(r)
            if u.scheme or u.netloc or r.startswith("/"):
                falla(n, f"recurso externo o absoluto: {r}")
                continue
            destino = os.path.normpath(os.path.join(base, unquote(u.path)))
            if not os.path.isfile(destino):
                falla(n, f"no existe {r}")
            usados.add(os.path.relpath(destino, docs))
        for a, es_figura in p.imagenes:
            if "alt" not in a or (es_figura and not (a["alt"] or "").strip()):
                falla(n, f"imagen sin texto alternativo: {a.get('src')}")
            if not a.get("src", "").startswith("data:") and not (a.get("width") and a.get("height")):
                falla(n, f"imagen sin dimensiones: {a.get('src')}")

    # se llega a todas las páginas y no sobra ningún fichero
    for r in ficheros(docs):
        if r not in usados and r not in ("index.html", ".nojekyll") and not r.startswith("assets/fuentes/"):
            falla(r, "no se usa en ninguna página")
    if not os.path.isfile(os.path.join(docs, ".nojekyll")):
        falla(".nojekyll", "falta: GitHub Pages pasaría el sitio por Jekyll")
    return paginas


def ficheros(docs):
    return sorted(os.path.relpath(os.path.join(d, f), docs) for d, _, fs in os.walk(docs) for f in fs)


def revisa_ficheros(docs):
    yo = os.path.basename(os.path.expanduser("~"))
    personal = re.compile(PERSONAL.pattern + (rf"|\b{re.escape(yo)}/" if len(yo) > 3 else ""), re.I)
    for r in ficheros(docs):
        with open(os.path.join(docs, r), "rb") as f:
            datos = f.read()
        ext = r.rsplit(".", 1)[-1].lower()
        if ext in ("docx", "xlsx", "zip"):
            with zipfile.ZipFile(os.path.join(docs, r)) as z:
                texto = "\n".join(z.read(x).decode("utf-8", "replace") for x in z.namelist() if x.endswith((".xml", ".rels")))
        else:
            texto = datos.decode("utf-8", "replace")
        if m := personal.search(texto):
            falla(r, f"ruta personal: …{texto[max(0, m.start() - 20):m.end() + 40]!r}…")
        if ext == "css":
            for u in re.findall(r"url\(\s*['\"]?([^'\")]+)", texto) + re.findall(r"@import[^;]+", texto):
                if not os.path.isfile(os.path.join(docs, os.path.dirname(r), u)):
                    falla(r, f"recurso externo o que no existe: {u}")
        elif ext == "js" and r != "assets/indice.js":
            for x in re.findall(r"https?://[^\s'\"]+|\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource|\bimport\s*\(", texto):
                falla(r, f"conexión desde un script: {x}")
        elif ext == "svg":
            for x in re.findall(r"(?:href|src)\s*=\s*[\"']((?!#|data:)[^\"']+)|url\(\s*['\"]?((?!#|data:)[^)'\"]+)|(<script|<foreignObject)", texto):
                falla(r, f"referencia externa o script en un SVG: {''.join(x)}")


# -------------------------------------------------------------- frente al Word
def del_word(docx):
    """Párrafos del Word: (estilo, texto), sin el índice ni los que van vacíos."""
    with zipfile.ZipFile(docx) as z:
        cuerpo = ElementTree.fromstring(z.read("word/document.xml")).find(W + "body")
        nombres = {e.get(W + "styleId"): e.find(W + "name").get(W + "val")
                   for e in ElementTree.fromstring(z.read("word/styles.xml")).iter(W + "style")}
    for p in cuerpo.iter(W + "p"):
        texto = "".join(e.text or "" if e.tag == W + "t" else "\t" if e.tag == W + "tab" else " " if e.tag == W + "br" else ""
                        for r in p.iter(W + "r") for e in r)
        estilo = p.find(f"{W}pPr/{W}pStyle")
        if texto.strip():
            yield nombres.get(estilo.get(W + "val"), "").lower() if estilo is not None else "", texto
    # las tablas se cuentan aparte: solo las que llevan fila de cabecera
    yield "tablas", str(sum(1 for _ in cuerpo.iter(W + "tblHeader")))


def compara(docs, docx, paginas):
    todo = [llano("".join(p.texto)) for p in paginas.values()]
    titulos = {llano(t) for p in paginas.values() for _, t in p.titulos}
    pies = {llano(x) for p in paginas.values() for x in p.pies}
    cuenta, primero = Counter(), False
    for estilo, texto in del_word(docx):
        if estilo == "tablas":
            n = sum(p.tablas for p in paginas.values())
            cuenta["tablas"] = int(texto)
            if n < int(texto):
                falla(os.path.basename(docx), f"tiene {texto} tablas y la web, {n}")
            continue
        titulo = estilo.startswith("heading")
        primero = primero or titulo                     # antes del primer título: portada e índice
        if not primero or re.search(r"\t\s*\d+$", texto):
            continue
        x = llano(texto)
        if titulo and x in ("Índice", "Contenido"):
            continue
        if titulo:
            cuenta["títulos"] += 1
            bien = x in titulos
        elif estilo == "caption" or re.match(r"(Figura|Tabla) \d+\.", texto):
            cuenta["figuras"] += 1
            bien = x in pies
        else:
            cuenta["párrafos y celdas"] += 1
            bien = any(x in t for t in todo)
        if not bien:
            falla(os.path.basename(docx), f"no está en la web ({estilo or 'normal'}): {texto[:110]}")
    if not cuenta["títulos"]:
        falla(os.path.basename(docx), "no tiene títulos con estilo: no se puede comparar")
    return cuenta


# ----------------------------------------------------------------- buscador
def consultas(docs, paginas):
    """Por página, su título y una palabra que casi no salga en las demás."""
    palabras = {n: Counter(re.findall(r"[^\W\d_]{6,}", "".join(p.texto).lower())) for n, p in paginas.items() if n != "index.html"}
    en = Counter(w for c in palabras.values() for w in c)
    for n, c in palabras.items():
        titulos = {w for _, t in paginas[n].titulos for w in re.findall(r"\w+", t.lower())}
        solo_texto = [w for w in c if w not in titulos] or list(c)
        yield n, min(solo_texto, key=lambda w: (en[w], -c[w], w)), en
        yield n, re.sub(r"^(Ejercicio )?\d+\.\s*", "", next(t for k, t in paginas[n].titulos if k == 1)).strip(), None


def revisa_buscador(docs, paginas):
    casos = [(n, q, en[q] if en else None) for n, q, en in consultas(docs, paginas)]
    if not shutil.which("osascript"):
        print("  (sin osascript no se prueba el buscador: solo en macOS)")
        return 0
    guion = "var window = {};\n" + "\n".join(
        open(os.path.join(docs, "assets", f), encoding="utf-8").read() for f in ("indice.js", "buscar.js"))
    guion += ("\nfunction run() { return JSON.stringify(" + json.dumps([q for _, q, _ in casos] + ["", "a", "zzqqxx"], ensure_ascii=False)
              + ".map(function (q) { return Buscar.busca(window.INDICE, q).map(function (r) { return [r.url, r.ancla, r.fragmento.join('')]; }); })); }")
    r = subprocess.run(["osascript", "-l", "JavaScript", "-"], input=guion, capture_output=True, text=True, timeout=60)
    if r.returncode:
        falla("buscar.js", r.stderr.strip())
        return 0
    res = json.loads(r.stdout)
    for (n, q, _), encontrados in zip(casos, res):
        if n not in [u for u, _, _ in encontrados]:
            falla(n, f"el buscador no la encuentra con «{q}»")
    for u, ancla, _ in (x for y in res for x in y):
        if u not in paginas or (ancla and ancla not in paginas[u].ids):
            falla("indice.js", f"lleva a {u}#{ancla}, que no existe")
    if any(res[-3:]):
        falla("buscar.js", "encuentra algo con una consulta vacía, de una letra o inventada")
    return len(casos)


def revisa_descargas(docs, docx):
    n = 0
    del_manual = {os.path.join(os.path.dirname(os.path.abspath(r)), f) for r in docx for f in os.listdir(os.path.dirname(os.path.abspath(r)))}
    for r in glob.glob(os.path.join(docs, "descargas", "*")):
        junto = [x for x in del_manual if os.path.basename(x) == os.path.basename(r)]
        for d, ds, fs in [(os.path.dirname(x), [], [os.path.basename(x)]) for x in junto] or os.walk(REPO):
            ds[:] = [x for x in ds if x not in (".git", "build", "dist", ".venv", "docs")]
            if os.path.basename(r) in fs:
                n += 1
                if open(r, "rb").read() != open(os.path.join(d, os.path.basename(r)), "rb").read():
                    falla(os.path.relpath(r, docs), f"distinto del de {os.path.relpath(d, REPO)}/: vuelve a generar la web")
    return n


def main():
    docs = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(REPO, "docs")
    docx = sys.argv[2:] or [r for r in glob.glob(os.path.join(REPO, "manual", "*.docx")) if not os.path.basename(r).startswith("~")]
    paginas = revisa_paginas(docs)
    revisa_ficheros(docs)
    print(f"{len(paginas)} páginas, {sum(len(p.enlaces) for p in paginas.values())} enlaces, "
          f"{sum(len(p.imagenes) for p in paginas.values())} imágenes")
    if not docx:
        falla("manual/", "no hay ningún .docx con el que comparar")
    for r in docx:
        c = compara(docs, r, paginas)
        print(f"{os.path.basename(r)}: " + ", ".join(f"{v} {k}" for k, v in c.items()))
    print(f"buscador: {revisa_buscador(docs, paginas)} consultas")
    print(f"descargas: {revisa_descargas(docs, docx)} comparadas")
    tam = Counter()
    for r in ficheros(docs):
        k = r.split("/")[0] if r.startswith("descargas") else "imágenes" if r.startswith("assets/img") else "resto"
        tam[k] += os.path.getsize(os.path.join(docs, r))
    print(f"tamaño: {sum(tam.values()) / 1e6:.1f} MB (" + ", ".join(f"{k} {v / 1e6:.1f}" for k, v in tam.most_common()) + ")")
    for x in problemas:
        print("  MAL", x)
    print("MANUAL WEB: " + (f"{len(problemas)} problemas" if problemas else "TODO BIEN"))
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
