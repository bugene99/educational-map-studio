"""Crea copias mutadas del checkout fuera del repositorio para medir la sensibilidad del arnés T1."""
import shutil, sys
from pathlib import Path

SRC = Path(sys.argv[1]); DEST = Path(sys.argv[2])
MUTANTS = {
    "M1-inversa-robinson": ("lat=(Math.max(0,j-1)+Math.max(0,Math.min(1,t)))/20*", "lat=(Math.max(0,j-1)+Math.max(0,Math.min(1,t)))/21*"),
    "M2-rueda-desactivada": ("zoom(e.deltaY<0?.85:1/.85)", "zoom(1)"),
    "M3-png-rapido-roto": ("$('quickPNG').addEventListener('click',()=>$('png').click());", "$('quickPNG').addEventListener('click',()=>{});"),
    "M4-margen-impresion": ("@page{size:landscape;margin:8mm}", "@page{size:landscape;margin:25mm}"),
    "M5-cita-freire": ("La lectura del mundo precede a la lectura de la palabra", "La lectura del mundo precede a la palabra"),
}
html = (SRC / "index.html").read_text(encoding="utf-8")
for name, (old, new) in MUTANTS.items():
    assert html.count(old) == 1, (name, html.count(old))
    target = DEST / name
    if target.exists(): shutil.rmtree(target)
    shutil.copytree(SRC, target, ignore=shutil.ignore_patterns(".git", "docs"))
    (target / "docs").mkdir()
    (target / "index.html").write_text(html.replace(old, new), encoding="utf-8")
    print(name, "ok")
