# Informe de conformidad del plan 002 (mapa interactivo) — 30-nov-2026

Documento interno, para Jairo y la sesión principal. No es texto para el equipo ni para la interfaz.

**Tarea**: T-002-50 (`docs/planes/002-mapa-interactivo/plan.md:552`). Una sola auditoría al cerrar el plan, con las
fases 1 a 9 implementadas (T-002-01 a T-002-49 y T-002-51 marcadas `[x]`).
**Auditado contra**: `docs/specs/002-mapa-interactivo/spec.md`, `docs/specs/000-vision-alcance.md`,
`docs/specs/contrato-datos.md`, `docs/specs/trazabilidad.md`, `docs/arquitectura/arquitectura.md` (M06, M10, M12, M14
a M22), ADR-003, ADR-004 y ADR-005, `docs/interfaz/flujos.md` (F-002-1 a F-002-5) y
`docs/interfaz/revision-manual-mapa.md`, frente a `src/egm/`, `app/` y `tests/`.
**Evidencia**: los archivos y la ejecución de las herramientas. No se usó el grafo.

---

## 0. Veredicto

El código y las pruebas del plan 002 cumplen el spec. No hay huecos de implementación ni fallos de prueba. Todos los
números del mapa, del cajón y de las exportaciones son la longitud de su lista de N.º. Las reglas inviolables se
cumplen.

**El plan todavía no se puede marcar como terminado.** Faltan dos revisiones humanas que exige la definición de
terminado (`plan.md:651`): P-002-65 (NVDA) y P-002-66 (aprobación de Jairo, SC-000-13). Esto es el hallazgo A-1.
Además quedan 4 hallazgos de gravedad media, todos de documentación o diseño, y 10 menores. Ninguno cambia un número
del mapa.

| Gravedad | Cantidad | IDs |
|---|---|---|
| Alta (bloquea el cierre) | 1 | A-1 |
| Media | 4 | M-1 a M-4 |
| Menor | 10 | m-1 a m-10 |
| Observación (no exige corrección) | 9 | O-1 a O-9 |

## 1. Resumen

### 1.1 Herramientas

| Comprobación | Resultado |
|---|---|
| `pytest` (suite completa, con cobertura) | **1269 aprobadas, 24 omitidas, 0 fallidas** (433,75 s). Las 24 omitidas son las capturas de P-002-66 (6 vistas × 2 anchos × 2 temas), que solo corren con `EGM_CAPTURAS` (`tests/navegador/test_accesibilidad_mapa.py:717`) |
| Cobertura de líneas de `src/egm/` | **99,71 %** (umbral: 90 %). Faltan `libro.py:124, 128, 148, 166` y `textos.py:1223` |
| `ruff check .` | Sin errores |
| `ruff format --check .` | 111 archivos ya formateados |
| `mypy --strict` (configuración del proyecto: `files = ["src/egm"]`, `pyproject.toml`) | Sin errores en 12 archivos |
| `mypy --strict app` con `MYPYPATH=src` (fuera de la compuerta; solo informativo) | 1 error: `app/presentacion.py:1320`, sentencia inalcanzable (ver O-5) |

### 1.2 Requisitos del plan

| Conjunto | Total | Con tarea | Con prueba | Fila en `trazabilidad.md` |
|---|---|---|---|---|
| FR-002-01 a FR-002-19 | 19 | 19 | 19 | 19 |
| NFR-000 propios del plan (04, 05, 08, 09, 10, 13, 16) | 7 | 7 | 7 (P-002-65 y P-002-66 manuales, pendientes) | 7 |
| SC-002-01 a SC-002-05 | 5 | 5 | 5 | **0** (M-1) |
| Pruebas P-002-01 a P-002-73 | 73 | — | 73 existen en `tests/` | 69 citadas; faltan P-002-12, 14, 19 y 33 (m-1) |

Ningún requisito queda sin tarea ni sin prueba. El único hueco está en el registro: `trazabilidad.md` no tiene filas
para los criterios SC.

### 1.3 Estados de trazabilidad (regla de `trazabilidad.md:5`)

