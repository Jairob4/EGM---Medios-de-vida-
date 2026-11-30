# Informe de conformidad del plan de corrección del plan 002 y cierre del plan 002 — 30-nov-2026

Documento interno, para Jairo y la sesión principal. No es texto para el equipo ni para la interfaz.

**Alcance**: una sola auditoría, al cerrar el plan de corrección. Cubre COR-024 a COR-028 (todas en estado `aplicada`),
las correcciones de código B-1 a B-8 y el cierre del plan 002 (Fases 1 a 9, T-002-01 a T-002-53), contrastado con el
informe previo `docs/informes/conformidad-plan-002-2026-11-30.md`.
**Evidencia**: lectura directa de los archivos, `git diff` y `git show` (COR-024 a COR-026 y B-1 a B-7 están en el
commit `8e3d0ca`; COR-027, COR-028, B-8 y la anotación de `invariantes.md` están sin confirmar en el árbol de trabajo) y
ejecución de las herramientas. No se usó el grafo.
**Decisiones de Jairo que no se reabren**: nombres de descarga, escala 2 del PNG, autor del `.xlsx`, límites conocidos
de Render (sueño y memoria por filas), omisión de P-002-65 en esta entrega y aprobación de las 24 capturas (P-002-66).

---

## 0. Veredicto

| COR | Resultado |
|---|---|
| COR-024 | **verificada** |
| COR-025 | **verificada** (con n-5 y n-6 como pendientes menores de registro, sin efecto en el comportamiento) |
| COR-026 | **verificada** |
| COR-027 | **verificada** |
| COR-028 | **verificada** (con n-3: una cifra no verificada queda escrita como hecho en la nota de ADR-004) |

Las cinco correcciones aplicaron su lista cerrada, sin tocar nada fuera de ella. Los 14 hallazgos del informe previo
están resueltos, salvo uno resuelto en parte (m-2). El código B-1 a B-8 hace lo que pedían las correcciones y las
pruebas lo cubren. Las herramientas están en verde y los invariantes se cumplen.

Quedan **2 hallazgos de gravedad media y 7 menores**, todos de registro o de documentación. Ninguno cambia un número del
mapa. Con ellos abiertos, el plan 002 **no cumple todavía** el punto «Informe del `verificador` sin huecos ni excesos
abiertos» de su definición de terminado (§8).

| Gravedad | Cantidad | IDs |
|---|---|---|
| Alta | 0 | — |
| Media | 2 | n-1, n-2 |
| Menor | 7 | n-3 a n-9 |
| Observación | 8 | o-1 a o-8 |

---

## 1. Herramientas e invariantes

### 1.1 Herramientas (ejecutadas el 30-nov-2026)

| Comprobación | Resultado |
|---|---|
| `.venv/Scripts/python.exe -m pytest --cov=src/egm` (suite completa) | **1297 aprobadas, 24 omitidas, 0 fallidas** (750,35 s). Las 24 omitidas son las capturas de P-002-66, que solo corren con `EGM_CAPTURAS` |
| Cobertura de líneas de `src/egm/` | **99,71 %** (umbral 90 %). Sin cubrir: `libro.py:124, 128, 148, 166` y `textos.py:1222` |
| `ruff check .` | «All checks passed!» |
| `ruff format --check .` | «111 files already formatted» |
| `mypy --strict src/egm` | «Success: no issues found in 12 source files» |
| `mypy --strict app` con `MYPYPATH=src` (fuera de la compuerta; solo informativo) | 1 error, el mismo de O-5 del informe previo (`app/presentacion.py`, rama `else: return None` inalcanzable) |

Avisos de la suite (199): `StarletteDeprecationWarning` (`tests/ayudas_web.py:137`), `RuntimeWarning` de `runpy` en
P-001-84 y `UserWarning` de `openpyxl` por la extensión de validación de datos (197, en `tests/unit/test_constructor.py`).
Ninguno es un fallo (o-7).

### 1.2 Invariantes

