import sys; sys.path.insert(0,'.')
import pandas as pd, numpy as np
from statsmodels.stats.meta_analysis import combine_effects
from robust import one_per_study
s=pd.read_csv("../resultados/datos_semielasticidades.csv"); s=s[s.e_se>0]
one=one_per_study(s)
r=combine_effects(one.e_beta.values, one.e_se.values**2, method_re="dl")
print("statsmodels DL RE:", r.mean_effect_re, r.conf_int(use_t=False)[1] if hasattr(r,'conf_int') else '')
r2=combine_effects(one.e_beta.values, one.e_se.values**2, method_re="pm")
print("Paule-Mandel RE:", r2.mean_effect_re)
# alternativa: estimación mediana de cada estudio (ignorando 'baseline')
alt=[]
for pid,g in s.groupby("p_id"):
    med=g.e_beta.median(); alt.append(g.iloc[(g.e_beta-med).abs().values.argmin()])
alt=pd.DataFrame(alt)
r3=combine_effects(alt.e_beta.values, alt.e_se.values**2, method_re="dl")
print("alt selection RE:", r3.mean_effect_re, "median", alt.e_beta.median())
for k in ["low","high"]:
    g=s[s.e_wage_skill==k]; o=one_per_study(g)
    print(k, combine_effects(o.e_beta.values,o.e_se.values**2,method_re="pm").mean_effect_re)