La regla dice que un requisito pasa a `implementado` en la tarea de cierre del **último plan que tenga tareas suyas**.
Comprobé fila por fila la columna «Tarea»:

| Estado en `trazabilidad.md` | Requisitos | ¿Coherente con la regla? |
|---|---|---|
| `implementado` | FR-002-01 a 11, 13 a 17; NFR-000-06, 09, 10, 14, 16, 17 | Sí: ninguno tiene tareas T-003 |
| `planificado` | FR-002-12 (T-003-56), FR-002-18 y FR-002-19 (T-003-63); NFR-000-04, 05, 07, 08, 13 (tareas T-003); NFR-000-01 y FR-001-29 (T-003-63) | Sí |

- **FR-002-17 en `implementado`** es coherente: su única tarea es T-002-13 (`trazabilidad.md:73`), y T-002-46 pide
  actualizar «FR-002-01 a FR-002-19» (`plan.md:543`). No es un exceso.
- **FR-002-15 en `implementado`** cumple la regla, pero sus escenarios del tablero (US-003-3.4, 5.1 y 5.2) los prueba
  el plan 003 sin tener tarea que lo cite (`docs/planes/003-tablero-conclusiones/plan.md:624-625`). Ver O-1.

### 1.4 Reglas inviolables y comprobaciones pedidas

| Comprobación | Resultado | Evidencia |
|---|---|---|
| Matriz intacta | **Cumple.** SHA-256 de `data/raw/matriz_bibliografica_estado_del_arte_v4.xlsx` = `7e1714de…52c3a1`, igual al registrado en `contrato-datos.md:374`. `git status` y `git diff HEAD` sobre `data/raw/` y `docs/fuentes/`: sin cambios | P-002-04 y P-002-39 comprueban la huella antes y después (`tests/integracion/test_mapa.py:39`) |
| Ninguna cifra de la lámina 7 | **Cumple.** Los fixtures FX-01 a FX-19 usan nombres sintéticos («Intervención A», «Programa sintético…»; `tests/constructor.py:2623-2669`). Los esperados contra la matriz real salen del apéndice A y de `referencia-v4.md:59-64`. Ninguna prueba ni texto reproduce la tabla de `presentacion_equipo_2026-10_texto.md:98-104` | `tests/unit/test_fixtures_002.py:470-487` |
| Cada número es trazable a N.º | **Cumple.** Burbuja: `VistaBurbuja.numero` es la longitud de `estudios: Conteo` (`app/presentacion.py:376-379`). Cajón: lista de N.º de la celda de M07. Tabla `.xlsx`: columna «N.º de los estudios» por cajón (`app/exportacion.py:389-393, 477-486`). Comprobado contra recálculo independiente en P-002-14, P-002-37 y P-002-60 | `tests/propiedades/test_filtros.py:48-148, 212-244` |
| Conteos, nunca porcentajes | **Cumple.** Ningún `%` de porcentaje en plantillas, catálogo M10 ni exportación (solo marcadores `%(…)s` y `strftime`) | P-002-59 |
| Celda en 0 = «ningún estudio registrado» | **Cumple.** Rótulo y nota de brecha provisional (`src/egm/textos.py:422`); con filtros, el rótulo propio y nunca «brecha». Ninguna aparición de «no investigado» fuera de comentarios | P-002-15, P-002-21, P-002-42, `tests/unit/test_revision_textos_mapa.py` |
| Sin atributo `style` | **Cumple.** 0 coincidencias de `style=` en `app/plantillas/`, `app/cliente/`, `app/presentacion.py` y `app/exportacion.py`; el JS no usa `.style`. La página del mapa con FX-06 no contiene `style=` (comprobado al renderizarla). El SVG exportado lleva un elemento `<style>` interno, previsto en T-002-42 | P-002-16 |
| Sin número fijo de columnas en la cajonera | **Cumple.** Una `<col class="dimension">` por dimensión leída; el CSS solo da el ancho de **una** columna (`app/estaticos/egm.css:252-263`). Ver O-6 sobre `.filtros-grupos` | P-002-07 |
| Colofón por defecto | **Cumple.** Página del mapa con FX-06 y configuración por defecto: «Datos. Matriz: 002_fuentes.xlsx, leída el …, 3 documentos. Referencia de diseño. International Initiative for Impact Evaluation (3ie) …». Ningún bloque institucional | P-002-18; ver m-9 |
| Hallazgos de la matriz (regla 9) no aparecen en la interfaz | **Cumple.** No hay mención de la tabla 3 ni de otros hallazgos en `app/` ni en el catálogo M10. Los textos de interfaz que tocan A-01 y A-02 («Sin clasificar…», estudios empíricos pendientes) son el tratamiento de lectura que fijan `flujos.md:108-109` y FR-002-17, no una mención del hallazgo | `src/egm/textos.py:444-456, 530-533` |
| Textos de usted, sin jerga ni preguntas | **Cumple** en el catálogo del mapa (`src/egm/textos.py:400-546`): imperativos de usted («pulse», «cambie»), sin signos de interrogación, sin fórmulas | T-002-49, `tests/unit/test_revision_textos_mapa.py` |
| Esperados desde fixtures o `referencia-v4.md` | **Cumple.** Docstrings de FX-01 a FX-19 con esperados escritos a mano (`tests/constructor.py:2623-3065`); la prueba de propiedades P-002-37 recalcula desde lo escrito en la matriz sintética, no desde el núcleo (`tests/propiedades/test_filtros.py:48-148`) | — |
| Docstring de cada prueba con su ID | **Cumple en casi todas**; ver m-2 | — |