| Comprobación | Resultado | Evidencia |
|---|---|---|
| Huella de la matriz | **Cumple.** SHA-256 de `data/raw/matriz_bibliografica_estado_del_arte_v4.xlsx` = `7e1714de871883818532bf6307c0e4093fb3b62f9b54662c3ac17a7c1952c3a1`, igual a la registrada | `docs/specs/contrato-datos.md:374` |
| `data/raw/` y `docs/fuentes/` sin cambios | **Cumple.** `git status --short` y `git diff --stat` sobre las dos carpetas: vacíos | — |
| Conteos, nunca porcentajes | **Cumple.** Sin `%` de porcentaje en plantillas ni en el catálogo (solo marcadores `%(…)s`); P-002-59 pasa | `tests/unit/test_exportacion.py` |
| Sin cifras de la lámina 7 | **Cumple.** Búsqueda de las cinco filas de la tabla de `presentacion_equipo_2026-10_texto.md:99-104` y de su leyenda de colores en `tests/`, `app/`, `src/` y `data/fixtures/`: solo aparecen las frases que dicen que no se usan | `tests/unit/test_fixtures_002.py:470` |
| Sin atributos `style` | **Cumple.** 0 coincidencias de `style=` en `app/plantillas/`, `app/cliente/`, `app/presentacion.py` y `app/exportacion.py`; el JS no usa `.style`. El SVG exportado lleva solo un elemento `<style>` interno | `tests/unit/test_exportacion.py:215` |
| Ningún hallazgo de la matriz en la interfaz | **Cumple.** Sin «tabla 3», «cuenta doble» ni otros hallazgos en `app/` ni en `src/egm/textos.py`. «Principales hallazgos / tesis central» (`textos.py:521`) es el nombre de una columna de la ficha, no un hallazgo | — |
| Textos de usted, sin jerga ni preguntas | **Cumple** en los textos nuevos: el texto de fallo de la descarga («No se pudo preparar la descarga. Pulse de nuevo el botón para intentarlo.», `app/plantillas/_descargas.html:30`) y las redacciones de F-001-2 y F-002-1 (`flujos.md:110-111, 165-167`). Sin signos de interrogación en las plantillas | — |
| Esperados desde fixtures o `referencia-v4.md` | **Cumple** en las pruebas nuevas: P-002-13 (matriz sintética con niveles nuevos), P-002-54 («=Intervención sintética»), P-002-55 (fechas escritas a mano), P-002-74 (fallos simulados), P-001-84 (valores de entorno escritos a mano) | `tests/unit/test_vista_mapa.py:343-380`; `tests/unit/test_exportacion.py:408-455` |

---

## 2. Hallazgos del informe previo

