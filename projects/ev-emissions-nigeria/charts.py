"""Draws the six figures. Run: python charts.py"""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import model as m
B,O,A,Y,G,INK,MUT = "#257de0","#f47230","#00b894","#f2a600","#b9bec6","#1c2430","#5a6472"
plt.rcParams.update({"font.family":["Liberation Sans","DejaVu Sans"],"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#c9ced6",
 "axes.labelcolor":MUT,"xtick.color":MUT,"ytick.color":MUT,"text.color":INK,"axes.grid":True,"grid.color":"#e8ebef","axes.axisbelow":True,"figure.dpi":200})
def save(f,name): f.tight_layout(); f.savefig(f"{m.H}/charts/{name}.png",dpi=200,facecolor="white"); plt.close(f)

n=m.n.carbon_intensity_elec
f,a=plt.subplots(figsize=(6.5,3.2)); a.plot(n.index,n.values,color=B,lw=2); a.set_ylim(0,620); a.set_xlim(2000,2026.5); a.grid(axis="x",visible=False)
for y,dy in ((2000,-14),(2014,8),(2025,-15)): a.plot(y,n[y],"o",color=B,ms=6); a.annotate(f"{n[y]:.0f}",(y,n[y]),xytext=(0,dy),textcoords="offset points",ha="left" if y==2000 else "center",fontweight="bold")
a.set_ylabel("g CO₂e per kWh generated"); save(f,"fig1_grid_trend")

names=[("petrol","Petrol car"),("generator","EV, petrol generator"),("gas","EV, gas power only"),("grid","EV, 2025 grid"),("solar","EV, solar")]
f,a=plt.subplots(figsize=(6.5,3.3)); parts=[("car","Car manufacture",G),("battery","Battery manufacture",Y),("maintenance","Maintenance",A),("energy","Fuel or electricity",B)]
order=names[::-1]
for i,(k,_) in enumerate(order):
    left=0
    for p,lab,c in parts: v=m.S[k][p]; a.barh(i,v,left=left,color=c,height=.6,edgecolor="white",lw=1.2); left+=v
    a.text(left+5,i,f"{left:.0f}",va="center",fontweight="bold")
a.set_yticks(range(5),[t for _,t in order]); a.tick_params(axis="y",length=0,labelcolor=INK); a.grid(axis="y",visible=False); a.set_xlim(0,450); a.set_xlabel("g CO₂e per km over the life of the car")
f.legend(handles=[plt.Rectangle((0,0),1,1,color=c) for *_,c in parts],labels=[l for _,l,_ in parts],ncol=4,loc="upper center",frameon=False,fontsize=8.5,columnspacing=1.2,handlelength=1)
f.subplots_adjust(top=.88); f.tight_layout(rect=(0,0,1,.93)); f.savefig(f"{m.H}/charts/fig2_life_cycle.png",dpi=200,facecolor="white"); plt.close(f)

km=np.linspace(0,m.LIFE,200); f,a=plt.subplots(figsize=(6.5,3.6))
bev0=(m.GL_EV*1e6+m.BATT_KWH*m.BATT_EF*1e3)/1e6
L=[("New petrol car",m.GL_ICE,m.run_new,O,"-"),("EV, 2025 grid",bev0,m.KWH/100*m.PLUG["grid"]+4,B,"-"),("EV, solar",bev0,m.KWH/100*m.PLUG["solar"]+4,A,"-")]
for t,s,r,c,ls in L: y=s+r*km/1e6; a.plot(km/1e3,y,color=c,lw=2,ls=ls); a.text(167,y[-1],t,va="center",fontsize=9)
pb=m.R["payback_new"]["grid"]; yp=m.GL_ICE+m.run_new*pb/1e6; a.plot(pb/1e3,yp,"o",color=INK,ms=6,zorder=5); a.annotate(f"EV breaks even\nat {pb/1e3:.0f},000 km",(pb/1e3,yp),xytext=(-18,42),textcoords="offset points",fontsize=9,arrowprops=dict(arrowstyle="-",color=MUT))
a.set_xlim(0,205); a.set_xticks(range(0,166,30)); a.set_ylim(0,50); a.set_xlabel("Distance driven (thousand km)"); a.set_ylabel("Total emissions (tonnes CO₂e)"); save(f,"fig3_payback")