---

## 2. Huecos

**A-1 (alta, bloquea el cierre). Faltan las revisiones manuales P-002-65 y P-002-66.**
`docs/interfaz/revision-manual-mapa.md:76-77` deja ambas en «Pendiente», con fecha, revisor, navegador y versión de
NVDA marcados `[NEEDS CLARIFICATION]`. Faltan dos cosas que pide la definición de terminado: «Jairo aprueba cada vista
del mapa (SC-000-13) y queda registrada la revisión con teclado y lector de pantalla» (`plan.md:651`). NFR-000-04 y
NFR-000-13 siguen en `planificado` por las tareas T-003, así que el estado es correcto. Pero T-002-50 dice «no marcar el
plan como terminado con hallazgos abiertos» (`plan.md:552-553`). La revisión del `disenador-front` del 30-nov
(`revision-manual-mapa.md:74`) es una revisión previa y no reemplaza la aprobación de Jairo.
*Propuesta*: que Jairo haga la pasada con NVDA (ocho pasos, `revision-manual-mapa.md:23-32`), apruebe las 24 capturas
y lo registre en la tabla de resultados.

**M-1 (media). `trazabilidad.md` no registra SC-002-01 a SC-002-05.**
T-002-46 pide actualizar la columna «Prueba» y el estado «para FR-002-01 a FR-002-19, SC-002-01 a SC-002-05 y las
NFR-000 de este plan» (`plan.md:543-544`). La tabla principal (`trazabilidad.md:7-97`) no tiene filas SC, así que la
tarea no se pudo cumplir en esa parte. P-002-14, que es la prueba propia de SC-002-01 (`plan.md:270`), no aparece en
ninguna fila. La definición de terminado exige que cada requisito del plan tenga tarea y prueba en `trazabilidad.md`
(`plan.md:641`).
*Propuesta* (por `analista-impacto`, regla 11): agregar filas SC a la tabla o quitar los SC del texto de T-002-46.

**m-1 (menor). Cuatro pruebas del plan no se citan en `trazabilidad.md`.**
P-002-12 (caso borde de dos intervenciones, `tests/unit/test_vista_mapa.py`), P-002-14 (SC-002-01,
`tests/propiedades/test_vista_mapa.py`), P-002-19 (US-001-5.4 / NFR-000-17, `tests/navegador/test_mapa_teclado.py`) y
P-002-33 (caso borde de campo vacío, `tests/unit/test_filtros.py`) existen y pasan, pero no aparecen en ninguna fila.
En particular, la fila de NFR-000-17 (`trazabilidad.md:25`) nombra P-002-38 y P-002-48 pero no P-002-19, aunque
T-002-11 dice que «P-002-19 cubre NFR-000-17» (`plan.md:284`).