| ID | Estado | Evidencia |
|---|---|---|
| A-1 | **Cerrado por decisión de Jairo.** P-002-66: aprobadas las 24 capturas (`revision-manual-mapa.md:77`). P-002-65: no se ejecuta en esta entrega (`revision-manual-mapa.md:76`). Ver §8, último punto | — |
| M-1 | **Resuelto.** Regla de los SC en `trazabilidad.md:5`; SC-002-01 a 05 anotados en las filas NFR-000-04 (`:12`), FR-002-02 (`:58`), FR-002-05 (`:61`), FR-002-13 (`:69`) y FR-002-16 (`:72`), como dice la tabla «Cobertura» | COR-024 |
| M-2 | **Resuelto.** Spec (`spec.md:224, 259`), flujos (`flujos.md:334`) y plan (`plan.md:269, 293, 299, 555`) dicen lo mismo: K = 4 muestras por posición, que se repiten en orden. Código: `app/presentacion.py:330, 883-888` ($k = ((p-5) \bmod 4) + 1$); `app/exportacion.py:95-108`; `app/plantillas/_cajonera.html:43-55`; `app/estaticos/tokens.css:49-66` (idéntico a `docs/interfaz/tokens.css` salvo el aviso de copia); `app/estaticos/egm.css:207-210, 318-321, 422-425`. Las orientaciones coinciden en la leyenda y en las burbujas: «/», «\», vertical y horizontal. Pruebas: P-002-13 (`tests/unit/test_vista_mapa.py:343-380`), SVG (`tests/unit/test_exportacion.py:218-240`) y P-002-63 en escala de grises (`tests/navegador/test_accesibilidad_mapa.py:422-495`) | COR-025, B-8 (T-002-52) |
| M-3 | **Resuelto** en lo que señalaba: 0 coincidencias de «roja hasta» en `trazabilidad.md`. Aparecen notas vencidas nuevas en otras filas: ver n-2 | COR-024 |
| M-4 | **Resuelto.** `plan.md:205` (FX-19 sin marca); `plan.md:584-604` (puntos del plan 001 en «cumplido», con la línea de estado). La definición de terminado (`plan.md:644-656`) sigue sin marcar, como se esperaba | COR-024 |
| m-1 | **Resuelto.** P-002-12 en FR-002-01 (`:57`), P-002-14 en NFR-000-02 (`:10`) y FR-002-02 (`:58`), P-002-19 en NFR-000-17 (`:25`), P-002-33 en FR-002-11 (`:67`) | COR-024 |
| m-2 | **Resuelto en parte.** Las pruebas señaladas ya citan un ID (`tests/integracion/test_cajon.py:296-298`; `tests/unit/test_definiciones.py:94-126`; `tests/unit/test_textos_cajon.py:12-32`). Queda un resto: ver n-7 | B-6 |
| m-3 | **Resuelto.** `flujos.md:234-238` (F-002-5) define el estado de fallo; `app/plantillas/_descargas.html:30` trae el texto en `data-egm-texto-fallo`, en la región `role="status"`; `app/cliente/egm.js:715-753` lo muestra en los tres casos (sin respuesta, respuesta con error e imagen que no se dibuja), deja los botones activos y lo borra en la descarga siguiente. Prueba P-002-74 (`tests/navegador/test_exportacion.py:200-240`), con los tres casos | COR-026 §A, B-1 (T-002-53) |
| m-4 | **Resuelto.** Decisión registrada en `flujos.md:231-233`, con fuente. El código coincide: `app/plantillas/_descargas.html:26-28`, `app/exportacion.py:62-63, 409`, `app/cliente/egm.js:640` | COR-026 §B |
| m-5 | **Resuelto.** La fecha se pasa a UTC antes de escribirla con «Z» (`app/exportacion.py:428-431, 450, 483-484`). Pruebas: `tests/unit/test_exportacion.py:408-430` | B-4 |
| m-6 | **Resuelto.** `_escribir` guarda como texto todo valor que empieza por «=» (`app/exportacion.py:434-440`), y lo usa para la cabecera, los encabezados y el cuerpo (`:493, 506, 523`). Prueba: `tests/unit/test_exportacion.py:431-455` | B-4 |
| m-7 | **Resuelto.** Las tres pruebas buscan cada variante con `hypothesis.find`, con `derandomize=True` y `database=None` (`tests/unit/test_estrategias_002.py:85-88, 128-147, 173-177, 242-263`) | B-5 |
| m-8 | **Resuelto.** `revision-manual-mapa.md:74`: «revisión visual de 6 de las 24 capturas (una por vista) y pruebas automáticas» | COR-026 §D |
| m-9 | **Resuelto.** La nueva prueba `test_p_002_18_el_colofon_por_defecto_solo_trae_datos_y_la_referencia_a_3ie` (`tests/integracion/test_mapa.py:275-300`) comprueba que no aparece ningún bloque configurable ni ningún logo | B-5 |
| m-10 | **Resuelto.** Sin marcas en `src/egm/textos.py:444` ni en la etiqueta de varios niveles; redacciones aprobadas en `flujos.md:110-111` (F-001-2) y `:165-167` (F-002-1). En `textos.py` solo quedan las dos marcas heredadas del plan 001 (`:366, 369`) | COR-026 §C, B-7 |
| O-5, O-7 | Siguen igual (o-6, o-7) | — |
| O-8 | **Abierto.** `docs/informes/hallazgos-matriz-para-equipo.md:20` y `:28` (A-03) aún dicen que los filtros «quedan para los planes 002 y 003». Le toca a la sesión principal (n-9) | — |

---

## 3. Correcciones: lista cerrada y secciones 7 a 9

