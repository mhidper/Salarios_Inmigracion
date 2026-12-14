import pandas as pd, numpy as np
from statsmodels.stats.meta_analysis import combine_effects
from robust import one_per_study, re_dl, egger
s = pd.read_csv("../resultados/datos_semielasticidades.csv"); s = s[s.e_se > 0]
rows = []
for reg in ["Europa", "EE. UU.", "Resto"]:
    for sk in ["Baja", "Alta", "Todos"]:
        g = s[(s.region == reg) & (s.cualif_nativos == sk)]
        k = g.p_id.nunique()
        if k < 3:
            rows.append(dict(region=reg, cualif=sk, estudios=k)); continue
        o = one_per_study(g)
        re, lo, hi, t2 = re_dl(o.e_beta.values, o.e_se.values**2)
        pm = combine_effects(o.e_beta.values, o.e_se.values**2, method_re="pm").mean_effect_re
        rows.append(dict(region=reg, cualif=sk, estudios=k, estimaciones=len(g), ea_dl=re, lo=lo, hi=hi, ea_pm=pm,
                         mediana=o.e_beta.median(), paises=", ".join(sorted(g.e_country.unique()))))
t = pd.DataFrame(rows); t.to_csv("../resultados/region_por_cualificacion.csv", index=False)
pd.set_option("display.width", 250); print(t.round(3).to_string())
e = s[(s.region == "Europa") & (s.cualif_nativos == "Baja")]
print(e.groupby(["p_author1", "p_pub_year", "e_country"]).e_beta.agg(["count", "median"]).round(3))
