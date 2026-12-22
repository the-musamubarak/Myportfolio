"""Life-cycle emissions of an electric and a petrol car on African grids.
Run: python model.py   (needs pandas, numpy, matplotlib)"""
import json, os
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "data")

# Inputs. All from ICCT (Bieker, 2021), China "A" segment, unless stated.
KWH, LITRES = 20.4, 7.9                 # per 100 km, real world; kWh includes charging losses
WTT, TTW = 0.69, 2.24                   # kg CO2e per litre: production, combustion
MASS = 1.281                            # tonnes
GL_EV, GL_ICE = 4.7 * MASS, 5.2 * MASS  # t CO2e, car without battery
BATT_KWH, BATT_EF = 52.9, 68            # kWh, kg CO2e per kWh
MNT_EV, MNT_ICE = 4, 5                  # g CO2e per km
LIFE, KM_YR = 165_000, 11_000           # km (ICCT, India)
SOLAR, HYDRO = 48, 24                   # g CO2e per kWh (IPCC AR5, used by Ember)
GEN_EFF = 0.20                          # petrol generator efficiency: assumption
MJ_L = 2.24e3 / 70.9                    # MJ per litre, implied by ICCT tables A.9 and A.10
USED_L = 11.0                           # L/100 km, older used car: assumption

def ev(plug, kwh=KWH, bk=BATT_KWH, bf=BATT_EF, life=LIFE):
    """g/km by stage. plug = g CO2e per kWh delivered to the socket."""
    return dict(car=GL_EV*1e6/life, battery=bk*bf*1e3/life, maintenance=MNT_EV, energy=kwh/100*plug)
def ice(l=LITRES, wtw=WTT+TTW, life=LIFE, made=GL_ICE):
    return dict(car=made*1e6/life, battery=0, maintenance=MNT_ICE, energy=l/100*wtw*1e3)
tot = lambda d: sum(d.values())

g = pd.read_csv(f"{D}/grid_intensity.csv"); l = pd.read_csv(f"{D}/grid_losses.csv")
n = g[g.iso_code == "NGA"].set_index("year")
CI = n.carbon_intensity_elec[2025]; LOSS = l[(l.iso_code == "NGA")].set_index("year").loss_pct[2024]/100
x = n.loc[2025]
GAS = (CI - x.hydro_share_elec/100*HYDRO - x.solar_share_elec/100*SOLAR)/(x.gas_share_elec/100)
GEN = 3.6/(GEN_EFF*MJ_L)*(WTT+TTW)*1e3
PLUG = dict(grid=CI/(1-LOSS), gas=GAS/(1-LOSS), generator=GEN, solar=SOLAR)
S = {"petrol": ice(), **{k: ev(v) for k, v in PLUG.items()}}
P = tot(ice())
fixed = tot(ev(0)); BE_PLUG = (P-fixed)/(KWH/100)
def payback(up_ice, run_ice, plug):
    d = run_ice-(KWH/100*plug+MNT_EV); return (GL_EV*1e6+BATT_KWH*BATT_EF*1e3-up_ice)/d if d > 0 else None
run_new = LITRES/100*(WTT+TTW)*1e3+MNT_ICE; run_used = USED_L/100*(WTT+TTW)*1e3+MNT_ICE
R = dict(grid_intensity=CI, loss=LOSS, gas_factor=GAS, generator_g_per_kwh=GEN, plug=PLUG,
  totals={k: tot(v) for k, v in S.items()}, stages=S, saving={k: 1-tot(v)/P for k, v in S.items()},
  breakeven_plug=BE_PLUG, breakeven_grid_at_ng_losses=BE_PLUG*(1-LOSS),
  breakeven_generator_share=(BE_PLUG-PLUG["grid"])/(GEN-PLUG["grid"]),
  payback_new={k: payback(GL_ICE*1e6, run_new, v) for k, v in PLUG.items()},
  payback_used={k: payback(0, run_used, v) for k, v in PLUG.items()},
  used=dict(run=run_used, life_total=run_used, ev_saving=1-tot(S["grid"])/run_used),
  validation_icct_petrol=tot(ice(life=285_000)))

