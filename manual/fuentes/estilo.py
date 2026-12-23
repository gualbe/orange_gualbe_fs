# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Piezas de maquetación del manual (python-docx)."""
import os
import re
import tempfile

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

TRABAJO = os.environ.get("MANUAL_TRABAJO") or os.path.join(tempfile.gettempdir(), "manual_orange_gualbe_fs")
IMG = os.path.join(TRABAJO, "img")
os.makedirs(IMG, exist_ok=True)
FUENTE = "Arial"
NARANJA, OSCURO, TEXTO, GRIS = "FFA85C", "9A5313", "24292F", "57606A"
AZUL, VIOLETA, VERDE, ROJO = "1F5F9E", "5B3A99", "1E7A4A", "B3261E"
ANCHO = 17.0  # cm útiles

CAJAS = {  # tipo: (rótulo, color, fondo)
    "comprueba": ("COMPRUEBA", VERDE, "E6F5EC"),
    "ojo": ("OJO", ROJO, "FCEBEA"),
    "idea": ("LA IDEA", OSCURO, "FFF3E6"),
    "truco": ("TRUCO", AZUL, "E8F1FB"),
    "reto": ("RETO", VIOLETA, "F1EBFA"),
}


def rgb(h):
    return RGBColor.from_string(h)


def _el(nombre, **attrs):
    e = OxmlElement(nombre)
    for k, v in attrs.items():
        e.set(qn(k.replace("_", ":")), str(v))
    return e