| COR | ¿Aplicó exactamente su lista? | ¿Tocó algo fuera? | Secciones 7 a 9 |
|---|---|---|---|
| COR-024 | Sí. `trazabilidad.md`: regla de los SC y las filas de §5. `plan.md`: T-002-46 (`:544-545`), FX-19 (`:205`) y «Del plan 001» (`:584-604`). Estados y columna «Tarea» sin cambios | No | Completas (7 aplicación, 8 verificación, 9 estado) |
| COR-025 | Sí. `spec.md:224, 259`; `flujos.md:334`; `plan.md:269, 293, 299` y T-002-52 (`:555`), ubicada tras T-002-50 y registrada como discrepancia en §9 | No. Además del texto de §5, su redacción nueva de `flujos.md` quitó «con advertencia de diseño», sin anotarlo en §4 (ver n-6) | Completas (§9 «Discrepancias y pendientes»; el estado va en la cabecera) |
| COR-026 | Sí. `flujos.md` (F-002-5, F-001-2, F-002-1); `plan.md` (P-002-74 `:489`, T-002-53 `:556`); `revision-manual-mapa.md:74` | No | Completas. Las secciones 1 a 6 no siguen la numeración de la plantilla (§A a §D, «Impacto», «Archivos…»; o-5) |
| COR-027 | Sí. ADR-004 (cabecera, nota de revisión, punto 6 y bloque NC-ADR004-1); `arquitectura.md:9-10, 53, 798, 804`; `000-vision-alcance.md:124`. El `diff` coincide con §5 | No. `invariantes.md:27, 89` los editó la sesión principal, como prevé §1 | Completas. §8 se titula «(`analisis-impacto`)», aunque la hizo el `corrector` (o-5) |
| COR-028 | Sí. ADR-004 (frase de memoria de la nota, Contexto, fila D2 y Consecuencias); `000-vision-alcance.md:122`; `README_KIT.md:51`; `arquitectura.md` §9 (fila nueva tras `:792`) | No | Completas |

Código fuera de las COR (B-1 a B-8):
- `app/servidor.py`: host desde `EGM_HOST` (por defecto `127.0.0.1`) y puerto desde `PORT`, entero de 1 a 65535; si no
  lo es, el arranque falla con un mensaje claro (`:96-99, 693-720`). Se mantienen `access_log=False` y
  `server_header=False`, sin `workers` ni `reload`. Esto cumple COR-027 §6 C1.
- `tests/integracion/test_carga_web.py`: la prueba anterior quita las variables del entorno (`:787-788`), y hay tres
  casos nuevos de P-001-84 (`:830-874`). Esto cumple C2.
- `trazabilidad.md:23` anota los casos nuevos de P-001-84 en NFR-000-15.

---

## 4. Huecos

**n-1 (media). `trazabilidad.md` no registra las tareas nuevas T-002-52 y T-002-53.**
- El plan les asigna requisitos: T-002-52 cubre FR-002-03, NFR-000-06, NFR-000-10 y SC-000-10 (`plan.md:555`), y
  T-002-53 cubre FR-002-16 y NFR-000-04 (`plan.md:556`).
- La columna «Tarea» de esas filas no las nombra: NFR-000-06 (`trazabilidad.md:14`), NFR-000-10 (`:18`), NFR-000-04
  (`:12`), FR-002-03 (`:59`) y FR-002-16 (`:72`).
- La fila de FR-002-03 tampoco cita P-002-13 ni P-002-63, que son las pruebas de T-002-52.
- La regla de `trazabilidad.md:5` dice que «Tarea» «solo cambia por una corrección». COR-025 §4 y COR-026 §4 dijeron
  «Ninguna en esta COR», así que nadie quedó a cargo de este registro.
- Incumple la skill `trazabilidad` (toda tarea cita requisitos y todo requisito del plan tiene su tarea registrada) y
  el punto 3 de la definición de terminado (`plan.md:646`).

*Propuesta*: una corrección corta (`analista-impacto` → Jairo → `corrector`) que agregue T-002-52 y T-002-53 a esas
cinco filas, y P-002-13 y P-002-63 a la fila de FR-002-03.

**n-4 (menor). El cambio de código de COR-027 (C1 y C2) no tiene tarea en ningún plan.**
- El cambio en `app/servidor.py` lo autorizó COR-027 §6, que Jairo aprobó.
- Pero no hay ningún `T-…` que lo cite, y la fila de NFR-000-15 (`trazabilidad.md:23`) solo nombra T-001-02 y
  T-001-69.
- La prueba sí está anotada. La trazabilidad queda «requisito → COR → prueba», sin tarea.

*Propuesta*: anotarlo en la misma corrección de n-1 (por ejemplo, «COR-027 C1» en «Tarea») o dejar la excepción
escrita.

---

## 5. Excesos

No hay código sin requisito. Cada cambio de B-1 a B-8 viene de una COR aprobada o de un hallazgo del informe previo.

**o-1 (observación).** Las correcciones B-2 a B-6 (m-5, m-6, m-7, m-9 y m-2) cambiaron código y pruebas sin una tarea
`T-…` propia. Son arreglos dentro de lo que ya cubrían T-002-39 a T-002-42 y T-002-47, así que no amplían el alcance.

