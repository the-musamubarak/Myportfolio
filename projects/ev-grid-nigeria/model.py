"""Can Nigeria's electricity supply support electric vehicles? Calculation model.
Run from this folder: python model.py   (writes data/results.json and data/countries.csv)"""
import calendar, json
import numpy as np, pandas as pd

# --- inputs (low, main, high) ---------------------------------------------------
KM    = (4_260, 17_000, 29_595)   # km per car per year (World Bank 2013, tables 21.4-21.6)
KWH   = (15.9, 20.4, 24.5)        # kWh per 100 km at the socket, incl. charging losses (Bieker 2021)
LOSS  = (.10, .1415, .239)        # share of generation lost: author's floor; World Bank 2024; NERC 2025 upper bound
CARS  = 4_868_294                 # private vehicles, Q4 2018 (NBS)
CARS_WB, MOTO = 4_650_509, 3_322_888   # cars and motorcycles, World Bank 2013
MOTO_KM, MOTO_KWH = 7_000, (3.0, 4.0, 5.2)
GEN_GWH, AVAIL, GEN_MW = 39_208.68, 5_398.33, 4_475.88    # NERC 2025
LITRES = 7.9                      # petrol per 100 km (Bieker 2021)
PV = (3.2, 4.0, 4.8)              # kWh per kWp per day
SEED, N = 7, 100_000
nerc_upper = 1-(1-.0801)*.8277    # transmission loss and energy received but not billed (includes theft)
assert abs(nerc_upper-LOSS[2]) < .001

plug = lambda km=KM[1], k=KWH[1]: km*k/100                          # kWh per car per year at the socket
gen  = lambda km=KM[1], k=KWH[1], l=LOSS[1]: plug(km, k)/(1-l)      # kWh per car per year at the power station
twh  = GEN_GWH/1e3
R = dict(plug_kwh=plug(), day_kwh=plug()/365, gen_kwh=gen(), per_million_twh=gen()/1e3, per_million_pct=gen()/1e3/twh*100,
         per_million_mw=gen()*1e6/8760/1e3, nerc_upper_loss=nerc_upper)
R['fleet'] = [dict(share=s, evs=CARS*s/100, twh=CARS*s/100*gen()/1e9, pct=CARS*s/100*gen()/1e9/twh*100) for s in (1,5,10,25,50,100)]

# --- grid margin ------------------------------------------------------------------
m = pd.read_csv('data/nerc_monthly_2025.csv'); d = np.array([calendar.monthrange(2025, i)[1] for i in range(1, 13)])
R['check_mean_generated'] = float((m.generated_mwh_per_h*d).sum()/365); R['check_mean_available'] = float(m.available_mw.mean())
gap = m.available_mw-m.generated_mwh_per_h
R['margin_mw'] = AVAIL-GEN_MW; R['margin_twh'] = R['margin_mw']*8760/1e6; R['margin_min'] = [m.month[gap.idxmin()], float(gap.min())]; R['margin_max'] = [m.month[gap.idxmax()], float(gap.max())]
R['margin_evs'] = R['margin_twh']*1e9/gen(); R['margin_evs_worst_month'] = gap.min()*1e3*8760/gen()

# --- growth -----------------------------------------------------------------------
g = pd.read_csv('data/generation.csv'); n = g[g.country == 'Nigeria'].set_index('year')
G = n.electricity_generation
R['growth'] = dict(g2015=G[2015], g2025=G[2025], add_per_year=(G[2025]-G[2015])/10, cagr=((G[2025]/G[2015])**.1-1)*100,
    pop_cagr=((n.population[2025]/n.population[2015])**.1-1)*100, pc2015=n.per_capita_electricity[2015], pc2025=n.per_capita_electricity[2025])
R['growth']['slope'] = float(np.polyfit(range(2015, 2026), G.loc[2015:2025], 1)[0])
R['growth']['evs_per_year'] = R['growth']['add_per_year']*1e9/gen()
R['people_per_ev'] = gen()/n.per_capita_electricity[2025]

