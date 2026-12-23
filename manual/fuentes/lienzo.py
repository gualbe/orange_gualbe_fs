# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Monta workflows de Orange de verdad, sin abrir ventanas, y los dibuja.

Los ajustes de Orange y de los widgets se aíslan: no se leen ni se tocan los del usuario."""
import atexit, os, shutil, sys, tempfile, time, traceback
os.environ["QT_QPA_PLATFORM"] = "cocoa"         # aspecto nativo de macOS
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TRABAJO = os.environ.get("MANUAL_TRABAJO") or os.path.join(tempfile.gettempdir(), "manual_orange_gualbe_fs")
IMG = os.path.join(TRABAJO, "img")
os.makedirs(IMG, exist_ok=True)
sys.path.insert(0, os.path.join(REPO,'tests'))
import comun  # noqa: E402  (el de tests/)
import warnings; warnings.filterwarnings("ignore")
from AnyQt.QtCore import QSettings, Qt, QRectF, QCoreApplication
_ini = tempfile.mkdtemp(prefix="manual_ini_")
atexit.register(shutil.rmtree, _ini, ignore_errors=True)
QSettings.setDefaultFormat(QSettings.IniFormat)
QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, _ini)
QCoreApplication.setOrganizationName("manual-fs"); QCoreApplication.setApplicationName("manual-fs")
from AnyQt.QtWidgets import QApplication
app = QApplication.instance() or QApplication(["manual"])
app.setQuitOnLastWindowClosed(False)
from Orange.canvas.config import Config
from orangecanvas import config
from orangecanvas.registry import WidgetRegistry
from orangecanvas.scheme import SchemeLink, SchemeNode
from orangewidget.workflow.discovery import WidgetDiscovery
from orangewidget.workflow.widgetsscheme import WidgetsScheme
from importlib.metadata import EntryPoint
config.set_default(Config())
registro = WidgetRegistry()
d = WidgetDiscovery(registro)
d.run([EntryPoint("Orange Widgets","Orange.widgets","orange.widgets"),
       EntryPoint("Selección","orangecontrib.orange_gualbe_fs.widgets","orange.widgets")])
W = {w.qualified_name.rsplit(".",1)[-1]: w for w in registro.widgets()}
errores=[]
sys.excepthook=lambda *a: (errores.append("".join(traceback.format_exception(*a))), print(errores[-1],file=sys.stderr))
import Orange
DATOS=os.path.join(os.path.dirname(Orange.__file__),"datasets")
from orangewidget.utils.filedialogs import RecentPath
def file_props(nombre):
    p=os.path.join(DATOS,nombre+".tab")
    return dict(recent_paths=[RecentPath(p,"sample-datasets",nombre+".tab")],source=0)
IMPUTE=dict(_default_method_index=2)
def escala(m): return dict(storedsettings={"name":"","preprocessors":[("orange.preprocess.scale",{"method":m})]},__version__=2)
def flujo(nodos, enlaces, espera=90):
    """nodos: {id:(clase,titulo,(x,y),ajustes)}; enlaces: [(de,salida,a,entrada)]"""
    s=WidgetsScheme(); s.widget_manager.set_creation_policy(s.widget_manager.Immediate)
    N={}
    for k,(cl,t,pos,aj) in nodos.items():
        N[k]=SchemeNode(W[cl],title=t or W[cl].name,position=pos,properties=aj or {}); s.add_node(N[k])
    for de,o,a,i in enlaces:
        s.add_link(SchemeLink(N[de],N[de].output_channel(o),N[a],N[a].input_channel(i)))
    reposo(s,espera)
    return s,N,{k:s.widget_for_node(n) for k,n in N.items()}
def reposo(s,espera=90):
    t=time.monotonic(); q=0
    while time.monotonic()-t<espera:
        app.processEvents(); time.sleep(.01)
        ocupado = s.signal_manager.has_pending() or any(getattr(s.widget_for_node(n),"blocking",False) or s.signal_manager.is_ready(n) is False or s.signal_manager.has_invalidated_outputs(n) for n in s.nodes)
        q = 0 if ocupado else q+1
        if q>25: return
    raise TimeoutError
def msgs(w): return [str(m) for g in w.message_groups for m in g.active]

# ---------------------------------------------------------------- dibujo
from AnyQt.QtGui import QImage, QPainter, QColor
from AnyQt.QtWidgets import QWidget
_vivos=[]
def dibuja(esquema, nombre, escala=4, margen=14):
    """El workflow tal y como lo pinta el lienzo de Orange."""
    from orangecanvas.document.schemeedit import SchemeEditWidget
    ed=SchemeEditWidget(); ed.setRegistry(qreg); ed.resize(1200,700)
    ed.setAttribute(Qt.WA_DontShowOnScreen); ed.setScheme(esquema); ed.show()
    for _ in range(30): app.processEvents(); time.sleep(.01)
    sc=ed.scene(); sc.clearSelection(); app.processEvents()
    r=sc.itemsBoundingRect().adjusted(-margen,-margen,margen,margen)
    im=QImage(int(r.width()*escala),int(r.height()*escala),QImage.Format_ARGB32); im.setDevicePixelRatio(escala); im.fill(QColor("white"))
    p=QPainter(im); p.setRenderHints(QPainter.Antialiasing|QPainter.TextAntialiasing|QPainter.SmoothPixmapTransform)
    sc.render(p,QRectF(0,0,r.width(),r.height()),r); p.end(); im.save(os.path.join(IMG,nombre+".png"))
    print(nombre,im.width(),im.height()); ed.hide(); _vivos.append(ed); return r
def captura(w, nombre, tam=None):
    w.setAttribute(Qt.WA_DontShowOnScreen); w.show()
    for _ in range(10): app.processEvents(); time.sleep(.01)
    if tam: w.resize(*tam)
    else: w.adjustSize()
    for _ in range(30): app.processEvents(); time.sleep(.01)
    pm=w.grab(); pm.save(os.path.join(IMG,nombre+".png")); print(nombre,pm.width(),pm.height(),pm.devicePixelRatio()); w.hide()
from orangecanvas.registry.qt import QtWidgetRegistry
qreg=QtWidgetRegistry(registro)