**m-2 (menor). Pruebas cuyo docstring no cita escenario ni criterio.**
Su nombre tampoco lleva ID:
- `tests/integracion/test_cajon.py:296`
- `tests/unit/test_definiciones.py:94, 100, 119, 134, 141, 150`
- `tests/unit/test_textos_cajon.py:19`

Otras citan solo el paso de un flujo (F-002-2, F-002-4) y no un escenario: `tests/unit/test_textos_cajon.py:12, 28`,
`tests/unit/test_textos_filtros.py:89, 143` y `tests/unit/test_vista_filtros.py:176`. La skill `calidad-python` pide
el ID del escenario o del criterio en cada docstring.

**m-3 (menor). La descarga falla sin avisar.**
Si la petición o el dibujo del PNG fallan, `descargar` no muestra nada: el bloque `catch` vacío dice «no se descarga
nada y la persona puede reintentar» (`app/cliente/egm.js`, función `descargar`, cerca de las líneas 698-746). F-002-5
(`flujos.md:220-232`) define el estado «Preparando la descarga.» pero no el de fallo. Es un hueco de diseño, no del
código.
*Propuesta*: que `disenador-front` defina en `flujos.md` un texto para el fallo, por el flujo de corrección.

---

## 3. Excesos

**O-2 (observación). Fase 7 tocó archivos fuera de la lista literal de T-002-39 a T-002-42.**
Se agregaron `archivo` y `fecha_lectura` a `VistaMapa` (`app/presentacion.py:857-860, 1132-1133`) y los rótulos
`exportacion.*` al catálogo M10 (`src/egm/textos.py:536-546`). Las tareas nombran solo `app/exportacion.py`,
`app/servidor.py`, `app/cliente/` y `app/plantillas/`. Está justificado por la arquitectura:
- La interfaz de M20 es `imagen_mapa(vista: VistaMapa)` y `tabla_conteos(vista: VistaMapa)`, y M20 debe indicar
  «el archivo y la fecha de lectura» (`arquitectura.md:654-661`). Sin esos campos en `VistaMapa`, M20 tendría que
  recibir otro dato o leer la sesión.
- Los textos de la interfaz viven en M10 (`calidad-python`; `arquitectura.md`, M10).

No amplía el alcance. *Propuesta*: anotarlo en el resumen de la fase, sin corrección.

**m-4 (menor). Decisiones del implementador sin marca `[NEEDS CLARIFICATION]` y sin fuente.**
Ningún spec, flujo ni ADR fija estos tres valores (búsqueda en `docs/` sin coincidencias):
- Nombres de las descargas: `mapa-de-evidencias.svg` y `conteos-del-mapa.xlsx` (`app/exportacion.py:53-54`). El PNG
  toma su nombre del atributo `data-egm-nombre` de la plantilla.
- PNG dibujado al doble del tamaño del SVG (`ESCALA_DEL_PNG = 2`, `app/cliente/egm.js:640`).
- Autor y último editor del libro `.xlsx`: «EGM · Medios de vida» (`_CREADOR`, `app/exportacion.py:386`, usado en
  444-445).

No son datos sobre la matriz ni sobre personas (regla 3), y el creador es el nombre de la herramienta, no un
responsable. Aun así son elecciones visibles para el equipo que nadie aprobó.
*Propuesta*: que Jairo las confirme. Si las acepta, quedan registradas como decisión suya. Si no, se marcan
`[NEEDS CLARIFICATION]`.

**O-3 (observación). Documentos nuevos fuera del alcance del plan.**
`docs/informes/contrato-base-matriz.md` y `docs/informes/presentacion-herramienta-egm-2026-11-30.html` están sin
versionar y no son entregables del plan 002. El primero va dirigido al equipo. Una búsqueda de N.º concretos, de «v4»,
de «hoja EGM» y de «tabla 3» dio 0 coincidencias, así que no menciona hallazgos concretos de la matriz. No los audité
a fondo porque no son de este plan.

