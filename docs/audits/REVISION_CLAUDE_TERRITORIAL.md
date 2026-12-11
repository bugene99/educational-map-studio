# Revisión independiente de la auditoría territorial · Claude Code

- **Fecha de corte:** 11-12-2026.
- **Revisor:** Claude Code (arquitectura, datos y revisión independiente).
- **Objeto:** `docs/audits/AUDITORIA_TERRITORIAL.md`, elaborado por ChatGPT. Corresponde al Issue #7 y al PR #8, con head `f56ba82` y merge `489bc23`, fusionado el 11-12-2026 a las 21:08 UTC sin comentarios de revisión.
- **Contexto adicional:** se revisó el PR #10 (`7279199`, abierto), que añade el §12 al mismo archivo. El registro colombiano CO1–CO12 y la conciliación con esta revisión figuran al final del §4 (actualización del 11-12-2026).
- **Base técnica:** `index.html`, blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b` (SHA-256 `9cbd8546…e3a08`), sin cambios desde v2.0.
- **Issue de esta revisión:** #11.

> Documento de revisión. No es una decisión aprobada. No modifica la aplicación, los datos, las geometrías ni DECISIONES.md. Todas las decisiones finales corresponden a Nicolás Rocha.

---

## 1. Resumen ejecutivo

**Dictamen.** La auditoría de ChatGPT es sólida en lo conceptual y prudente en lo jurídico. Separa estatus, reconocimiento, reclamación y control. Evita atribuir a la ONU adjudicaciones que sus textos no hacen. Advierte con acierto sobre proyectos no adoptados y documentos de parte. De las 35 afirmaciones del registro del §4.1:
- 25 quedan **confirmadas**, casi todas por registro oficial indexado (V2), no por lectura del texto íntegro (§12).
- 6 son **parcialmente correctas**.
- 1 es **incorrecta**.
- 2 están **insuficientemente documentadas**.
- 1 queda **pendiente de verificación**.

El fallo principal no es jurídico. Es de **auditoría de datos**: ChatGPT no ejecutó la aplicación ni identificó la procedencia de los datos. Por eso no detectó varios problemas que esta revisión confirma con pruebas.

**Hallazgos nuevos o corregidos de mayor peso:**

1. **T-02 · P0 · Serranilla y Bajo Nuevo.**
   - **Qué muestra el mapa mundial y por países:** ambas formaciones aparecen como entidades separadas de Colombia, con los rótulos «Isla Serranilla» (`SER`) y «Bajo Nuevo» (`BJN`). Natural Earth las clasifica como *Indeterminate* y las describe como «reclamadas por Colombia, Honduras o Jamaica, Nicaragua y Estados Unidos».
   - **Qué decidió la CIJ:** en 2012 atribuyó ambas a Colombia frente a Nicaragua.
   - **Rótulos intercambiados:** el polígono llamado «Isla Serranilla» está a 2,0 km de las coordenadas publicadas de Bajo Nuevo y a 128 km de las de Serranilla.
   - **Qué muestra el modo Colombia:** el departamento 88 del DANE embebido contiene solo San Andrés, Providencia y Santa Catalina. No incluye ninguno de los cayos septentrionales.
   - **Qué dijo ChatGPT:** «Bajo Nuevo sin coincidencia». Es **incorrecto**: el error procede de un punto de control mío de la revisión v2, que no tocó el polígono diminuto. Corrijo ese resultado en esta revisión.
2. **T-04 · P1 · Procedencia identificada.**
   - Las 258 entidades de `countries` coinciden exactamente, en código y en nombre español, con `ne_10m_admin_0_countries` de Natural Earth (rama master, `VERSION` 5.2.0-pre; último cambio cultural registrado 5.1.2 del 13-5-2022).
   - Las capas de áreas disputadas de Natural Earth existen y son de dominio público. Sin embargo, están **desactualizadas** para usos de «control efectivo»:
     - Nagorno Karabaj aparece todavía como *breakaway*, según el alto el fuego de 2020.
     - En Ucrania solo figuran Crimea y dos áreas del Donbás de 2022.
   - No sirven, por sí solas, para el modo «Control territorial efectivo» con fecha reciente.
3. **T-03 · P1 · Nombres heredados sin revisión editorial.** Los nombres proceden literalmente de `NAME_ES` de Natural Earth. Incluyen:
   - Un error de hecho: las islas Spratly aparecen como «Isla Wake».
   - Una ambigüedad pedagógica grave: la zona de amortiguación de Chipre se llama «Línea Verde», el mismo nombre que la línea de armisticio de 1949 en Israel y Palestina.
   - Denominaciones propias de una de las partes sin calificativo, por ejemplo «República Turca del Norte de Chipre».
4. **T-01 · P0 (H-01, se mantiene) · Criterio mixto.** La base no es ni una vista jurídica ni una vista de control coherente:
   - Crimea se asigna a Rusia, pero Donetsk, Luhansk, Mariúpol, Melitópol y la orilla izquierda de Jersón se asignan a Ucrania.
   - El Golán y las Granjas de Shebaa se asignan a Israel.
   - El Sahara se divide por el berm.
   - ChatGPT identificó el P0, pero no explicitó esta incoherencia interna.
5. **Actualizaciones jurídicas verificadas:**
   - S/RES/2797 (2025), adoptada 11-0-3, confirmada.
   - El proyecto S/2026/868 fue **vetado por la Federación de Rusia** (11-1-3) y MINURSO expiró. ChatGPT omite el veto y el proyecto ruso rechazado.
   - S/RES/2815 (2026), adoptada 13-0-2, confirmada.
   - El reconocimiento israelí de Somalilandia del 26-12-2025 está confirmado.
   - Son **parcialmente correctas** la cita de A/RES/79/229 para el Golán (es la resolución sobre recursos naturales) y la caracterización de la opinión de la CIJ del 22-10-2025.
   - Queda **insuficientemente documentado** el número A/RES/80/264.

**Recomendación sobre el PR #8:** *aprobar con correcciones*. El PR ya está fusionado; no procede revertirlo. Las correcciones se integrarían mediante un PR de fe de erratas de su autor, o dentro del PR #10 antes de su fusión, a decisión de Nicolás. H-01 sigue abierto y bloquea la publicación (§14).

---

## 2. Metodología

1. **Lectura completa:** AGENTS.md, DECISIONES.md, PLAN.md, CREDITOS.md, LICENSE y CONTRIBUTING.md; AUDITORIA_CODEX_V2, REVISION_CLAUDE_V2, AUDITORIA_LICENCIAS_2026, AUDITORIA_TERRITORIAL (PR #8) y su §12 (PR #10). También el cuerpo de los Issues #5 y #7 y el de los PR #8 y #10, y la suite `tests/` de Codex fusionada en el PR #9 (`d53d477`).
2. **Verificación documental:**
   - **Acceso:** el proxy de esta sesión bloquea `un.org`, `docs.un.org`, `icj-cij.org`, `api.icj-cij.org` y `naturalearthdata.com` (HTTP 403, *connect_rejected*). El agente de lectura web tampoco resolvió esos dominios.
   - **Método:** se usó un buscador web cuyos resultados reproducen registros y fragmentos de fuentes oficiales: `press.un.org`, `digitallibrary.un.org`, `un.org/unispal`, `icj-cij.org`, `peacekeeping.un.org`, `cancilleria.gov.co` y `gov.il`.
   - **Niveles de verificación:**
     - **V1:** texto oficial leído íntegro.
     - **V2:** registro o fragmento oficial indexado (símbolo, fecha, votación, título).
     - **V3:** fuente secundaria concordante.
     - **V0:** no verificado.
   - **Alcance real:** ningún texto de la ONU ni de la CIJ alcanzó V1 en esta sesión. Esta es la principal limitación (§12).
3. **Auditoría de datos,** solo lectura:
   - Extracción de atributos (código, nombre y continente) de `countries` sin exportar geometría.
   - Cotejo con Natural Earth descargado de `raw.githubusercontent.com/nvkelso/natural-earth-vector`, de dominio público.
   - 77 puntos de control de punto en polígono en Chromium mediante las funciones `project` e `isPointInFill` de la propia aplicación.
   - Inspección del panel Israel/Palestina y de la extensión del departamento 88.
4. **Clasificación:**
   - **Severidad:** P0 bloquea la publicación; P1 es grave; P2, moderado; P3, mejora recomendada.
   - **Afirmaciones:** Confirmada, Parcialmente correcta, Incorrecta, Insuficientemente documentada o Pendiente de verificación.
5. **Separación entre pruebas y opinión:** las pruebas ejecutadas figuran en el §10. Lo que se infiere sin prueba se marca como hipótesis.

---

## 3. Matriz de verificación por territorio

**Columnas:**
- **«v2.0 (punto → entidad)»:** resultado reproducido en esta revisión (`resultados/territorial.json`).
- **«Afirmaciones de ChatGPT»:** veredicto sobre las afirmaciones de su ficha.
- **«Nivel»:** nivel de verificación de las fuentes clave.

| Caso | v2.0 (punto → entidad) | Estado jurídico y hechos recientes verificados | Afirmaciones de ChatGPT | Nivel |
| --- | --- | --- | --- | --- |
| Palestina e Israel | Ramala, Belén, Hebrón y Gaza → PSX; Ciudad Vieja de Jerusalén → ISR | A/RES/67/19 (29-11-2012). S/RES/2334 (23-12-2016). CIJ, opinión de 19-7-2024: el §285 declara ilícita la presencia continuada (11 votos contra 4). A/RES/ES-10/24 (18-9-2024; 124-14-43). CIJ, opinión de 22-10-2025 (caso 196): obligaciones respecto de la ONU y otros organismos en el territorio ocupado | Confirmadas, salvo «22-10-2025 reafirma hallazgos de 2024» (parcialmente correcta, T-06) | V2 |
| Jerusalén Oriental | Ciudad Vieja → ISR; ninguna entidad propia | S/RES/478 (1980) y S/RES/2334. Natural Earth tiene polígonos «East Jerusalem», «No Man's Land» y «Mount Scopus» en `ne_10m_admin_0_disputed_areas` | Confirmada: el modo «un» no la delimita por separado. ChatGPT no menciona que existe una geometría abierta en Natural Earth | V2 / V1 (Natural Earth) |
| Golán | Katzrin, Majdal Shams y Shebaa → ISR | S/RES/497 (17-12-1981), S/RES/350 (1974). Natural Earth tiene «Golan Heights» (*Indeterminate*) y «UNDOF Zone» | Parcialmente correcta: A/RES/79/229 es la resolución sobre recursos naturales (T-07). Confirmado que el modo «Palestina histórica» incluye el Golán y Shebaa (T-13) | V2 |
| Crimea y regiones ocupadas de Ucrania | Simferópol y Sebastopol → RUS. Donetsk, Luhansk, Mariúpol, Melitópol, Zaporiyia y Oleshky → UKR | A/RES/68/262 (27-3-2014), A/RES/ES-11/4 (12-10-2022). A/HRC/62/59: informe del Secretario General examinado el 3-7-2026. Sin alto el fuego general al 11-12-2026; propuestas de treguas festivas el 11-12-2026 (V3) | Confirmadas. Omisión: el criterio mixto RUS/UKR de la base (T-01) | V2 |
| Sahara Occidental | El Aaiún y Smara → MAR. Bir Lehlu y Tifariti → SAH. Dajla → ninguna | CIJ, opinión de 1975. S/RES/690 (1991). S/RES/2797 (31-10-2025; 11-0-3; China, Pakistán y Rusia se abstienen; Argelia no participó). S/2026/868 (EE. UU.) vetado por Rusia el 30-10-2026 (11-1-3). Proyecto ruso rechazado (3-1-11). MINURSO cesó el 31-10-2026; debate en la Asamblea General sobre el veto (GA/12807) | Confirmada en lo esencial. «Alternando MAR y SAH» es impreciso (T-14). Omite el veto (T-05) | V2 |
| Kosovo | Pristina → KOS | S/RES/1244 (1999). CIJ, opinión de 22-7-2010 | Confirmada | V2 |
| Taiwán | Taipéi y Kinmen → TWN «República de China» | A/RES/2758 (XXVI) no menciona Taiwán | Confirmada. La denominación del dato requiere decisión (T-03) | V2 |
| Cachemira y Aksai Chin | Srinagar y Leh → IND. Gilgit y Muzaffarabad → PAK. Aksai Chin y Shaksgam → CHN. Siachen → KAS (entidad propia) | S/RES/47 (1948). Acuerdo de Simla (1972) | Confirmada. No menciona que Siachen ya existe como entidad en los datos | V2 |
| Chipre del Norte | Kyrenia y Nicosia norte → CYN. Akrotiri → WSB. Dekelia → ESB. Zona de amortiguación → CNM «Línea Verde» | S/RES/541 (1983), S/RES/550 (1984). S/RES/2815, adoptada el 30-1-2026 (13-0-2; Pakistán y Somalia se abstienen); UNFICYP prorrogada hasta el 31-1-2027 | Confirmada. Las fuentes 541 y 550 citadas son reproducciones de una parte (T-15) | V2 |
| Malvinas | Stanley → FLK «Islas Malvinas» | A/RES/2065 (XX) (1965), A/RES/3160 (1973) | Confirmada. Georgias del Sur: SGS existe con continente «Seven seas», y el punto de Grytviken no coincide con el polígono simplificado | V2 |
| Esequibo | Centro y Anna Regina → GUY | CIJ, caso 171: audiencias de fondo del 4 al 11-5-2026; sin sentencia de fondo localizada al 11-12-2026. Medidas provisionales de 1-12-2023 y orden de 2025 | Pendiente: la fecha «1-5-2025» no se confirmó (el índice muestra una entrada del 2-5-2025, T-09) | V2 / V0 |
| Kuriles del sur | Iturup y Shikotan → RUS. El punto de Kunashir no coincide | Disputa bilateral; no hay resolución de la ONU | Confirmada | V3 |
| Abjasia y Osetia del Sur | Sujumi y Tsjinvali → GEO | S/RES/1808 (2008). Resolución de la Asamblea General de 4-6-2026 sobre desplazados (A/80/L.73, GA/12763) | Insuficientemente documentada: el número A/RES/80/264 no se verificó (T-08) | V2 |
| Transnistria | Tiraspol → MDA | A/RES/72/282 (2018) | Confirmada | V3 |
| Somalilandia | Hargeisa y Las Anod → SOL | Reconocimiento israelí del 26-12-2025 confirmado. El de Sudán del Sur no está confirmado. EE. UU. no reconoce | Confirmada. El control oriental está mal representado, y Las Anod queda en SOL (T-16) | V2 / V3 |
| Nagorno Karabaj | Jankendi/Stepanakert → AZE | S/RES/822, 853, 874 y 884 (1993). Casos CIJ 180 y 181: sentencias sobre excepciones preliminares de 12-11-2024. Sin retiro confirmado: Armenia lo condiciona a la firma del tratado de paz rubricado (V3, noviembre de 2026) | Confirmada. Natural Earth conserva la entidad *breakaway* de 2020, que no debe usarse (T-04) | V2 |
| San Andrés, Serranilla y Bajo Nuevo | San Andrés y Providencia → COL. Serranilla y Bajo Nuevo (coordenadas publicadas) → ninguna. Puntos representativos de Natural Earth → «Bajo Nuevo» (BJN) e «Isla Serranilla» (SER), con nombres intercambiados | CIJ, caso 124: 2007 (las tres islas mayores quedan resueltas por el tratado de 1928) y 19-11-2012 (siete grupos a Colombia). Caso 154 (13-7-2023). Caso 155 (21-4-2022) | **Incorrecta:** «Bajo Nuevo sin coincidencia» oculta que los datos atribuyen esas formaciones a entidades no colombianas (T-02) | V2 / V1 (Natural Earth) |
| Otros presentes en los datos | Bir Tawil → BRT. Halaib → EGY. Abyei → SDN. Ilemi → KEN. Gibraltar → GIB. Ceuta y Melilla → ESP. Mayotte → FRA. Paracel → CHN. Arunachal → IND. Belice sur → BLZ. Guantánamo → USG (polígono). Sin coincidencia: Senkaku, Dokdo, Itu Aba, Scarborough (existe SCR), Diego García, Isla de Aves, Quitasueño, Serrana, Roncador, Alburquerque | — | El §6 de ChatGPT trata como «candidatos no verificados» casos que ya existen como entidades (T-11) | V1 (datos) |

---

## 4. Errores y omisiones de ChatGPT

### 4.1 Registro de afirmaciones revisadas

| # | Afirmación de ChatGPT (PR #8) | Clasificación | Ref. |
| --- | --- | --- | --- |
| 1 | Palestina, Estado observador no miembro (A/RES/67/19) | Confirmada | V2 |
| 2 | S/RES/2334: los asentamientos carecen de validez jurídica | Confirmada | V2 |
| 3 | S/RES/478 sobre Jerusalén | Confirmada | V2 |
| 4 | CIJ 2024, §285: presencia ilícita | Confirmada | V2 |
| 5 | CIJ 22-10-2025 «reafirma hallazgos de 2024» | Parcialmente correcta | T-06 |
| 6 | A/RES/ES-10/24 | Confirmada | V2 |
| 7 | A/RES/181(II) fue una recomendación | Confirmada | V2 |
| 8 | El modo «un» no delimita Jerusalén Oriental | Confirmada | P-7 |
| 9 | El modo «region» puede incluir el Golán | Confirmada | T-13 |
| 10 | Ucrania: A/RES/68/262 y ES-11/4 | Confirmada | V2 |
| 11 | A/HRC/62/59 (2026) | Confirmada | V2 |
| 12 | Sahara: CIJ 1975, A/RES/1514, S/RES/690 | Confirmada | V2 |
| 13 | S/RES/2797 no adjudica soberanía; negociación sobre la base de la propuesta marroquí | Confirmada | V2 |
| 14 | S/RES/2797 «consideró viable la autonomía» | Parcialmente correcta | §4, otras |
| 15 | S/2026/868 no adoptado; MINURSO expiró | Confirmada (omite el veto) | T-05 |
| 16 | Puntos «alternando MAR y SAH» | Parcialmente correcta | T-14 |
| 17 | Kosovo: S/RES/1244 y CIJ 2010 | Confirmada | V2 |
| 18 | A/RES/2758 no menciona Taiwán | Confirmada | V2 |
| 19 | Cachemira: S/RES/47 (1948) | Confirmada | V2 |
| 20 | S/RES/541 y 550 (citadas mediante gov.cy) | Insuficientemente documentada | T-15 |
| 21 | S/RES/2815 prorroga UNFICYP hasta el 31-1-2027 | Confirmada | V2 |
| 22 | Malvinas: A/RES/2065 y 3160 | Confirmada | V2 |
| 23 | Esequibo: sin sentencia de fondo | Confirmada | V2 |
| 24 | Esequibo: orden de 1-5-2025 | Pendiente de verificación | T-09 |
| 25 | Golán: S/RES/497 | Confirmada | V2 |
| 26 | Golán: A/RES/79/229 como fuente | Parcialmente correcta | T-07 |
| 27 | Abjasia: S/RES/1808 | Confirmada | V2 |
| 28 | A/RES/80/264 | Insuficientemente documentada | T-08 |
| 29 | Transnistria: A/RES/72/282 | Confirmada | V3 |
| 30 | Israel reconoce Somalilandia el 26-12-2025 | Confirmada | V2/V3 |
| 31 | Nagorno Karabaj: resoluciones de 1993, A/RES/62/243 y control azerí desde 2023 | Confirmada | V2 |
| 32 | San Andrés: CIJ 2007, 2012, 2022 y 2023 | Confirmada | V2 |
| 33 | «Bajo Nuevo sin coincidencia» como diagnóstico de los datos | Incorrecta | T-02 |
| 34 | La vista de Natural Earth es *de facto* (H-01) | Parcialmente correcta (incompleta) | T-01 |
| 35 | El §6 enumera candidatos «no verificados» | Parcialmente correcta | T-11 |

### 4.2 Hallazgos

Cada hallazgo indica: afirmación original, verificación, evidencia, fuente primaria, corrección, impacto y criterio de aceptación.

### T-02 · P0 · Serranilla y Bajo Nuevo atribuidas a entidades no colombianas y con nombres intercambiados

- **Afirmación original:** fila del §3: «San Andrés COL; Bajo Nuevo sin coincidencia». §5.6: «la coincidencia vacía de Bajo Nuevo en el SVG no prueba ausencia de tierra o de derechos».
- **Verificación:** **Incorrecta** como diagnóstico.
- **Evidencia:**
  - `countries` contiene `SER` «Isla Serranilla» y `BJN` «Bajo Nuevo», con continente *North America*. Ambas son seleccionables en «Países y territorios».
  - En Natural Earth (`NOTE_BRK`), BJN figura como «Claimed by Colombia, Jamaica, Nicaragua and the United States» y SER como «Claimed by Colombia, Honduras, Nicaragua, and the United States».
  - Punto representativo de SER (−78,6378; 15,8656): a 2,0 km de las coordenadas publicadas de Bajo Nuevo (15°53′N 78°38′W) y a 128,1 km de las de Serranilla (15°50′N 79°50′W).
  - Punto representativo de BJN: a 17,1 km de Serranilla y a 145,5 km de Bajo Nuevo.
  - El departamento 88 embebido (DANE) tiene 3 partes entre 12,48° y 13,39° N. No incluye ningún cayo al norte de Providencia.
  - Resultados en `resultados/natural_earth_cotejo.json`, `territorial.json` y `archipielago_dane.json`.
- **Autocorrección:** en REVISION_CLAUDE_V2 usé el punto (−78,64; 15,88) con la etiqueta «Bajo Nuevo» y obtuve «ninguna». El punto quedó a unos 1,6 km del polígono diminuto llamado «Isla Serranilla», así que el resultado era correcto, pero la conclusión fue engañosa. La suite de Codex (`tests/test_cartography.py`, `test_v2_de_facto_control_points`) fija ese punto con resultado `None`. Debe revisarse en el Issue #5, sin intervención mía en su rama.
- **Fuente primaria:**
  - CIJ, *Territorial and Maritime Dispute (Nicaragua v. Colombia)*, sentencia de 19-11-2012, parte dispositiva §251(1): soberanía de Colombia sobre Alburquerque, Bajo Nuevo, Este-Sudeste, Quitasueño, Roncador, Serrana y Serranilla (V2, resumen oficial indexado).
  - Coordenadas: fuentes V3 concordantes. Pendiente de cotejo V1 con la sentencia.
- **Corrección propuesta:**
  1. Documentar que los datos heredan una clasificación de Natural Earth que no refleja la sentencia de 2012 entre las partes ni la posición colombiana, y que rotula las formaciones de forma intercambiada.
  2. En el modo jurídico, representar los siete grupos como parte de Colombia, con nota «soberanía insular conforme a la CIJ (2012) entre Colombia y Nicaragua; reclamaciones de terceros no resueltas por esa sentencia».
  3. Corregir la ubicación de los nombres.
  4. Añadir los cayos al modo Colombia mediante un recuadro.
- **Impacto:**
  - **Jurídico:** el producto educativo colombiano contradice una sentencia de la CIJ en la que Colombia es parte.
  - **Cartográfico:** nombres en el lugar equivocado.
  - **Técnico:** prueba de regresión mal etiquetada.
- **Criterio de aceptación:**
  - En el modo jurídico, los 7 puntos de control de §251(1) devuelven Colombia o un recuadro colombiano identificado.
  - Ningún nombre queda a más de 5 km de su coordenada publicada.
  - Existe una prueba automatizada que lo comprueba.

### T-01 · P0 (H-01) · La base mezcla criterios jurídicos y de control

- **Afirmación original:** §3: la vista de Natural Earth es *de facto* y no debe presentarse como jurídica.
- **Verificación:** **Parcialmente correcta**. El diagnóstico general es acertado, pero falta mostrar que la base no es coherente ni siquiera como vista de control.
- **Evidencia:**
  - Crimea y Sebastopol → RUS, mientras que Donetsk, Luhansk, Mariúpol, Melitópol y Oleshky → UKR. Es una instantánea de Natural Earth de 2022 que no corresponde ni a la referencia jurídica (A/RES/68/262 y ES-11/4) ni al control fechado.
  - Golán y Shebaa → ISR.
  - El Sahara está dividido por el berm.
  - Abjasia, Osetia y Transnistria se integran en sus Estados.
  - Natural Earth lo explica así: la columna por defecto es su criterio editorial *de facto*, y las variantes `FCLASS_*` son puntos de vista nacionales. Entre los 33 puntos de vista no hay uno colombiano (`FCLASS_CO` no existe).
- **Fuentes:** A/RES/68/262 y A/RES/ES-11/4 (V2); CHANGELOG de Natural Earth 5.1.2: «Ukraine's boundary POV updated… Default boundary values remains same» (V1).
- **Corrección:** declarar en la auditoría que la base por defecto debe sustituirse, no anotarse. Construir el modo jurídico desde un registro propio (§8), no desde `fclass` por defecto.
- **Impacto:** jurídico y pedagógico. Si se presenta sin aviso, el alumno percibe una mezcla de criterios como si fuera neutralidad.
- **Criterio:** H-01 se cierra cuando los puntos de control de cada caso del §3 devuelven, en cada modo, el resultado aprobado por Nicolás en una tabla versionada, y cuando la vista por defecto no reproduce ningún resultado *de facto* sin aviso visible.

### T-03 · P1 · Nombres españoles heredados de Natural Earth sin revisión editorial

- **Afirmación original:** ChatGPT discute denominaciones en las fichas de Taiwán, Malvinas y Chipre, pero no identifica su origen.
- **Verificación:** **Omisión**.
- **Evidencia:** los 258 nombres coinciden exactamente con `NAME_ES` de Natural Earth 10m (`natural_earth_cotejo.json`: 0 diferencias). Casos problemáticos:
  - **PGA «Isla Wake»:** el polígono corresponde a las Spratly. Wake pertenece a UMI. Es un **error de hecho**.
  - **CNM «Línea Verde»:** es la zona de amortiguación de la ONU en Chipre. Choca con la «Línea Verde» de 1949, que el propio panel Israel/Palestina usa como concepto.
  - **CYN «República Turca del Norte de Chipre»:** denominación propia, sin calificativo. S/RES/541 considera inválida la declaración.
  - **TWN «República de China»:** decisión de nomenclatura pendiente.
  - **FLK «Islas Malvinas»:** sin doble denominación.
  - **SAH, PSX y KOS:** sin nota de estatus.
  - **SER y BJN:** véase T-02.
- **Fuente:** Natural Earth (V1, atributos); S/RES/541 (V2).
- **Corrección:** crear un diccionario de nombres propio, revisado y bilingüe, con campo `name_policy`. No usar `NAME_ES` sin revisar para las 31 entidades marcadas por Natural Earth (`natural_earth_atributos.json`).
- **Impacto:** cartográfico y pedagógico; neutralidad.
- **Criterio:** ninguna de las 31 entidades usa `NAME_ES` sin una entrada revisada. Hay una prueba que compara los nombres mostrados con el diccionario aprobado.

### T-04 · P1 · Natural Earth identificado, pero sus capas de disputa están desactualizadas

- **Afirmación original:** §12.4 (PR #10): Natural Earth es «candidato prioritario; extracto local sin versión/hash upstream trazado».
- **Verificación:** **Parcialmente correcta**. Se confirma la traza; falta advertir de la vigencia.
- **Evidencia:**
  - Código y nombre: 258/258 coinciden con Natural Earth 10m (rama master, `VERSION` 5.2.0-pre).
  - Existen `ne_10m_admin_0_disputed_areas` (99 entidades), `ne_10m_admin_0_boundary_lines_disputed_areas`, `ne_50m_admin_0_breakaway_disputed_areas` (28) y variantes `countries_iso` y `countries_tlc`.
  - Las capas no recogen:
    - el control azerí de 2023 (AZE sigue como «Self admin.; Claimed by Azer.»);
    - la ocupación de 2022 fuera del Donbás;
    - la situación de Gaza;
    - el fin de MINURSO.
  - El último cambio de las capas culturales en el CHANGELOG es 5.1.2 (13-5-2022).
- **Fuente:** repositorio `nvkelso/natural-earth-vector` (V1). Licencia: dominio público según el README del proveedor (V1). La página de términos no se consultó por el bloqueo; véase la auditoría de licencias.
- **Corrección:** usar Natural Earth para la geometría de base y para las áreas disputadas estables, como Jerusalén Oriental, el Golán, la zona de la UNDOF, Siachen, Bir Tawil, Halaib y Abyei. El control fechado requiere otra fuente o un trazado propio documentado.
- **Impacto:** técnico y cartográfico. El modo «Control territorial efectivo» no es implementable con Natural Earth sin advertir que el dato es de 2022.
- **Criterio:** cada capa registra la URL, el commit upstream, el SHA-256, la fecha de observación y la fecha de revisión. La interfaz muestra «dato de control a [fecha]».

### T-05 · P3 · MINURSO: omite el veto y el proyecto ruso

- **Afirmación original:** §4.3: «el proyecto S/2026/868… no fue adoptado; tampoco prosperaron las dos propuestas… comunicado ONU, 31-10-2026».
- **Verificación:** **Confirmada**, con omisión.
- **Evidencia:** el 30-10-2026, S/2026/868 obtuvo 11 votos a favor, 1 en contra (Federación de Rusia, miembro permanente) y 3 abstenciones (China, Pakistán y Somalia). El proyecto ruso S/2026/870 obtuvo 3-1-11. Hay una declaración del portavoz sobre el fin del mandato, y la Asamblea General examinó el veto (GA/12807).
- **Fuentes:** press.un.org SC/16498 y GA/12807; peacekeeping.un.org, declaración del portavoz; news.un.org de noviembre de 2026 (V2).
- **Corrección:** consignar el veto, el proyecto rival y la fecha de la votación (30-10-2026).
- **Impacto:** jurídico menor; mejora la trazabilidad.
- **Criterio:** la ficha cita el registro de votación con símbolo y fecha.

### T-06 · P3 · Alcance de la opinión de la CIJ de 22-10-2025

- **Afirmación original:** «CIJ 22-10-2025 reafirma hallazgos de 2024».
- **Verificación:** **Parcialmente correcta**.
- **Evidencia:** la opinión (caso 196) versa sobre las obligaciones de Israel respecto de la presencia y actividades de la ONU, otros organismos y terceros Estados en el territorio palestino ocupado, incluida la UNRWA. Se apoya en la de 2024 y examina hechos posteriores al 7-10-2023. No es una fuente de delimitación.
- **Fuente:** resumen y comunicado de la CIJ de 22-10-2025, reproducidos en UNISPAL (V2).
- **Corrección:** citarla como fuente sobre la condición de potencia ocupante y sus obligaciones, no como fuente cartográfica.
- **Criterio:** cada fuente de la ficha indica para qué afirmación se usa.

### T-07 · P2 · Golán: resolución citada inadecuada

- **Afirmación original:** fuente «A/RES/79/229» en el §5.1.
- **Verificación:** **Parcialmente correcta**.
- **Evidencia:** A/RES/79/229 trata la soberanía permanente sobre los recursos naturales del pueblo palestino y de la población árabe del Golán sirio ocupado. Las resoluciones específicas son:
  - «The Syrian Golan» (proyecto A/79/L.19, adoptado el 3-12-2024, 97-8-64).
  - «The occupied Syrian Golan» (registro de la Biblioteca Digital A/RES/79/90, 150-4-25).
  - Los números se obtuvieron de registros indexados y deben cotejarse.
- **Fuentes:** UNISPAL, Biblioteca Digital ONU, press.un.org GA/12661 (V2).
- **Corrección:** citar la resolución específica y, si se mantiene, la 79/229 como complementaria.
- **Criterio:** cada resolución citada tiene símbolo, fecha, votación y párrafo pertinente cotejado.

### T-08 · P2 · A/RES/80/264 sin verificación de número

- **Afirmación original:** §5.2: «A/RES/80/264, 2026».
- **Verificación:** **Insuficientemente documentada**.
- **Evidencia:** la Asamblea adoptó el 4-6-2026 el proyecto A/80/L.73 sobre desplazados de Abjasia y de la región de Tsjinvali (GA/12763). No se localizó el símbolo definitivo. A/RES/80/263 corresponde a la resolución sobre la opinión climática del 20-5-2026, así que 80/264 es plausible pero no está confirmado.
- **Corrección:** consignar el proyecto, la fecha y el comunicado, y cotejar el símbolo en la Biblioteca Digital.
- **Criterio:** símbolo verificado en V1.

### T-09 · P2 · Esequibo: estado procesal y fecha de la orden

- **Afirmación original:** «órdenes 1-12-2023 y 1-5-2025»; «no se identificó una sentencia final».
- **Verificación:**
  - Fallo pendiente: **Confirmada**. Audiencias de fondo del 4 al 11-5-2026; no se localizó sentencia al 11-12-2026.
  - Fecha de la orden: **Pendiente**. El índice de la CIJ muestra una entrada del 2-5-2025 que no pudo leerse.
- **Fuentes:** icj-cij.org, caso 171 (V2, índice).
- **Corrección:** confirmar la fecha y añadir que la fase de fondo concluyó en mayo de 2026. Bloquear el contorno «definitivo».
- **Criterio:** la ficha refleja el último acto del expediente con fecha de consulta.

### T-10 · P2 · No se ejecutó la aplicación ni se verificó la procedencia

- **Afirmación original:** §1: la auditoría se basa en los JSON de Claude y Codex.
- **Verificación:** **Confirmada** como limitación declarada, pero tiene consecuencias. T-02, T-03, T-11 y T-13 solo podían detectarse ejecutando o cotejando los datos.
- **Corrección:** toda ficha que afirme el estado de v2.0 debe apoyarse en una prueba reproducible.
- **Criterio:** cada fila del §3 enlaza un resultado de prueba.

### T-11 · P2 · El §6 trata como «no verificados» casos que ya existen en los datos

- **Verificación:** **Parcialmente correcta**.
- **Evidencia:**
  - Entidades propias en v2.0: Siachen (KAS), Bir Tawil (BRT), Campo de hielo Patagónico Sur (SPI), Isla Brasilera (BRI), Bajo de Masinloc (SCR), Spratly (PGA «Isla Wake»), Guantánamo (USG), Baikonur (KAB), Akrotiri y Dekelia (WSB/ESB), Gibraltar (GIB), Territorio Británico del Océano Índico (IOT), Georgias del Sur (SGS) y Antártida (ATA).
  - Absorbidos en un Estado sin aviso: Abyei → SDN; Halaib → EGY; Ilemi → KEN; Shebaa → ISR; Mayotte → FRA; Ceuta y Melilla → ESP; Paracel → CHN; Arunachal → IND.
  - Sin polígono al nivel de simplificación actual: Senkaku, Dokdo, Itu Aba, Diego García, Isla de Aves, Quitasueño, Serrana, Roncador y Alburquerque.
- **Corrección:** sustituir la lista por un inventario con estado (en los datos / absorbido / ausente) y prioridad.
- **Criterio:** el inventario cubre las 31 entidades marcadas por Natural Earth y las 99 áreas de `disputed_areas`, con decisión por fila.

### T-12 · P2 · Prueba de regresión con etiqueta errónea (coordinación con el Issue #5)

- **Evidencia:** `tests/test_cartography.py` incluye `(-78.64, 15.88, None)`, heredado de mi punto «Bajo Nuevo».
- **Corrección:** Codex, en el Issue #5, valora sustituirlo por pruebas de los puntos representativos de SER y BJN y por una prueba de nombres. No modifico su rama.
- **Criterio:** una prueba falla si cambian el nombre o la posición de esas entidades.

### T-13 · P2 · El modo «Palestina histórica» incluye el Golán y Shebaa

- **Afirmación original:** §3: «region une geometrías actuales, pudiendo incluir Golán».
- **Verificación:** **Confirmada**, ahora con prueba. Katzrin, Majdal Shams y Shebaa → ISR, y por tanto quedan dentro de la unión ISR+PSX.
- **Corrección:** retirar el modo, o recortar con la geometría «Golan Heights» y «Shebaa Farms» de Natural Earth y renombrarlo «Israel y Palestina (conjunto actual)», sin «histórica».
- **Criterio:** los puntos del Golán y de Shebaa quedan fuera de ese modo.

### T-14 · P3 · «Puntos alternando MAR y SAH»

- **Verificación:** **Parcialmente correcta**. El patrón es espacial, no alterno: al oeste del berm → MAR (El Aaiún, Smara); al este → SAH (Bir Lehlu, Tifariti); Dajla queda sin coincidencia por la simplificación de la costa.
- **Corrección:** describirlo como «división por el berm».

### T-15 · P3 · Citas de las resoluciones 541 y 550 mediante una reproducción de parte

- **Verificación:** **Insuficientemente documentada** como fuente primaria.
- **Corrección:** citar el texto del Consejo en docs.un.org (S/RES/541(1983), S/RES/550(1984)).

### T-16 · P2 · Somalilandia: control oriental

- **Afirmación original:** «áreas orientales son disputadas».
- **Verificación:** **Confirmada** como advertencia.
- **Evidencia:** Las Anod (Sool) → SOL en v2.0.
- **Hipótesis (V0):** el control de Hargeisa sobre partes de Sool cambió desde 2023. No se verificó con fuente primaria.
- **Otros datos:** el reconocimiento de Sudán del Sur aparece en una fuente (V3) sin confirmación posterior. No usarlo.
- **Criterio:** la capa de control de Somalilandia indica su fecha y fuente, o se desactiva.

### Otras afirmaciones confirmadas (sin hallazgo)

- A/RES/2758 no menciona Taiwán.
- S/RES/497 declara nula la imposición de leyes israelíes.
- A/RES/181(II) era una recomendación.
- S/RES/2797 no adjudica soberanía. El texto llama a negociaciones sobre la base de la propuesta marroquí y menciona la autodeterminación. La expresión «consideró viable la autonomía» simplifica el texto, que habla de un resultado posiblemente «most feasible»: es parcialmente correcta como paráfrasis.
- El reconocimiento israelí de Somalilandia (26-12-2025) y la carta de Somalia como «posición de parte».
- S/RES/2815 prorroga UNFICYP hasta el 31-1-2027.
- A/HRC/62/59 es un informe del Secretario General (HRC62).
- La CIJ en 2007 y 2012 distingue la soberanía insular de la delimitación.
- Caso 154 (2023) y caso 155 (2022).
- A/RES/62/243 (2008) y A/RES/72/282 (2018).
- Kosovo (2010).

### Sobre el PR #10 (§12): registro colombiano y conciliación

**Actualización del 11-12-2026.** El proxy bloquea la descarga directa de `cancilleria.gov.co`. Las páginas se leyeron mediante la copia almacenada de la herramienta de lectura web (fecha de copia indicada), que devuelve un extracto, no el HTML íntegro. Por eso el nivel máximo es V2.

| Ref. | Afirmación del PR #10 | Resultado | Nivel y nota |
| --- | --- | --- | --- |
| CO1 | Reconocimiento de Palestina el 3-8-2018; credenciales palestinas el 28-7-2026 | **Confirmada.** La ficha bilateral da ambas fechas y no menciona revocación ni revisión del reconocimiento | V2 (copia del 10-12-2026) |
| CO2 | Relaciones con Israel restablecidas el 11-8-2026 tras la ruptura de 2024 | **Confirmada.** La ficha no indica el día de la ruptura | V2 (copia del 27-11-2026) |
| CO3 | Embajada en Jerusalén inaugurada el 14-10-2026 | **Confirmada.** El comunicado no menciona capitalidad, Jerusalén Oriental ni la ubicación de la sede: la cautela del PR #10 («no atribuir una frontera municipal») es correcta | V2 (copia del 7-12-2026) |
| CO4 | Reconocimiento de la soberanía israelí sobre el Golán, 10-8-2026 | **Confirmada** | V2 |
| CO5 | Conversación con Ucrania del 9 de octubre | **Confirmada.** Texto: «rechazo al uso de la fuerza contra la integridad territorial o la independencia política de cualquier Estado». No nombra a Rusia ni a Crimea, y el año no figura en el texto (2026 por contexto). Coincide con «no es una delimitación específica» | V2 (copia del 4-12-2026) |
| CO6 | Soberanía marroquí sobre el Sahara y congelación de relaciones con la RASD, 10-8-2026 | **Confirmada** | V2 |
| CO7 | Kosovo: relaciones desde 2019, acuerdos del 27-3-2026 y credenciales del 21-8-2026 | **Parcialmente verificada.** La ficha bilateral da relaciones diplomáticas desde el 3-3-2019, sin fecha de reconocimiento separada. Los acuerdos y las credenciales constan en el índice de la Cancillería, pero no se leyeron | V2 / V0 (fecha de reconocimiento) |
| CO8 | Política de una sola China, comunicado de 2025 | **Confirmada, con riesgo de vigencia.** El comunicado es del 26-11-2025, anterior al cambio de gobierno del 7-8-2026. No se localizó un pronunciamiento posterior. Debe llevar `review_by` | V2 (copia del 10-12-2026) |
| CO9 | Relaciones con la República de Chipre | **Pendiente.** La ficha no pudo leerse (error del sitio) | V0 |
| CO10 | Respaldo a Argentina en la disputa de soberanía | **Confirmada en el texto:** «constante respaldo de Colombia a los legítimos derechos de la República Argentina en la disputa de soberanía» sobre Malvinas, Georgias del Sur, Sándwich del Sur y espacios marítimos circundantes. La página no indica la fecha; la de 2023 se infiere del bicentenario. Vigencia posterior no verificada | V2 (copia del 17-11-2026) |
| CO11 | Participación en el diálogo de Kingstown, diciembre de 2023 | **Confirmada.** Asistencia del canciller Leyva; el texto no toma posición sobre la soberanía del Esequibo. La fecha (14-12-2023) se infiere del archivo de la foto | V2 |
| CO12 | Casos CIJ 124, 154 y 155 | **Confirmada** (§3). La posición ejecutiva de 2026 sobre su aplicación no se verificó | V2 / V0 |

Además, un medio informa de que Colombia votó en contra, en noviembre de 2026, de la resolución sobre recursos naturales palestinos (V3). Es pertinente para el pendiente «votos colombianos».

**Conciliación con esta revisión.**

- **Coinciden:** H-01 sigue abierto; la vista por defecto es la referencia jurídica internacional; la posición colombiana es opcional, con nota de divergencia y nunca «mapa ONU»; registros separados de estatus, reclamación, control y fuentes, sin booleano `disputed`; no redistribuir cartas de la ONU ni de la CIJ; objetivo de 8 pt en exportaciones; fixtures de prueba independientes; Esequibo sin sentencia de fondo.
- **Debe corregirse en el PR #10 antes de fusionarlo:**
  1. §12.1, fila COL: sustituir «Bajo Nuevo sin coincidencia» por el diagnóstico de T-02 (P0).
  2. §12.5: Serranilla y Bajo Nuevo no son «candidatos a investigación adicional». La soberanía frente a Nicaragua está resuelta (CIJ 2012, §251); lo pendiente son las reclamaciones de terceros y la corrección de los datos.
  3. §12.4: sustituir «extracto local sin versión/hash upstream trazado» por la procedencia identificada en T-04, con la advertencia de que las capas de disputa son de 2022.
  4. §12.5, selector: ajustarlo a la decisión de Nicolás del 11-12-2026 (tres modos y capa de notas colombianas; §7).
  5. §12.2: añadir `review_by` a CO8 y CO10 y marcar CO9 como pendiente.
  6. Siguen sin corregir los hallazgos del PR #8: T-03, T-05–T-09, T-11, T-13 y T-15.
- **Incorporado del PR #10 a esta revisión:** el registro de reconocimientos (`recognition_by`) pasa al §8 como `recognition.json`, porque la capa de notas colombianas depende de él.

---

## 5. Hallazgos técnicos

1. **Procedencia.** `countries` = Natural Earth 10m `admin_0_countries`, columna por defecto *de facto*. Coinciden los 258 códigos `ADM0_A3` y los 258 `NAME_ES`. No es el 50m: faltan 16 códigos allí, entre ellos BJN, SER, SCR, PGA y CNM.
2. **Entidades marcadas por Natural Earth** (31; `natural_earth_atributos.json`):
   - **Tipo `Indeterminate`:** PSX, SAH, CNM, KAS, BRI, SPI, BRT, ATA, PGA, BJN, SER y SCR.
   - **Tipo `Disputed`:** ISR, KOS, GIB, IOT y FLK.
   - **`Sovereign` con nota «Self admin.; Claimed by…»:** SOL, CYN y TWN.
   - **Arriendos y bases:** USG, KAB, ESB y WSB.
   - **Dependencias:** las restantes.
3. **Continente «Seven seas (open ocean)»:** 9 entidades (ATF, SYC, HMD, SHN, MUS, IOT, MDV, SGS y CLP). Seychelles, Mauricio y Maldivas son Estados y quedan fuera de los filtros continentales. Esto afecta a la selección por continente; no es un problema territorial, pero sí de usabilidad.
4. **Superposición.** Natural Earth `admin_0_countries` es una partición sin superposiciones; las áreas disputadas son una capa aparte. La v2.0 solo usa la partición, así que hoy no hay superposiciones, pero tampoco hay representación de reclamaciones. Las capas de reclamación, por definición, se superpondrán: la arquitectura debe admitirlo (§8).
5. **Islas pequeñas.** 10 de los 77 puntos no coinciden por la simplificación (§3, última fila). Afecta a Colombia (Quitasueño, Serrana, Roncador, Alburquerque), a Asia oriental y al Índico.
6. **Panel Israel/Palestina.**
   - Modos: `standard`, `un` y `region`.
   - Fuentes: el panel solo ofrece el texto «Consultar aviso y fuentes».
   - Solo aparece con el ámbito «país» y una región que contenga ISR o PSX. No hay paneles equivalentes para otros casos.
7. **Geometrías abiertas para implementar las recomendaciones:**
   - Disponibles en Natural Earth, de dominio público: Jerusalén Oriental, Golán, zona de la UNDOF, zona de amortiguación de Chipre, Siachen, Aksai Chin y otras áreas indias, chinas o paquistaníes, Halaib, Bir Tawil, Abyei (SDN «Claimed by South Sudan»), Crimea, Kuriles, Malvinas, Georgias, Chagos y la línea de disputa del Esequibo (GUY «Claimed by Venezuela»).
   - No disponibles, o desactualizadas: Cisjordania por zonas de Oslo, control en Gaza, frente de Ucrania, berm actualizado, control en Somalilandia, Nagorno Karabaj posterior a 2023 y delimitación marítima colombiana. Para estas hacen falta fuentes adicionales con licencia verificada, o un trazado propio desde coordenadas de sentencias y tratados, que son hechos no protegidos (hipótesis jurídica pendiente de la auditoría de licencias).
8. **Redistribución.** Natural Earth es de dominio público (V1 en el README). Las cartas de la ONU (UNISPAL, UNMOGIP 3828, UNFICYP) no tienen licencia abierta verificada y no deben redistribuirse; coincido con el §12.4 de ChatGPT. Esta revisión no incluye geometrías: solo atributos, códigos, nombres, extensiones y puntos de control.

---

## 6. Evaluación jurídica

- **Marco.** El enfoque de ChatGPT es correcto y coherente con DECISIONES.md:
  - distingue las resoluciones del Consejo con efecto jurídico (497, 541 y 478) de las de la Asamblea (recomendatorias, con valor declarativo);
  - distingue las opiniones consultivas de la CIJ (no vinculantes en sí mismas, pero autorizadas) de las sentencias contenciosas (obligatorias entre las partes, art. 59 del Estatuto);
  - trata como posición de parte las cartas de Estados distribuidas como documentos de la ONU.
- **Principios que conviene explicitar en la interfaz y en los datos:**
  1. **Efecto relativo de las sentencias** (art. 59). Es la base para tratar Serranilla y Bajo Nuevo, colombianas frente a Nicaragua y con reclamaciones de terceros no resueltas.
  2. **La ONU no reconoce Estados;** lo hacen los Estados. La admisión como miembro es un acto distinto. Afecta a Kosovo, Palestina, Taiwán y Somalilandia.
  3. **Territorio no autónomo ≠ territorio en disputa.** El Sahara y las Malvinas están en la lista del Comité Especial; Gibraltar también. Natural Earth marca Gibraltar como «Disputed», pero el informe no lo trata.
  4. **Ocupación** (Golán, territorio palestino, regiones de Ucrania) ≠ **reclamación** ≠ **administración separatista**. El esquema de tramas propuesto lo recoge.
- **Riesgos de sesgo detectados:**
  - Usar los nombres propios de una parte sin calificativo (T-03).
  - Usar el punto de vista *de facto* de Natural Earth como neutral (T-01).
  - Presentar la posición colombiana (PR #10) como alternativa equivalente a la referencia internacional. ChatGPT lo evita al proponerla como opcional y con nota de divergencia; coincido.
- **Rigor histórico.** «Palestina histórica» no debe usarse sin geometría del Mandato y con rótulo fechado (T-13). Nagorno Karabaj de 1994 y 2020 solo puede usarse como mapa histórico explícito.

---

## 7. Evaluación del diseño y UX

**Tres modos.** La división es suficiente y comprensible si cada modo responde a una pregunta: «¿Qué dice el derecho internacional?», «¿Quién controla hoy, y a qué fecha?» y «¿Quién reclama qué?». El PR #10 propone además «Perspectiva oficial de Colombia» y «Vista histórica». Cinco modos en un selector son demasiados para docentes no especialistas y duplican conceptos. Recomendación:
- un solo selector con los **tres modos**;
- la perspectiva colombiana como **capa de notas** que se puede activar sobre el modo jurídico (casos de divergencia marcados con un número);
- la vista histórica solo dentro de la ficha de cada caso, cuando exista geometría validada.

**Decisión de Nicolás (11-12-2026):** se adopta esta opción (tres modos y capa de notas colombianas).

**Ubicación.**
- El panel actual solo aparece con Israel y Palestina. El selector debe ser global y estar en «Estilo y contenido», con valor por defecto «Referencia jurídica internacional».
- La ficha de caso, con fuentes y fecha, debe abrirse al pulsar el territorio o una nota numerada.

**Convenciones monocromas** (§7 de ChatGPT). Propone 6 tipos de línea y 2 tramas. A 0,25 mm en A4 o Carta y fotocopia, distinguir trazos, puntos y trazo-punto exige longitudes mínimas. Propuesta medible:
- Frontera internacional: continua, 0,35 mm.
- Límite en disputa: discontinua 2,0 mm / 1,0 mm, 0,3 mm.
- Línea de control o armisticio: trazo-punto 3,0 / 0,8 / 0,5 / 0,8 mm.
- Reclamación: punteada, 0,6 mm de paso.
- Una sola trama (45°, 1,5 mm de separación) para «ocupado o administrado sin título reconocido».
- La distinción entre ocupación y administración separatista se hace con notas, no con una segunda trama. Dos tramas cruzadas en áreas pequeñas (Golán, Jerusalén, Abjasia) se vuelven ilegibles.

**Islas pequeñas.** Usar un símbolo puntual con halo y un número de nota cuando el polígono mida menos de 1 mm a la escala de salida. Aplica a Serranilla, Bajo Nuevo, Scarborough y Senkaku.

**Exportación y mapa mudo.**
- Al ocultar nombres, se conservan los símbolos y los números de nota.
- La leyenda territorial y la fecha de los datos son obligatorias en PNG, PDF y SVG cuando el área visible contenga un caso.
- Hoy la leyenda territorial mide unos 5,3–5,7 pt al imprimir en Carta (H-10, `tests/BASELINE.md`). Objetivo: 8 pt o más.

**Móvil.** La ficha del caso debe ser una hoja inferior con el foco gestionado. El selector de modo no debe añadir un nivel más de menús.

**ES/EN.** Los textos de ChatGPT del §8 son claros. Hay que evitar «histórica» (T-13) y los nombres de parte (T-03). Pendiente: revisar la longitud en EN, donde las cadenas suelen ser un 10–20 % más largas, para evitar desbordamientos a 320 px.

**Accesibilidad.**
- No depender del patrón visual: cada caso visible debe tener un nombre accesible y una nota textual equivalente.
- El selector necesita una etiqueta y una descripción (`aria-describedby`) con la fecha.

**Rendimiento.** Las áreas de disputa de Natural Earth 10m pesan unos 700 KB en GeoJSON sin cuantizar. Cuantizadas y filtradas a los casos aprobados, la estimación es de unos 60–120 KB (hipótesis, no medida). Deben cargarse bajo demanda al cambiar de modo, no en la carga inicial.

**Neutralidad.** El modo por defecto jurídico, más las notas con fuente, es la opción más defendible. Ningún modo debe llamarse «mapa ONU», porque la ONU no publica una geometría única; coincido con DECISIONES.md.

---

## 8. Propuesta de arquitectura (no implementada)

**Principio:** la geometría no lleva el estatus. Los modos son vistas calculadas a partir de registros independientes.

```
data/territorial/
  units.json          # unidades territoriales con ID estable y referencias a geometría
  geometry/           # TopoJSON cuantizado por escala (110m/50m/10m), generado offline
  status.json         # estatus jurídico por unidad, con fuentes
  claims.json         # reclamaciones: actor, alcance (unit_ids o geometría), fuentes, fechas
  control.json        # control: actor, alcance, observed_at, incertidumbre, fuente, licencia
  lines.json          # segmentos tipados: international|disputed|control|claim|maritime
  names.json          # nombres ES/EN revisados y name_policy
  recognition.json    # reconocimientos y posiciones por Estado: acto, fecha, vigencia, fuente
  sources.json        # catálogo de fuentes: órgano, símbolo, fecha, párrafo, URL, nivel V0–V3
  CHANGELOG.md        # cambios territoriales fechados
