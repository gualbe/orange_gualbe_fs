# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gualberto Asencio Cortés
# Part of orange_gualbe_fs. See the LICENSE and NOTICE files for details.

"""Gráficos del manual con los valores reales. Va después de capturas.py: lee res_7.json."""
import json, os, tempfile, warnings; warnings.filterwarnings("ignore")
TRABAJO = os.environ.get("MANUAL_TRABAJO") or os.path.join(tempfile.gettempdir(), "manual_orange_gualbe_fs")
IMG = os.path.join(TRABAJO, "img")
os.makedirs(IMG, exist_ok=True)
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from Orange.data import Table; from Orange.preprocess import Impute
from sklearn.feature_selection import f_regression, RFECV
from sklearn.ensemble import RandomForestRegressor; from sklearn.linear_model import LinearRegression, LogisticRegression
plt.rcParams.update({"font.family":"Arial","font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#A0A7AF","xtick.color":"#57606A","ytick.color":"#24292F"})
AZ,VI,VE,GR,NA="#1F5F9E","#5B3A99","#1E7A4A","#C9CED4","#E08A35"
h=Table("housing"); n=[a.name for a in h.domain.attributes]; V={}
def coma(x,d): return f"{x:.{d}f}".replace(".",",")
def barras(ax,v,col,fmt,sel):
    o=np.argsort(v); ax.barh([n[i] for i in o],v[o],color=[col if n[i] in sel else GR for i in o],height=.68)
    for k,i in enumerate(o): ax.text(v[i]+v.max()*.012,k,fmt(v[i]),va="center",fontsize=9.5,color="#24292F",zorder=5,bbox=dict(fc="white",ec="none",pad=.8))
    ax.set_xlim(0,v.max()*1.12); ax.tick_params(length=0); ax.xaxis.set_visible(False); ax.spines["bottom"].set_visible(False)
f,p=f_regression(h.X,h.Y); V["F"]=dict(zip(n,f)); V["p_max"]=float(p.max())
fig,ax=plt.subplots(figsize=(6.6,3.9)); barras(ax,f,AZ,lambda x:f"{x:.0f}",("LSTAT","RM","PTRATIO")); fig.tight_layout(); fig.savefig(os.path.join(IMG, "g_f.png"),dpi=220); 
rf=RandomForestRegressor(n_estimators=100,random_state=0).fit(h.X,h.Y).feature_importances_; V["rf"]=dict(zip(n,rf)); V["rf_media"]=rf.mean(); V["rf_mediana"]=np.median(rf)
fig,ax=plt.subplots(figsize=(6.6,4.1)); barras(ax,rf,VE,lambda x:coma(x,3),("LSTAT","RM"))
ax.axvline(rf.mean(),color=NA,ls="--",lw=1.8); ax.text(rf.mean()+.008,1.2,f"media = {coma(rf.mean(),3)}",color="#9A5313",fontsize=10.5,fontweight="bold"); fig.tight_layout(); fig.savefig(os.path.join(IMG, "g_rf.png"),dpi=220)
c=np.abs(LinearRegression().fit(h.X,h.Y).coef_); X=(h.X-h.X.mean(0))/h.X.std(0); d=np.abs(LinearRegression().fit(X,h.Y).coef_); V["crudo"]=dict(zip(n,c)); V["norm"]=dict(zip(n,d))
fig,(a,b)=plt.subplots(1,2,figsize=(8.4,4.1)); barras(a,c,VE,lambda x:coma(x,2),("CHAS","NOX","RM")); a.set_title("Datos originales",fontsize=12,fontweight="bold",loc="left"); barras(b,d,VE,lambda x:coma(x,2),("NOX","RM","DIS","RAD","TAX","PTRATIO","LSTAT")); b.set_title("Datos normalizados",fontsize=12,fontweight="bold",loc="left"); 
for q,v in((a,c),(b,d)): q.axvline(v.mean(),color=NA,ls="--",lw=1.6)
fig.tight_layout(w_pad=3); fig.savefig(os.path.join(IMG, "g_escalas.png"),dpi=220)
hd=Impute()(Table("heart_disease")); r=RFECV(LogisticRegression(max_iter=1000),cv=5).fit(hd.X,hd.Y); m=r.cv_results_["mean_test_score"]; V["rfecv"]=list(m); V["rfecv_n"]=int(r.n_features_)
fig,ax=plt.subplots(figsize=(6.6,3.1)); x=range(1,14); ax.plot(x,m*100,color=VI,marker="o",ms=5,lw=2); k=r.n_features_; ax.plot([k],[m[k-1]*100],"o",ms=12,color=VI); ax.annotate(f"{k} atributos: {coma(m[k-1]*100,1)} %",(k,m[k-1]*100),xytext=(0,12),textcoords="offset points",ha="center",fontweight="bold",color=VI)
ax.set_xticks(list(x)); ax.set_yticks([70,75,80,85]); ax.set_xlabel("Número de atributos"); ax.set_ylabel("Exactitud media (%)"); ax.set_ylim(m.min()*100-1.5,m.max()*100+2.2); ax.grid(axis="y",color="#E6E9EC"); ax.tick_params(length=0); fig.tight_layout(); fig.savefig(os.path.join(IMG, "g_rfecv.png"),dpi=220)
R=json.load(open(os.path.join(TRABAJO, "res_7.json"))); L=[("Sin selección (13)","e7_todos",GR),("Wrapper SFS (5)","e7_wrapper",VI),("Filtro K mejores (5)","e7_filtro",AZ),("Embebida, bosque (5)","e7_embebida",VE)]
fig,ax=plt.subplots(figsize=(6.6,2.4)); 
for i,(t,k,co) in enumerate(reversed(L)): v=R[k]["punt"]["R2"]; ax.barh(t,v,color=co,height=.62); ax.text(v+.01,i,coma(v,3),va="center",fontweight="bold")
ax.set_xlim(0,.85); ax.tick_params(length=0); ax.xaxis.set_visible(False); ax.spines["bottom"].set_visible(False); fig.tight_layout(); fig.savefig(os.path.join(IMG, "g_r2.png"),dpi=220)
# El icono de la categoría, para la portada
from AnyQt.QtCore import QRectF, Qt; from AnyQt.QtGui import QColor, QImage, QPainter, QPen; from AnyQt.QtSvg import QSvgRenderer
im=QImage(640,640,QImage.Format_ARGB32); im.fill(Qt.transparent); q=QPainter(im); q.setRenderHint(QPainter.Antialiasing)
q.setBrush(QColor("#FFCFA0")); q.setPen(QPen(QColor(NA),12)); q.drawEllipse(QRectF(10,10,620,620))
QSvgRenderer(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../orangecontrib/orange_gualbe_fs/widgets/icons/category.svg")).render(q,QRectF(110,110,420,420)); q.end(); im.save(os.path.join(IMG,"icono.png"))
json.dump(V,open(os.path.join(TRABAJO, "valores.json"),"w"),indent=1,default=float)