---

## 6. Contradicciones y notas vencidas

**n-2 (media). Notas vencidas en «Prueba» de `trazabilidad.md`.**
- La fila de NFR-000-13 (`:21`) dice «P-002-66 (… pendiente de aprobación de Jairo)». Jairo aprobó las 24 capturas
  el 30-nov-2026 (`revision-manual-mapa.md:77`).
- La fila de NFR-000-04 (`:12`) dice «P-002-65 y revisión manual (…, pendiente de Jairo)». Por decisión de Jairo,
  P-002-65 no se ejecuta en esta entrega (`revision-manual-mapa.md:76`).

Es la misma clase de defecto que M-3. No cambia ningún estado: las dos filas siguen en `planificado` por las tareas
T-003.

**n-3 (menor). La nota de revisión de ADR-004 da por hecho una cifra no verificada.**
- `ADR-004-despliegue-y-entrega-de-la-matriz.md:8` dice: «de modo que los límites de NFR-000-19 caben en los 512 MB del
  plan gratuito».
- Según COR-027:7 y COR-028:27, los 512 MB «vienen de cifras de comparativas de terceros no verificadas».
- La unidad «MB» de la medición también está abierta (COR-028:18).
- La regla 3 de `CLAUDE.md` pide marcar lo no verificado con `[NEEDS CLARIFICATION]`.
- En `invariantes.md:89`, «sueño a los 15 min» está en el mismo caso. Es un registro interno de la sesión principal.

Esto no reabre la decisión de Jairo: el límite conocido sigue siendo el mismo. Solo falta marcar la cifra.

**n-5 (menor). Cita equivocada en los tokens.**
- `app/estaticos/tokens.css:53` y `docs/interfaz/tokens.css:51` dicen «K lo fija app.presentacion.VARIANTES_DERIVADAS
  (P-002-69)».
- P-002-69 es la prueba del radio de la burbuja (`plan.md:276`).
- La prueba que compara tokens, plantilla y presentación es P-002-63
  (`tests/navegador/test_accesibilidad_mapa.py:422-436`).

**n-6 (menor). La skill de diseño todavía pide una advertencia que nadie más prevé.**
- `.claude/skills/sistema-diseno-egm/references/tokens.md:27-28` dice que un nivel nuevo lleva «un estilo derivado y
  [se debe] mostrar una advertencia de diseño».
- COR-025 cambió `flujos.md` §7.3 y quitó «con advertencia de diseño» (antes en `flujos.md:326`), sin decirlo en su
  §4.
- Ningún spec, flujo ni código muestra esa advertencia. Hoy la skill contradice a los flujos.

*Propuesta*: que `analista-impacto` confirme que se quitó a propósito y alinee la skill.

**o-2 (observación).** El Contexto de ADR-004 (`:13`) conserva «lo decide **el equipo después de la demostración**» con
una actualización entre paréntesis. Lo pidió COR-028 §5 para conservar el contexto original. No es contradicción.

**o-3 (observación).** `contrato-datos.md:53` describe el rol del nivel de evidencia como «Color, filtro y conteos»,
mientras el spec ya dice «muestra». COR-025 §4 lo dejó sin cambio a propósito.

**o-4 (observación).** `000-vision-alcance.md:122-124` tiene el encabezado «## Despliegue» y debajo un punto que
empieza otra vez por «**Despliegue.**». Es redundante, pero no contradice nada.

### 6.1 Coherencia pedida en el punto (3)

| Tema | Spec | ADR / arquitectura | Flujos | Plan | Trazabilidad | Resultado |
|---|---|---|---|---|---|---|
| Tramas derivadas, K = 4 | `spec.md:224` («muestras derivadas», repetición en orden; sin cifra) | — | `flujos.md:334` (4 tramas) | `plan.md:269, 293, 299, 555` | NFR-000-06 y NFR-000-10 citan COR-025 | Coherente; falta registrar T-002-52 (n-1) |
| Aviso de fallo de la descarga | FR-002-16 sin cambio | — | `flujos.md:234-238` | P-002-74 (`:489`), T-002-53 (`:556`) | FR-002-16 cita P-002-74 | Coherente; falta registrar T-002-53 (n-1) |
| Nombres y escala de descarga | — | — | `flujos.md:231-233` | — | — | Coherente con el código (§2, m-4) |
| Despliegue (NC-ADR004-1) | `000:122-124` | ADR-004 `:3-8, 13, 40, 68-70, 77`; `arquitectura.md:9-10, 53, 798-805` | — | Los planes dicen `127.0.0.1` para la versión local (`plan 002:45`), algo que la nota de ADR-004 sigue permitiendo | NFR-000-15 | Coherente. «Decisiones futuras», «decide el equipo» y «queda abierto»: 0 coincidencias fuera de `docs/correcciones/` y `docs/informes/`, salvo el Contexto de ADR-004 (o-2) |
| Límite de memoria | NFR-000-19 sin cambio (bytes) | ADR-004 `:8`; `arquitectura.md` §9, fila tras `:792` | — | — | — | Coherente en el fondo (límite por filas y sin tope). Falta marcar la cifra no verificada (n-3) |

