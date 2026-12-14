"""Verificación independiente: no importa prep.py ni robust.py."""
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.meta_analysis import combine_effects
import statsmodels.api as sm
D = pd.read_stata(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"..","datos","dataset.dta"), convert_categoricals=False)
print("filas brutas", len(D), "estudios", D.p_id.nunique())

# --- preparación reescrita ---
d = D[D.e_beta.notna()].copy()
m = d.e_tstat.isna() & d.e_se.isna() & d.e_pvalue.isna()
t = d.e_tstat.copy(); t[t.isna()] = (d.e_beta/d.e_se).abs()[t.isna()]
se = d.e_se.where(d.e_se != 0)
se = se.fillna((d.e_beta/t).abs()); se = se.where(se != 0)
d["se"] = se
d = d[~(d.se > 100)]
def grubbs(v):
    v = v.astype(float).copy(); out = []
    while len(v) > 2:
        n = len(v); z = (v - v.mean()).abs()/v.std(ddof=1)
        tc = stats.t.ppf(1-0.05/(2*n), n-2); g = (n-1)/np.sqrt(n)*np.sqrt(tc**2/(n-2+tc**2))
        if z.max() > g: out.append(z.idxmax()); v = v.drop(z.idxmax())
        else: break
    return out
for ty in ["ela","semi"]:
    d.loc[grubbs(d.loc[d.e_beta_type==ty,"e_beta"]), "e_beta"] = np.nan
semi = np.where(d.e_beta_type=="semi", d.e_beta, np.where(d.e_beta_type=="ela", d.e_beta/d.e_val_immig, np.nan))
s = d.assign(b=semi); s = s[s.b.notna()]
s.loc[grubbs(s.b), "b"] = np.nan; s = s[s.b.notna()]
print("SEMI: N", len(s), "estudios", s.p_id.nunique(), "media", round(s.b.mean(),4))
s = s[s.se.notna() & (s.se>0)]
print("SEMI con SE: N", len(s), "estudios", s.p_id.nunique())

# --- una por estudio (misma regla, reescrita) ---
def una(g):
    rows=[]
    for pid, x in g.groupby("p_id"):
        bl = x[x.e_baseline==1]
        rows.append(bl.loc[bl.se.idxmin()] if len(bl) else x.loc[(x.b-x.b.median()).abs().idxmin()])
    return pd.DataFrame(rows)
def re(g, meth="dl"):
    o = una(g); r = combine_effects(o.b.values, o.se.values**2, method_re=meth)
    ci = r.conf_int(use_t=False)[1] if meth=="dl" else (np.nan, np.nan)
    return r.mean_effect_re, ci[0], ci[1], len(o)
EU = ["france","germany","the uk","west germany","norway","italy","greece","denmark","the netherlands","ireland","austria","spain"]
s["reg"] = np.where(s.e_country=="the us","US", np.where(s.e_country.isin(EU),"EU", np.where(s.e_country=="several","SEV","ROW")))
print("\nTOTAL", [round(x,3) for x in re(s)], "PM", round(re(s,"pm")[0],3))
for sk in ["low","high"]:
    print("cualif", sk, [round(x,3) for x in re(s[s.e_wage_skill==sk])])
for rg in ["EU","US"]:
    print("region", rg, [round(x,3) for x in re(s[s.reg==rg])])
    for sk in ["low","high"]:
        print("   ", rg, sk, [round(x,3) for x in re(s[(s.reg==rg)&(s.e_wage_skill==sk)])])
ss = s[(s.e_estimator=="iv-2sls") & (s.e_shiftshare==1)]
print("shift-share", [round(x,3) for x in re(ss)])
print("MCO", [round(x,3) for x in re(s[s.e_estimator=="ols"])])
# FAT/PET con pesos EA
def pet(g):
    o = una(g); r = combine_effects(o.b.values, o.se.values**2, method_re="dl"); tau2 = r.tau2
    f = sm.WLS(o.b.values, sm.add_constant(o.se.values), weights=1/(o.se.values**2+tau2)).fit(cov_type="HC1")
    return np.round(f.params,3), np.round(f.pvalues,3)
print("PET total", pet(s), "PET US", pet(s[s.reg=="US"]))
# peso FE
w = 1/s.se**2; print("peso Mouw 2016:", round(w[s.p_id==52].sum()/w.sum(),3), s.loc[s.p_id==52,"p_author1"].iloc[0])

# --- UNIDADES: estudios cuya variable de inmigración está en % (valor medio > 1) ---
pct = d.groupby("p_id").e_val_immig.max()
bad = pct[pct > 1].index.tolist()
print("\nestudios con e_val_immig>1:", bad)
print("TOTAL sin esos estudios", [round(x,3) for x in re(s[~s.p_id.isin(bad)])])
print("baja cualif sin esos", [round(x,3) for x in re(s[(~s.p_id.isin(bad))&(s.e_wage_skill=="low")])])
print("EU baja sin esos", [round(x,3) for x in re(s[(~s.p_id.isin(bad))&(s.e_wage_skill=="low")&(s.reg=="EU")])])
