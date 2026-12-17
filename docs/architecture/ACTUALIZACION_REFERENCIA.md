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

La columna «Anterior» es un **registro histórico** de la referencia previa aprobada, posterior al retiro del CNMH (PR #22); no es un criterio vigente ni se ha alterado ninguna evidencia. Los valores del criterio de datos actuales son los de `tools/ems_datos.py`, `data/manifiesto.json` y `tools/referencia/huellas_actuales.json`.

### Transición de #34 (atribuciones cartográficas), sobre `main` `2a322af`

| Dato | Anterior (`2a322af`) | Siguiente (`9c7c3b9`) |
| --- | --- | --- |
| SHA-256 | `c393f09ef6cfc460bb1c920a43a2613ed09468956b0e047adaa4fb9339113835` | `c0f3c15a55e98b216e9889b0abe64b7e96923b21929feea4311210ee1f65613a` |
| Bytes | 25.211.289 | 25.216.992 |
| Datos (16 bloques) | 25.084.347 B | 25.084.347 B, sin cambios |

Antes de rotar se extrajeron los 16 bloques del HTML anterior y del nuevo con `ems_datos.extract_blocks`: los 16 literales son idénticos (mismo SHA-256, vértices, partes y medidas por bloque; huellas actuales idénticas salvo `origen_sha256`). El cambio de `index.html` es solo de código, CSS y texto de la interfaz (créditos). Los valores anteriores quedan como registro histórico.

El diff de `index.html` entre ambas referencias es de +94/−12 líneas, sin líneas con coordenadas ni estructuras `Feature`. Los 16 bloques conservan su SHA-256 y su huella geométrica.

#### Correcciones tras la revisión de Codex (#34)

| Dato | Anterior (`f6100a0`) | Siguiente (`9c7c3b9`) |
| --- | --- | --- |
| SHA-256 | `c0f3c15a55e98b216e9889b0abe64b7e96923b21929feea4311210ee1f65613a` | `c1ef52ae7aef1c5228620535a663a05c57ae7f057130ac753faca3a1afaafa6f` |
| Bytes | 25.216.992 | 25.218.896 |
| Datos (16 bloques) | 25.084.347 B | 25.084.347 B, sin cambios |

El cambio es solo de código (criterio de atribución). Los 16 literales son idénticos a los de `2a322af`.

#### Franja de créditos dentro del tamaño de exportación (#35)

| Dato | Anterior (`9c7c3b9`) | Posterior (`b84a642`) |
| --- | --- | --- |
| SHA-256 | `c1ef52ae7aef1c5228620535a663a05c57ae7f057130ac753faca3a1afaafa6f` | `c5eebf8aaccaa6d30659544ffbc1b705052fc40838c52a61c4fec01262f96bc3` |
| Bytes | 25.218.896 | 25.221.397 |
| Datos (16 bloques) | 25.084.347 B | 25.084.347 B |

Los literales son idénticos byte a byte. Se midieron el HTML y el código sin datos y se trasladó la diferencia a los escenarios de compresión, que conservan los paquetes medidos [en la revisión anterior](https://github.com/bugene99/educational-map-studio/pull/35#issuecomment-7791771465).

#### Aviso de ancho mínimo visible fuera de Guardar (#35)

| Dato | Anterior (`b84a642`) | Vigente (rama `fix/cartographic-attribution`) |
| --- | --- | --- |
| SHA-256 | `c5eebf8aaccaa6d30659544ffbc1b705052fc40838c52a61c4fec01262f96bc3` | `214d64c694467471c7330825193a30ddc7325772fcdd8cf8177db2d914b0b50c` |
| Bytes | 25.221.397 | 25.221.417 |

El cambio añade el prefijo de error a dos avisos. Los 16 literales, sus posiciones de línea y sus huellas coinciden. Se midieron de nuevo el HTML y el código sin datos y se conservaron las mediciones por bloque.

### Finales de línea (CRLF) en Windows

El SHA-256 de referencia corresponde a `index.html` con finales de línea LF, tal como está en Git. Con `core.autocrlf=true` (habitual en Windows) el checkout lo convierte a CRLF (25.211.858 B) y las herramientas lo rechazan con el aviso de SHA-256, por diseño. No se relaja esa comprobación (§1), no se edita ni normaliza el `index.html` del árbol de trabajo y no se cambia la configuración global de Git.

**No usar** `git show <commit>:index.html > index.html` en Windows PowerShell 5.1: el operador `>` recodifica la salida a UTF-16LE y corrompe el archivo.

**Comprobación reproducible en Windows PowerShell 5.1.** Se hace en un worktree temporal fuera del repositorio, con checkout LF aplicado solo a ese comando (`-c core.autocrlf=false`). No imprime geometría: solo el tamaño, el SHA-256 y recuentos.

```powershell
$commit = 'origin/main'                         # o el commit que se quiere comprobar
$wt = Join-Path $env:TEMP ('ems-ref-lf-' + [guid]::NewGuid().ToString('N'))
if (Test-Path -LiteralPath $wt) { throw "La ruta temporal ya existe: $wt" }
git -c core.autocrlf=false worktree add --detach $wt $commit
if ($LASTEXITCODE -ne 0) { throw "git worktree add fallo (codigo $LASTEXITCODE). No se retira nada." }
try {
    (Get-Item -LiteralPath "$wt\index.html").Length
    (Get-FileHash -Algorithm SHA256 -LiteralPath "$wt\index.html").Hash.ToLower()
}
finally {
    git worktree remove $wt
    if ($LASTEXITCODE -ne 0) { Write-Warning "No se pudo retirar el worktree temporal. Se conserva en $wt (no usar --force)." }
}
```

Control de errores: la ruta es única (GUID) y se comprueba que no exista antes de crear. Si `worktree add` falla, el script se detiene **antes** del `try`, de modo que no se retira nada. El `finally` retira exclusivamente el worktree creado por esa ejecución, sin `--force` y comprobando el código de salida. Si el worktree no está limpio o la retirada falla, se conserva y se informa. No se usa `Remove-Item` recursivo ni se altera la configuración global de Git.

El tamaño y el SHA-256 deben coincidir con los de `REFERENCE_SHA256` y `data/manifiesto.json` (25.211.289 B y `c393f09e…3835` para `7edd353` y `232dfc6`). La receta se validó en Windows PowerShell 5.1.26100 con `core.autocrlf=true` global: tamaño y SHA-256 coincidieron, la configuración global no cambió y el worktree temporal se retiró sin `--force`. Se probaron también, en un repositorio sintético y en temporales propios, el fallo de creación (sin retirar un worktree ajeno preexistente) y la retirada de un worktree no limpio (se conserva y avisa). Para ejecutar las herramientas sobre ese HTML, hágase dentro del bloque `try`, antes de la retirada, con el worktree dedicado como directorio de trabajo.

El repositorio no tiene `.gitattributes`. Una regla persistente (por ejemplo, `index.html -text`) queda como propuesta a Nicolás y ChatGPT, fuera de este PR.

### Comparación con la referencia anterior aprobada

El cambio de `index.html` debe compararse con la **referencia anterior aprobada posterior al PR #22**, y no solo con `origin/main` tras sincronizar. Si `main` ya se integró en la rama, `git diff --stat origin/main -- index.html` puede quedar vacío aunque el HTML haya cambiado desde la referencia anterior. No se usan referencias anteriores al PR #22 ni se recuperan blobs del CNMH. Para la rotación vigente la referencia anterior es `60799e3` (SHA-256 `1f2ffcc2…84bfe4`):

```powershell
git diff --numstat 60799e3 $commit -- index.html
(git diff -U0 60799e3 $commit -- index.html | Select-String -Pattern '^[-+].*(coordinates|"type"\s*:\s*"Feature")' | Measure-Object).Count
```

Resultado de la rotación vigente: `94  12  index.html` y 0 líneas con coordenadas o `Feature`. Los comandos solo emiten números, de modo que los registros y los comentarios no exponen geometría. Un recuento distinto de cero obliga a detenerse (§3, paso 1).

## 3. Procedimiento

Desde la raíz del repositorio, con el `index.html` ya aprobado en el árbol de trabajo.

1. **Confirmar el alcance.** Comparar con la referencia anterior aprobada (véase «Comparación con la referencia anterior aprobada»), no solo con `origin/main`. Si el cambio toca algún bloque cartográfico, detenerse: no es una actualización de referencia, sino un cambio de datos que requiere aprobación, licencias y T1/E1.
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
4. Los documentos vigentes no conservan el SHA-256 ni los tamaños anteriores. Solo se admiten como registro histórico rotulado, como el de §2.
5. Revisión independiente y aprobación de Nicolás antes del merge.

## 6. Reversión

Esta rama no ejecuta ninguna reversión. Solo se documenta el método y cualquier reversión requiere autorización expresa de Nicolás.

- **Antes del merge:** cerrar o descartar el PR. No revertir el merge de actualización `eb8b980`: `git revert -m 1 eb8b980` también revertiría los cambios de `index.html`, del arnés y de la evidencia de impresión traídos desde `main`, y provocaría regresiones. Tampoco revertir `31975ef` de forma aislada: dejaría el HTML vigente con la referencia antigua y las herramientas lo rechazarían.
- **Después de un merge autorizado:** revertir **solo la contribución neta de T2**, según el método real de integración (merge, squash o rebase) y calculada contra la base de `main` en ese momento. Verificar antes las dependencias: `REFERENCE_SHA256`, manifiesto, huellas, evidencias, documentos de arquitectura que los citan y cualquier trabajo posterior (T3) que las use. Comprobar con `inventario_datos.py --comprobar` y las pruebas de herramientas **únicamente si esas herramientas permanecen en el árbol tras revertir**; si la reversión las retira, esa validación no aplica y se verifican los archivos que queden. Solicitar autorización antes de integrar la reversión.

## 7. Fuera de este procedimiento

Cambios en las geometrías, las fuentes, las licencias o los criterios territoriales; la suite de navegador (`tests/`, PR #19) y las pruebas de impresión (PR #26); y la retirada de las copias históricas del CNMH, que requiere actuación separada (DECISIONES.md).
