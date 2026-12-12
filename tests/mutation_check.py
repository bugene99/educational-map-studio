"""Comprueba que el arnés detecta cinco mutaciones de la revisión de Claude (RT1-03).

Cada mutación cambia UNA cadena de `index.html` en una copia temporal fuera del repositorio. El
script exige que falle la aserción prevista con la copia mutada. Con --full también se ejecutan
los demás casos funcionales. Los errores de ejecución invalidan la comprobación. Uso:

    python tests/mutation_check.py [--full]
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

from scratch import external_directory

ROOT = Path(__file__).resolve().parents[1]
DETECTED = 10
PROBE_ERROR = 2
MUTANTS = {
    "M1-inversa-robinson": (
        "lat=(Math.max(0,j-1)+Math.max(0,Math.min(1,t)))/20*",
        "lat=(Math.max(0,j-1)+Math.max(0,Math.min(1,t)))/21*",
        "test_guards.py::test_graphic_and_numeric_scale",
    ),
    "M2-rueda-desactivada": (
        "zoom(e.deltaY<0?.85:1/.85)",
        "zoom(1)",
        "test_guards.py::test_wheel_zoom_only_when_map_is_unlocked",
    ),
    "M3-png-rapido-roto": (
        "$('quickPNG').addEventListener('click',()=>$('png').click());",
        "$('quickPNG').addEventListener('click',()=>{});",
        "test_guards.py::test_quick_png_matches_the_export_png",
    ),
    "M4-margen-impresion": (
        "const m=$('marginCm').valueAsNumber,manual=",
        "const m=$('marginCm').valueAsNumber+1.5,manual=",
        "test_exports.py::test_native_print_single_page",
    ),
    "M5-cita-freire": (
        "La lectura del mundo precede a la lectura de la palabra",
        "La lectura del mundo precede a la palabra",
        "test_interface.py::test_load_and_signature",
    ),
}


def probe(selector, full):
    import pytest

    from support import MutationAssertion

    executed = set()
    detected = set()
    unexpected = set()

    class MutationReports:
        @pytest.hookimpl(wrapper=True)
        def pytest_runtest_makereport(self, item, call):
            report = yield
            target = item.nodeid.split("[", 1)[0] == selector and report.when == "call"
            if target:
                executed.add(item.nodeid)
            if report.failed:
                if target and call.excinfo is not None and call.excinfo.errisinstance(MutationAssertion):
                    detected.add(item.nodeid)
                else:
                    unexpected.add(f"{item.nodeid} ({report.when})")
            return report

        def pytest_collectreport(self, report):
            if report.failed:
                unexpected.add(f"{report.nodeid} (recolección)")

    args = ["-q", "-m", "not performance"]
    if not full:
        args.append(selector)
    status = pytest.main(args, plugins=[MutationReports()])
    valid = bool(detected)
    if selector == MUTANTS["M4-margen-impresion"][2]:
        valid = detected == executed and len(detected) == 10
    elif selector == MUTANTS["M1-inversa-robinson"][2]:
        valid = f"{selector}[japon]" in detected
    if status == pytest.ExitCode.TESTS_FAILED and valid and not unexpected:
        print(f"Aserciones previstas: {', '.join(sorted(detected))}")
        return DETECTED
    if status == pytest.ExitCode.OK and executed:
        return 0
    details = ", ".join(sorted(unexpected))
    print(f"Comprobación inválida (pytest={int(status)}): {details or 'sin fallo válido de la prueba objetivo'}")
    return PROBE_ERROR


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--probe", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.probe:
        return probe(args.probe, args.full)

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    pending = []
    with external_directory("ems-mutant-") as scratch:
        # El hijo ve la copia como raíz y no podría reconocer el checkout original en TMPDIR.
        child_env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        child_env.update(dict.fromkeys(("TMPDIR", "TMP", "TEMP"), str(scratch)))
        for name, (old, new, selector) in MUTANTS.items():
            assert html.count(old) == 1, f"{name}: la cadena original aparece {html.count(old)} veces"
            target = scratch / name
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git", "docs", "__pycache__"))
            (target / "index.html").write_text(html.replace(old, new), encoding="utf-8")
            command = [sys.executable, "-m", "mutation_check", "--probe", selector]
            if args.full:
                command.append("--full")
            result = subprocess.run(
                command, cwd=target / "tests", capture_output=True, encoding="utf-8",
                env=child_env,
            )
            if result.returncode == DETECTED:
                print(f"{name}: DETECTADA · {result.stdout.strip().splitlines()[-1]}", flush=True)
                continue
            pending.append(name)
            if result.returncode == 0:
                print(f"{name}: NO DETECTADA", flush=True)
            else:
                print(f"{name}: ERROR DE EJECUCIÓN", flush=True)
                print(result.stdout + result.stderr, file=sys.stderr, end="")
    if pending:
        print("Mutaciones sin detección válida:", ", ".join(pending), file=sys.stderr)
    return int(bool(pending))


if __name__ == "__main__":
    raise SystemExit(main())