```

- **ID estable:** `ems:t:<slug>`, por ejemplo `ems:t:western-sahara` o `ems:t:serranilla`. No depende de `ADM0_A3`. Se mapea a Natural Earth en `units.json` (`ne_adm0_a3`, `ne_version`, `ne_commit`, `sha256`).
- **Reconocimientos** (incorporado del §12.5 del PR #10): `{unit_id, by_state, stance, act, date, in_force, review_by, source_id}`. `stance` toma valores como `recognizes_sovereignty_of:<actor>`, `supports_claim_of:<actor>`, `recognizes_state`, `one_china` o `no_position_verified`. La ausencia de registro significa «sin posición verificada», no neutralidad.
- **Registro mínimo por fuente:** `{id, organ, symbol, date, paragraph, url, accessed, level, supports:[status|claim|control|name]}`.
- **Fechas:** `as_of` en control, `review_by` en casos dinámicos (Ucrania, Gaza, Sahara, Esequibo, Somalilandia) y `approved_by` / `approved_at`. La aprobación la hace Nicolás.
- **Modos como funciones:**
  - `legal(unit)`: soberano según `status.json`, más trama si `status ∈ {occupied, nsgt, disputed}`.
  - `control(unit, date)`: controlador vigente en `control.json`.
  - `claims(unit)`: unión de `claims.json`.
  - `notes_col(unit)`: capa de notas activable sobre `legal(unit)`. Toma `recognition.json` filtrado por `by_state = COL`; si la posición colombiana difiere del modo jurídico, muestra una nota numerada de divergencia con acto, fecha y fuente. No modifica geometría ni colores.
  - Un solo renderizador; la leyenda se deriva de los mismos registros.
- **Topología:** un script offline (Python con Shapely; no es dependencia en tiempo de ejecución) genera arcos compartidos, de modo que una frontera se dibuja una vez y se tipa por segmento. El sitio sigue siendo HTML, CSS y JS estáticos.
- **Mecanismo de actualización:**
  - Plantilla de issue «Actualización territorial».
  - Una prueba falla si se supera `review_by`.
  - Cada cambio actualiza `CHANGELOG.md` y las fichas, con revisión de un agente distinto del autor y aprobación de Nicolás.
- **Pruebas** (propuestas para el Issue #5; Codex decide la integración):
  1. Puntos de control por modo, con un fixture JSON independiente que incluya los puntos del §3 y las 7 formaciones de la sentencia de 2012.
  2. Nombres mostrados igual a `names.json` para las 31 entidades marcadas.
  3. Cada unidad con `status` tiene al menos una fuente V1 o V2 con símbolo y fecha.
  4. Topología: cobertura sin huecos ni solapes en la partición; reclamaciones superpuestas permitidas solo en `claims`.
  5. Exportaciones: si el encuadre contiene un caso, el SVG, PNG o PDF contiene la leyenda, la fecha y la nota. Tamaño ≥ 8 pt en Carta y A4.
  6. Distancia nombre–coordenada ≤ 5 km en islas.
  7. Ningún `review_by` vencido.

### Criterios de aceptación medibles

| ID | Criterio | Medida |
| --- | --- | --- |
| CA-1 | Modo por defecto jurídico | 100 % de los puntos del fixture devuelven el resultado aprobado |
| CA-2 | Fuentes | 100 % de las unidades con estatus tienen fuente con símbolo, fecha y nivel ≥ V2; V1 antes de publicar |
| CA-3 | Nombres | 0 entidades marcadas con `NAME_ES` sin revisar |
| CA-4 | Colombia | 7/7 formaciones de 2012 representadas y rotuladas a ≤ 5 km |
| CA-5 | Legibilidad | Leyenda y notas ≥ 8 pt; líneas distinguibles en escala de grises a 300 dpi (prueba visual registrada) |
| CA-6 | Rendimiento | Capa territorial bajo demanda; sin aumento de la carga inicial; ≤ 150 KB gzip por modo (objetivo a medir) |
| CA-7 | Vigencia | 0 `review_by` vencidos en el momento de publicar |
| CA-8 | Notas colombianas | 100 % de las notas con acto, fecha, fuente ≥ V2 y `review_by`; 0 casos sin registro presentados como posición colombiana |

---

## 9. Plan de implementación (propuesto; cada fase requiere issue, rama y aprobación)

0. **Fe de erratas documental** (autor: ChatGPT), en el PR #10 o en un PR aparte: T-02, T-03, T-05–T-09, T-11, T-13–T-15. Sin código.
1. **Decisiones de Nicolás** (§13): modo por defecto, nombres, Colombia y casos en alcance.
2. **Esquema y registro** (Claude): `sources.json`, `status.json` y `names.json` para los casos del §3, sin geometría nueva. Revisión: ChatGPT (fuentes) y Codex (pruebas).
3. **Pruebas primero** (Codex, Issue #5): fixtures territoriales y pruebas que fallan contra v2.0 (deben fallar T-01, T-02 y T-03).
4. **Geometría** (Claude): pipeline offline desde Natural Earth con commit fijado, recorte de las áreas disputadas aprobadas y archipiélago colombiano desde las coordenadas de las sentencias. Requiere que el monolito ya esté dividido, por turnos de edición; no editar `index.html` en paralelo.
5. **Interfaz** (Codex): selector global, fichas, leyenda y exportaciones. Accesibilidad y móvil.
6. **Control fechado:** solo para los casos con fuente fiable y redistribuible. Si no la hay, el modo queda desactivado para ese caso.

---

## 10. Pruebas ejecutadas y resultados

| # | Prueba | Herramienta | Resultado | Archivo |
| --- | --- | --- | --- | --- |
| P-1 | Integridad de `index.html` | `git ls-tree` | Blob `ff903cf5…` sin cambios | — |
| P-2 | Cotejo de códigos y nombres con Natural Earth 10m y 50m | Python, `natural_earth_cotejo.py` | 258/258 códigos y 0 diferencias de nombre con 10m; el 50m no cubre 16 códigos | `natural_earth_cotejo.json` |
| P-3 | Atributos de las capas de disputa de Natural Earth | Python | 99 áreas 10m; 28 *breakaway* 50m; 31 entidades marcadas | `natural_earth_atributos.json` |
| P-4 | 77 puntos de control | Playwright para Python, Chrome for Testing 158.0.8127.88, servidor local gzip | Véase §3; 0 errores de consola | `territorial.json` |
| P-5 | Distancias SER y BJN frente a las coordenadas publicadas | pyproj, Geod WGS84 | SER→Bajo Nuevo 2,0 km; BJN→Serranilla 17,1 km | `natural_earth_cotejo.json` |
| P-6 | Extensión del departamento 88 y del contorno nacional | Playwright | 3 partes; latitud máxima 13,3945° | `archipielago_dane.json` |
| P-7 | Panel Israel/Palestina | Playwright | 3 modos; fuentes solo «Consultar aviso y fuentes» | `territorial.json` |
| P-8 | Continentes y selector | Playwright | 9 entidades en «Seven seas»; 259 opciones de país | `territorial.json` |

**Sin ejecutar:**
- Firefox y WebKit.
- Dispositivos reales.
- Impresión física.
- Medición de rendimiento de capas nuevas (no existen).
- Lectura V1 de los textos de la ONU y la CIJ.

---

## 11. Fuentes primarias (con nivel de verificación)

Se usaron registros indexados de dominios oficiales. Los enlaces no se abrieron directamente desde esta sesión por el bloqueo del proxy, salvo Natural Earth en GitHub.

**Natural Earth (V1):**
- `raw.githubusercontent.com/nvkelso/natural-earth-vector/master/`: VERSION, README.md, CHANGELOG.
- `geojson/ne_10m_admin_0_countries.geojson`, `ne_10m_admin_0_disputed_areas.geojson`, `ne_50m_admin_0_breakaway_disputed_areas.geojson` y `ne_10m_admin_0_boundary_lines_disputed_areas.geojson`, descargados el 11-12-2026.

**Consejo de Seguridad (V2):**
- [Resolución 2797 (2025), registro](https://digitallibrary.un.org/record/4093660).
- [SC/16208](https://press.un.org/en/2025/sc16208.doc.htm).
- [SC/16498, 30-10-2026](https://press.un.org/en/2026/sc16498).
- [GA/12807, debate sobre el veto](https://press.un.org/en/2026/ga12807.doc.htm).
- [Declaración del portavoz sobre el fin de MINURSO](https://peacekeeping.un.org/en/speeches-and-statements/statement-attributable-to-the-spokesperson-for-the-40).
- [UN News, 11-2026](https://news.un.org/en/story/2026/11/1168717).
- [SC/16286, resolución 2815 (2026)](https://press.un.org/en/2026/sc16286.doc.htm).

**Asamblea General (V2):**
- [A/RES/ES-10/24, registro](https://digitallibrary.un.org/record/4062853).
- [«The occupied Syrian Golan», registro](https://digitallibrary.un.org/record/4070781).
- [A/79/L.19 «The Syrian Golan»](https://un.org/unispal/document/the-syrian-golan-draft-ga-resolution-22nov24).
- [GA/12661](https://press.un.org/en/2024/ga12661.doc.htm).
- [GA/12763, desplazados de Georgia, 4-6-2026](https://press.un.org/en/2026/ga12763.doc.htm).

**CIJ (V2):**
- [Opinión del 19-7-2024 (nodo 204160)](https://www.icj-cij.org/index.php/node/204160) y [resumen](https://icj-cij.org/node/204176).
- [Opinión del 22-10-2025, resumen en UNISPAL](https://www.un.org/unispal/wp-content/uploads/2025/10/196-20251022-sum-01-00-en.pdf).
- [Caso 171](https://www.icj-cij.org/en/case/171) y [audiencias de fondo 2026](https://www.icj-cij.org/multimedia/206330).
- [Caso 124](https://www.icj-cij.org/en/case/124) y [resumen de la sentencia de 2012](https://icj-cij.org/node/103952).
- [Caso 154, resumen de 2023](https://www.icj-cij.org/index.php/node/202955).
- [Casos 180 y 181, sentencias de 12-11-2024](https://www.icj-cij.org/index.php/node/204315).

**Consejo de Derechos Humanos (V2):** [HRC62, programa con A/HRC/62/59](https://hrc62session.sched.com/event/2Nx9S); [UNOG, 3-7-2026](https://www.unognewsroom.org/teleprompter/en/3188/hrc-62-human-rights-in-ukraine-03-july-2026).

**Estados (V2; son posiciones de parte):**
- [Cancillería de Colombia, Golán, 10-8-2026](https://cancilleria.gov.co/sala-de-prensa/noticias/colombia-reconoce-la-soberania-de-israel-sobre-los-altos-del-golan).
- [Cancillería de Colombia, RASD](https://cancilleria.gov.co/sala-de-prensa/noticias/colombia-congela-relaciones-diplomaticas-con-la-entidad-denominada-como-republica-arabe-saharaui-democratica-rasd).
- Israel, reconocimiento de Somalilandia, 26-12-2025: el anuncio oficial es el citado por ChatGPT en gov.il; corroborado en V3 por [Al Jazeera](https://aljazeera.com/news/2025/12/26/israel-becomes-first-country-to-recognise-somaliland).

**V3, solo corroboración:**
- Coordenadas de Serranilla y Bajo Nuevo: [Serranilla Bank](https://en.wikipedia.org/wiki/Serranilla_Bank) y [Bajo Nuevo Bank](https://en.wikipedia.org/wiki/Bajo_Nuevo_Bank).
- Ucrania: [Kyiv Independent](https://kyivindependent.com/ukraine-ready-for-ceasefire-along-current-front-line-zelensky-says/).
- Armenia y Azerbaiyán: [news.az](https://news.az/news/armenia-to-withdraw-claims-against-azerbaijan-after-peace-treaty).

---

## 12. Limitaciones

1. **Acceso a fuentes.** No se leyó íntegramente ningún texto de la ONU ni de la CIJ: el proxy bloquea sus dominios. Todas las verificaciones jurídicas son V2 o V3. Antes de publicar, alguien con acceso debe cotejar en V1, como mínimo:
   - S/RES/2797 (párrafos operativos);
   - SC/16498 y S/2026/868;
   - el §285 de la opinión de 2024;
   - el §251 de la sentencia de 2012 y la descripción de la ubicación de las formaciones;
   - el símbolo de A/RES/80/264;
   - la fecha de la orden de 2025 en el caso 171.
2. **Intercambio SER/BJN.** Se apoya en coordenadas V3 concordantes. Es muy probable, pero debe confirmarse con la sentencia.
3. **Versión de Natural Earth.** Se identificó la rama y la versión, no el commit exacto. La coincidencia de códigos y nombres no prueba que las geometrías sean idénticas; la geometría de v2.0 está simplificada.
4. **Control actual** (Ucrania, Gaza, Somalilandia, Sahara tras MINURSO): no verificado a 11-12-2026. Ningún resultado de esta revisión debe usarse como dato de control.
5. **Registro colombiano del PR #10.** CO1–CO8 y CO10–CO12 se verificaron en V2 mediante copias almacenadas, no en texto íntegro. CO9 queda pendiente y la fecha de reconocimiento de Kosovo (CO7) no se verificó.
6. **Sin pruebas** en Firefox, WebKit, dispositivos reales ni impresión física.
7. **Hipótesis no verificadas:** el control actual en Sool (T-16), el peso de la capa territorial (§7) y la condición de hecho no protegido de las coordenadas de sentencias (§5.7).

---

## 13. Decisiones que requieren aprobación de Nicolás

1. **Modo por defecto:** «Referencia jurídica internacional» como único modo por defecto y retirada de la vista *de facto* sin aviso (H-01).
2. **Número de modos:** **decidido el 11-12-2026:** tres modos más una capa de notas colombianas (§7).
3. **Serranilla y Bajo Nuevo:** representarlas como colombianas en el modo jurídico, con nota sobre los terceros (T-02).
4. **Nomenclatura:** Taiwán, Chipre del Norte, Malvinas/Falkland, Kosovo, Palestina y Sahara Occidental (T-03). Incluye la corrección de «Isla Wake» → «Islas Spratly» y de «Línea Verde» → «Zona de amortiguación de la ONU (Chipre)».
5. **«Palestina histórica»:** retirarla o renombrarla (T-13).
6. **Alcance de los casos** para la primera versión pública. Lista mínima sugerida: los del §3, más Gibraltar, Chagos y Siachen.
7. **Fuentes de control:** autorizar fuentes de control con licencia, o desactivar el modo de control por caso.
8. **Fe de erratas:** si las correcciones del §4 se integran en el PR #10 o en un PR aparte, y quién las redacta. Se sugiere a ChatGPT como autor del informe.

---

## 14. Recomendación sobre el PR #8

**Aprobar con correcciones.** El PR ya está fusionado en `main` (489bc23).

- **Mantener:** el marco conceptual, las fichas jurídicas y las advertencias sobre proyectos no adoptados y documentos de parte. Son correctos y útiles.
- **No basta para cerrar H-01 ni para publicar,** por tres motivos:
  1. Contiene un error material sobre Colombia (T-02).
  2. No identificó la procedencia de los nombres ni de los datos (T-03, T-04).
  3. Tiene citas que hay que precisar (T-05–T-09, T-15).
- **No se propone revertir el merge.** Se propone que las correcciones del §4 se integren mediante una fe de erratas de su autor, antes de fusionar el PR #10 o en él.
- **H-01 (P0) sigue abierto.** T-02 se añade como bloqueo de publicación.

**Pasos de reversión de esta revisión:** es solo documentación. Cerrar el PR sin fusionar, o, si se fusiona, revertir el commit `docs: revisión independiente de la auditoría territorial`.

**Autoría y decisión final del proyecto: Nicolás Rocha.**