---

## 7. Carpeta de despliegue `C:\Users\HP\Desktop\Proyectos\egm-despliegue` (solo lectura)

| Comprobación | Resultado |
|---|---|
| Sin `data/`, `docs/`, `tests/`, `.claude/`, `CLAUDE.md`, `.xlsx` ni `egm.toml` | **Cumple.** Contenido: `.dockerignore`, `Dockerfile`, `README.md`, `pyproject.toml`, `app/`, `src/` y `.git/` (un commit, «despliegue»; árbol limpio). `.dockerignore` excluye además esas rutas |
| Sin nombres fuera de `app/` y `src/` | **Cumple.** Búsqueda de nombres de personas, de la Universidad, del grupo, del semillero, de «author», «email» y «@» en `pyproject.toml`, `README.md`, `Dockerfile` y `.dockerignore`: 0 coincidencias |
| `app/` y `src/` coinciden con el repositorio | **Cumple.** `diff -rq` sin diferencias (sin contar `__pycache__`); 54 archivos versionados en cada lado; `pyproject.toml` idéntico |
| Dockerfile | Python 3.13 slim, `TZ=America/Bogota`, `EGM_HOST=0.0.0.0`, `tzdata`, `pip install -e ".[web]"`, usuario sin privilegios y `CMD ["python","-m","app.servidor"]`, como pide COR-027 §6 C3 a C5. Sin `egm.toml`: rige la configuración por defecto (colofón solo con «Datos» y 3ie; definiciones no disponibles, como decidió Jairo en P7) |

**o-8 (observación).** La carpeta de despliegue ya tiene, confirmados en git, `app/servidor.py` con `EGM_HOST` y `PORT`.
En este repositorio esos cambios siguen sin confirmar (`git status`: `app/servidor.py`, la prueba, ADR-004,
arquitectura, `000`, plan, trazabilidad, `README_KIT.md`, `invariantes.md`, COR-027 y COR-028). Conviene que Jairo los
confirme, para que el repositorio y el despliegue no se separen.

---

## 8. Trazabilidad: qué puede pasar a `verificado`

Regla de `trazabilidad.md:5`: un requisito pasa a `verificado` cuando el informe no deja hallazgos abiertos sobre él. El
cambio de estado lo hace la sesión principal.

| Requisito | Hallazgos abiertos | ¿Pasa a `verificado`? |
|---|---|---|
| FR-002-01, 02, 04 a 11, 13, 14 y 17 | Ninguno (n-7 es de forma y no afecta a lo que se prueba) | **Sí** |
| FR-002-03 | n-1 (le faltan T-002-52 y sus pruebas en la fila); el comportamiento está probado | **Sí, una vez corregido el registro** |
| FR-002-16 | n-1 (le falta T-002-53); m-3 a m-6 resueltos | **Sí, una vez corregido el registro** |
| NFR-000-06, NFR-000-10 | n-1; M-2 resuelto; P-002-13 y P-002-63 pasan | **Sí, una vez corregido el registro** |
| NFR-000-09, NFR-000-14, NFR-000-16, NFR-000-17 | Ninguno (m-1 y m-9 resueltos) | **Sí** |
| NFR-000-15 (ya `verificado`) | El código cambió (COR-027) y las pruebas pasan; n-4 es de registro | **Sigue en `verificado`** |
| NFR-000-12, NFR-000-18, NFR-000-19 (ya `verificado`) | Ninguno; la nota de ADR-004 no cambia la herramienta | **Siguen en `verificado`** |
| FR-002-15 | O-1 del informe previo: la parte del tablero es del plan 003 | **No**: queda en `implementado` |
| FR-002-12, 18, 19; NFR-000-01, 02, 03, 05, 07, 08; FR-001-29 | Tienen tareas del plan 003 | **No aplica**: siguen en `planificado` |
| NFR-000-04 | Plan 003; además P-002-65 queda fuera de esta entrega por decisión de Jairo, y n-2 | **No** |
| NFR-000-13 | Plan 003; además n-2 | **No** |
| SC-002-01 a 05 | Registrados en las filas de su requisito (M-1 resuelto); sus pruebas pasan | Siguen el estado de su requisito |