# --- one input at a time, then together ---------------------------------------------
base = R['per_million_pct']
R['sensitivity'] = {k: [gen(**{a: v[0]})/1e3/twh*100, gen(**{a: v[2]})/1e3/twh*100] for k, a, v in (('km','km',KM),('kwh','k',KWH),('loss','l',LOSS))}
r = np.random.default_rng(SEED); t = lambda x: r.triangular(*x, N)
s = gen(t(KM), t(KWH), t(LOSS))/1e3/twh*100
R['sim'] = dict(p5=np.percentile(s,5), p50=np.median(s), p95=np.percentile(s,95), hist=np.histogram(s, bins=48, range=(0,24))[0].tolist())
R['extremes'] = [gen(KM[0],KWH[0],LOSS[0])/1e3/twh*100, gen(KM[2],KWH[2],LOSS[2])/1e3/twh*100]

# --- charging pattern of one million cars (simulated; the author's assumptions) -------
kw = 3.3; hrs = np.arange(0, 48, .25); need = plug()/365/kw          # hours of charging per day
def load(start):                                                     # MW at the power station, by quarter hour
    y = np.zeros(96)
    for i in range(96):
        h = i/4+.125; y[i] = sum(((h+k >= start) & (h+k < start+need)).mean() for k in (0, 24))
    return y*kw*1e6/1e3/(1-LOSS[1])
def even(h0, h1):                                                    # charging shared equally over a window
    y = np.zeros(96); q = np.arange(96)/4; y[(q >= h0) & (q < h1) if h0 < h1 else (q >= h0) | (q < h1)] = 1
    return y/y.mean()*R['per_million_mw']
R['profile'] = dict(evening=load(r.normal(18.5, 1.5, 40_000)).tolist(), night=even(22, 6).tolist(), day=even(9, 16).tolist())
R['peak_mw'] = {k: max(v) for k, v in R['profile'].items()} | {'all_day': R['per_million_mw']}
R['evs_within_margin'] = {k: R['margin_mw']/v*1e6 for k, v in R['peak_mw'].items()}
R['need_hours'] = {str(p): plug()/365/p for p in (2.3, 3.3, 7.4)}
R['profile_check'] = {k: float(np.mean(v)) for k, v in R['profile'].items()}
# service bands: energy a car can take if supply hours fall evenly and it is parked at home 14 h a day
R['bands'] = [dict(band=b, hours=h, home_hours=h*14/24, kwh=h*14/24*2.3) for b, h in zip('ABCDE', (20,16,12,8,4))]

# --- other routes ---------------------------------------------------------------------
mt = lambda k: MOTO*MOTO_KM*k/100/(1-LOSS[1])/1e9
R['moto'] = dict(kwh=MOTO_KM*MOTO_KWH[1]/100, twh=mt(4.0), pct=mt(4.0)/twh*100, pct_range=[mt(MOTO_KWH[0])/twh*100, mt(MOTO_KWH[2])/twh*100])
R['wb_cars'] = dict(twh=CARS_WB*gen()/1e9, pct=CARS_WB*gen()/1e9/twh*100)
R['solar_kwp'] = [plug()/365/x for x in PV]
R['petrol_l'] = KM[1]*LITRES/100
R['loss_cut_to_10pct'] = dict(twh=twh*(LOSS[1]-.10), evs=twh*(LOSS[1]-.10)*1e9/plug())
R['target_13m'] = dict(twh=13e6*gen()/1e9, ratio=13e6*gen()/1e9/twh)

# --- African comparison: one EV for every 100 people -------------------------------------
c = g.dropna(subset=['electricity_generation']).sort_values('year').groupby('country').tail(1).copy()
c = c[c.electricity_generation > .01]   # Lesotho is recorded as zero in the source
c['kwh_pc'] = c.electricity_generation*1e9/c.population
c['pct'] = gen()/100/c.kwh_pc*100; c = c.sort_values('pct'); c['rank'] = range(1, len(c)+1)
c.to_csv('data/countries.csv', index=False)
R['africa'] = dict(n=len(c), rank=int(c[c.country=='Nigeria']['rank'].iloc[0]), pct=float(c[c.country=='Nigeria'].pct.iloc[0]), median=float(c.pct.median()), kwh_pc=float(c[c.country=='Nigeria'].kwh_pc.iloc[0]))
json.dump(R, open('data/results.json','w'), indent=1, default=float)
if __name__ == '__main__':
    print(json.dumps({k:v for k,v in R.items() if k!='profile'}, default=lambda x: round(float(x),3)))
    print(c[['rank','country','year','kwh_pc','pct']].round(1).to_string(index=False))
