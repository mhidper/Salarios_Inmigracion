"""Estimaciones robustas: una estimación por estudio + efectos aleatorios; sesgo de publicación con varias variantes."""
import sys; sys.path.insert(0,'.')
import pandas as pd, numpy as np, statsmodels.api as sm
s = pd.read_csv("../resultados/datos_semielasticidades.csv")
s = s[s.e_se > 0]

def re_dl(y, v):
    w = 1/v; fe = (w*y).sum()/w.sum(); Q = (w*(y-fe)**2).sum(); k = len(y)
    C = w.sum() - (w**2).sum()/w.sum(); tau2 = max(0, (Q-(k-1))/C)
    wr = 1/(v+tau2); re = (wr*y).sum()/wr.sum(); se = np.sqrt(1/wr.sum())
    return re, re-1.96*se, re+1.96*se, tau2

def one_per_study(d):
    rows = []
    for pid, g in d.groupby("p_id"):
        b = g[g.e_baseline == 1]
        if len(b): r = b.iloc[b.e_se.values.argmin()]
        else:
            med = g.e_beta.median(); r = g.iloc[(g.e_beta-med).abs().values.argmin()]
        rows.append(r)
    return pd.DataFrame(rows)

def egger(one, tau2=0.0):
    """PET con pesos de efectos aleatorios: beta = b0 + b1*se."""
    X = sm.add_constant(one.e_se.values)
    r = sm.WLS(one.e_beta.values, X, weights=1/(one.e_se.values**2 + tau2)).fit(cov_type="HC1")
    X2 = sm.add_constant(one.e_se.values**2)
    r2 = sm.WLS(one.e_beta.values, X2, weights=1/(one.e_se.values**2 + tau2)).fit(cov_type="HC1")
    return r, r2

def block(d, lab):
    one = one_per_study(d); k = len(one)
    o = {"grupo": lab, "estudios": k, "estimaciones": len(d),
         "mediana_estudios": one.e_beta.median(), "media_estudios": d.groupby("p_id").e_beta.mean().median()}
    if k >= 5:
        re, lo, hi, tau2 = re_dl(one.e_beta.values, one.e_se.values**2)
        o.update(ea=re, ea_lo=lo, ea_hi=hi)
        r, r2 = egger(one, tau2)
        b, p = np.asarray(r.params), np.asarray(r.pvalues); ci = np.asarray(r.conf_int())
        o.update(pet=b[0], pet_lo=ci[0][0], pet_hi=ci[0][1], fat=b[1], fat_p=p[1])
        o["peese"] = np.asarray(r2.params)[0]
        o["corregido"] = o["peese"] if (ci[0][0] > 0 or ci[0][1] < 0) else o["pet"]
        o["neg_sig"] = (one.e_beta/one.e_se < -1.96).mean(); o["pos_sig"] = (one.e_beta/one.e_se > 1.96).mean()
    return o

if __name__ == "__main__":
    rows = [block(s, "Total"), block(s[s.formato_limpio], "Total (solo cuota o tasa)")]
    for var in ["metodo", "enfoque", "region", "e_period", "cualif_nativos", "experimento"]:
        for k, g in s.groupby(var):
            if g.p_id.nunique() >= 5: rows.append(block(g, f"{var}: {k}"))
    t = pd.DataFrame(rows); t.to_csv("../resultados/tabla_robusta_por_estudio.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(t.round(3).to_string())
    # dejar-uno-fuera en efectos aleatorios
    one = one_per_study(s)
    loo = [re_dl(one[one.p_id != p].e_beta.values, one[one.p_id != p].e_se.values**2)[0] for p in one.p_id]
    print("leave-one-out EA: min %.4f max %.4f" % (min(loo), max(loo)))
    one.to_csv("../resultados/una_por_estudio.csv", index=False)