# One-at-a-time ranges, also used in the simulation (triangular: low, central, high)
RNG = dict(intensity=(412, CI, GAS), loss=(.10, LOSS, .30), kwh=(15.9, KWH, 24.5), litres=(6.8, LITRES, 11.0),
           wtw=(2.79, WTT+TTW, 3.22), batt_kwh=(40, BATT_KWH, 70), batt_ef=(51, BATT_EF, 72), life=(120_000, LIFE, 285_000))
def saving(intensity=CI, loss=LOSS, kwh=KWH, litres=LITRES, wtw=WTT+TTW, batt_kwh=BATT_KWH, batt_ef=BATT_EF, life=LIFE):
    e = GL_EV*1e6/life+batt_kwh*batt_ef*1e3/life+MNT_EV+kwh/100*intensity/(1-loss)
    i = GL_ICE*1e6/life+MNT_ICE+litres/100*wtw*1e3
    return 1-e/i, i-e
R["sensitivity"] = {k: [float(saving(**{k: v[0]})[0]), float(saving(**{k: v[2]})[0])] for k, v in RNG.items()}
R["worst"] = float(saving(**{k: (v[0] if k in ("litres","wtw","life") else v[2]) for k, v in RNG.items()})[0])
R["best"] = float(saving(**{k: (v[2] if k in ("litres","wtw","life") else v[0]) for k, v in RNG.items()})[0])
rng = np.random.default_rng(2026); N = 100_000
mc, mcg = saving(**{k: rng.triangular(*v, N) for k, v in RNG.items()})
R["mc"] = dict(n=N, median=float(np.median(mc)), p5=float(np.quantile(mc,.05)), p95=float(np.quantile(mc,.95)),
               positive=float((mc > 0).mean()), g_median=float(np.median(mcg)), g_p5=float(np.quantile(mcg,.05)), g_p95=float(np.quantile(mcg,.95)))

# Countries: latest year. Losses missing or above 35% are replaced by the African median.
c = g.sort_values("year").groupby("iso_code").tail(1).merge(l.sort_values("year").groupby("iso_code").tail(1)[["iso_code","loss_pct"]], how="left", on="iso_code")
med = c.loc[c.loss_pct <= 35, "loss_pct"].median(); c["loss_filled"] = ~(c.loss_pct <= 35)
c.loc[c.loss_filled, "loss_pct"] = med
c = c[c.carbon_intensity_elec > 0].copy()          # Central African Republic is reported as 0
c["plug"] = c.carbon_intensity_elec/(1-c.loss_pct/100)
c["ev_total"] = [tot(ev(p)) for p in c.plug]; c["saving_pct"] = 100*(1-c.ev_total/P)
c = c.sort_values("ev_total"); c.to_csv(f"{D}/results_by_country.csv", index=False, float_format="%.4f")
R["countries"] = dict(n=len(c), median_loss=med, filled=int(c.loss_filled.sum()), cleaner=int((c.ev_total < P).sum()),
   over50=int((c.saving_pct >= 50).sum()), under25=int((c.saving_pct < 25).sum()), median_saving=float(c.saving_pct.median()),
   nigeria_rank=int((c.iso_code == "NGA").to_numpy().argmax()+1))
R["trend"] = {int(y): tot(ev(v/(1-LOSS))) for y, v in n.carbon_intensity_elec.items()}
if __name__ == "__main__":
    json.dump(R, open(f"{D}/results.json", "w"), indent=1); print(json.dumps({k: v for k, v in R.items() if k != "trend"}, indent=1))
    print({y: round(R["trend"][y]) for y in (2000, 2014, 2024, 2025)}); print(c[["country","year","loss_pct","loss_filled","ev_total","saving_pct"]].round(1).to_string(index=False))