---

## 9. Definición de terminado del plan 002 (`plan.md:642-656`)

| Punto | ¿Se cumple? | Evidencia o motivo |
|---|---|---|
| Pruebas en verde; cobertura ≥ 90 % | **Sí** | 1297 aprobadas, 0 fallidas; 99,71 % |
| `ruff` y `mypy --strict` sin errores | **Sí** | §1.1 |
| Cada requisito con tarea y prueba en `trazabilidad.md` | **No del todo** | Todos tienen prueba, pero T-002-52 y T-002-53 no están registradas (n-1) |
| Cada número es la longitud de su lista de N.º | **Sí** | Sin cambios desde el informe previo; P-002-14, P-002-37 y P-002-60 pasan |
| `data/raw/` y `docs/fuentes/` sin cambios; huella igual en P-002-04 y P-002-39 | **Sí** | §1.2; las dos pruebas pasan |
| Informe del `verificador` sin huecos ni excesos abiertos | **No** | Siguen abiertos n-1 (hueco) y n-4 (hueco menor de registro) |
| Sin cifras de la lámina 7; ninguna tabla no comparable en la interfaz | **Sí** | §1.2 |
| Conteos y nunca porcentajes | **Sí** | §1.2 |
| Sin `style`; sin número fijo de columnas | **Sí** | §1.2; O-6 del informe previo sigue igual (cuatro controles de filtro, no la cajonera) |
| Colofón por defecto: solo «Datos» y 3ie | **Sí** | P-002-18 reforzada (m-9) |
| Jairo aprueba cada vista (SC-000-13) y queda registrada la revisión con teclado y lector de pantalla | **En parte, por decisión de Jairo** | Aprobación de las 24 capturas registrada (`revision-manual-mapa.md:77`). Teclado: P-002-17 y P-002-68 automáticas y en verde. Lector de pantalla: P-002-65 queda fuera de esta entrega (`:76`), así que este punto se cierra como excepción aceptada, no como cumplido |

**Conclusión.** El plan 002 puede marcarse como terminado cuando se cierren n-1 y n-2, por el flujo de corrección. Si
Jairo lo prefiere, n-4 puede quedar como excepción escrita. La excepción de P-002-65 debe constar al marcar el último
punto. Los menores n-3 y n-5 a n-9 no afectan ningún requisito del plan y pueden ir en la misma corrección o después.

---

## 10. Otros hallazgos menores y observaciones

**n-7 (menor). Resto de m-2: pruebas cuyo docstring no cita escenario ni criterio.**
- `tests/unit/test_definiciones.py:109-110` y `:129-130` citan solo NC-P002-3, que es una decisión y no un escenario.
- `tests/integracion/test_filtros_mapa.py:583-584, 605-606, 649-650` citan solo la tarea T-002-23.

**n-8 (menor). Tres reglas de lectura del archivo de definiciones no tienen fuente.**
- Las tres pruebas lo marcan con `[NEEDS CLARIFICATION: regla de lectura sin fuente]`
  (`tests/unit/test_definiciones.py:136-157`).
- Las reglas son: con un encabezado repetido vale el primero; un archivo con saltos CRLF o CR da el mismo resultado; la
  marca de orden de bytes (BOM) al inicio no estorba.
- `egm.definiciones` ya las aplica, y NC-P002-3 (`plan.md:638`) no las fija.
- Son decisiones de lectura sin aprobar. No tocan la matriz.

**n-9 (menor, registro interno).** O-8 del informe previo sigue abierto (§2).

**o-5 (observación).** Forma de las COR: COR-026 no numera sus secciones 1 a 6; COR-027 §8 se atribuye a
`analisis-impacto`, aunque la escribió el `corrector`.

