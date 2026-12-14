import pandas as pd, numpy as np, statsmodels.api as sm
from statsmodels.stats.meta_analysis import combine_effects
from robust import one_per_study
s = pd.read_csv("../resultados/datos_semielasticidades.csv"); s = s[s.e_se > 0]
s = s[s.region.isin(["Europa","EE. UU."])]
one = one_per_study(s)
print("Mezcla de métodos por región (una estimación por estudio):")
for v in ["metodo","enfoque","e_period","cualif_nativos","experimento"]:
    print(pd.crosstab(one[v], one.region, normalize="columns").round(2), "\n")
print("Media del periodo muestral:", one.groupby("region").e_mid_year.median())
# meta-regresión con pesos de efectos aleatorios
tau2 = combine_effects(one.e_beta.values, one.e_se.values**2, method_re="dl").tau2
one["eu"] = (one.region=="Europa").astype(int)
one["ss"] = (one.metodo=="VI shift-share").astype(int)
one["iv_otro"] = (one.metodo=="VI otro instrumento").astype(int)
one["celdas"] = (one.enfoque=="Celdas de cualificación").astype(int)
one["post2007"] = (one.e_period=="después de 2007").astype(int)
one["baja"] = (one.cualif_nativos=="Baja").astype(int)
for cols in [["eu"], ["eu","ss","iv_otro","celdas"], ["eu","ss","iv_otro","celdas","post2007","baja","se"]]:
    o = one.assign(se=one.e_se)
    X = sm.add_constant(o[cols].astype(float))
    r = sm.WLS(o.e_beta, X, weights=1/(o.e_se**2+tau2)).fit(cov_type="HC1")
    print(cols, "→ coef Europa = %.3f (p = %.3f), n = %d" % (r.params["eu"], r.pvalues["eu"], len(o)))
