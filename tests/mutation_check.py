"""Comprueba que el arnés detecta cinco mutaciones de la revisión de Claude (RT1-03).

Cada mutación cambia UNA cadena de `index.html` en una copia temporal fuera del repositorio. El
script exige que la prueba correspondiente (o la suite completa con --full) falle con la copia
mutada; no se guarda ninguna copia ni dato en el repositorio. Uso:

    python tests/mutation_check.py [--full]
"""

from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = {
    "M1-inversa-robinson": (
        "lat=(Math.max(0,j-1)+Math.max(0,Math.min(1,t)))/20*",
        "lat=(Math.max(0,j-1)+Math.max(0,Math.min(1,t)))/21*",
        "test_graphic_and_numeric_scale",
    ),
    "M2-rueda-desactivada": ("zoom(e.deltaY<0?.85:1/.85)", "zoom(1)", "test_wheel_zoom_only_when_map_is_unlocked"),
    "M3-png-rapido-roto": (
        "$('quickPNG').addEventListener('click',()=>$('png').click());",
        "$('quickPNG').addEventListener('click',()=>{});",
        "test_quick_png_matches_the_export_png",
    ),
    "M4-margen-impresion": ("@page{size:landscape;margin:8mm}", "@page{size:landscape;margin:25mm}",
                            "test_native_print_margins"),
    "M5-cita-freire": (
        "La lectura del mundo precede a la lectura de la palabra",
        "La lectura del mundo precede a la palabra",
        "test_load_and_signature",
    ),
}


def main():
    full = "--full" in sys.argv[1:]
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    outcome = {}
    with TemporaryDirectory(prefix="ems-mutant-", dir="/tmp") as scratch:
        for name, (old, new, selector) in MUTANTS.items():
            assert html.count(old) == 1, f"{name}: la cadena original aparece {html.count(old)} veces"
            target = Path(scratch) / name
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git", "docs", "__pycache__"))
            (target / "index.html").write_text(html.replace(old, new), encoding="utf-8")
            command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-m", "not performance"]
            if not full:
                command += ["-k", selector]
            result = subprocess.run(command, cwd=target / "tests", capture_output=True, text=True)
            lines = result.stdout.strip().splitlines()
            outcome[name] = (result.returncode != 0, lines[-1] if lines else result.stderr[-200:])
            print(f"{name}: {'DETECTADA' if outcome[name][0] else 'NO DETECTADA'} · {outcome[name][1]}", flush=True)
    undetected = [name for name, (detected, _) in outcome.items() if not detected]
    if undetected:
        print("Mutaciones sin detectar:", ", ".join(undetected), file=sys.stderr)
    return 1 if undetected else 0


if __name__ == "__main__":
    raise SystemExit(main())