---

## 4. Contradicciones

**M-2 (media). Un nivel nuevo no siempre tiene «su propio color».**
- El spec dice que un nivel nuevo «aparece en la leyenda y en el filtro, con su propio color»
  (`spec.md`, *Edge Cases*).
- El plan (T-002-13, T-002-14: «nivel nuevo con la trama derivada», `plan.md:294-299`) y el código asignan la misma
  clase `nivel-derivado` a **todo** nivel posterior al cuarto (`app/presentacion.py:323-328, 374-375`).

Con un solo nivel nuevo (FX-16, P-002-13) se cumple. Con dos o más, todos comparten tono y trama, y la celda ya no
distingue el nivel por borde ni por color (NFR-000-10, SC-000-10). Es una contradicción entre el spec y el diseño, no
un error del implementador.
*Propuesta*: que `analista-impacto` evalúe entre derivar una trama o borde por posición y precisar el spec.

**M-3 (media). Notas vencidas en la columna «Prueba».**
Varias filas dicen «navegador, roja hasta T-002-24» o «roja hasta T-002-31» (`trazabilidad.md:25, 61, 68, 74, 75`).
Esas tareas están hechas y las pruebas pasan, así que el registro contradice el estado real.

**M-4 (media). El plan conserva texto vencido.**
- En «Dependencias con otros planes», los once puntos del plan 001 siguen como «· pendiente» (`plan.md:581-599`),
  aunque el plan 001 está cerrado (`conformidad-plan-001-2026-11-26.md`) y este plan se ejecutó sobre él.
- El `[NEEDS CLARIFICATION]` del nombre de FX-19 (`plan.md:205`) ya está resuelto en los hechos: el archivo es
  `data/fixtures/002_definiciones_7x9.txt`.
- La definición de terminado (`plan.md:639-651`) tiene todas sus casillas vacías. Es esperable antes de esta
  auditoría.

*Propuesta*: actualizar el plan por el flujo de corrección (regla 11). La sesión principal no lo edita directamente.

**O-1 (observación). FR-002-15 en `implementado` con la parte del tablero sin probar.**
La regla de estados lo permite, porque ninguna tarea T-003 lo cita. Sin embargo, el spec lo verifica también con
US-003-3.4, 5.1 y 5.2, que prueba el plan 003 (P-003-56, 60 y 61; `plan 003:624-625`).
*Recomendación*: no pasarlo a `verificado` con este informe. Quede en `implementado` hasta el cierre del plan 003. La
parte del mapa (P-002-03, P-002-36, P-002-45) sí queda verificada.

---

## 5. Puntos que pidió revisar

**(a) Fase 7: `archivo`, `fecha_lectura` y rótulos `exportacion.*`.** Ver O-2. Está justificado por la interfaz de M20.
Los dos campos salen de `resultado.identificacion` (`app/presentacion.py:1132-1133`), así que el reloj no interviene
(NFR-000-09).

**(b) Decisiones sin marca.** Ver m-4. Además:
- **m-5 (menor).** La fecha de modificación del libro se escribe con sufijo `Z` (UTC) (`app/exportacion.py:413`),
  pero `fecha_lectura` es la hora local sin zona. El metadato afirma una zona horaria que no tiene. No afecta al
  determinismo (P-002-55 pasa).
- **m-6 (menor).** `tabla_conteos` escribe en las celdas los nombres de intervención y dimensión tal como vienen de la
  matriz (`app/exportacion.py:477-486`). `openpyxl` trata como fórmula todo texto que empiece por «=». Un nombre así
  (improbable) saldría como fórmula y no como texto. Es un riesgo de robustez, no de la v4.

**(c) Arreglo de `tests/unit/test_estrategias_002.py`.**
- El cambio (`:62-76`) busca los extremos 0 y 4 con `hypothesis.find`, con `derandomize=True` y `database=None`, en vez
  de esperarlos de la muestra. Es correcto y no debilita lo que se prueba.
