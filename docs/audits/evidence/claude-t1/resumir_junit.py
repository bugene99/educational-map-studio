"""Resume archivos JUnit de pytest por identificador de prueba (sin datos cartográficos).
Uso: python -I resumir_junit.py salida.json etiqueta=archivo.xml [...]"""
import json, sys
from collections import Counter
import xml.etree.ElementTree as ET


def outcomes(path):
    result = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        key = f"{case.get('classname')}::{case.get('name')}"
        outcome = "passed"
        for child in case:
            if child.tag in ("failure", "error"):
                outcome = child.tag
            elif child.tag == "skipped":
                outcome = "xfail" if "xfail" in (child.get("type", "") + child.get("message", "")) else "skipped"
        result[key] = outcome
    return result


runs = dict(arg.split("=", 1) for arg in sys.argv[2:])
data = {label: outcomes(path) for label, path in runs.items()}
summary = {label: dict(Counter(values.values())) for label, values in data.items()}
base = next(iter(data.values()))
diffs = {label: {k: v for k, v in values.items() if base.get(k) != v} for label, values in data.items()}
json.dump({"resumen": summary, "diferencias_frente_a_la_primera": diffs}, open(sys.argv[1], "w"),
          ensure_ascii=False, indent=2, sort_keys=True)
print(json.dumps({"resumen": summary, "diferencias": diffs}, ensure_ascii=False, indent=2))
