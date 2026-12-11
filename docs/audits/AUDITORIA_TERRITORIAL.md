# Auditoría territorial · Educational Map Studio

**Fecha de corte documental:** 11 de diciembre de 2026.  
**Estado:** propuesta para revisión independiente y aprobación expresa de Nicolás Rocha. No es una política aprobada, un mapa oficial de Naciones Unidas ni un dictamen jurídico.  
**Alcance:** Issue #7, relacionado con #2, #3, #4 y #6; hallazgo H-01/P0. Cambio exclusivamente documental.

## 1. Resumen ejecutivo

La vista política de v2.0 mezcla asignaciones de facto con otras de derecho, sin distinguirlas sistemáticamente. La prioridad no es elegir un único mapa que resuelva todas las disputas, sino separar cuatro variables: título/estatus jurídico, reconocimiento diplomático, reclamación declarada y administración/control efectivo. La propuesta es una referencia jurídica internacional por defecto, apoyada en documentos de la ONU y otros instrumentos pertinentes, con capas alternativas explícitas y fechadas. No se equipara una anexión rechazada por la ONU a una controversia de soberanía no resuelta.

Bloqueos P0: geometrías y versiones exactas no trazadas; asignaciones erróneas en la vista predeterminada; falta de separación de líneas y avisos exportados; derechos de redistribución e historial pendientes (auditoría #6). Este informe no autoriza publicar ni modificar la aplicación.

## 2. Reglas y metodología

Base examinada: main, commit [351ec255](https://github.com/bugene99/educational-map-studio/tree/351ec255afdcc85e2420d27e77be13eced23cdf1). Documentación: [DECISIONES.md](../../DECISIONES.md), [AGENTS.md](../../AGENTS.md), [PLAN.md](../../PLAN.md), [LICENSE](../../LICENSE), [CREDITOS.md](../../CREDITOS.md), [CONTRIBUTING.md](../../CONTRIBUTING.md), [Codex V2](AUDITORIA_CODEX_V2.md), [Claude V2](REVISION_CLAUDE_V2.md), [licencias](AUDITORIA_LICENCIAS_2026.md). Evidencia: [puntos Claude](evidence/claude-v2/resultados/claude_v2.json), [Sahara](evidence/claude-v2/resultados/sahara_limites.json), [datos](evidence/claude-v2/resultados/datos_v2.json), [variantes Codex](evidence/codex-v2/resultados/resultados.json). Referencia HTML de Claude: blob ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b; tamaño reportado 36.099.407 bytes. No se ejecutó el HTML ni se descargó el monolito completo en esta investigación. Se leyeron informes y resultados JSON versionados; no se recalcularon las geometrías ni se validó el catálogo íntegro de 259 entradas.

Jerarquía de fuentes: Carta y tratados pertinentes; sentencias y órdenes de la Corte Internacional de Justicia (CIJ) con su alcance procesal; resoluciones adoptadas (no borradores), diferenciando Consejo de Seguridad y Asamblea General; documentación de misiones/Secretaría para hechos geográficos; declaraciones de las partes como evidencia de sus posiciones; Natural Earth como proveedor de geometrías y no como árbitro. Las opiniones consultivas no son sentencias contenciosas; las órdenes de medidas provisionales son vinculantes para sus destinatarios y no prejuzgan el fondo. No toda resolución de la Asamblea es jurídicamente vinculante; el efecto de cada disposición del Consejo depende de su texto y contexto. Una carta de un Estado distribuida por la ONU no se convierte en posición de la ONU.

Fuentes generales consultadas: [Carta ONU](https://www.un.org/en/about-us/un-charter/full-text), [UN Geospatial, servicios y avisos](https://www.un.org/geospatial/en/mapsgeo/webservices), [UNCTAD, aviso cartográfico](https://unctad.org/map-disclaimer), [permisos cartográficos de la ONU](https://www.un.org/geospatial/en/mandates/public), [política de fronteras disputadas Natural Earth](https://www.naturalearthdata.com/about/disputed-boundaries-policy/). El aviso de la ONU separa representación y aceptación oficial; el aviso UNCTAD identifica varias controversias sin decidir su solución. Natural Earth describe su criterio predeterminado de facto y capas auxiliares de reclamaciones. Su edición concreta en v2.0 no está identificada: no se asume que la política o geometría actual de su sitio corresponda al extracto integrado.

Las fechas de documentos se indican en cada ficha. El corte documental NO es una fecha de observación de control en terreno. No se dispone de polígonos de control verificados al 11-12-2026; para guerras o cambios rápidos la vista de control requiere una instantánea fechada, fuente y licencia; en ausencia de ellas mostrar «sin datos verificados» en lugar de interpolar una frontera. Las fichas no son una auditoría exhaustiva de todos los documentos posteriores; revisar fuentes dinámicas antes de aprobación y de cada publicación.

## 3. Diagnóstico técnico reproducible a partir de evidencia existente

| Punto o caso | Asignación encontrada por Claude (códigos del dato, no códigos oficiales de soberanía) | Acción propuesta |
| --- | --- | --- |
| Simferópol | RUS | Reasignar referencia jurídica a Ucrania; capa de ocupación aparte |
| Donetsk y ciudad de Zaporiyia | UKR | Conservar referencia; no inferir el control de ambas ciudades ni de los óblasts completos |
| Jerusalén Oriental y Golán | ISR | Separar territorio palestino y territorio sirio ocupado |
| Ramala y Gaza | PSX | Conservar identificación palestina, revisar contornos y Jerusalén Oriental |
| El Aaiún, Smara; Dajla | MAR; MAR; sin coincidencia | Restituir unidad territorial del Sahara Occidental; investigar ausencia en Dajla |
| Srinagar, Gilgit, Aksai Chin | IND, PAK, CHN | Delimitar zona disputada y separar administraciones |
| Puerto Argentino/Stanley | FLK | Mantener entidad separada con nota y doble denominación |
| Esequibo | GUY | Conservar administración identificada, marcar área disputada |
| Taipéi; Pristina; Kyrenia | TWN; KOS; CYN | Etiquetas diferenciadas, no equivalentes a Estados miembros ONU |
| Iturup | RUS | Marcar cuatro grupos de islas reclamadas por Japón |
| Sujumi; Tsjinvali; Tiraspol | GEO; GEO; MDA | Mantener referencia jurídica; documentar entidades de facto |
| Hargeisa | SOL | Distinguir Somalia y administración/entidad separatista con reconocimiento parcial |
| Stepanakert/Khankendi | AZE | Mantener referencia, contextualizar historia, no dibujar enclave independiente actual |
| San Andrés; Bajo Nuevo | COL; sin coincidencia | Verificar recuadros e islas; no convertir ausencia gráfica en ausencia de soberanía |

Claude documentó que el polígono SAH cubre solo parte oriental; su JSON confirma puntos interiores alternando MAR y SAH. No demuestra exactitud de la línea del berm. Codex verificó 3 variantes Israel/Palestina: standard (0 overlays), un (1), region (2). La variante un no delimita Jerusalén Oriental; region une geometrías actuales, pudiendo incluir Golán: no reconstruye el Mandato británico. No conservar la etiqueta «histórica» sin geometría históricamente validada. Los resultados de punto-en-polígono son una evidencia de asignación del SVG, no de soberanía ni de control actualizado.

## 4. Fichas prioritarias

Para cada ficha: J = estatus jurídico/reconocimiento; R = reclamaciones/posiciones; C = control/administración en términos generales (fecha o fuente de referencia cuando disponible); F = fuentes primarias y alcance; P = representación propuesta; A = alternativas; N = aviso bilingüe. Los avisos son originales de este informe, no textos oficiales ni citas de la ONU.

### 4.1 Israel y Palestina, incluida Jerusalén Oriental (P0)

- J: Israel es Estado miembro ONU desde 1949. Palestina tiene estatus de Estado observador no miembro desde 2012; el territorio palestino ocupado desde 1967 comprende Cisjordania, incluida Jerusalén Oriental, y Gaza. La CIJ (2024) concluyó que la presencia continuada de Israel en ese territorio es ilícita y debe terminar con rapidez. La Línea Verde es línea de armisticio de 1949, no una frontera final negociada; la referencia a las líneas del 4-6-1967 no fija todos los trazados definitivos.
- R: el Estado de Palestina reivindica ese territorio y Jerusalén Oriental como capital. Israel considera Jerusalén su capital unificada y mantiene posiciones de seguridad y territoriales que no equivalen al reconocimiento internacional de la anexión; el estatus final está sujeto a negociación conforme a las referencias internacionales.
- C: Israel administra Jerusalén Oriental y mantiene ocupación y control militar de distinto alcance en Cisjordania y Gaza; la Autoridad Palestina ejerce funciones civiles/locales limitadas en partes de Cisjordania, con áreas A/B/C de los acuerdos de Oslo; Gaza ha tenido administración de facto de Hamás desde 2007 y control militar/restricciones israelíes cambiantes durante la guerra y posteriores acuerdos. No inferir un controlador único de Gaza en diciembre de 2026. OCHA documentó restricciones y líneas temporales el 26-6-2026, no fronteras soberanas ni una instantánea de diciembre.
- F: [A/RES/67/19, 29-11-2012, párrs. 1–4](https://mandates.un.org/mandate/A/RES/67/19); [S/RES/2334, 23-12-2016, párrs. 1 y 3](https://www.un.org/unispal/document/unsc-resolution-2334-illegality-israeli-settlements/) rechaza cambios a líneas del 4-6-1967 salvo acuerdo y declara sin validez jurídica los asentamientos; [S/RES/478, 20-8-1980](https://docs.un.org/S/RES/478(1980)) sobre Jerusalén; [CIJ opinión 19-7-2024, párr. 285](https://www.un.org/unispal/document/advisory-opinion-icj-19jul24/); [CIJ 22-10-2025](https://www.un.org/unispal/document/icj-advisory-opinion-22oct2025/) reafirma hallazgos de 2024; [A/RES/ES-10/24](https://docs.un.org/A/RES/ES-10/24); [OCHA 26-6-2026](https://www.un.org/unispal/document/ocha-humanitarian-situation-report-26-june-2026/), [colección cartográfica UNISPAL](https://www.un.org/unispal/map-collection/). S/RES/242 (1967) y 338 (1973) son antecedentes; no asignan por sí solas coordenadas. A/RES/181(II), 29-11-1947, fue una recomendación de partición, no el trazado vigente.
- P: Israel y Estado de Palestina como entidades diferenciadas. Contorno de Cisjordania (incluida Jerusalén Oriental) y Gaza con trama de ocupación, Línea Verde diferenciada, Jerusalén con recuadro ampliado y sin símbolo inequívoco de capital exclusiva. No incluir Golán sirio en Israel ni Palestina. En mapa mudo conservar nota y símbolo aunque se oculten nombres.
- A: control/administración fechada (incluye áreas Oslo solo como régimen administrativo, no soberanía; Gaza requiere dato actual); reclamaciones declaradas por cada parte, sin incorporarlas al relleno jurídico; serie histórica separada 1947/1949/1967/Mandato si fuentes y permisos se verifican.
- N ES: «Estado de Palestina: Cisjordania, incluida Jerusalén Oriental, y Gaza. Referencia a las líneas de 1967; no constituye una frontera final acordada. El control efectivo varía.» EN: «State of Palestine: West Bank, including East Jerusalem, and Gaza. Reference to the 1967 lines; not an agreed final border. Effective control varies.»

### 4.2 Crimea y territorios ucranianos ocupados (P0)

- J: Crimea y Sebastopol, Donetsk, Lugansk/Luhansk, Jersón/Kherson y Zaporiyia/Zaporizhzhia pertenecen a Ucrania dentro de sus fronteras reconocidas internacionalmente. La Asamblea General rechazó los cambios de estatus de 2014 y los intentos de anexión de 2022.
- R: Rusia reclama Crimea desde 2014 y los cuatro óblasts desde 2022 (reclamación no equivalente a área controlada); Ucrania mantiene su integridad territorial. No tratar la anexión como alternativa jurídica de igual validez.
- C: Rusia administra Crimea y ocupa partes de Ucrania continental. El frente es móvil; el dato de la auditoría sobre dos ciudades no confirma quién las controla. No se verificó un frente fechado en diciembre de 2026.
- F: [A/RES/68/262, 27-3-2014](https://mandates.un.org/mandate/A/RES/68/262?subject=Crimea+%28Ukraine%29), [A/RES/ES-11/4, 12-10-2022, párrs. 1–5](https://mandates.un.org/mandate/A/RES/ES-11/4), [A/RES/76/179](https://mandates.un.org/mandate/A/RES/76/179) usa denominación de Crimea/Sebastopol como Ucrania temporalmente ocupada; [informe A/HRC/62/59, 2026](https://digitallibrary.un.org/record/4115978). ES-11/1 (2022) es antecedente; no usar documentos de la Federación Rusa depositados en ONU como si fueran resoluciones.
- P: frontera internacional de Ucrania completa; Crimea no separada como parte de Rusia; límites administrativos de óblasts internos, ocupación en capa diferente. No sombrear los cuatro óblasts completos como ocupados por el hecho de reclamarlos.
- A: instantánea fechada de ocupación, zonas sin datos y líneas de contacto; capa de pretensión rusa 2014/2022 con trazo de reclamación y nota de no reconocimiento; mapa histórico anterior a 2014.
- N ES: «Territorios de Ucrania. La Asamblea General rechazó las anexiones; las zonas de ocupación y reclamación no son fronteras internacionales.» EN: «Territories of Ukraine. The General Assembly rejected the annexations; areas of occupation and claims are not international borders.»

### 4.3 Sahara Occidental (P0)

- J: territorio no autónomo inscrito en la lista ONU desde 1963; descolonización y libre determinación pendientes. La CIJ (16-10-1975) no encontró vínculos de soberanía territorial que impidieran aplicar la libre determinación; sí identificó determinados vínculos históricos de lealtad y derechos. No es sentencia que otorgue soberanía a Marruecos ni a la RASD.
- R: Marruecos reclama soberanía y propone autonomía; Frente POLISARIO y República Árabe Saharaui Democrática (RASD) defienden la autodeterminación y la independencia. Hay reconocimiento estatal variable de posiciones y la RASD es miembro de la Unión Africana, no miembro ONU.
- C: Marruecos administra gran parte del territorio, incluidas las principales ciudades al oeste del berm; POLISARIO opera en zonas orientales. No fijar porcentajes ni trasladar el berm a una frontera internacional. Claude detectó que SAH no representa todo el territorio.
- F: [lista ONU](https://www.un.org/es/events/nonselfgoverning/territories.shtml); [CIJ caso 61, 1975](https://icj-web.leman.un-icc.cloud/case/61); [A/RES/1514(XV)](https://docs.un.org/A/RES/1514(XV)); [S/RES/690 (1991)](https://docs.un.org/S/RES/690(1991)); [S/RES/2797, 31-10-2025, párrs. 1–3](https://mandates.un.org/mandate/S/RES/2797%282025%29) hizo de la propuesta marroquí una base de negociación y consideró viable la autonomía, manteniendo una solución aceptable y la autodeterminación: no adjudicó soberanía. Importante actualización: el proyecto S/2026/868 de prórroga y cambio de nombre no fue adoptado ([registro ONU](https://digitallibrary.un.org/record/4131814?ln=es)); tampoco prosperaron las dos propuestas de renovación según [comunicado ONU, 31-10-2026](https://peacekeeping.un.org/en/node/137242), que registra el vencimiento del mandato MINURSO. No afirmar que la misión sigue vigente por la resolución de 2025; verificar cualquier decisión posterior antes del lanzamiento. [UNMAS](https://unmas.un.org/en/unmas/where-we-work/territory-of-western-sahara) documenta el berm como referencia operativa, no frontera.
- P: polígono completo de Sahara Occidental, distinto de Marruecos, identificado como territorio no autónomo; berm discontinuo opcional, no sustituye el contorno. No usar el polígono residual SAH como territorio completo.
- A: administración marroquí y zonas bajo POLISARIO con fecha; reclamaciones de Marruecos/RASD separadas; propuesta de autonomía como propuesta, no soberanía consolidada.
- N ES: «Sahara Occidental: territorio no autónomo. Su estatus final está pendiente; el control efectivo no resuelve la soberanía.» EN: «Western Sahara: Non-Self-Governing Territory. Final status remains unresolved; effective control does not settle sovereignty.»

### 4.4 Kosovo

- J: declaración de independencia el 17-2-2008, reconocimiento por parte de numerosos Estados y no por otros; no miembro ONU. S/RES/1244 creó administración civil internacional y régimen provisional en el contexto de la República Federativa de Yugoslavia. La opinión CIJ de 2010 concluyó que la declaración no infringió el derecho internacional; no decidió un derecho general de secesión ni ordenó reconocer Kosovo ni adjudicó definitivamente el título.
- R: Kosovo se considera Estado independiente; Serbia lo reclama como parte de su territorio. Existen acuerdos de normalización sin que ello equivalga a reconocimiento universal.
- C: instituciones kosovares administran el territorio con presencia internacional y tensiones en zonas del norte; Serbia no ejerce administración general equivalente a la anterior a 1999.
- F: [S/RES/1244, 10-6-1999](https://digitallibrary.un.org/record/274488?ln=en); [CIJ caso 141, 22-7-2010](https://icj-web.leman.un-icc.cloud/case/141). [UNMIK](https://unmik.unmissions.org/) como fuente operativa. No atribuir a la ONU reconocimiento de Kosovo como Estado miembro.
- P: Kosovo diferenciado con perímetro de estatus disputado, sin asignarlo automáticamente como provincia ordinaria de Serbia ni como Estado de reconocimiento universal. Nota de reconocimiento parcial.
- A: administración efectiva; reclamación serbia; independencia según instituciones de Kosovo; histórico 1999 y 2008.
- N ES: «Kosovo se administra de forma separada, tiene reconocimiento parcial y su estatus es disputado por Serbia.» EN: «Kosovo is administered separately, has partial recognition and its status is disputed by Serbia.»

### 4.5 Taiwán

- J: entidad autónomamente gobernada por la República de China (ROC), con reconocimiento diplomático limitado, no miembro ONU. A/RES/2758 reconoce a los representantes de la República Popular China como representantes legítimos de China en la ONU y excluye a los representantes de Chiang Kai-shek; el texto no menciona expresamente a Taiwán ni decide por sí mismo su soberanía territorial. Distinguir la práctica institucional de la ONU, el principio de una sola China de Pekín y las distintas políticas nacionales de una sola China.
- R: RPC reclama Taiwán como parte de China y busca reunificación; autoridades taiwanesas sostienen que se gobiernan separadamente y que su futuro corresponde a su población; existen distintas posiciones políticas internas. No atribuir a todo Taiwán una sola postura.
- C: autoridades ROC administran Taiwán, Penghu, Kinmen y Matsu; la RPC no administra esas islas. Otras islas y controversias marítimas requieren fichas propias.
- F: [A/RES/2758(XXVI), 25-10-1971](https://mandates.un.org/mandate/A/RES/2758%28XXVI%29?end_year=1972&start_year=1972); [biblioteca ONU, representación de China](https://ask.un.org/faq/320138); [libro blanco RPC 10-8-2022](https://dusseldorf.china-consulate.gov.cn/det/xwdt_6/202208/t20220810_10740036.htm) (posición de parte); [Mainland Affairs Council ROC](https://www.mac.gov.tw/en/News_Content.aspx?n=1C6028CA080A27B3&s=009AC30F69AB6064&sms=6F070A2443531120) (posición de parte).
- P: identificar Taiwán (República de China) como entidad separadamente administrada; no usar relleno que sugiera soberanía resuelta de la RPC ni categoría de Estado miembro ONU. Controversia mediante nota y símbolo en isla; no trazar frontera marítima artificial en el estrecho.
- A: control efectivo de ambas administraciones; reclamación RPC; posición ROC con documento y fecha concretos; práctica nomenclatural ONU como metadato, no fallo jurídico.
- N ES: «Taiwán tiene gobierno propio de facto y reconocimiento diplomático limitado. La resolución 2758 trata de la representación de China en la ONU.» EN: «Taiwan is self-governed in practice and has limited diplomatic recognition. Resolution 2758 addresses China's representation at the UN.»

### 4.6 Cachemira y Aksai Chin (P0)

- J: estatus de Jammu y Cachemira no acordado entre India y Pakistán; el Consejo de Seguridad propuso un proceso condicionado de cese, retirada/reducción de fuerzas y plebiscito en 1948, que no se completó. Aksai Chin es disputa sino-india distinta; no aplicar automáticamente S/RES/47 a China. La Línea de Control (LoC) no es frontera internacional definitiva; distinguirla de la Línea de Control Efectivo (LAC) entre India y China, con trazado no acordado en sectores.
- R: India reclama el antiguo territorio principesco, incluido Aksai Chin y zonas administradas por Pakistán; Pakistán disputa la incorporación a India y defiende la autodeterminación; China reclama y administra Aksai Chin; el acuerdo chino-pakistaní de 1963 sobre el valle Shaksgam es rechazado por India. Arunachal Pradesh es otra disputa sino-india y no se debe fusionar con Cachemira.
- C: India administra Jammu, valle de Cachemira y parte de Ladakh; Pakistán administra Azad Jammu y Cachemira y Gilgit-Baltistán; China administra Aksai Chin y Shaksgam. No inferir un deslinde LAC exacto ni equiparar los regímenes administrativos.
- F: [S/RES/47, 21-4-1948](https://mandates.un.org/mandate/S/RES/47%281948%29?budget_location=%5B%22entity%22%2C%22UNMOGIP%22%5D&ppb_version=ppb2027); [UNMOGIP](https://peacekeeping.un.org/en/factsheet/unmogip); [registro del mapa UNMOGIP 3828 Rev.26 (marzo 2024)](https://digitallibrary.un.org/record/4090682); [Acuerdo de Simla, 2-7-1972](https://www.mea.gov.in/Portal/LegalTreatiesDoc/PA72B1578.pdf) art. 4(ii); [UN Geospatial](https://www.un.org/geospatial/en/mapsgeo/webservices) y [UNCTAD](https://unctad.org/map-disclaimer) identifican el estatus sin acordar; [India MEA 22-8-2024](https://www.mea.gov.in/Images/CPV/RTI-22-08-2024.pdf) posición oficial. Pendiente complementar documentos propios de Pakistán y China y verificar sectores exactos de la LAC antes de implementar.
- P: área disputada con contorno generalizado verificado; subáreas administrativas identificadas con trama de reclamación y líneas LoC/LAC diferentes; Aksai Chin separado; ninguna línea de control presentada como definitiva.
- A: tres administraciones de facto y reclamaciones de India/Pakistán/China por separado; no fundir territorios de reclamo que se superponen.
- N ES: «Cachemira y Aksai Chin: territorios con estatus disputado. Las líneas de control no son fronteras internacionales definitivas.» EN: «Kashmir and Aksai Chin: territories with disputed status. Lines of control are not final international borders.»

### 4.7 Chipre del Norte

- J: República de Chipre es Estado miembro ONU; S/RES/541 calificó de inválida la declaración secesionista de 1983 y llamó a no reconocer otro Estado chipriota; 550 reiteró el no reconocimiento. La autodenominada República Turca del Norte de Chipre es reconocida por Türkiye, no por la ONU como miembro. Las áreas de bases soberanas británicas Akrotiri y Dhekelia tienen estatus distinto conforme a los acuerdos de 1960 y no son parte del territorio disputado norte-sur.
- R: la República de Chipre reivindica la integridad del Estado; autoridades turcochipriotas y Türkiye sostienen posiciones separatistas/de dos Estados; los parámetros del proceso ONU contemplan una solución negociada, no una frontera internacional en la línea verde.
- C: administración turcochipriota en el norte con presencia militar turca; República de Chipre administra el sur; UNFICYP supervisa zona de amortiguamiento.
- F: [S/RES/541, 18-11-1983](https://www.gov.cy/pio/en/documents/important-security-council-resolutions/resolution-541-1983/), [S/RES/550, 11-5-1984](https://www.gov.cy/pio/en/documents/important-security-council-resolutions/resolution-550-1984/) textos del Consejo reproducidos por Chipre; [S/RES/2815 (2026)](https://mandates.un.org/mandate/S/RES/2815%282026%29?budget_location=%5B%22stream%22%2C%22pko%22%2C%22group%22%2C%22missions%22%2C%22UNFICYP%22%5D&ppb_version=ppb2027) prorroga UNFICYP hasta 31-1-2027 y reafirma su delineación de la zona; [UNFICYP](https://unficyp.unmissions.org/).
- P: República de Chipre con norte tramado como administración de facto no reconocida conforme a resoluciones, zona tampón diferenciada y bases británicas separadas.
- A: administración efectiva y propuesta de dos Estados de las autoridades correspondientes; variante histórica pre-1974.
- N ES: «Chipre del Norte: administración de facto. El Consejo de Seguridad pidió no reconocer otro Estado chipriota.» EN: «Northern Cyprus: de facto administration. The Security Council called for non-recognition of any Cypriot state other than the Republic of Cyprus.»

### 4.8 Islas Malvinas / Falkland Islands

- J: territorio no autónomo bajo administración británica, listado ONU desde 1946; controversia de soberanía Argentina–Reino Unido. La resolución 2065 invita a negociar atendiendo a los intereses de la población; no adjudica título ni establece que el referendo local sea resolución definitiva de la disputa.
- R: Argentina reivindica soberanía y negociación bilateral; Reino Unido afirma soberanía y derecho a la autodeterminación de isleños, posición también reflejada en su gobierno local. Distinguir los argumentos de ambas partes y la formulación específica de la ONU.
- C: administración británica con autogobierno interno; Argentina no administra las islas actualmente. No agrupar Georgias del Sur y Sandwich del Sur sin ficha distinta.
- F: [A/RES/2065(XX), 16-12-1965](https://digitallibrary.un.org/record/661370?ln=es) y [texto de mandatos](https://mandates.un.org/mandate/A/RES/2065%28XX%29); [A/RES/3160(XXVIII), 1973](https://mandates.un.org/mandate/A/RES/3160%28XXVIII%29?subject=Argentina); [lista ONU](https://www.un.org/es/events/nonselfgoverning/territories.shtml); [aviso ONU](https://www.un.org/geospatial/en/mapsgeo/webservices); [posición británica](https://www.gov.uk/guidance/doing-business-with-the-falkland-islands). La posición argentina consta en la controversia y sus comunicaciones estatales: verificar declaración argentina específica vigente antes de vectorizar sus reclamaciones.
- P: entidad separada, no relleno soberano de Argentina o del Reino Unido sin nota; ES «Islas Malvinas (Falkland Islands)», EN «Falkland Islands (Malvinas)». Capital administrativa: doble nombre Stanley/Puerto Argentino según contexto.
- A: administración británica; reclamaciones argentina y británica con identificación; mapa histórico 1982 separado.
- N ES: «Territorio no autónomo administrado por el Reino Unido y reclamado por Argentina. Existe una controversia de soberanía.» EN: «Non-Self-Governing Territory administered by the United Kingdom and claimed by Argentina. A sovereignty dispute exists.»

### 4.9 Esequibo

- J: controversia entre Guyana y Venezuela por la validez del laudo arbitral de 1899; Acuerdo de Ginebra 1966, proceso ante CIJ caso 171. Las medidas provisionales no constituyen fallo definitivo de fondo. No se identificó una sentencia final en las fuentes consultadas; comprobar estado procesal inmediatamente antes de implementar.
- R: Guyana sostiene validez del laudo; Venezuela la cuestiona y reivindica Guayana Esequiba al oeste del río Esequibo. El área precisa debe seguir el objeto de controversia, no un buffer del río ni una extensión automática al mar.
- C: Guyana administra y controla el territorio disputado según constatación de la CIJ en sus órdenes de 2023 y 2025. Actos legislativos o elecciones venezolanas no prueban transferencia de control.
- F: [CIJ caso 171, órdenes 1-12-2023 y 1-5-2025](https://icj-web.leman.un-icc.cloud/case/171); [texto dispositivo reproducido por Guyana 1-5-2025](https://www.minfor.gov.gy/node/252) ordena abstenerse de organizar/preparar elecciones en el área y reafirma las medidas de 2023; [Acuerdo de Ginebra, 17-2-1966](https://peacemaker.un.org/) localizar instrumento exacto en el repositorio de tratados antes de uso geométrico. No se identificó resolución ONU que adjudique soberanía a una parte; el Secretario General intervino en selección del medio de solución, no como juez.
- P: área diferenciada dentro de la representación administrativa de Guyana, borde y trama de controversia sin presentar una sentencia inexistente. Etiqueta «Esequibo (en disputa)».
- A: administración guyanesa; reclamación venezolana y posición guyanesa conforme al laudo; aguas marinas por separado si se autorizan y documentan.
- N ES: «Esequibo: administrado por Guyana y reclamado por Venezuela. Controversia ante la CIJ; las medidas provisionales no deciden el fondo.» EN: «Essequibo: administered by Guyana and claimed by Venezuela. Dispute before the ICJ; provisional measures do not decide the merits.»

### 4.10 Kuriles del sur / Territorios del Norte

- J: controversia bilateral Japón–Rusia sobre Etorofu/Iturup, Kunashiri/Kunashir, Shikotan y Habomai. El Tratado de San Francisco (1951) incluye renuncia japonesa a las Kuriles sin identificar al beneficiario en esa cláusula; Japón sostiene que estos cuatro grupos no se incluyen en esa renuncia. La URSS no firmó el tratado. Declaración conjunta soviético-japonesa de 1956 prevé entrega de Shikotan y Habomai tras tratado de paz; no hay tratado de paz definitivo verificado. No se identificó resolución ONU que adjudique estas islas.
- R: Rusia sostiene su soberanía derivada del resultado de la Segunda Guerra Mundial; Japón las reivindica como Territorios del Norte. Se necesita fuente rusa primaria específica vigente y texto de tratados antes de fijar capa de reclamación.
- C: Rusia administra las cuatro agrupaciones desde el final de la Segunda Guerra Mundial; no confundir con toda la cadena de Kuriles.
- F: [Ministerio japonés, antecedentes](https://www.mofa.go.jp/region/europe/russia/territory/overview.html) y [preguntas frecuentes, tratados 1855/1875/1951/1956](https://www.mofa.go.jp/policy/q_a/faq11.html) son fuentes de parte; [aviso UNCTAD](https://unctad.org/map-disclaimer) enumera Kuriles entre los casos sin estatus final acordado; no atribuir adjudicación a la ONU.
- P: representación separada de los cuatro grupos, administrados por Rusia y reclamados por Japón, con trama/símbolo e inserto, no toda la cadena.
- A: administración rusa; reclamación japonesa; reconstrucciones históricas fechadas.
- N ES: «Kuriles del sur/Territorios del Norte: administrados por Rusia y reclamados por Japón. Soberanía disputada.» EN: «Southern Kurils/Northern Territories: administered by Russia and claimed by Japan. Sovereignty is disputed.»

## 5. Casos adicionales comprobados en los datos de v2.0

### 5.1 Altos del Golán (P0)

J: territorio sirio ocupado desde 1967. El Consejo declaró nula y sin efecto jurídico internacional la imposición de leyes israelíes de 1981. R: Israel afirma soberanía sobre la zona anexada; Siria reclama su territorio; reconocimientos bilaterales particulares no alteran la posición del Consejo. C: Israel administra la mayor parte del área ocupada de 1967; zona de separación del acuerdo de 1974 y movimientos posteriores requieren capa fechada; no se certifica despliegue actual. F: [S/RES/497, 17-12-1981](https://www.un.org/unispal/document/auto-insert-180751/), [S/RES/350 (1974)](https://docs.un.org/S/RES/350(1974)), [A/RES/79/229](https://www.un.org/unispal/document/permanent-sovereignty-of-the-palestinian-people-in-the-occupied-palestinian-territory-including-east-jerusalem-and-of-the-arab-population-in-the-occupied-syrian-golan-over-their-natural-resources-4/), [UNDOF](https://undof.unmissions.org/). P: parte de Siria con trama de ocupación; A: administración israelí y reclamaciones, separación de 1974 con fecha; no incluir en Palestina histórica. N ES: «Golán sirio ocupado. La resolución 497 rechaza la imposición de jurisdicción israelí.» EN: «Occupied Syrian Golan. Resolution 497 rejects the imposition of Israeli jurisdiction.»

### 5.2 Abjasia y Osetia del Sur

J: dentro de las fronteras internacionalmente reconocidas de Georgia; entidades separatistas de reconocimiento limitado. R: Georgia reivindica integridad; autoridades de ambas entidades se declaran independientes y Rusia las reconoce desde 2008. C: autoridades de facto con apoyo/presencia rusa, no administración general de Tiflis. F: [S/RES/1808, 15-4-2008](https://mandates.un.org/mandate/S/RES/1808%282008%29) reafirma integridad de Georgia en contexto abjasio, antes de la guerra de agosto; [A/RES/80/264, 2026](https://mandates.un.org/mandate/A/RES/80/264) trata refugiados y desplazados de ambas regiones; no es adjudicación territorial nueva. P: dentro de Georgia, trama de administración separatista, límites de facto discontinuos. A: control efectivo y reclamaciones independentistas; histórico 2008. N ES: «Abjasia y Osetia del Sur: administraciones separatistas con reconocimiento limitado, dentro de las fronteras internacionalmente reconocidas de Georgia.» EN: «Abkhazia and South Ossetia: separatist administrations with limited recognition, within Georgia's internationally recognized borders.»

### 5.3 Transnistria

J: parte de Moldavia dentro de sus fronteras reconocidas; entidad separatista sin reconocimiento internacional general. R: Moldavia busca reintegración con estatus especial; autoridades de facto reivindican independencia; presencia militar rusa no equivale a soberanía rusa. C: administración de facto en gran parte de la margen izquierda del Dniéster y algunas áreas de margen derecha; no usar el río completo como frontera. F: [OSCE misión Moldavia](https://moldova.osce.org/) documenta objetivo de solución con integridad territorial y estatus especial; [A/RES/72/282, 22-6-2018](https://docs.un.org/A/RES/72/282) sobre retirada de fuerzas militares extranjeras, no delimitación. P: parte de Moldavia con trama/contorno de facto. A: administración separada y pretensión separatista. N ES: «Transnistria: administración de facto dentro de Moldavia; estatus sin solución acordada.» EN: «Transnistria: de facto administration within Moldova; no agreed settlement of its status.»

### 5.4 Somalilandia

J: dentro de las fronteras internacionalmente reconocidas de Somalia según posición de la Unión Africana; declaró independencia en 1991; no miembro ONU. Cambio relevante: Israel anunció reconocimiento el 26-12-2025. No repetir la afirmación antigua de que ningún Estado miembro ONU la reconoce; tampoco afirmar que cuenta con reconocimiento general. R: Somalilandia reivindica independencia; Somalia la rechaza y defiende su integridad. C: instituciones de Hargeisa administran buena parte de la región; áreas orientales son disputadas, no adjudicar todo el territorio reclamado a control uniforme. F: [anuncio israelí 26-12-2025](https://www.gov.il/en/pages/israel-recognizes-the-republic-of-somaliland-as-an-independent-and-sovereign-state-26-dec-2025) (acto de un Estado); [carta Somalia S/2025/851](https://digitallibrary.un.org/record/4097845?v=pdf) (posición de parte, no resolución); [Comisión UA](https://au.int/sw/node/46283?qt-qt_documents_sp=1) recuerda comunicado del 6-1-2026 y rechaza reconocimiento unilateral. No se identificó resolución ONU específica que adjudique título a Somalilandia; verificar cambios de reconocimiento posteriores. P: Somalia con región identificada y estatus disputado, no eliminar etiqueta Somalilandia; A: administración de facto por sectores y reclamación separatista. N ES: «Somalilandia: gobierno de facto y reconocimiento limitado; Somalia rechaza la secesión.» EN: «Somaliland: de facto government and limited recognition; Somalia rejects secession.»

### 5.5 Nagorno Karabaj

J: parte de Azerbaiyán dentro de sus fronteras internacionalmente reconocidas. No Estado independiente reconocido por ONU. R: anterior entidad separatista Artsaj proclamaba independencia; Azerbaiyán defendió integridad; no presentar automáticamente a Armenia como reclamante soberano actual. C: Azerbaiyán recuperó control del enclave en septiembre de 2023; el éxodo de población armenia no equivale a un cambio de soberanía. F: [S/RES/884 (1993)](https://digitallibrary.un.org/record/176731?v=pdf), antecedentes 822, 853 y 874; [A/RES/62/243 (2008)](https://mandates.un.org/mandate/A/RES/62/243) afirma integridad; [CIJ caso 180 Armenia v. Azerbaijan](https://www.icj-cij.org/case/180) medidas sobre derechos de las personas, no adjudicación de frontera. P: dentro de Azerbaiyán; etiqueta de región histórica solo si seleccionada; no capa de ocupación armenia actual basada en mapas anteriores a 2023. A: reconstrucción 1994/2020/2023 con fechas y fuentes; delimitar aparte disputas fronterizas actuales. N ES: «Nagorno Karabaj: región de Azerbaiyán; el mapa histórico del conflicto no representa el control posterior a 2023.» EN: «Nagorno-Karabakh: region of Azerbaijan; historical conflict maps do not represent control after 2023.»

### 5.6 San Andrés, Serranilla y Bajo Nuevo (Colombia)

J: CIJ, sentencia 19-11-2012, adjudicó a Colombia frente a Nicaragua soberanía sobre siete grupos de formaciones insulares (Alburquerque, Este-Sudeste, Roncador, Serrana, Quitasueño, Serranilla y Bajo Nuevo); soberanía sobre San Andrés, Providencia y Santa Catalina había quedado fuera de la controversia resuelta por el tratado de 1928 según decisión de 2007. Delimitación marítima distinta de soberanía terrestre; fallo de 13-7-2023 rechazó pretensión nicaragüense de plataforma continental más allá de 200 millas en el contexto resuelto. La sentencia entre Colombia y Nicaragua no adjudica derechos de terceros no partes. R: Nicaragua planteó reclamaciones insulares y marítimas resueltas entre las partes; eventuales pretensiones de terceros sobre bancos requieren documentación independiente. C: Colombia administra el archipiélago; la coincidencia vacía de Bajo Nuevo en el SVG no prueba ausencia de tierra o de derechos. F: [CIJ caso 124, 2007/2012](https://icj-web.leman.un-icc.cloud/case/124), [caso 154, 2023](https://www.icj-cij.org/case/154); [caso 155, 2022](https://www.icj-cij.org/case/155) sobre derechos soberanos y espacios marítimos. No es resolución de Asamblea o Consejo, sino sentencia contenciosa. P: recuadros de Colombia con los siete grupos cuando la escala lo permita y nota «soberanía terrestre ≠ jurisdicción marítima»; marcador fuera de escala para bancos diminutos. A: capa marítima con coordenadas oficiales de decisiones/tratados y fecha, no pintar el mar como tierra; histórica pre-2012. N ES: «Las decisiones de la CIJ distinguen soberanía insular y delimitación marítima; no prejuzgan derechos de terceros.» EN: «ICJ decisions distinguish island sovereignty from maritime delimitation; third-party rights are not prejudged.»

## 6. Lista de ampliación: no verificada en el extracto local

La política de Natural Earth y el aviso [UNCTAD](https://unctad.org/map-disclaimer) justifican revisar estos candidatos en un inventario automático posterior. No se ha comprobado su presencia, geometría o etiqueta en v2.0; no incorporarlos como fichas aprobadas ni afirmar un inventario exhaustivo. Prioridad tras los casos anteriores:

| Caso | Tratamiento preliminar y fuente primaria de partida |
| --- | --- |
| Abyei, Sudan/Sudán del Sur | Estatus y frontera no definitivos; separar administración y línea; [S/RES/1990(2011)](https://docs.un.org/S/RES/1990(2011)), UNISFA |
| Hala'ib, Bi'r Tawil, triángulo Ilemi | Verificar reclamaciones y control local por separado; el aviso UNCTAD no resuelve título |
| Arunachal Pradesh | Disputa India–China; separar de Cachemira, revisar LAC y documentos bilaterales |
| Senkaku/Diaoyu/Diaoyutai | Administración japonesa; reclamaciones China y Taiwán; no asumir resolución ONU |
| Paracel, Spratly, Scarborough | Reclamos y control por formación, separar mar y tierra; [PCA caso 2013-19](https://pca-cpa.org/en/cases/7/) laudo 12-7-2016 trata derechos marítimos bajo CONVEMAR, no adjudica soberanía terrestre; verificar vigencia factual |
| Gibraltar | Territorio no autónomo administrado por Reino Unido y reclamado por España; lista ONU, verificar proceso bilateral |
| Chagos/Diego García | Revisar opinión CIJ 2019, A/RES/73/295 y estado de entrada en vigor de acuerdos posteriores Reino Unido–Mauricio; no asumir control/título actual de un tratado no verificado |
| Ceuta/Melilla, Perejil; Georgias del Sur/Sandwich del Sur | Revisar posiciones oficiales; no extrapolar resoluciones sobre otras áreas |
| Antártida | Art. IV del Tratado Antártico preserva posiciones y limita nuevas reclamaciones; no colorear reclamaciones como soberanía plena; verificar geometrías |

## 7. Convenciones propuestas, aptas para mapas monocromáticos

No existe una única geometría «ONU». El nombre de la modalidad debe ser «Referencia jurídica internacional / International legal reference», descripción «Criterio editorial del proyecto basado en documentos citados / Project editorial approach based on cited documents». No usar emblema ONU ni insinuar afiliación. Las modalidades «Control territorial efectivo / Effective territorial control» y «Reclamaciones territoriales / Territorial claims» son alternativas pedagógicas, no equivalencias jurídicas. Cada modo debe conservar la nota de estatus. No activar alternativas según idioma o ubicación del usuario.

| Elemento / English | Convención propuesta (medidas físicas iniciales, sujetas a prueba) |
| --- | --- |
| Frontera internacional establecida / International boundary | Negro continuo 0,25–0,35 mm |
| Límite administrativo / Administrative boundary | Gris oscuro continuo 0,12–0,18 mm |
| Límite disputado o no acordado / Disputed or undetermined boundary | Negro discontinuo 0,25 mm, guiones 1,8 mm, espacios 1 mm |
| Línea de armisticio o control / Armistice or control line | Punto-raya 0,25 mm, distinta del límite disputado; etiqueta LoC, LAC, Línea Verde, berm según corresponda |
| Reclamación / Territorial claim | Punteado 0,20–0,25 mm, sin relleno soberano; nombre de reclamante y fecha |
| Ocupación / Occupation | Rayado diagonal a 45°, espaciado 2 mm, línea 0,15 mm; preservar titularidad jurídica en metadato |
| Territorio no autónomo o estatus final pendiente / Non-Self-Governing Territory or unresolved final status | Contorno propio y trama de puntos; etiqueta precisa por caso (no equivalentes jurídicamente) |
| Administración de facto / De facto administration | Rayado a 135° o símbolo distinto; nota de reconocimiento |
| Zona tampón / Buffer zone | Trama cruzada o doble línea fina, sin rellenar como Estado |
| Sin dato verificado / Unverified data | Sin relleno; signo de interrogación y nota, no inventar límite |
| Islas pequeñas / Small islands | Símbolo con llamada o recuadro, escala propia declarada; no aumentar superficie real |

Valores propuestos, no resultados de pruebas. Preferir contraste y patrones distinguibles en fotocopia, evitar más de dos superposiciones en mapa mundial. Prioridad de capas: costa/tierra, jurisdicción jurídica, límites administrativos, tramas, líneas de control/reclamo, rótulos y avisos. Si no cabe la trama, símbolo y ficha textual, no omitir disputa. Para Carta/A4 proponer leyendas y avisos >= 8 pt (objetivo 9 pt), nombres esenciales >= 8 pt o recuadros. En móvil no comprimir aviso dentro de SVG hasta ser ilegible: texto equivalente accesible adyacente. La exportación debe contener aviso visible, no solo metadatos o enlace externo. No suprimir aviso al ocultar títulos o etiquetas en mapas mudos.

## 8. Textos bilingües para interfaz y exportación

**General ES:** «Mapa educativo de Educational Map Studio. La representación distingue estatus jurídico, reclamaciones y control efectivo según fuentes y fechas indicadas. No constituye reconocimiento de soberanía ni un mapa oficial de Naciones Unidas. Las líneas de control pueden cambiar.»

**General EN:** «Educational map by Educational Map Studio. This representation distinguishes legal status, claims and effective control using the indicated sources and dates. It does not constitute recognition of sovereignty or an official United Nations map. Lines of control may change.»

**Exportación breve ES:** «Referencia jurídica internacional · Fuente/fecha: [fuente, fecha] · Límites discutidos indicados en la leyenda. Mapa educativo, no oficial ONU.»
**Export short EN:** «International legal reference · Source/date: [source, date] · Disputed boundaries shown in legend. Educational map, not an official UN map.»

**Control ES:** «Control observado al [fecha]. No equivale a soberanía ni a frontera internacional. Información variable.»
**Control EN:** «Control observed as of [date]. It does not imply sovereignty or an international border. Information may change.»

**Reclamación ES:** «Posición declarada por [actor] al [fecha]. Su representación no implica aceptación jurídica.»
**Claims EN:** «Position stated by [actor] as of [date]. Its depiction does not imply legal acceptance.»

**Sin datos ES:** «No hay geometría de control verificada para la fecha seleccionada.» EN: «No verified control geometry is available for the selected date.»

**Actividad de aula ES:** «Compara dos versiones. ¿Quién administra el territorio? ¿Quién lo reclama? ¿Qué dice el documento citado? ¿La línea representa una frontera o control efectivo?»
**Classroom prompt EN:** «Compare two versions. Who administers the territory? Who claims it? What does the cited document say? Does the line represent a border or effective control?»

Los avisos por territorio de las fichas 4 y 5 se mostrarían al entrar en una región afectada y en exportación cuando la escala o recorte la incluya; en mapas globales usar símbolos y ficha/leyenda compacta accesible. Si el usuario selecciona una reclamación, indicar su autor y fecha antes de exportar; no ocultar la fuente jurídica contraria. La lengua de los nombres no cambia geometría ni criterio.

## 9. Requisitos de datos, implementación futura y pruebas

Propuesta de esquema conceptual (no código implementado): id territorial estable; entidad/área; nombres ES/EN; clasificación jurídica y nivel de certeza; reclamantes con fuente primaria y fecha de declaración; controlador(es) y fecha de observación; reconocimientos (lista fechada, no recuento hardcodeado); línea de referencia y tipo; fuentes jurídicas con órgano, símbolo, fecha, párrafos y alcance; geometría con proveedor, capa, versión, licencia, hash y transformación; proyección/escala/tolerancia; avisos y variantes; estado de aprobación y fecha. Mantener identificadores separados de ISO y no usar códigos Natural Earth como reconocimiento. Registrar discrepancias, huecos y áreas sin verificar.

Natural Earth 1:10m es punto de partida, no verdad jurídica. Inventariar atributos de admin-0 countries, map units, disputed areas y boundary lines/claim lines de una versión fijada; comparar unión y áreas de solapamiento, no copiar líneas de un mapa no licenciado. La política de Natural Earth permite evaluar variantes; no asumir que todos los campos y capas existían en v2.0. Geometrías de Naciones Unidas pueden estar protegidas: [permisos](https://www.un.org/geospatial/en/mandates/public). Usar documentos como referencia y geometría abierta verificable; no redistribuir mapas o datos sin autorización y trazabilidad. No incluir imágenes ni extractos de geometrías en este PR. Derechos de datos independientes de AGPL del código.

Pruebas propuestas para tareas posteriores (no ejecutadas aquí):

1. Inventario completo de entradas/polígonos y líneas, identificadores duplicados, campos de disputa, selector por región, y tablas de nombres; cada caso debe tener ficha o estado pendiente. Comparar con Natural Earth de versión/hash fijados.
2. Repetir puntos del JSON Claude para cada modo, incluir Simferópol, Jerusalén Oriental, Ramala, Gaza, Golán, El Aaiún, Smara, Dajla, Iturup, Srinagar, Gilgit, Aksai Chin, Hargeisa, Pristina, Taipéi, Kyrenia, Esequibo, Stanley/Puerto Argentino, Sujumi, Tsjinvali, Tiraspol, Khankendi y Bajo Nuevo. Resultados esperados se fijarán tras aprobación; para puntos sin coincidencia validar escala, proyección y llamada, no fingir existencia de polígono a 1:10m.
3. Validez topológica, unión de territorio jurídico, ausencia de huecos/solapes no explicados, perímetro de Sahara completo, Jerusalén Oriental diferenciada, islas Kuriles reclamadas exclusivamente, no anexar por reclamo óblasts enteros. Separar control y reclamos superpuestos como capas deliberadas, no error topológico.
4. Regresión: mundo, continentes, país/territorio y recorte/zoom; verificar que selector, leyenda y SVG comparten criterio; los modos alternativos no cambian titularidad base; cambiar ES/EN no altera geometría. Mapa mudo mantiene avisos.
5. Exportaciones PNG/PDF/SVG y papel A4/Carta horizontal/vertical a 300/600 DPI; texto/atribuciones visibles, patrones distinguibles en fotocopia y no cortados; pruebas móvil/escritorio y lectores de pantalla. No confundir medidas propuestas con evidencia.
6. Pruebas de datos temporales: sin fecha, fuente, licencia o dato geométrico se desactiva vista de control o se muestra ausencia explícita; fuente de reclamación no equivale a control; versiones históricas no aparecen como actuales.
7. Revisión independiente de todas las fichas y fuentes (Codex/Claude que no redactó este informe) y de geometrías; revisión jurídica especializada si necesaria. Cambios políticos/decisiones judiciales: verificar antes de cada versión, y revisión trimestral propuesta; conflictos activos necesitan corte más frecuente o desactivar control desactualizado.

## 10. Decisiones pendientes de Nicolás y criterios de cierre

- [ ] Aprobar nombre y semántica de vista predeterminada, no «mapa oficial ONU».
- [ ] Aprobar cada ficha: Palestina/Jerusalén, Golán, Ucrania, Sahara, Kosovo, Taiwán, Cachemira/Aksai Chin, Chipre, Malvinas, Esequibo, Kuriles y casos adicionales.
- [ ] Aprobar nomenclatura bilingüe, convenciones, umbral de legibilidad y tratamiento de mapas mudos.
- [ ] Aprobar qué alternativas y fechas históricas ofrecer; no activar variantes no documentadas.
- [ ] Completar fuentes oficiales de las partes no revisadas exhaustivamente (en especial Rusia/Japón, India/Pakistán/China, Argentina y posiciones específicas de Serbia/Kosovo y Türkiye/Chipre), actualizaciones de Gaza/Ucrania/Sahara/Somalilandia y expediente Esequibo.
- [ ] Completar inventario de casos no comprobados y geometrías reproducibles, verificar permisos y ejecutar pruebas.
- [ ] Revisión independiente y aprobación expresa de PR; P0 H-01 sigue abierto hasta criterio aprobado e implementación probada. Derechos e historial son puerta de publicación independiente.

## 11. Limitaciones, impacto y reversión

Investigación documental de fuentes oficiales enlazadas y resultados técnicos existentes. No se comprobó cada documento posterior, secciones históricas o posiciones de todas las partes al mismo nivel; no hay cartografía de frentes actualizada, descarga de geometrías, mediciones nuevas, verificación jurídica profesional ni ejecución del navegador. Las referencias a expedientes y resoluciones que no se pudieron contrastar en texto completo son puntos de partida, no evidencia de delimitación. Ningún resultado de punto de control se presenta como prueba de soberanía. Los casos adicionales de §5 sí constan en JSON local; §6 son candidatos por contrastar. No se adoptó criterio final ni se modificaron decisiones, datos, HTML, código, dependencias o visibilidad. No se incluyó material cartográfico de terceros. La rama se crea desde main, independiente de las auditorías y pruebas en curso. Reversión: cerrar el PR sin integrar; si Nicolás decidiera integrarlo posteriormente, revertir únicamente el commit documental. La aplicación y el repositorio permanecen privados hasta autorización separada.

**Autoría del proyecto y decisión final: Nicolás Rocha.** Informe de investigación y recomendaciones de ChatGPT, pendiente de revisión independiente.