**o-6 (observación).** O-5 del informe previo (rama inalcanzable en `app/presentacion.py`) sigue igual, fuera de la
compuerta.

**o-7 (observación).** Avisos de dependencias (§1.1); O-7 del informe previo sigue igual.

**Fuera del alcance de este plan.** Unas 100 pruebas del plan 001 (`tests/unit/test_esquema.py`,
`tests/unit/test_lectura.py` y otras) tienen docstrings sin ID y se apoyan en el docstring del módulo. El plan 001 ya
cerró con ellas. No se reporta como hallazgo de este plan.

---

## 11. `[NEEDS CLARIFICATION]` abiertos

| # | Ubicación | Asunto |
|---|---|---|
| 1 | `docs/correcciones/COR-025.md:23, 74` | Si K = 4 tramas se distinguen en grises con la burbuja pequeña. P-002-63 lo comprueba de forma automática y pasa (`tests/navegador/test_accesibilidad_mapa.py:441`), pero nadie registró el cierre de la marca |
| 2 | `docs/correcciones/COR-027.md:24` | P4: si Jairo acepta que el proxy de Render registre rutas o cabeceras |
| 3 | `docs/correcciones/COR-027.md:25` | P5 (visibilidad del repositorio actual en GitHub), P6 (tarjeta o Docker desde un repositorio privado en el plan gratuito) y P8 (nombre neutro del servicio) |
| 4 | `docs/correcciones/COR-027.md:68`; `egm-despliegue/Dockerfile` (comentario `[NEEDS CLARIFICATION: no comprobado el build; …]`) | Si la imagen `slim` trae los datos de zonas horarias; la imagen no se ha construido |
| 5 | `docs/correcciones/COR-028.md:18` | Si «MB» son $10^6$ o $2^{20}$ bytes |
| 6 | `ADR-004…md:8` (sin marca; ver n-3) | Cifra de 512 MB del plan gratuito, no verificada |
| 7 | `tests/unit/test_definiciones.py:137, 145, 155` | Las tres reglas de lectura de n-8 |
| 8 | `tests/navegador/test_mapa_teclado.py:18-22` | Destino de Ctrl+Inicio y Ctrl+Fin; foco inicial (heredado del informe previo, #5) |
| 9 | `tests/navegador/test_mapa_burbujas.py:17-19` | Burbujas saturadas en un cajón de 92 × 80 px (heredado, #6) |
| 10 | `src/egm/textos.py:366, 369`; `app/configuracion.py:31` | Heredados del plan 001: nombre sin archivo, texto de fallo interno y nombre del archivo de configuración |

Los #1 a #4 del informe previo quedaron cerrados por COR-026 (§C) y por la decisión de Jairo sobre P-002-65 y P-002-66.
El #7 lo cerró COR-024.

---

## 12. Lo que NO se verificó

- La revisión con lector de pantalla (P-002-65): Jairo decidió omitirla en esta entrega.
- Las 24 capturas de P-002-66: no se generaron ni se miraron. No se comprobó si la aprobación de Jairo es posterior a
  los cambios de CSS y de plantilla de T-002-52 y T-002-53. Con las matrices de las capturas (FX-02, FX-05, FX-06 y
  FX-14), ninguna vista tiene niveles nuevos, y el texto de fallo no se ve si no hay un fallo.
- La construcción y el arranque de la imagen Docker y el despliegue real en Render (dirección, HTTPS, sueño, memoria,
  `TZ`).
- La medición C6 de memoria: sus cifras están en COR-028 §1.2, pero el script quedó en el espacio temporal de otra
  sesión y no está en el repositorio. No se reprodujo.
- Los registros del proxy de Render (P4, sin respuesta).
- El orden real de aplicación de COR-024 a COR-026 y de B-1 a B-7 dentro del commit `8e3d0ca`: se audita el resultado,
  no la secuencia.
- `invariantes.md`: solo se leyó el `diff` de la sesión principal (líneas 27 y 89), no el archivo entero.
- Los specs 001 y 003, el plan 003 y los informes históricos: solo se buscaron términos («decisión futura», «decide el
  equipo», «127.0.0.1», «nivel nuevo»), sin leerlos enteros.
- La auditoría visual en navegador fuera de lo que cubren las pruebas automáticas (que pasaron).

---

Lectura: todo directo sobre los archivos, `git` y las herramientas; no se consultó el grafo (verificador, regla 12 c).
