"""Réplica en Python de prepare_datasets.do (Aubry, Héricourt, Marchal y Nedoncelle, 2025)."""
import numpy as np, pandas as pd
from scipy import stats

import os
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "dataset.dta")

def grubbs_flag(x, alpha=0.05):
    """Grubbs iterativo bilateral; devuelve máscara de atípicos."""
    x = pd.Series(x, dtype=float)
    flag = pd.Series(False, index=x.index)
    while True:
        v = x[~flag & x.notna()]
        n = len(v)
        if n < 3: break
        m, s = v.mean(), v.std(ddof=1)
        dev = (v - m).abs()
        G = dev.max() / s
        t = stats.t.ppf(1 - alpha / (2 * n), n - 2)
        Gc = (n - 1) / np.sqrt(n) * np.sqrt(t**2 / (n - 2 + t**2))
        if G > Gc:
            flag[dev.idxmax()] = True
        else:
            break
    return flag

def load_all():
    d = pd.read_stata(RAW, convert_categoricals=False)
    d = d[d.e_beta.notna()].copy()
    noinfo = d.e_tstat.isna() & d.e_se.isna() & d.e_pvalue.isna()
    for st, p in [("*", .05), ("**", .01), ("***", .001)]:
        d.loc[noinfo & (d.e_stars == st), "e_pvalue"] = p
    d["e_tstat"] = d.e_tstat.fillna((d.e_beta / d.e_se).abs())
    d.loc[d.e_se == 0, "e_se"] = np.nan
    d["e_se"] = d.e_se.fillna((d.e_beta / d.e_tstat).abs())
    d.loc[d.e_se == 0, "e_se"] = np.nan
    d = d[~((d.e_se > 100) & d.e_se.notna())]
    # Grubbs por tipo (ela y semi)
    for ty in ["ela", "semi"]:
        idx = d.e_beta_type == ty
        f = grubbs_flag(d.loc[idx, "e_beta"])
        d.loc[f[f].index, "e_beta"] = np.nan
    d["e_country"] = d.e_country.replace({"west germany": "germany"})
    d["e_anglo"] = d.e_country.isin(["the us", "the uk", "australia", "canada"]).astype(float)
    d.loc[d.e_country == "several", "e_anglo"] = np.nan
    dev = ["colombia", "costa rica", "malaysia", "peru", "south africa", "thailand"]
    d["e_dvping"] = d.e_country.isin(dev).astype(float)
    d.loc[d.e_country == "several", "e_dvping"] = np.nan
    lead = ["american economic review", "journal of political economy", "review of economic studies",
            "quarterly journal of economics", "journal of the european economic association",
            "journal of labor economics", "economic journal", "european economic review",
            "journal of economic geography", " journal of population economics",
            "journal of economic history", "journal of health economics", "world development"]
    d["p_lead_j"] = d.p_pub_source.isin(lead).astype(int)
    d["e_mid_year"] = (d.e_year_min + d.e_year_max) / 2
    d["e_period"] = np.where(d.e_mid_year >= 2007, "después de 2007",
                     np.where(d.e_mid_year >= 1973, "1973-2007", "antes de 1973"))
    d["e_resid_wage"] = (d.e_resid_wage == "yes").astype(int)
    d["p_cross"] = (d.p_data_stru == "cross-section").astype(int)
    d.loc[d.e_shiftshare.isna() & (d.e_estimator == "iv-2sls"), "e_shiftshare"] = 0
    d["e_shiftshare_esti"] = np.where(d.e_estimator == "iv-2sls", d.e_shiftshare, 0)
    return d

def finish(d):
    d = d[d.e_beta.notna()].copy()
    d["nr_e"] = d.groupby("p_id").e_id.transform("max")
    return d

def data_all():
    return finish(load_all())

def data_semi():
    d = load_all()
    t = np.where(d.e_beta_type == "semi", d.e_beta,
         np.where(d.e_beta_type == "ela", d.e_beta / d.e_val_immig, np.nan))
    d["e_beta"] = t
    d = d[d.e_beta.notna()].copy()
    f = grubbs_flag(d.e_beta)
    d.loc[f, "e_beta"] = np.nan
    return finish(d)

def data_ela():
    d = load_all()
    t = np.where(d.e_beta_type == "ela", d.e_beta, np.nan)
    t = np.where(np.isnan(t), d.e_reported_elasticity, t)
    t = np.where(np.isnan(t) & (d.e_beta_type == "semi"), d.e_beta * d.e_val_immig, t)
    d["e_beta"] = t
    d = d[d.e_beta.notna()].copy()
    d = d[(d.e_beta <= 3) & (d.e_beta >= -3)]
    f = grubbs_flag(d.e_beta)
    d.loc[f, "e_beta"] = np.nan
    return finish(d)