lab=dict(intensity="Grid carbon intensity\n(412 to 653 g/kWh)",loss="Grid losses\n(10% to 30%)",kwh="EV electricity use\n(15.9 to 24.5 kWh/100 km)",litres="Petrol use\n(6.8 to 11 L/100 km)",wtw="Petrol emissions\n(2.79 to 3.22 kg/L)",batt_kwh="Battery size\n(40 to 70 kWh)",batt_ef="Battery manufacture\n(51 to 72 kg/kWh)",life="Lifetime distance\n(120,000 to 285,000 km)")
s=sorted(m.R["sensitivity"].items(),key=lambda x:abs(x[1][1]-x[1][0])); base=m.R["saving"]["grid"]*100
f,a=plt.subplots(figsize=(6.5,4.4))
for i,(k,(lo,hi)) in enumerate(s):
    for v,c in ((lo*100,G),(hi*100,B)): a.barh(i,v-base,left=base,color=c,height=.55); a.text(v+(.7 if v>base else -.7),i,f"{v:.0f}%",va="center",ha="left" if v>base else "right",fontsize=8.5)
a.axvline(base,color=INK,lw=1); a.set_yticks(range(8),[lab[k] for k,_ in s],fontsize=8.5); a.tick_params(axis="y",length=0,labelcolor=INK); a.grid(axis="y",visible=False); a.set_xlim(15,60); a.set_xlabel(f"EV saving against the petrol car (%). Central case: {base:.0f}%")
f.legend(handles=[plt.Rectangle((0,0),1,1,color=c) for c in (G,B)],labels=["Input at its low value","Input at its high value"],ncol=2,loc="upper center",frameon=False,fontsize=8.5); f.tight_layout(rect=(0,0,1,.95)); f.savefig(f"{m.H}/charts/fig4_sensitivity.png",dpi=200,facecolor="white"); plt.close(f)

v=m.mc*100; q=m.R["mc"]; f,a=plt.subplots(figsize=(6.5,3)); a.hist(v,bins=np.arange(-5,70,1.5),color=B,edgecolor="white",lw=.6,weights=np.full(len(v),100/len(v)))
top=a.get_ylim()[1]
for x,t in ((q["p5"]*100,"5th percentile"),(q["median"]*100,"Median"),(q["p95"]*100,"95th percentile")): a.axvline(x,color=INK,lw=1,ls="--"); a.text(x,top*1.03,f"{t}\n{x:.0f}%",ha="center",fontsize=8.5)
a.set_ylim(0,top*1.0); a.set_xlim(0,65); a.grid(axis="x",visible=False); a.set_xlabel("EV saving against the petrol car (%)"); a.set_ylabel("Share of simulations (%)"); save(f,"fig5_simulation")

c=m.c.reset_index(drop=True); c["country"]=c.country.replace({"Democratic Republic of Congo":"DR Congo","Sao Tome and Principe":"São Tomé and Príncipe","Cote d'Ivoire":"Côte d'Ivoire"}); f,a=plt.subplots(figsize=(6.5,8.6)); y=np.arange(len(c))[::-1]
a.hlines(y,0,c.ev_total,color="#dfe3e8",lw=1.2)
a.scatter(c.ev_total[~c.loss_filled],y[~c.loss_filled],color=B,s=26,zorder=3); a.scatter(c.ev_total[c.loss_filled],y[c.loss_filled],facecolor="white",edgecolor=B,s=26,lw=1.4,zorder=3)
i=c.index[c.iso_code=="NGA"][0]; a.scatter(c.ev_total[i],y[i],color=O,s=50,zorder=4); a.text(c.ev_total[i]+6,y[i],f"{c.ev_total[i]:.0f}",va="center",fontsize=8.5,fontweight="bold")
a.axvline(m.P,color=INK,lw=1.2,ls="--"); a.text(m.P-4,y[0]+.2,f"Petrol car: {m.P:.0f}",ha="right",va="center",fontsize=8.5)
a.set_yticks(y,c.country,fontsize=7.6); a.get_yticklabels()[i].set_fontweight("bold"); a.tick_params(axis="y",length=0,labelcolor=INK); a.grid(axis="y",visible=False); a.set_ylim(-1,len(c)); a.set_xlim(0,310); a.set_xlabel("Electric car, g CO₂e per km over the life of the car")
f.legend(handles=[Line2D([],[],marker="o",ls="",color=B,ms=5),Line2D([],[],marker="o",ls="",mfc="white",mec=B,ms=5),Line2D([],[],marker="o",ls="",color=O,ms=7)],labels=["Reported grid losses","Losses estimated","Nigeria"],ncol=3,loc="upper center",frameon=False,fontsize=8.5); f.tight_layout(rect=(0,0,1,.97)); f.savefig(f"{m.H}/charts/fig6_countries.png",dpi=200,facecolor="white"); plt.close(f)
