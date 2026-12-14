"""Análisis principal sobre semielasticidades (efecto de +1 p.p. de inmigrantes sobre el salario nativo, en %)."""
import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd, statsmodels.api as sm, json
from prep import data_semi, data_ela, data_all

EUROPA = ["france","germany","the uk","norway","italy","greece","denmark","the netherlands","ireland","austria","spain"]

def study_means(d):
    g = d.groupby("p_id").e_beta.mean()
    m, se = g.mean(), g.std(ddof=1)/np.sqrt(len(g))
    return m, m-1.96*se, m+1.96*se, len(g)

def wls(d, xcols=(), w="ivar", cluster=True):
    d = d[d.e_se.notna() & (d.e_se>0)].copy()
    X = sm.add_constant(d[list(xcols)].values, has_constant="add") if xcols else np.ones((len(d),1))
    wt = 1/d.e_se**2
    if w == "ivar_study": wt = wt/d.groupby("p_id").e_id.transform("count")
    m = sm.WLS(d.e_beta.values, X, weights=wt.values)
    r = m.fit(cov_type="cluster", cov_kwds={"groups": d.p_id.values}) if cluster else m.fit()
    r.ci = np.asarray(r.conf_int()); r.b = np.asarray(r.params); r.p = np.asarray(r.pvalues)
    return r, d

def summary_block(d, label):
    out = {"grupo": label, "n_est": len(d), "n_estudios": d.p_id.nunique(),
           "media_simple": d.e_beta.mean(), "mediana": d.e_beta.median()}
    m, lo, hi, k = study_means(d)
    out.update(media_por_estudio=m, mpe_lo=lo, mpe_hi=hi)
    ds = d[d.e_se.notna() & (d.e_se>0)]
    if ds.p_id.nunique() >= 5:
        r,_ = wls(ds); out.update(fe_wls=r.b[0], fe_lo=r.ci[0][0], fe_hi=r.ci[0][1])
        ds2 = ds.assign(se=ds.e_se, se2=ds.e_se**2)
        r,_ = wls(ds2, ["se"]); out.update(pet=r.b[0], pet_lo=r.ci[0][0], pet_hi=r.ci[0][1],
                                         fat=r.b[1], fat_p=r.p[1])
        r,_ = wls(ds2, ["se2"]); out.update(peese=r.b[0], peese_lo=r.ci[0][0], peese_hi=r.ci[0][1])
        # regla condicional PET-PEESE (Stanley y Doucouliagos, 2014)
        out["pet_peese"] = out["peese"] if (out["pet_lo"]>0 or out["pet_hi"]<0) else out["pet"]
        # WAAP: estimaciones con potencia adecuada (SE < |FE|/2.8)
        thr = abs(out["fe_wls"])/2.8
        wa = ds[ds.e_se < thr]
        out["waap_n"] = len(wa); out["waap_estudios"] = wa.p_id.nunique()
        if wa.p_id.nunique() >= 2:
            r,_ = wls(wa); out["waap"] = r.b[0]
    return out

if __name__ == "__main__":
    s = data_semi()
    s["region"] = np.where(s.e_country=="the us","EE. UU.",
                  np.where(s.e_country.isin(EUROPA),"Europa",
                  np.where(s.e_country=="several","Varios países","Resto")))
    s["metodo"] = np.where(s.e_estimator=="ols","MCO",
                  np.where((s.e_estimator=="iv-2sls")&(s.e_shiftshare_esti==1),"VI shift-share",
                  np.where(s.e_estimator=="iv-2sls","VI otro instrumento","Otro")))
    s["enfoque"] = s.e_approach.map({"pure spatial":"Espacial (efecto total)","national skill-cell":"Celdas de cualificación",
                                      "mixture":"Mixto","other":"Otro"})
    s["cualif_nativos"] = s.e_wage_skill.map({"all":"Todos","low":"Baja","medium":"Media","high":"Alta"})
    s["experimento"] = np.where(s.p_nat_exp==1,"Experimento natural","Resto")
    s["formato_limpio"] = s.e_immig_format.isin(["share","rate"])
    s.to_csv("../resultados/datos_semielasticidades.csv", index=False)

    rows = [summary_block(s, "Total")]
    rows.append(summary_block(s[s.formato_limpio], "Total (solo cuota o tasa)"))
    rows.append(summary_block(s[s.e_baseline==1], "Solo estimación principal de cada estudio"))
    for var in ["metodo","enfoque","region","e_period","cualif_nativos","experimento"]:
        for k, g in s.groupby(var):
            rows.append(summary_block(g, f"{var}: {k}"))
    t = pd.DataFrame(rows)
    t.to_csv("../resultados/tabla_ponderada_estimaciones.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 30)
    cols = ["grupo","n_est","n_estudios","media_simple","mediana","media_por_estudio","fe_wls","pet","pet_lo","pet_hi","fat","fat_p","peese","pet_peese","waap","waap_n"]
    print(t[cols].round(3).to_string())
