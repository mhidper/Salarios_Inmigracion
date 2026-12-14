import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BLUE, ORANGE, GRAY, INK, INK2 = "#257de0", "#f47230", "#9a9a9a", "#191919", "#666666"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":INK2,"xtick.color":INK2,"ytick.color":INK2})
t = pd.read_csv("descomposicion_2021_2025.csv")
c = t[(t.escenario=="Europa (todos los nativos)")].set_index("beta")
fig, ax = plt.subplots(figsize=(8.5, 4.6))
items = [("Variación total del salario medio", c.loc["central","dW_eur"], INK2, None),
         ("Inmigración: efecto composición", c.loc["central","composicion_eur"], ORANGE, None),
         ("Inmigración: efecto sobre el salario\nde los nacidos en España", c.loc["central","efecto_nativos_eur"], ORANGE,
          (c.loc["IC bajo","efecto_nativos_eur"], c.loc["IC alto","efecto_nativos_eur"])),
         ("Otros factores", c.loc["central","otros_eur"], BLUE, None)]
y = list(range(len(items)))[::-1]
for yi, (lab, v, col, ci) in zip(y, items):
    ax.barh(yi, v, color=col, height=0.55)
    if ci: ax.hlines(yi, ci[0], ci[1], color=INK, lw=1.5); ax.vlines(ci, yi-0.12, yi+0.12, color=INK, lw=1.5)
    txt = f"{v:+.0f} €".replace("+-", "−")
    x = (ci[1] if ci else max(v, 0)) + 8
    ax.text(x, yi, txt, va="center", fontsize=10, color=INK)
ax.set_yticks(y); ax.set_yticklabels([i[0] for i in items], fontsize=10)
ax.axvline(0, color=INK2, lw=.8); ax.set_xlim(-60, 520)
ax.set_xlabel("Euros al mes (salario bruto mensual medio, EPA)")
ax.set_title("Salario medio 2021-2025: +421 € al mes.\nLa inmigración explica una parte pequeña,\ncasi toda por composición",
             loc="left", fontsize=12, color=INK, fontweight="bold")
ax.text(0, -0.2, "Fuente: elaboración propia con INE (EPA, tablas 82369 y 82335) y semielasticidad europea del metaanálisis\n"
        "de Aubry et al. (2025): −0,026 % por punto (barra: IC 95 %). Euros corrientes.", transform=ax.transAxes, fontsize=7, color=INK2, va="top")
fig.tight_layout(); fig.savefig("04_descomposicion_salarios_2021_2025.png", dpi=200)
