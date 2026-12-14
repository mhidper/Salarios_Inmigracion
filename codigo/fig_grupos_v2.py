import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BLUE, ORANGE, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":INK2,"xtick.color":INK2,"ytick.color":INK2})
rc = pd.read_csv("../resultados/region_por_cualificacion.csv")
rb = pd.read_csv("../resultados/tabla_robusta_por_estudio.csv").set_index("grupo")
def g(reg, sk): r = rc[(rc.region==reg)&(rc.cualif==sk)].iloc[0]; return r.ea_dl, r.lo, r.hi, int(r.estudios)
tot = rb.loc["Total"]
rows = [("Todos los estudios", (tot.ea, tot.ea_lo, tot.ea_hi, int(tot.estudios)), INK2, False),
        ("Europa · total", tuple(rb.loc["region: Europa",["ea","ea_lo","ea_hi"]])+(int(rb.loc["region: Europa","estudios"]),), BLUE, True),
        ("Europa · baja cualificación", g("Europa","Baja"), BLUE, False),
        ("Europa · alta cualificación", g("Europa","Alta"), BLUE, False),
        ("EE. UU. · total", tuple(rb.loc["region: EE. UU.",["ea","ea_lo","ea_hi"]])+(int(rb.loc["region: EE. UU.","estudios"]),), ORANGE, True),
        ("EE. UU. · baja cualificación", g("EE. UU.","Baja"), ORANGE, False),
        ("EE. UU. · alta cualificación", g("EE. UU.","Alta"), ORANGE, False)]
fig, ax = plt.subplots(figsize=(8.5, 5.4))
y = np.arange(len(rows))[::-1]
for yi, (lab, (m, lo, hi, k), col, _) in zip(y, rows):
    ax.hlines(yi, lo, hi, color=col, lw=2.5, alpha=.75); ax.plot(m, yi, "o", color=col, ms=8)
    lbl = "0,00 %" if abs(m) < 0.005 else (f"{m:+.2f} %".replace(".", ",")).replace("-", "−")
    ax.text(0.17, yi, lbl + f"   ({k} estudios)", va="center", fontsize=9, color=INK)
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=10)
ax.axvline(0, color=INK2, lw=.8, ls=":"); ax.set_xlim(-0.3, 0.33)
ax.set_xlabel("Variación del salario de los nativos (%) ante +1 p.p. de inmigrantes\n(efectos aleatorios, una estimación por estudio, IC 95 %)")
ax.set_title("En Europa el efecto es nulo, también para los poco cualificados.\nEn EE. UU. el coste recae en los trabajadores de baja cualificación",
             loc="left", fontsize=12, color=INK, fontweight="bold")
ax.text(0, -0.2, "Fuente: elaboración propia con datos de Aubry, Héricourt, Marchal y Nedoncelle (Labour Economics, 2025).",
        transform=ax.transAxes, fontsize=7, color=INK2, va="top")
fig.tight_layout(); fig.savefig("../graficos/03_por_grupos.png", dpi=200)