class Manual:
    def __init__(self, paginas=None):
        self.d = Document()
        self.paginas = paginas or {}
        self.titulos = []
        self.nfig = 0
        self._marca = 0
        s = self.d.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2)
        s.top_margin, s.bottom_margin = Cm(2.1), Cm(1.9)
        s.header_distance = s.footer_distance = Cm(1)
        self._estilos()

    # ---------------------------------------------------------- estilos
    def _estilos(self):
        st = self.d.styles
        n = st["Normal"]
        self._fuente(n, 10.5, TEXTO)
        n.paragraph_format.space_after = Pt(6)
        n.paragraph_format.line_spacing = 1.12
        lang = _el("w:lang", w_val="es-ES", w_eastAsia="es-ES")
        n.element.get_or_add_rPr().append(lang)
        for nombre, tam, color, antes, desp in (
                ("Heading 1", 22, OSCURO, 0, 10), ("Heading 2", 15, TEXTO, 14, 6),
                ("Heading 3", 12, OSCURO, 10, 4)):
            h = st[nombre]
            self._fuente(h, tam, color, True)
            h.font.italic = False
            f = h.paragraph_format
            f.space_before, f.space_after, f.keep_with_next = Pt(antes), Pt(desp), True
        c = st["Caption"]
        self._fuente(c, 9, GRIS)
        c.font.bold = False
        c.font.italic = False
        c.paragraph_format.space_after = Pt(10)
        c.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    @staticmethod
    def _fuente(estilo, tam, color, negrita=None):
        f = estilo.font
        f.name, f.size, f.color.rgb = FUENTE, Pt(tam), rgb(color)
        if negrita is not None:
            f.bold = negrita
        rf = estilo.element.get_or_add_rPr().get_or_add_rFonts()
        for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rf.attrib.pop(qn(k), None)
        for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(k), FUENTE)

    # ------------------------------------------------------------ texto
    def _runs(self, p, texto, tam=None, color=None, negrita=None):
        """**negrita**, *cursiva* y `código`."""
        for t in re.split(r"(\*\*.+?\*\*|`.+?`|\*.+?\*)", texto):
            if not t:
                continue
            if t.startswith("**"):
                r = p.add_run(t[2:-2]); r.bold = True
            elif t.startswith("`"):
                r = p.add_run(t[1:-1]); r.font.name = "Courier New"
                r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:cs"), "Courier New")
            elif t.startswith("*"):
                r = p.add_run(t[1:-1]); r.italic = True
            else:
                r = p.add_run(t)
            if tam:
                r.font.size = Pt(tam)
            if color:
                r.font.color.rgb = rgb(color)
            if negrita:
                r.bold = True
        return p

    def p(self, texto, donde=None, despues=None, junto=False, **k):
        q = (donde or self.d).add_paragraph()
        self._runs(q, texto, **k)
        if despues is not None:
            q.paragraph_format.space_after = Pt(despues)
        q.paragraph_format.keep_with_next = junto
        return q

    def h(self, nivel, texto, salto=False):
        q = self.d.add_heading(texto, nivel)
        q.paragraph_format.page_break_before = salto
        self._marca += 1
        marca = f"_man{self._marca}"
        ini = _el("w:bookmarkStart", w_id=self._marca, w_name=marca)
        q._p.insert(1 if q._p.pPr is not None else 0, ini)
        q._p.append(_el("w:bookmarkEnd", w_id=self._marca))
        self.titulos.append((nivel, texto, marca))
        return q

    def _numeracion(self, formato, texto, sangria=0.75):
        """Crea una lista nueva (la numeración empieza en 1)."""
        num = self.d.part.numbering_part.element
        ids = [int(a.get(qn("w:abstractNumId"))) for a in num.findall(qn("w:abstractNum"))]
        nid = max(ids or [0]) + 1
        a = _el("w:abstractNum", w_abstractNumId=nid)
        a.append(_el("w:multiLevelType", w_val="singleLevel"))
        lv = _el("w:lvl", w_ilvl=0)
        lv.append(_el("w:start", w_val=1))
        lv.append(_el("w:numFmt", w_val=formato))
        lv.append(_el("w:lvlText", w_val=texto))
        lv.append(_el("w:lvlJc", w_val="left"))
        pp = _el("w:pPr")
        tw = int(sangria * 567)
        pp.append(_el("w:ind", w_left=tw, w_hanging=tw))
        lv.append(pp)
        rp = _el("w:rPr")
        rp.append(_el("w:rFonts", w_ascii=FUENTE, w_hAnsi=FUENTE, w_cs=FUENTE))
        rp.append(_el("w:b"))
        rp.append(_el("w:color", w_val=OSCURO))
        lv.append(rp)
        a.append(lv)
        primero = num.find(qn("w:num"))
        if primero is not None:
            primero.addprevious(a)
        else:
            num.append(a)
        nn = max([int(x.get(qn("w:numId"))) for x in num.findall(qn("w:num"))] or [0]) + 1
        x = _el("w:num", w_numId=nn)
        x.append(_el("w:abstractNumId", w_val=nid))
        num.append(x)
        return nn

    def _lista(self, items, nid, donde=None, despues=4):
        for t in items:
            q = (donde or self.d).add_paragraph()
            self._runs(q, t)
            pp = q._p.get_or_add_pPr()
            np = _el("w:numPr")
            np.append(_el("w:ilvl", w_val=0))
            np.append(_el("w:numId", w_val=nid))
            pp.append(np)
            q.paragraph_format.space_after = Pt(despues)

    def pasos(self, items, donde=None, sigue=None):
        nid = sigue or self._numeracion("decimal", "%1.")
        self._lista(items, nid, donde)
        return nid

    def puntos(self, items, donde=None, despues=3):
        if not hasattr(self, "_bul"):
            self._bul = self._numeracion("bullet", "\u2022", 0.55)
        self._lista(items, self._bul, donde, despues)

    # ----------------------------------------------------------- tablas
    @staticmethod
    def _bordes(celda, **lados):
        tc = celda._tc.get_or_add_tcPr()
        b = _el("w:tcBorders")
        for lado in ("top", "left", "bottom", "right"):
            v = lados.get(lado)
            b.append(_el(f"w:{lado}", w_val="single", w_sz=v[0], w_space=0, w_color=v[1])
                     if v else _el(f"w:{lado}", w_val="nil"))
        tc.append(b)

    @staticmethod
    def _fondo(celda, color):
        celda._tc.get_or_add_tcPr().append(_el("w:shd", w_val="clear", w_color="auto", w_fill=color))

    @staticmethod
    def _margen(celda, arriba=80, izq=140, abajo=80, der=140):
        m = _el("w:tcMar")
        for k, v in (("top", arriba), ("left", izq), ("bottom", abajo), ("right", der)):
            m.append(_el(f"w:{k}", w_w=v, w_type="dxa"))
        celda._tc.get_or_add_tcPr().append(m)

    def _tabla(self, filas, anchos):
        t = self.d.add_table(rows=filas, cols=len(anchos))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        g = t._tbl.tblGrid
        for col, a in zip(g.findall(qn("w:gridCol")), anchos):
            col.set(qn("w:w"), str(int(a * 567)))
        pr = t._tbl.tblPr
        w = pr.find(qn("w:tblW"))
        if w is None:
            w = _el("w:tblW"); pr.append(w)
        w.set(qn("w:type"), "dxa"); w.set(qn("w:w"), str(int(sum(anchos) * 567)))
        for f in t.rows:
            f._tr.get_or_add_trPr().append(_el("w:cantSplit"))
            for c, a in zip(f.cells, anchos):
                c.width = Cm(a)
        return t

    def _aire(self, puntos=6):
        q = self.d.add_paragraph()
        q.paragraph_format.space_after = Pt(0)
        q.paragraph_format.line_spacing = Pt(puntos)
        for r in (q.add_run(""),):
            r.font.size = Pt(1)

    @staticmethod
    def _limpia(celda):
        """Quita el párrafo vacío inicial de una celda ya rellena."""
        p0 = celda.paragraphs[0]
        if not p0.text and len(celda.paragraphs) > 1 and not p0._p.findall(".//" + qn("w:drawing")):
            p0._p.getparent().remove(p0._p)
        celda.paragraphs[-1].paragraph_format.space_after = Pt(0)

    def caja(self, tipo, *parrafos, rotulo=None):
        nombre, color, fondo = CAJAS[tipo]
        t = self._tabla(1, [ANCHO])
        c = t.cell(0, 0)
        self._bordes(c, left=(36, color))
        self._fondo(c, fondo)
        self._margen(c, 100, 200, 100, 180)
        q = c.paragraphs[0]
        r = q.add_run((rotulo or nombre) + "   ")
        r.bold = True; r.font.size = Pt(9); r.font.color.rgb = rgb(color)
        self._runs(q, parrafos[0])
        q.paragraph_format.space_after = Pt(3)
        for x in parrafos[1:]:
            if isinstance(x, (list, tuple)):
                self.puntos(x, c)
            else:
                self.p(x, c, 3)
        c.paragraphs[-1].paragraph_format.space_after = Pt(0)
        self._aire(9)

    def tabla(self, cabecera, filas, anchos, tam=9.5, color=OSCURO, primera_negrita=True):
        t = self._tabla(len(filas) + 1, anchos)
        t.rows[0]._tr.get_or_add_trPr().append(_el("w:tblHeader"))
        for c, x in zip(t.rows[0].cells, cabecera):
            self._bordes(c); self._fondo(c, color); self._margen(c, 70, 110, 70, 110)
            self._runs(c.paragraphs[0], x, tam, "FFFFFF", True)
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            c.paragraphs[0].paragraph_format.keep_with_next = True
        for i, fila in enumerate(filas):
            for j, (c, x) in enumerate(zip(t.rows[i + 1].cells, fila)):
                self._bordes(c, bottom=(4, "D8DEE4"))
                if i % 2:
                    self._fondo(c, "FAFBFC")
                self._margen(c, 60, 110, 60, 110)
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                self._runs(c.paragraphs[0], x, tam, negrita=(j == 0 and primera_negrita) or None)
                c.paragraphs[0].paragraph_format.space_after = Pt(0)
        self._aire(10)
        return t

    def ficha(self, filas, color=OSCURO, fondo="FFF3E6"):
        """Ficha resumen al principio de cada ejercicio."""
        t = self._tabla(len(filas), [3.2, ANCHO - 3.2])
        for i, (a, b) in enumerate(filas):
            for c, x, neg in ((t.cell(i, 0), a, True), (t.cell(i, 1), b, None)):
                self._bordes(c, bottom=(4, "FFFFFF"))
                self._fondo(c, fondo); self._margen(c, 55, 140, 55, 140)
                self._runs(c.paragraphs[0], x, 10, color if neg else None, neg)
                c.paragraphs[0].paragraph_format.space_after = Pt(0)
        self._aire(9)

    # --------------------------------------------------------- imágenes
    def _imagen(self, parrafo, nombre, ancho, alt, borde=True):
        ruta = os.path.join(IMG, nombre + ".png")
        with Image.open(ruta) as im:
            alto = ancho * im.height / im.width
        f = parrafo.add_run().add_picture(ruta, width=Cm(ancho))
        dp = f._inline.docPr
        dp.set("descr", alt); dp.set("name", nombre)
        if borde:
            sp = f._inline.find(".//" + qn("pic:spPr"))
            ln = _el("a:ln", ); ln.set("w", "9525")
            sf = _el("a:solidFill"); cl = _el("a:srgbClr"); cl.set("val", "C9CED4")
            sf.append(cl); ln.append(sf); sp.append(ln)
        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return alto

    def _pie(self, texto, donde=None):
        self.nfig += 1
        q = (donde or self.d).add_paragraph(style="Caption")
        r = q.add_run("Figura "); r.bold = True
        for tipo, t in (("begin", None), (None, " SEQ Figura \\* ARABIC "), ("separate", None),
                        ("txt", str(self.nfig)), ("end", None)):
            r = q.add_run(); r.bold = True
            if tipo == "txt":
                r.text = t
            elif tipo:
                r._r.append(_el("w:fldChar", w_fldCharType=tipo))
            else:
                e = _el("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = t
                r._r.append(e)
        q.add_run(". ").bold = True
        self._runs(q, texto)
        return q

    def figura(self, nombre, ancho, pie, alt=None, borde=True):
        q = self.d.add_paragraph()
        q.paragraph_format.space_before = Pt(4)
        q.paragraph_format.space_after = Pt(4)
        q.paragraph_format.keep_with_next = True
        self._imagen(q, nombre, ancho, alt or re.sub(r"[*`]", "", pie), borde)
        self._pie(pie)

    def lado(self, izquierda, nombre, ancho, pie, alt=None):
        """Texto a la izquierda (función que recibe la celda) y captura a la derecha."""
        col = ancho + 0.5
        t = self._tabla(1, [ANCHO - col, col])
        a, b = t.cell(0, 0), t.cell(0, 1)
        for c, m in ((a, (0, 0, 0, 200)), (b, (0, 0, 0, 0))):
            self._bordes(c); self._margen(c, *m)
        res = izquierda(a)
        self._limpia(a)
        self._imagen(b.paragraphs[0], nombre, ancho, alt or re.sub(r"[*`]", "", pie))
        b.paragraphs[0].paragraph_format.space_after = Pt(4)
        q = self._pie(pie, b)
        q.paragraph_format.space_after = Pt(0)
        self._aire(8)
        return res

    def par(self, uno, dos):
        """Dos capturas, una al lado de la otra: (nombre, ancho, pie)."""
        t = self._tabla(1, [ANCHO / 2, ANCHO / 2])
        for c, (n, a, pie) in zip(t.rows[0].cells, (uno, dos)):
            self._bordes(c); self._margen(c, 0, 60, 0, 60)
            self._imagen(c.paragraphs[0], n, a, re.sub(r"[*`]", "", pie))
            c.paragraphs[0].paragraph_format.space_after = Pt(4)
            self._pie(pie, c).paragraph_format.space_after = Pt(0)
        self._aire(8)

    # ---------------------------------------------------- pie e índice
    def cabecera_y_pie(self, texto):
        s = self.d.sections[0]
        s.different_first_page_header_footer = True
        q = s.header.paragraphs[0]
        self._runs(q, texto, 8.5, GRIS)
        q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        q = s.footer.paragraphs[0]
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for tipo in ("begin", None, "separate", "txt", "end"):
            r = q.add_run(); r.font.size = Pt(9); r.font.color.rgb = rgb(GRIS)
            if tipo == "txt":
                r.text = "1"
            elif tipo:
                r._r.append(_el("w:fldChar", w_fldCharType=tipo))
            else:
                e = _el("w:instrText"); e.text = "PAGE"; r._r.append(e)

    def indice(self, ancla, max_nivel=2):
        """Campo TOC ya relleno, con enlaces y las páginas medidas en el PDF."""
        entradas = [t for t in self.titulos if t[0] <= max_nivel]
        for i, (niv, texto, marca) in enumerate(entradas):
            q = ancla.insert_paragraph_before()
            f = q.paragraph_format
            f.left_indent = Cm(0 if niv == 1 else 0.7)
            f.space_before = Pt(7 if niv == 1 else 0)
            f.space_after = Pt(2)
            f.tab_stops.add_tab_stop(Cm(ANCHO), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            if i == 0:
                for tipo in ("begin", None, "separate"):
                    r = q.add_run()
                    if tipo:
                        r._r.append(_el("w:fldChar", w_fldCharType=tipo))
                    else:
                        e = _el("w:instrText"); e.set(qn("xml:space"), "preserve")
                        e.text = f' TOC \\o "1-{max_nivel}" \\h \\z \\u '; r._r.append(e)
            enlace = _el("w:hyperlink", w_anchor=marca, w_history="1")
            q._p.append(enlace)
            r = q.add_run(f"{texto}\t{self.paginas.get(texto, '')}")
            r.bold = niv == 1
            r.font.size = Pt(11 if niv == 1 else 10)
            r.font.color.rgb = rgb(OSCURO if niv == 1 else TEXTO)
            enlace.append(r._r)
            if i == len(entradas) - 1:
                q.add_run()._r.append(_el("w:fldChar", w_fldCharType="end"))
        ancla._p.getparent().remove(ancla._p)
