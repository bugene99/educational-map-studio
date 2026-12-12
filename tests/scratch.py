"""Temporales del arnés, incluidos los de las copias mutadas."""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir


@contextmanager
def external_directory(prefix):
    root = Path(__file__).resolve().parents[1]
    parent = Path(gettempdir()).resolve()
    if parent.is_relative_to(root):
        # TMPDIR, TEMP o TMP puede apuntar al checkout. No copiarlo dentro de sí mismo.
        parent = root.parent
    if parent.is_relative_to(root):
        raise RuntimeError("Se requiere un directorio temporal externo al repositorio")
    with TemporaryDirectory(prefix=prefix, dir=parent) as directory:
        yield Path(directory)
