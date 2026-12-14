import sys; sys.path.insert(0,'.')
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from robust import one_per_study, re_dl
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.edgecolor":INK2,"axes.labelcolor":INK,
    "xtick.color":INK2,"ytick.color":INK2,"axes.spines.top":False,"axes.spines.right":False})
s = pd.read_csv("../resultados/datos_semielasticidades.csv"); s = s[s.e_se > 0]
one = one_per_study(s).sort_values("e_beta").reset_index(drop=True)
re, lo, hi, tau2 = re_dl(one.e_beta.values, one.e_se.values**2)
fuente = "Fuente: elaboración propia con datos de Aubry, Héricourt, Marchal y Nedoncelle (Labour Economics, 2025)."

# 1. Forest plot: una estimación por estudio
fig, ax = plt.subplots(figsize=(8, 11))
y = np.arange(len(one))
ax.hlines(y, one.e_beta-1.96*one.e_se, one.e_beta+1.96*one.e_se, color=BLUE, lw=1.2, alpha=.55)
ax.plot(one.e_beta, y, "o", color=BLUE, ms=4)
ax.axvline(0, color=INK2, lw=.8, ls=":")
ax.axvspan(lo, hi, color=ORANGE, alpha=.18, lw=0)
ax.axvline(re, color=ORANGE, lw=2)
lab = one.apply(lambda r: f"{r.p_author1.title()}{' et al.' if r.p_author_nr>2 else (' y '+str(r.p_author2).title() if r.p_author_nr==2 else '')} ({r.p_pub_year})", axis=1)
ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=5.5)
ax.set_xlim(-2.5, 2.5)
ax.set_xlabel("Variación del salario de los nativos (%) ante +1 p.p. de inmigrantes")
ax.text(re+0.08, 2, f"Media (efectos aleatorios): {re:.2f} %".replace(".", ","), color=ORANGE, fontsize=9, va="center", fontweight="bold")
ax.set_title("78 estudios, un resultado cada uno", loc="left", fontsize=13, color=INK, fontweight="bold")
ax.text(0, -0.06, fuente+"\nIntervalos al 95 %; recortado a ±2,5 para legibilidad.", transform=ax.transAxes, fontsize=7, color=INK2, va="top")
fig.tight_layout(); fig.savefig("../graficos/01_forest_estudios.png", dpi=200); plt.close(fig)

# 2. Embudo
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(s.e_beta, 1/s.e_se, s=6, color=BLUE, alpha=.35, lw=0)
ax.set_yscale("log"); ax.set_xlim(-4, 4)
ax.axvline(0, color=INK2, lw=.8, ls=":"); ax.axvline(re, color=ORANGE, lw=2)
ax.text(re-0.1, 0.06, f"Media de los estudios: {re:.2f} %".replace(".", ","), color=ORANGE, fontsize=9, ha="right", fontweight="bold")
ax.set_xlabel("Variación del salario de los nativos (%) ante +1 p.p. de inmigrantes")
ax.set_ylabel("Precisión (1 / error estándar, escala log.)")
ax.set_title("Las estimaciones más precisas se agrupan cerca de cero", loc="left", fontsize=13, color=INK, fontweight="bold")
ax.grid(axis="y", color=GRID, lw=.6)
ax.text(0, -0.13, fuente+f" {len(s):,} estimaciones de {s.p_id.nunique()} estudios.".replace(",", "."), transform=ax.transAxes, fontsize=7, color=INK2, va="top")
fig.tight_layout(); fig.savefig("../graficos/02_embudo.png", dpi=200); plt.close(fig)

# 3. Por grupos
t = pd.read_csv("../resultados/tabla_robusta_por_estudio.csv")
sel = [("Total","Todos los estudios"),
       ("cualif_nativos: Alta","Nativos alta cualificación"),("cualif_nativos: Baja","Nativos baja cualificación"),
       ("metodo: MCO","Método: MCO"),("metodo: VI shift-share","Método: VI shift-share"),
       ("region: Europa","Europa"),("region: EE. UU.","EE. UU.")]
tt = t.set_index("grupo").loc[[a for a,_ in sel]]
fig, ax = plt.subplots(figsize=(8, 5))
yy = np.arange(len(sel))[::-1]
for yi, (k, name) in zip(yy, sel):
    r = tt.loc[k]; c = ORANGE if k=="cualif_nativos: Baja" else BLUE
    ax.hlines(yi, r.ea_lo, r.ea_hi, color=c, lw=2.5, alpha=.7); ax.plot(r.ea, yi, "o", color=c, ms=8)
    ax.text(0.27, yi, f"{r.ea:+.2f} %".replace(".", ",") + f"  ({int(r.estudios)} estudios)", va="center", fontsize=9, color=INK)
ax.set_yticks(yy); ax.set_yticklabels([n for _, n in sel], fontsize=10)
ax.axvline(0, color=INK2, lw=.8, ls=":"); ax.set_xlim(-0.35, 0.45)
ax.set_xlabel("Variación del salario (%) ante +1 p.p. de inmigrantes (efectos aleatorios, IC 95 %)")
ax.set_title("El efecto medio es casi nulo; el coste se concentra\nen los nativos de baja cualificación", loc="left", fontsize=12.5, color=INK, fontweight="bold")
ax.text(0, -0.16, fuente.replace("(Labour", "\n(Labour")+" Una estimación por estudio.", transform=ax.transAxes, fontsize=7, color=INK2, va="top")
fig.tight_layout(); fig.savefig("../graficos/03_por_grupos.png", dpi=200); plt.close(fig)
print("ok", re, lo, hi)
