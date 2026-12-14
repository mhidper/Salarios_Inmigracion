# ¿Bajan los salarios cuando llegan inmigrantes?

Datos, código y gráficos de un metaanálisis divulgativo sobre el efecto de la inmigración en los salarios de los trabajadores nativos, con una aplicación a España (2021-2025).

Autor: Manuel Alejandro Hidalgo Pérez ([@manuj_hidalgo](https://x.com/manuj_hidalgo) · [El escáner económico](https://manujhidalgo.substack.com)).

## De dónde salen los datos

El análisis reutiliza el paquete de réplica de:

> Aubry, A., Héricourt, J., Marchal, L. y Nedoncelle, C. (2025). «Does immigration affect native wages? A meta-analysis». *Labour Economics*, 98, 102815. DOI: [10.1016/j.labeco.2025.102815](https://doi.org/10.1016/j.labeco.2025.102815)

Su base (`datos/dataset.dta`, 2.992 estimaciones de 88 estudios publicados entre 1985 y 2023) se distribuye con licencia **CC BY-NC-SA**, y se incluye aquí sin cambios junto con su README original (`datos/README.pdf`). El código de este repositorio es una traducción a Python de su `prepare_datasets.do` y un análisis propio a partir de ella.

La aplicación a España usa la Encuesta de Población Activa del INE (tablas 82369 y 82335, salario bruto mensual del empleo principal y asalariados por lugar de nacimiento).

## Resultados principales

Medida común: variación del salario de los nativos (%) cuando la proporción de inmigrantes sube 1 punto. Una estimación por estudio (78 estudios) y efectos aleatorios (DerSimonian-Laird).

| Grupo | Efecto | IC 95 % | Estudios |
|---|---|---|---|
| Todos los estudios | −0,04 % | −0,10 a +0,02 | 78 |
| Corregido por sesgo de publicación (PET) | 0,00 % | −0,09 a +0,09 | 78 |
| Europa | 0,00 % | −0,07 a +0,07 | 25 |
| Europa, nativos poco cualificados | +0,01 % | −0,08 a +0,09 | 17 |
| EE. UU. | −0,14 % | −0,22 a −0,07 | 35 |
| EE. UU., nativos poco cualificados | −0,19 % | −0,23 a −0,14 | 20 |

En EE. UU. el test de asimetría es significativo (p = 0,005) y la media corregida baja a −0,04 %.

**España, 2021-2025.** El salario medio pasa de 2.076,5 € a 2.497,2 € al mes (+421 €). La descomposición atribuye −30 € al efecto composición (más asalariados nacidos fuera, con salarios más bajos), unos −2 € al efecto sobre los nacidos en España (IC −12 € a +7 €, con la semielasticidad europea) y +453 € a otros factores, inflación incluida. Los salarios de los nacidos en España suben un 21,2 % y los de los nacidos fuera un 25,4 %, ambos por encima de la media (20,3 %).

## Estructura

```
datos/            base original del metaanálisis (CC BY-NC-SA) y su README
codigo/           réplica y análisis en Python
  prep.py           réplica de prepare_datasets.do (filtros y conversión de unidades)
  analysis.py       réplica de las cifras del artículo y tabla ponderada
  robust.py         una estimación por estudio, efectos aleatorios, PET-PEESE y cortes
  europa_cualif.py  región × cualificación de los nativos
  region_metodo.py  diferencia EE. UU.-Europa controlando por método, periodo y cualificación
  figs.py, fig_grupos_v2.py  gráficos 01 a 03
  check.py          comprobaciones (otros estimadores y reglas de selección)
  ejecutar_todo.py  ejecuta todo lo anterior
resultados/       tablas en CSV
descomposicion/   descomposición del salario medio en España 2021-2025 (INE, EPA) y gráfico 04
mercado_dual/     deciles salariales, paro y temporalidad por origen (INE, EPA) y gráfico 05
verificacion/     comprobaciones independientes de las cifras
graficos/         los ocho gráficos de la pieza
```

Los gráficos 06 a 08 se calculan con microdatos de la EPA (cuarto trimestre de 2019, 2021 y 2025). Los microdatos se descargan del INE y no se incluyen aquí.

## Cómo reproducirlo

```bash
pip install pandas numpy scipy statsmodels matplotlib
cd codigo
python ejecutar_todo.py
```

Se replican las cifras del artículo casi al decimal (2.991 de 2.992 estimaciones, media de semielasticidades −0,2653 frente a −0,2650).

## Cautelas

Los estudios miden sobre todo efectos de corto y medio plazo, en otros países y periodos. Trasladarlos a España supone una extrapolación lineal. El análisis no dice nada sobre vivienda, servicios públicos o integración, y mide salarios, no empleo.

## Licencia

- Datos y resultados derivados de la base del metaanálisis (`datos/`, `resultados/`, `graficos/` 01 a 03): **CC BY-NC-SA 4.0**, como la base original. Cite a Aubry et al. (2025) y este repositorio.
- Código: MIT (fichero `LICENSE`).