- Lo comprobé en dos órdenes: el archivo solo (8 aprobadas) y precedido de `tests/integracion/test_exportacion.py`
  (19 aprobadas), además de la suite completa.
- **m-7 (menor), riesgo latente.** Otras tres pruebas del mismo archivo siguen exigiendo que la muestra fija contenga
  ciertas variantes:
  - `test_las_matrices_para_filtros_cubren_las_variantes_de_los_filtros` (`:114-130`, doce variantes);
  - `test_los_anios_no_reconocidos_son_texto_que_la_lectura_no_reconoce` (`:154-155`, `assert encontrado`);
  - `test_las_selecciones_cubren_sin_tocar_todos_uno_y_varios_valores` (`:209-227`, catorce variantes).

  Dependen del mismo comportamiento de `hypothesis` que causó el fallo original (lo que genera cambia con lo que el
  proceso ya importó). Hoy pasan.
  *Propuesta*: aplicarles la misma técnica (`find` por variante).

**(d) `test_p_001_74_…`.** No lo reproduje. Las tres pruebas P-001-74 pasaron en la suite completa y solas (3
aprobadas). La única con un margen sensible es `test_p_001_74_la_lectura_del_cuerpo_se_corta_al_pasar_el_limite`
(`tests/integracion/test_carga_web.py:323-336`): exige que se lean como máximo dos trozos de 64 KiB por encima del
límite. Sin la traza del fallo no puedo atribuir la causa.
**O-4.** *Propuesta*: si vuelve a fallar, guardar la salida completa de `pytest` para un diagnóstico.

**(e) P-002-65 y P-002-66.** Ver A-1.

---

## 6. Otras observaciones

- **O-5.** Tras declarar `eje: Eje`, `mypy` marca como inalcanzable la rama `else: return None` de `vista_definicion`
  (`app/presentacion.py:1319-1320`). La configuración del proyecto solo exige `mypy --strict` en `src/egm/`, así que
  no incumple la compuerta.
- **O-6.** `.filtros-grupos` fija hasta cuatro columnas en pantallas anchas (`app/estaticos/egm.css:216, 244, 247`).
  Son los cuatro controles de filtro que fija FR-002-09, no la cajonera. No incumple NFR-000-06 ni P-002-07.
- **O-7.** Advertencias de la suite que pueden volverse fallos al actualizar dependencias:
  - `StarletteDeprecationWarning` por usar `httpx` con `starlette.testclient` (`tests/ayudas_web.py:137`);
  - `RuntimeWarning` de `runpy` en P-001-84.
- **O-8.** El archivo de trabajo `docs/informes/hallazgos-matriz-para-equipo.md:28` (A-03) todavía dice que los
  filtros «quedan para los planes 002 y 003». El tratamiento del filtro en el mapa ya está en `egm.filtros` (M06) y
  probado (P-002-24, P-002-33, P-002-73). Le toca actualizarlo a la sesión principal. Es un registro interno: no va al
  equipo antes del informe final aprobado (regla 9).
- **O-9.** COR-022 (T-002-51) está aplicada como se pidió: `src/egm/lectura.py` lee como `SIN_NIVEL` el nivel fuera de
  la lista, la advertencia conserva el valor tal cual (`tests/unit/test_lectura.py:444-458, 817-829`), y M07 conserva
  una defensa documentada (`src/egm/conteo.py`). Dos esperados de `tests/unit/test_vista_mapa.py` cambiaron: la
  leyenda de FX-02 y FX-16 ya no trae «Sin nivel». El cambio sigue FR-002-12 («cuando existan…») y no la salida del
  código.

Menores que no entran arriba:
- **m-8.** El guion manual dice «revisión visual de las 24 capturas sobre seis de ellas»
  (`revision-manual-mapa.md:74`). No queda claro si se miraron 6 o 24.
- **m-9.** P-002-18 comprueba que el colofón empieza por «Datos.» y trae la referencia a 3ie
  (`tests/integracion/test_mapa.py:257-272`), pero no que falten los demás bloques. El resultado es correcto (lo
  comprobé al renderizar la página), y lo cubren P-001-71 y P-001-82 del plan 001. La prueba propia del mapa es más
  débil que lo que pide el plan («solo con “Datos” y la referencia a 3ie», `plan.md:274`).
