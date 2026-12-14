"""Descomposición de la variación del salario medio (EPA, salario bruto mensual del empleo principal) 2021-2025.
Fuentes INE (op. 293 EPA): tabla 82369 (salarios medios por lugar de nacimiento) y 82335 (asalariados por lugar de nacimiento).
"""
import pandas as pd, numpy as np
years = [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
w_tot = [1944.4, 1982.3, 2038.6, 2076.5, 2118.8, 2273.0, 2385.6, 2497.2]
w_nat = [2041.4, 2090.3, 2124.6, 2174.8, 2214.9, 2394.4, 2516.0, 2634.9]
w_ext = [1452.6, 1489.2, 1630.9, 1639.6, 1714.6, 1826.7, 1927.7, 2055.8]
n_tot = [16215.8, 16664.9, 16103.8, 16633.6, 17274.1, 18000.2, 18459.1, 18848.4]
n_nat = [13545.0, 13672.0, 13299.5, 13575.9, 13954.7, 14150.4, 14365.8, 14367.3]
n_ext = [2670.9, 2992.9, 2804.4, 3057.7, 3319.3, 3849.8, 4093.3, 4481.0]
d = pd.DataFrame(dict(anyo=years, w_tot=w_tot, w_nat=w_nat, w_ext=w_ext, n_tot=n_tot, n_nat=n_nat, n_ext=n_ext))
d["s_ext"] = d.n_ext / (d.n_nat + d.n_ext)
d["w_rec"] = d.s_ext * d.w_ext + (1 - d.s_ext) * d.w_nat
d.to_csv("datos_ine_epa.csv", index=False)
print(d.round(4).to_string())

# Semielasticidades (% de salario nativo por +1 p.p.), metaanálisis: central, IC bajo, IC alto
ESC = {"Europa (todos los nativos)": (-0.026, -0.125, 0.073),
       "Todos los estudios": (-0.038, -0.097, 0.020)}

def descomp(a, b, beta):
    r0, r1 = d.set_index("anyo").loc[a], d.set_index("anyo").loc[b]
    W0 = r0.w_tot
    dW = r1.w_tot - r0.w_tot
    ds = r1.s_ext - r0.s_ext
    sbar = (r0.s_ext + r1.s_ext) / 2
    gap = ((r1.w_ext - r1.w_nat) + (r0.w_ext - r0.w_nat)) / 2
    comp = ds * gap                                   # efecto composición (mecánico)
    within = sbar * (r1.w_ext - r0.w_ext) + (1 - sbar) * (r1.w_nat - r0.w_nat)
    # efecto causal estimado sobre el salario nativo: beta (%) * ds (p.p.) * salario nativo inicial, ponderado por peso nativo
    nat_eff = (1 - sbar) * r0.w_nat * beta / 100 * ds * 100
    otros = within - nat_eff
    # diferencia entre EPA publicada y reconstrucción (redondeo / ponderación)
    resid = dW - (comp + within)
    out = {"dW_eur": dW, "dW_pct": 100 * dW / W0, "ds_pp": 100 * ds,
           "composicion_eur": comp, "composicion_pct": 100 * comp / W0,
           "efecto_nativos_eur": nat_eff, "efecto_nativos_pct": 100 * nat_eff / W0,
           "otros_eur": otros, "otros_pct": 100 * otros / W0, "discrepancia_eur": resid}
    return out

rows = []
for name, (c, lo, hi) in ESC.items():
    for lab, b in [("central", c), ("IC bajo", lo), ("IC alto", hi)]:
        o = descomp(2021, 2025, b); o.update(escenario=name, beta=lab, beta_val=b); rows.append(o)
t = pd.DataFrame(rows)
cols = ["escenario","beta","beta_val","dW_eur","dW_pct","ds_pp","composicion_eur","composicion_pct","efecto_nativos_eur","efecto_nativos_pct","otros_eur","otros_pct","discrepancia_eur"]
t[cols].to_csv("descomposicion_2021_2025.csv", index=False)
pd.set_option("display.width", 250); print(t[cols].round(3).to_string())

# año a año (escenario europeo central)
yy = []
for a in range(2021, 2025):
    o = descomp(a, a + 1, ESC["Europa (todos los nativos)"][0]); o["periodo"] = f"{a}-{a+1}"; yy.append(o)
y = pd.DataFrame(yy)[["periodo","dW_eur","dW_pct","ds_pp","composicion_eur","efecto_nativos_eur","otros_eur","discrepancia_eur"]]
y.to_csv("descomposicion_anual.csv", index=False); print(y.round(2).to_string())
# crecimiento por grupo
for col in ["w_tot","w_nat","w_ext"]:
    r = d.set_index("anyo")[col]; print(col, "2021-25 %:", round(100*(r[2025]/r[2021]-1),2))
