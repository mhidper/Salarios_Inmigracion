"""Ejecuta el análisis completo desde esta carpeta: python ejecutar_todo.py"""
import runpy, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for f in ["analysis.py", "robust.py", "figs.py", "europa_cualif.py", "fig_grupos_v2.py", "region_metodo.py", "check.py"]:
    print("=== ", f); runpy.run_path(f, run_name="__main__")
