# Actualización de la referencia de `index.html` (T2)

**Alcance.** Procedimiento para actualizar `REFERENCE_SHA256`, el manifiesto, las huellas y las evidencias cuando cambia `index.html`. No autoriza cambios cartográficos, de licencias ni de decisiones. No modifica `index.html`.

## 1. Por qué existe el SHA-256 fijo

`tools/ems_datos.py` fija `REFERENCE_SHA256`. `extraer_datos.py`, `reconstruir_html.py` y `validar_equivalencia.py` se niegan a leer o escribir cualquier HTML con otro SHA-256, incluido el HTML anterior a la retirada del CNMH (PR #22). Esa protección **no se flexibiliza**:

- No se añaden opciones, variables de entorno ni modos para omitir la comprobación.
- No se acepta un SHA-256 «por aviso». Un HTML distinto exige este procedimiento, con revisión.
- No se restablece ninguna lectura de blobs de Git ni de copias antiguas. Los datos retirados del CNMH no se recuperan.

Consecuencia: **cada cambio de `index.html`, aunque solo toque CSS o JavaScript, deja las herramientas en rojo hasta ejecutar este procedimiento.**

## 2. Cuándo aplicarlo

Solo después de que el cambio de `index.html` esté revisado y aprobado por Nicolás, y de integrarlo en la rama de trabajo. Debe haber un PR o commit dedicado: «Actualizar la referencia de `index.html`», sin otros cambios.

### Aplicación a `main` en `7edd353` (PR #26 y #19 integrados)

La rama del PR #16 integró `main` (`7edd353`) con un merge normal y aplicó este procedimiento. El valor informativo que figuraba antes (`d97e7814…`, del commit `2b4cd77` del PR #26) **no era el definitivo**: `main` incorpora cambios posteriores de `index.html`. El valor vigente se calculó sobre el blob de `origin/main`:

| Dato | Anterior (`60799e3`, tras el PR #22) | Vigente (`7edd353`) |
| --- | --- | --- |
| SHA-256 | `1f2ffcc2e7413c2edcadc3747bc3fb3a1acfad82982e8a34d54a99a5de84bfe4` | `c393f09ef6cfc460bb1c920a43a2613ed09468956b0e047adaa4fb9339113835` |
| Bytes | 25.206.166 | 25.211.289 |
| Resto (HTML, CSS, JS) | 121.819 B (38.026 B con gzip -6) | 126.942 B (39.642 B con gzip -6) |
| Datos (16 bloques) | 25.084.347 B | 25.084.347 B, sin cambios |

El diff de `index.html` entre ambas referencias es de +94/−12 líneas, sin líneas con coordenadas ni estructuras `Feature`. Los 16 bloques conservan su SHA-256 y su huella geométrica.

### Finales de línea (CRLF) en Windows

El SHA-256 de referencia corresponde a `index.html` con finales de línea LF, tal como está en Git. Con `core.autocrlf=true` (habitual en Windows) el checkout lo convierte a CRLF (25.211.858 B) y las herramientas lo rechazan con el aviso de SHA-256, por diseño. Para trabajar con el archivo en Windows: `git -c core.autocrlf=false checkout -- index.html` en un worktree dedicado, o `git show origin/main:index.html > index.html`. No se relaja la comprobación (§1). El repositorio no tiene `.gitattributes`; añadir `* -text` o `index.html -text` se deja como propuesta a Nicolás y ChatGPT, fuera de este PR.

## 3. Procedimiento

Desde la raíz del repositorio, con el `index.html` ya aprobado en el árbol de trabajo.

1. **Confirmar el alcance.** Revisar `git diff --stat origin/main -- index.html`. Si el cambio toca algún bloque cartográfico, detenerse: no es una actualización de referencia, sino un cambio de datos que requiere aprobación, licencias y T1/E1.
2. **Calcular el SHA-256 nuevo:**

   ```sh
   sha256sum index.html
   ```

3. **Editar a mano `REFERENCE_SHA256`** en `tools/ems_datos.py` con ese valor. Es una edición deliberada, visible en la revisión. No debe automatizarse.
4. **Actualizar manifiesto y huellas:**

   ```sh
   python3 tools/inventario_datos.py --actualizar
   ```

5. **Regenerar las evidencias:**

   ```sh
   python3 tools/relaciones_bloques.py --json docs/architecture/evidencias/relaciones_bloques.json
   ```

   ```sh
   python3 tools/evaluar_compresion.py --validar-lod --json docs/architecture/evidencias/compresion.json
   ```

   El segundo necesita varios minutos y, para las columnas Brotli, el paquete `brotli`.
6. **Actualizar los documentos** que citan medidas del HTML: SHA-256 y tamaños en `INVENTARIO_DATOS.md` (cabecera, §1 y la tabla de §3, incluidas las líneas), tabla de §2 y escenarios de §6 de `ARQUITECTURA_V3.md`. Buscar el SHA-256 anterior con `grep -rn "1f2ffcc2" docs tools data`.
7. **Registrar** en el cuerpo del PR el SHA-256 anterior y el nuevo, el PR que motivó el cambio y los resultados de §4.

## 4. Validación

```sh
python3 tools/inventario_datos.py --comprobar
```

```sh
python3 -m pytest -q -p no:cacheprovider tools/tests
```

```sh
python3 tools/extraer_datos.py /tmp/ems-extraccion
```

```sh
python3 tools/reconstruir_html.py /tmp/ems-extraccion /tmp/ems-rebuild/index.html
```

```sh
cmp index.html /tmp/ems-rebuild/index.html
```

```sh
python3 tools/validar_equivalencia.py --html index.html --original index.html
```

Comprobar además con `git diff`:

- `tools/referencia/huellas_actuales.json`: solo cambia `origen_sha256` (si los datos no cambian).
- `data/manifiesto.json`: solo cambian `origen.medidas` y las líneas de `ubicacion`. El `sha256` y la `huella_geometrica` de cada uno de los 16 bloques no cambian.
- `relaciones_bloques.json`: solo cambia `origen_sha256` (si los datos no cambian).

## 5. Criterios de aceptación

1. Los seis comandos de §4 terminan en verde y `cmp` no muestra diferencias (reconstrucción idéntica byte a byte).
2. Los 16 bloques conservan SHA-256 y huella, salvo cambio de datos aprobado aparte.
3. No hay vías nuevas para leer un HTML con otro SHA-256, ni blobs de Git, ni datos del CNMH. `test_los_datos_retirados_del_cnmh_no_estan_ni_se_pueden_reintroducir` sigue en verde.
4. Los documentos no conservan el SHA-256 ni los tamaños anteriores.
5. Revisión independiente y aprobación de Nicolás antes del merge.

## 6. Fuera de este procedimiento

Cambios en las geometrías, las fuentes, las licencias o los criterios territoriales; la suite de navegador (`tests/`, PR #19) y las pruebas de impresión (PR #26); y la retirada de las copias históricas del CNMH, que requiere actuación separada (DECISIONES.md).
