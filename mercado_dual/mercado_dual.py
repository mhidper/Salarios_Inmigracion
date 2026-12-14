"""Datos INE (EPA) para el argumento de mercado dual.
Tabla 82335: asalariados por lugar de nacimiento y decil de salario, % de cada grupo (2025).
Tabla 65336: tasas de paro por nacionalidad (T3 2026).
Tabla 65197: asalariados por tipo de contrato y edad (T3 2026)."""
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
dec = pd.DataFrame({"decil": range(1, 11),
    "nacidos_espana": [9.1, 8.6, 8.4, 9.0, 9.5, 10.2, 10.5, 11.4, 11.9, 11.3],
    "nacidos_extranjero": [13.0, 14.4, 15.1, 13.1, 11.5, 9.4, 8.5, 5.5, 3.9, 5.7]})
dec.to_csv("deciles_salario_lugar_nacimiento_2025.csv", index=False)
paro = pd.DataFrame({"nacionalidad": ["Total", "Española", "Extranjera", "Extranjera no UE"], "tasa_paro_T3_2026": [10.18, 9.26, 14.50, 16.04]})
paro.to_csv("tasa_paro_nacionalidad_T3_2026.csv", index=False)
edad = pd.DataFrame({"edad": ["Total", "20-24", "25-29", "30-39", "40-49", "50-59"],
    "asalariados_miles": [19675.4, 1285.7, 1915.4, 4298.1, 5160.1, 4992.9],
    "temporales_miles": [3024.1, 530.8, 494.3, 664.8, 550.5, 476.3]})
edad["tasa_temporalidad"] = (100 * edad.temporales_miles / edad.asalariados_miles).round(1)
edad.to_csv("temporalidad_edad_T3_2026.csv", index=False)
print(dec.assign(cum_esp=dec.nacidos_espana.cumsum(), cum_ext=dec.nacidos_extranjero.cumsum()))
print("3 deciles inferiores:", dec.nacidos_espana[:3].sum(), dec.nacidos_extranjero[:3].sum())
print("3 deciles superiores:", dec.nacidos_espana[7:].sum(), dec.nacidos_extranjero[7:].sum())
print(paro); print(edad)

BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
fig, ax = plt.subplots(figsize=(8.5, 5))
x = np.arange(10); w = 0.38
ax.bar(x - w/2 - 0.01, dec.nacidos_espana, w, color=BLUE, label="Nacidos en España")
ax.bar(x + w/2 + 0.01, dec.nacidos_extranjero, w, color=ORANGE, label="Nacidos en el extranjero")
ax.set_xticks(x); ax.set_xticklabels([f"D{i}" for i in range(1, 11)])
ax.set_xlabel("Decil de salario (D1 = 10 % que menos cobra; D10 = 10 % que más cobra)")
ax.set_ylabel("% de los asalariados de cada grupo")
ax.grid(axis="y", color=GRID, lw=.6); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper right")
ax.set_title("Los nacidos fuera se concentran en los salarios más bajos:\nel 42,5 % está en los tres primeros deciles,\nfrente al 26,1 % de los nacidos en España",
             loc="left", fontsize=12, color=INK, fontweight="bold")
ax.text(0, -0.2, "Fuente: elaboración propia con INE, EPA (tabla 82335), 2025.", transform=ax.transAxes, fontsize=7, color=INK2, va="top")
fig.tight_layout(); fig.savefig("05_deciles_lugar_nacimiento.png", dpi=200)
