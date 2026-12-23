# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Capturas reales y resultados (res_<parte>.json) de un ejercicio del manual.

Uso, con el Python de Orange: python capturas.py <parte>, con parte en 1 2 3 4 4b 5 6 7 8."""
import sys, json
from lienzo import *
from lienzo import _ini
from AnyQt.QtWidgets import QApplication
ej=sys.argv[1]; R={}
U="OWUnivariateSelection";Wr="OWWrapperSelection";Em="OWEmbeddedSelection";T="OWTable"
V=dict(__version__=2)
def nombres(w): 
    t=w.input.table if getattr(w,"input",None) else None
    return [a.name for a in t.domain.attributes] if t is not None else None
def anota(k,sel,tab): R[k]=dict(texto=sel.info_label.text(),attrs=nombres(tab),msgs=msgs(sel)); print(k,R[k])
def limpia_avisos(w):
    from orangewidget.utils.overlay import OverlayWidget
    for o in w.findChildren(OverlayWidget): o.hide()
def cadena(ds,pasos,x0=100,dx=190,y=150):
    nod={"f":("OWFile",None,(x0,y),file_props(ds))}; enl=[]; prev=("f","Data"); ks=[]
    for i,(cl,aj,sal) in enumerate(pasos):
        k=f"n{i}"; nod[k]=(cl,None,(x0+dx*(i+1),y),aj); enl.append((*prev,k,"Data")); prev=(k,sal); ks.append(k)
    s,N,w=flujo(nod,enl); return s,[w["f"]]+[w[k] for k in ks]
def caso(clave,ds,pre,cl,aj,cap=None,fl=None):
    s,ws=cadena(ds,pre+[(cl,aj,"Data"),(T,{},"Selected Data")]); anota(clave,ws[-2],ws[-1])
    if cap: captura(ws[-2],cap)
    if fl: dibuja(s,fl)
    return s,ws
I=("OWImpute",IMPUTE,"Data")
def Sc(m): return ("OWPreprocess",escala(m),"Preprocessed Data")

if ej=="1":
    s,N,w=flujo({"f":("OWFile",None,(100,150),file_props("iris")),"u":(U,None,(290,150),dict(scoring_index=1,k=2)),"t":(T,None,(480,90),{}),"g":("OWScatterPlot",None,(480,210),{})},
      [("f","Data","u","Data"),("u","Data","t","Data"),("u","Data","g","Data")])
    anota("e1",w["u"],w["t"]); dibuja(s,"e1_flujo"); captura(w["u"],"e1_filtro");
    f=w["f"]; f.setAttribute(Qt.WA_DontShowOnScreen); f.show(); app.processEvents(); limpia_avisos(f); captura(f,"e1_file")
    captura(w["t"],"e1_tabla",(760,360)); 
    g=w["g"]; g.setAttribute(Qt.WA_DontShowOnScreen); g.show(); g.resize(900,520)
    for _ in range(80): app.processEvents(); time.sleep(.01)
    captura(g,"e1_dispersion",(900,520)); print(g.attr_x,g.attr_y)
    from Orange.canvas.mainwindow import MainWindow
    from AnyQt.QtWidgets import QToolButton, QAbstractButton
    m=MainWindow(); m.set_widget_registry(qreg); m.setAttribute(Qt.WA_DontShowOnScreen); m.resize(980,560); m.show(); 
    m.current_document().setScheme(s)
    for _ in range(40): app.processEvents(); time.sleep(.01)
    tb=m.findChild(QWidget,"widgets-toolbox") or getattr(m,"widgets_tool_box",None)
    n=tb.count()
    for i in range(n): tb.tabButton(i).setChecked(i==n-1) if tb.tabButton(i).isChecked()!=(i==n-1) else None
    for _ in range(80): app.processEvents(); time.sleep(.01)
    m.current_document().scene().clearSelection()
    pm=m.grab(); pm.save(IMG+"/ventana.png"); print("main",pm.width(),pm.height())
    caso("r1","iris",[],U,dict(scoring_index=1,k=3)); caso("e1b","iris",[],U,dict(scoring_index=0,k=2))
if ej=="2":
    caso("e2_k3","housing",[],U,dict(scoring_index=2,k=3),"e2_k3","e2_flujo")
    caso("e2_p25","housing",[],U,dict(scoring_index=2,method_index=1,percentile=25))
    caso("e2_fpr","housing",[],U,dict(scoring_index=2,method_index=2),"e2_fpr")
    caso("e2_err","housing",[],U,dict(scoring_index=3,method_index=2),"e2_error")
    caso("e2_r","housing",[],U,dict(scoring_index=3,k=3))
    caso("r2_fpr","heart_disease",[I],U,dict(scoring_index=1,method_index=2))
    caso("r2_fdr","heart_disease",[I],U,dict(scoring_index=1,method_index=3))
    caso("r2_fwe","heart_disease",[I],U,dict(scoring_index=1,method_index=4))
if ej=="3":
    caso("e3_nan","brown-selected",[],U,dict(scoring_index=0,k=10),"e3_nan","e3_flujo1")
    s,ws=caso("e3_neg","brown-selected",[I],U,dict(scoring_index=0,k=10),"e3_neg"); captura(ws[1],"e3_impute")
    s,ws=caso("e3_ok","brown-selected",[I,Sc(3)],U,dict(scoring_index=0,k=10),"e3_ok","e3_flujo3"); captura(ws[2],"e3_preprocess")
    caso("r3","brown-selected",[I,Sc(3)],U,dict(scoring_index=1,k=10))
if ej=="4":
    caso("e4_rfe","heart_disease",[I],Wr,dict(method_index=0,n_features=5,**V),"e4_rfe","e4_flujo")
    caso("e4_rfecv","heart_disease",[I],Wr,dict(method_index=1,**V),"e4_rfecv")
    caso("e4_sfs","heart_disease",[I],Wr,dict(method_index=2,n_features=5,**V),"e4_sfs")
    caso("e4_todos","heart_disease",[I],Wr,dict(method_index=0,n_features=20,**V))
if ej=="4b":
    caso("r4","heart_disease",[I],Wr,dict(method_index=2,n_features=5,direction_index=1,**V))
if ej=="5":
    rf=dict(regression_estimator="random_forest",**V)
    caso("e5_media","housing",[],Em,dict(threshold_mode=0,**rf),"e5_media","e5_flujo")
    caso("e5_mediana","housing",[],Em,dict(threshold_mode=1,**rf))
    caso("e5_limite","housing",[],Em,dict(threshold_mode=1,limit_max_features=True,max_features=5,**rf),"e5_limite")
    caso("e5_alto","housing",[],Em,dict(threshold_mode=2,threshold_value=0.9,**rf),"e5_alto")
    caso("e5_005","housing",[],Em,dict(threshold_mode=2,threshold_value=0.05,**rf))
    caso("r5","housing",[],Em,dict(threshold_mode=0,regression_estimator="gradient_boosting",**V))
if ej=="6":
    li=dict(regression_estimator="linear",threshold_mode=0,**V)
    s,N,w=flujo({"f":("OWFile",None,(100,150),file_props("housing")),"p":("OWPreprocess",None,(290,220),escala(2)),"a":(Em,"Embebida (sin normalizar)",(500,80),li),"b":(Em,"Embebida (normalizada)",(500,220),li),"t":(T,None,(690,80),{}),"u":(T,None,(690,220),{})},
      [("f","Data","p","Data"),("f","Data","a","Data"),("p","Preprocessed Data","b","Data"),("a","Data","t","Data"),("b","Data","u","Data")])
    anota("e6_crudo",w["a"],w["t"]); anota("e6_norm",w["b"],w["u"]); dibuja(s,"e6_flujo"); captura(w["a"],"e6_crudo"); captura(w["b"],"e6_norm"); captura(w["p"],"e6_preprocess")
    rf=dict(regression_estimator="random_forest",threshold_mode=0,**V)
    caso("r6_crudo","housing",[],Em,rf); caso("r6_norm","housing",[Sc(2)],Em,rf)
if ej=="7":
    def prueba(k,c,fl=None,cap=None):
        nod={"f":("OWFile",None,(100,200),file_props("housing")),"d":("OWDataSampler",None,(290,200),{}),"l":("OWLinearRegression",None,(500,330),{}),"ts":("OWTestAndScore",None,(720,200),dict(resampling=5,__version__=4))}
        enl=[("f","Data","d","Data")]
        if c:
            nod["s"]=(c[0],None,(500,110),c[1]); nod["t"]=(T,None,(720,60),{}); enl+=[("d","Data Sample","s","Data"),("s","Data","ts","Data"),("s","Data","t","Data")]
        else: enl+=[("d","Data Sample","ts","Data")]
        enl+=[("d","Remaining Data","ts","Test Data"),("l","Learner","ts","Learner")]
        s,N,w=flujo(nod,enl); ts=w["ts"]; m=ts.score_table.model
        for _ in range(60): app.processEvents(); time.sleep(.01)
        h=[m.headerData(j,Qt.Horizontal) for j in range(m.columnCount())]
        R[k]=dict(attrs=[a.name for a in ts.data.domain.attributes],n=(len(ts.data),len(ts.test_data)),punt={h[j]:m.data(m.index(0,j),Qt.EditRole) for j in range(3,len(h))},msgs=msgs(ts)); print(k,R[k])
        if fl: dibuja(s,fl)
        if cap: captura(ts,cap,(900,470)); captura(w["d"],"e7_sampler")
    prueba("e7_todos",None,"e7_flujo1")
    prueba("e7_filtro",(U,dict(scoring_index=2,k=5)))
    prueba("e7_wrapper",(Wr,dict(method_index=2,n_features=5,**V)),"e7_flujo2","e7_test")
    prueba("e7_embebida",(Em,dict(regression_estimator="random_forest",threshold_mode=1,limit_max_features=True,max_features=5,**V)))
    prueba("r7",(Wr,dict(method_index=2,n_features=3,**V)))
if ej=="8":
    caso("n4_rfe","heart_disease",[I,Sc(2)],Wr,dict(method_index=0,n_features=5,**V))
    caso("n4_rfecv","heart_disease",[I,Sc(2)],Wr,dict(method_index=1,**V))
R["_errores"]=errores
json.dump(R,open(os.path.join(TRABAJO, f"res_{ej}.json"),"w"),ensure_ascii=False,indent=1,default=float)
print("ERRORES",len(errores)); sys.stdout.flush(); shutil.rmtree(_ini, ignore_errors=True); os._exit(1 if errores else 0)