- **m-10.** Dos textos del catálogo del mapa siguen marcados para que Jairo los revise «en T-002-49», pero T-002-49 la
  hizo el `disenador-front`, no Jairo: `src/egm/textos.py:444-445` y `:1115`. Ver §7.

---

## 7. `[NEEDS CLARIFICATION]` abiertos

Del plan 002 y de su código y pruebas:

| # | Ubicación | Asunto |
|---|---|---|
| 1 | `docs/interfaz/revision-manual-mapa.md:76` | Fecha, quién revisa con NVDA, navegador y versión de NVDA (P-002-65) |
| 2 | `docs/interfaz/revision-manual-mapa.md:77` | Fecha de la aprobación de Jairo de las capturas (P-002-66) |
| 3 | `src/egm/textos.py:444-445` | Redacción para un solo estudio empírico pendiente y para uno sin N.º (propuesta para Jairo) |
| 4 | `src/egm/textos.py:1115` | Forma de la etiqueta accesible de un cajón con varios niveles; `flujos.md` no la fija |
| 5 | `tests/navegador/test_mapa_teclado.py:18-22` | Si Ctrl+Inicio y Ctrl+Fin van al primer y último cajón o a los encabezados; foco inicial al entrar con Tab |
| 6 | `tests/navegador/test_mapa_burbujas.py:17-19` | Dos burbujas saturadas no caben en un cajón de 92 × 80 px; el cajón debe crecer con su contenido (P-002-71 pasa, así que el CSS ya lo permite; la marca quedó sin cerrar) |
| 7 | `docs/planes/002-mapa-interactivo/plan.md:205` | Nombre de FX-19: resuelto en los hechos (`002_definiciones_7x9.txt`), pero la marca sigue (M-4) |

Heredados del plan 001 que siguen en el código y tocan vistas de este plan: `app/configuracion.py:31` (nombre del
archivo de configuración) y `src/egm/textos.py:366-370` (nombre sin archivo y texto de fallo interno).

---

## 8. Qué queda verificado

Regla de `trazabilidad.md:5`: un requisito pasa a `verificado` cuando el informe no deja hallazgos abiertos sobre él.
El cambio de estado lo hace la sesión principal.

| Requisito | Hallazgos abiertos de este informe | Puede pasar a `verificado` |
|---|---|---|
| FR-002-01 a 11, 13, 14 y 17 | Ninguno de código. m-2 (docstrings de `test_definiciones.py`, FR-002-08) es de forma y no afecta a lo que se prueba | Sí |
| FR-002-16 | m-3 (fallo de descarga sin aviso), m-4 (nombres, escala y autor sin aprobar), m-5 (zona horaria del metadato), m-6 (texto con «=») | No, hasta que Jairo decida m-4 y se resuelvan o se acepten m-3, m-5 y m-6 |
| FR-002-15 | O-1 (parte del tablero, plan 003) | No: queda en `implementado` hasta el plan 003 |
| NFR-000-06 y NFR-000-10 | M-2 (dos o más niveles nuevos comparten estilo) | No, hasta resolver M-2 |
| NFR-000-09, NFR-000-14 y NFR-000-16 | Ninguno | Sí |
| NFR-000-17 | m-1 (P-002-19 no está en su fila); el comportamiento está probado | Sí, una vez corregido el registro |
| FR-002-12, 18, 19; NFR-000-04, 05, 07, 08 y 13 | Siguen en `planificado` por tareas del plan 003. NFR-000-04 y NFR-000-13 necesitan además A-1 | No aplica todavía |
| SC-002-01 a SC-002-05 | M-1 (no tienen fila) | Sus pruebas pasan; el registro queda pendiente |

El plan 002 queda **abierto** hasta cerrar A-1. M-1 a M-4 son correcciones de documentación o diseño, y van por el
flujo `analista-impacto` → aprobación de Jairo → `corrector` (regla 11).
