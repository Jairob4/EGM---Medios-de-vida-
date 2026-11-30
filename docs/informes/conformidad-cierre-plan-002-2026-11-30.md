# Verificación corta de cierre del plan 002 — 30-nov-2026

Documento interno, para Jairo y la sesión principal. No es texto para el equipo ni para la interfaz.

**Alcance**: verificación corta, no auditoría completa. Parte de `docs/informes/conformidad-plan-correccion-002-2026-11-30.md`
(en adelante, «informe previo»), que dejó abiertos n-1 a n-7 y n-9. Comprueba: COR-029 (estado `aplicada`), el cierre de
n-1 a n-7 y n-9, las dos copias de `tokens.css`, las herramientas, los invariantes, la carpeta de despliegue, los estados
de `trazabilidad.md` y la definición de terminado del plan 002.
**Evidencia**: lectura directa de los archivos, `git diff` del árbol de trabajo contra `8e3d0ca`, `diff` y ejecución de
las herramientas. No se usó el grafo (regla 12 c).

---

## 0. Veredicto

| Elemento | Resultado |
|---|---|
| COR-029 | **verificada** |
| n-1, n-2, n-3, n-4, n-5, n-6, n-9 | **Resueltos** (§2) |
| n-7 | **Resuelto** (§3) |
| n-8 | Sigue abierto por decisión de Jairo (COR-029:4); no es parte de esta verificación |
| Plan 002 | **Puede darse por terminado**, con la excepción de P-002-65 escrita en `plan.md:657` (§8) |

| Gravedad | Cantidad | IDs |
|---|---|---|
| Alta | 0 | — |
| Media | 0 | — |
| Menor | 2 | k-1, k-2 |
| Observación | 6 | q-1 a q-6 |

No hay huecos ni excesos abiertos. Los dos menores no cambian ningún número, ningún texto visible ni ningún requisito.

---

## 1. COR-029

### 1.1 ¿Aplicó exactamente su §5?

| Archivo (§5) | Cambio pedido | Resultado en el archivo |
|---|---|---|
| 1. `docs/specs/trazabilidad.md` | «Tarea» y «Prueba» de NFR-000-04, 06, 10, 13, 15, 17, FR-002-03 y 16 | **Cumple.** NFR-000-04 (`:12`): T-002-53 tras T-002-45; P-002-74 antes de «SC-002-04»; P-002-65 reescrita con el texto de §5. NFR-000-06 (`:14`): T-002-52 y P-002-63 al final. NFR-000-10 (`:18`): T-002-52. NFR-000-13 (`:21`): nota de las 24 capturas aprobadas. NFR-000-15 (`:23`) y NFR-000-17 (`:25`): T-002-54. FR-002-03 (`:59`): T-002-52, P-002-13 y P-002-63. FR-002-16 (`:72`): T-002-53. Textos idénticos a §5 |
| 2. `docs/planes/002-mapa-interactivo/plan.md` | T-002-54 tras T-002-53; excepción de P-002-65 sin marcar la casilla | **Cumple.** `plan.md:557` (T-002-54, `[x]`, texto de §5); `plan.md:657` (excepción, casilla `[ ]`). Ningún otro punto de la definición de terminado cambió (`git diff`: solo la línea 657) |
| 3. ADR-004 | Marca en los 512 MB y en «MB» | **Cumple.** `ADR-004-despliegue-y-entrega-de-la-matriz.md:8`, con el texto de §5; el estado sigue «aceptado» (`:3`) |
| 4 y 5. Los dos `tokens.css` | P-002-69 → P-002-63 en la cita de K | **Cumple.** `docs/interfaz/tokens.css:51` y `app/estaticos/tokens.css:53`; `:108` y `:110` (P-002-69 en `--burbuja-max`) sin tocar |
| 6. `.claude/skills/sistema-diseno-egm/references/tokens.md` | Quitar la «advertencia de diseño» | **Cumple.** `tokens.md:27`, con el texto de §5. Lo que afirma es cierto: `flujos.md:334` (§7.3) y `contrato-datos.md:361` («Intervención o nivel agregado a la lista: se toma sin cambios») |
| 7. `docs/informes/hallazgos-matriz-para-equipo.md` | Estado de la construcción y estado de A-03 | **Cumple.** `:19-20` y `:28`, con el texto de §5. El aviso de las líneas 3-6 y las demás columnas no cambiaron |

**¿Tocó algo fuera de los siete archivos?** No. Los demás archivos modificados en el árbol de trabajo vienen de otros
cambios ya auditados o pedidos aparte:
- `app/servidor.py`, `tests/integracion/test_carga_web.py`, `docs/arquitectura/arquitectura.md`, `docs/specs/000-vision-alcance.md`,
  `README_KIT.md` y `invariantes.md`: COR-027, COR-028 y la sesión principal, auditados en el informe previo (§3). Su
  `diff` coincide con lo que ese informe describe.
- `tests/unit/test_definiciones.py` y `tests/integracion/test_filtros_mapa.py`: n-7, del `implementador` (COR-029:4).

**Estados de `trazabilidad.md`.** El `git diff` del archivo cambia 8 filas. En las 8, la columna «Estado» es igual antes
y después: NFR-000-04 `planificado`, NFR-000-06 `implementado`, NFR-000-10 `implementado`, NFR-000-13 `planificado`,
NFR-000-15 `verificado`, NFR-000-17 `implementado`, FR-002-03 `implementado`, FR-002-16 `implementado`. Ningún estado
cambió. (La nota «incluidos los casos con `EGM_HOST`/`PORT`…» de NFR-000-15 es anterior a COR-029; el informe previo la
registró en §3.)

### 1.2 T-002-52: ¿3 filas o 4?

**Lo correcto son 3 filas, como manda §5.** El §6 de COR-029 (`COR-029.md:82`) está equivocado.
- `plan.md:555` asigna a T-002-52 cuatro requisitos: FR-002-03, NFR-000-06, NFR-000-10 y **SC-000-10**.
- La regla de `trazabilidad.md:5` dice que los SC «no tienen fila propia»: cada uno se anota en la fila del requisito
  que verifica.
- Según la tabla «Cobertura» (`trazabilidad.md:114`), SC-000-10 verifica NFR-000-10, que ya lleva T-002-52.
- Por eso T-002-52 aparece en 3 filas: NFR-000-06, NFR-000-10 y FR-002-03.

No hay que corregir §5 ni `trazabilidad.md`. El `corrector` ya dejó la discrepancia escrita en §8 y §9 de COR-029
(`:102, 110`). Basta que la sesión principal lo recoja al pasar este resultado a la sección 9. Volver a abrir COR-029
solo por el §6 no cambiaría nada.

### 1.3 Otras comprobaciones de §6

- `T-002-54` se define una sola vez en `plan.md` (`:557`) y aparece en 2 filas de `trazabilidad.md` (`:23, :25`).
- `T-002-53` aparece en 2 filas (`:12, :72`), como en `plan.md:556`.
- «advertencia de diseño» fuera de `docs/correcciones/` y `docs/informes/`: 0 coincidencias.
- «pendiente» en `trazabilidad.md`: 0 coincidencias.

---

## 2. Hallazgos n-1 a n-6 y n-9 del informe previo

| ID | Estado | Evidencia |
|---|---|---|
| n-1 | **Resuelto** | T-002-52 en `trazabilidad.md:14, 18, 59`; T-002-53 en `:12, 72`; P-002-13 y P-002-63 en la fila de FR-002-03 (`:59`) |
| n-2 | **Resuelto** | `trazabilidad.md:21` (24 capturas aprobadas, 30-nov-2026); `:12` (P-002-65 no se ejecuta en esta entrega, por decisión de Jairo) |
| n-3 | **Resuelto** en ADR-004 | `ADR-004…md:8`, con `[NEEDS CLARIFICATION]` sobre los 512 MB y sobre la unidad «MB». El resto, en `invariantes.md:89`, lo asignó COR-029 §4 a la sesión principal y sigue sin marca (q-1) |
| n-4 | **Resuelto** | T-002-54 en `plan.md:557`, con requisitos, prueba, módulo y archivos; citada en `trazabilidad.md:23, 25` |
| n-5 | **Resuelto** | `docs/interfaz/tokens.css:51` y `app/estaticos/tokens.css:53` dicen «(P-002-63)» |
| n-6 | **Resuelto** | `.claude/skills/sistema-diseno-egm/references/tokens.md:27`, alineado con `flujos.md:334` |
| n-9 (O-8) | **Resuelto** | `docs/informes/hallazgos-matriz-para-equipo.md:19-20` y `:28`. La parte de A-03 que se atribuye al plan 002 (P-002-30, 31, 33, 34) coincide con lo auditado. Es registro interno: no se copió a la interfaz ni a ningún texto para el equipo |

---

## 3. n-7: docstrings de las cinco pruebas

| Prueba | Docstring | ¿IDs reales y pertinentes? |
|---|---|---|
| `tests/unit/test_definiciones.py:110` | US-002-3.1, FR-002-08 (P-002-49), NC-P002-3 | **Sí.** US-002-3.1 (`spec.md:182`), FR-002-08 (`spec.md:242`), P-002-49 (`plan.md:446`, «US-002-3.1, FR-002-08»), NC-P002-3 (`plan.md:639`) |
| `tests/unit/test_definiciones.py:131` | Lo mismo | **Sí**, igual que la anterior |
| `tests/integracion/test_filtros_mapa.py:586` | T-002-23, NFR-000-17, FR-002-09 (regla de M14, como P-002-47) | **Sí.** FR-002-09 (`spec.md:243`); P-002-47 cita la misma regla de M14 y NFR-000-17 (`plan.md:407`) |
| `tests/integracion/test_filtros_mapa.py:608` | T-002-23, FR-002-09, FR-002-11 | **Sí.** FR-002-11 (`spec.md:245`); declara que no tiene escenario P propio |
| `tests/integracion/test_filtros_mapa.py:652` | T-002-23, E8 de `flujos.md` (US-001-5.1, FR-001-28) | **Sí.** E8 (`flujos.md:64`), US-001-5.1 (`spec 001:352`), FR-001-28 (`spec 001:430`). US-001-5.1 trata del descarte, y la prueba trata de no tener sesión: la relación es por E8 («Sesión terminada»), que es aceptable |

n-7 queda cerrado.

---

## 4. Las dos copias de `tokens.css`

**Igualdad.** `diff docs/interfaz/tokens.css app/estaticos/tokens.css` solo muestra las dos líneas de aviso de copia
(`app/estaticos/tokens.css:1-2`). El resto coincide línea por línea (209 + 2 = 211 líneas).

**k-1 (menor). Cierre de comentario duplicado al final de los dos archivos.**
- `docs/interfaz/tokens.css:208` termina el comentario con `*/` («pasa a CanvasText (--trama-trazo). */»). La línea
  `:209` (`   ===…=== */`) queda fuera de todo comentario. Es lo mismo en `app/estaticos/tokens.css:210-211`.
- Origen: el commit `8e3d0ca` (COR-025, B-8). En `fe206c7`, el bloque cerraba solo en la línea `===…=== */`. El
  párrafo nuevo de «Variantes derivadas» agregó su propio `*/` y dejó la línea anterior suelta.
- **¿Es CSS inválido?** Sí. Fuera de un comentario, `=…= */` no es una regla válida. Según la sintaxis de CSS, el
  analizador lo toma como el comienzo de una regla sin bloque `{…}`. Al llegar al final del archivo sin bloque, la
  descarta como error de análisis.
- **¿Algún navegador puede interpretarlo mal hoy?** No. El fragmento es lo último del archivo y no hay nada después que
  se pueda perder. Las reglas y los tokens anteriores ya están cerrados. La hoja se carga sola, con su propio
  `<link>` (`app/plantillas/base.html:37`), sin `@import` ni concatenación, así que no se mezcla con `egm.css`. Las
  pruebas que leen los tokens (P-002-63, P-002-69) pasan.
- **Riesgo latente.** Si alguien agrega una regla o un bloque después de esa línea, o une las hojas en un solo archivo,
  el fragmento se pegaría al selector siguiente y el navegador descartaría esa regla entera. Algunos validadores de CSS
  y herramientas de revisión también lo marcan como error.
- **¿Hay que corregirlo?** Conviene, pero no bloquea el cierre del plan. Basta quitar el `*/` de la línea 208 de la
  fuente (o la línea 209) y volver a copiar la fuente a `app/estaticos/tokens.css`. Como `docs/interfaz/` es interfaz,
  va por el flujo de la regla 11 (`analista-impacto` → Jairo → `corrector`). Puede ir con la recopia a la carpeta de
  despliegue (k-2).

---

## 5. Herramientas (ejecutadas el 30-nov-2026)

| Comprobación | Resultado |
|---|---|
| `.venv/Scripts/python.exe -m pytest tests/unit tests/integracion tests/propiedades -q` | **1159 aprobadas, 0 fallidas, 0 omitidas** (574,59 s); 199 avisos, los mismos de o-7 del informe previo. La configuración del proyecto añade la cobertura: **99,71 %** de `src/egm/` (umbral 90 %); sin cubrir 5 líneas, las mismas del informe previo |
| `ruff check .` | «All checks passed!» |
| `ruff format --check .` | «111 files already formatted» |
| `mypy --strict src/egm` | «Success: no issues found in 12 source files» |

**Pruebas de navegador.** No se corrieron en esta pasada, como se pidió. La última corrida completa (informe previo,
§1.1) dio 1297 aprobadas, 24 omitidas (capturas de P-002-66) y 0 fallidas. Desde entonces solo cambiaron un comentario
de `tokens.css`, cinco docstrings y documentos. `src/egm/` y `app/` no cambiaron fuera de ese comentario.

---

## 6. Invariantes

| Comprobación | Resultado |
|---|---|
| Huella SHA-256 de `data/raw/matriz_bibliografica_estado_del_arte_v4.xlsx` | `7e1714de871883818532bf6307c0e4093fb3b62f9b54662c3ac17a7c1952c3a1`, **igual** a la registrada en `docs/specs/contrato-datos.md:374` (escrita en mayúsculas) |
| `git status` y `git diff` sobre `data/raw/` y `docs/fuentes/` | **Vacíos.** Sin cambios |
| Sin cifras de la lámina 7 ni hallazgos de la matriz en la interfaz | Sin cambios desde el informe previo. COR-029 solo tocó el registro interno `hallazgos-matriz-para-equipo.md` (regla 9) |

---

## 7. Carpeta de despliegue `C:\Users\HP\Desktop\Proyectos\egm-despliegue` (solo lectura)

| Comprobación | Resultado |
|---|---|
| `src/` | Idéntica (`diff -rq`, sin `__pycache__`) |
| `pyproject.toml` | Idéntico |
| `app/` | Difiere **solo** en `app/estaticos/tokens.css` |
| Estado de git de la carpeta | Árbol limpio; un solo commit (`7bb4b0f despliegue`) |

**k-2 (menor). Pendiente de recopiar `app/estaticos/tokens.css` a la carpeta de despliegue.**
- `egm-despliegue/app/estaticos/tokens.css:53` sigue con «(P-002-69)»; el repositorio dice «(P-002-63)» desde COR-029.
- Las líneas 1-2 de la copia de despliegue terminan en LF, y las del repositorio en CRLF. Es solo el fin de línea
  (`diff --strip-trailing-cr` ya no las muestra).
- Es un comentario: no cambia lo que ve el navegador. Pero la carpeta ya no es copia exacta del repositorio.
- Si se corrige k-1, conviene recopiar después de esa corrección, en una sola vez.

---

## 8. Trazabilidad y definición de terminado

### 8.1 Qué requisitos pueden pasar a `verificado`

Regla (`trazabilidad.md:5`): pasa a `verificado` la sesión principal, «cuando el informe del `verificador` de ese plan no
deja hallazgos abiertos sobre el requisito». Esta verificación, junto con el informe previo, no deja hallazgos abiertos
sobre los requisitos de la tabla siguiente (k-1 y k-2 son de un comentario y de una copia, y no tocan ningún requisito).

| Requisito | Estado actual | ¿Pasa a `verificado`? |
|---|---|---|
| FR-002-01 a FR-002-11, FR-002-13, FR-002-14, FR-002-17 | `implementado` | **Sí** (informe previo §8; sin hallazgos nuevos) |
| FR-002-03, FR-002-16 | `implementado` | **Sí.** n-1 resuelto |
| NFR-000-06, NFR-000-10 | `implementado` | **Sí.** n-1 resuelto; P-002-13 pasa; P-002-63 pasó en la última corrida de navegador |
| NFR-000-09, NFR-000-14, NFR-000-16, NFR-000-17 | `implementado` | **Sí** |
| NFR-000-12, 15, 18, 19 | `verificado` | **Siguen en `verificado`.** n-4 resuelto (T-002-54) |
| FR-002-15 | `implementado` | **No.** La parte del tablero queda para el plan 003 (`plan.md:612`; O-1 del informe del plan 002, recogido en el §8 del informe previo) |
| FR-002-12, 18, 19; FR-001-29; NFR-000-01, 02, 03, 04, 05, 07, 08, 13 | `planificado` | **No aplica.** Tienen tareas T-003 en «Tarea». NFR-000-04 tiene además la excepción de P-002-65 |
| SC-002-01 a 05 | Sin fila propia | Siguen el estado de su requisito |

NFR-000-11 (`implementado`, solo con tareas del plan 001) no es requisito de este plan. Esta verificación no se pronuncia
sobre él (q-5).

### 8.2 Definición de terminado (`plan.md:643-657`)

| Punto | ¿Se cumple? | Evidencia |
|---|---|---|
| Pruebas en verde; cobertura ≥ 90 % (`:645`) | **Sí** | §5: 1159 aprobadas sin navegador; 1297 con navegador en el informe previo; 99,71 % |
| `ruff` y `mypy --strict` sin errores (`:646`) | **Sí** | §5 |
| Cada requisito con tarea y prueba en `trazabilidad.md` (`:647`) | **Sí** | n-1 y n-4 resueltos (§2) |
| Cada número es la longitud de su lista de N.º (`:648`) | **Sí** | Sin cambios de código de cálculo desde el informe previo; P-002-14, P-002-37 y P-002-60 pasan |
| `data/raw/` y `docs/fuentes/` sin cambios; huella igual (`:649-650`) | **Sí** | §6; P-002-04 y P-002-39 pasan |
| Informe del `verificador` sin huecos ni excesos abiertos (`:651`) | **Sí** | Este informe no deja huecos ni excesos; k-1 y k-2 son defectos menores fuera de los requisitos |
| Sin cifras de la lámina 7; ninguna tabla no comparable en la interfaz (`:652-653`) | **Sí** | Informe previo §1.2; sin cambios |
| Conteos y nunca porcentajes (`:654`) | **Sí** | P-002-59 pasa |
| Sin `style`; sin número fijo de columnas (`:655`) | **Sí** | Informe previo §1.2; sin cambios en plantillas |
| Colofón por defecto: solo «Datos» y 3ie (`:656`) | **Sí** | P-002-18 pasa |
| Jairo aprueba cada vista y queda registrada la revisión con teclado y lector de pantalla (`:657`) | **Sí, con la excepción escrita** | Capturas aprobadas (`revision-manual-mapa.md:77`); teclado: P-002-17 y P-002-68; lector de pantalla: excepción de P-002-65 aceptada por Jairo y escrita en el mismo punto |

**Conclusión.** Se cumplen los once puntos; el último, con la excepción de P-002-65 que Jairo aceptó y que ya consta en
`plan.md:657`. **El plan 002 puede darse por terminado.** Quedan a cargo de la sesión principal:
- marcar las casillas de la definición de terminado (hoy las 11 están en `[ ]`, `plan.md:645-657`) y T-002-50 (`:553`);
- pasar a `verificado` los requisitos de §8.1;
- llevar a la sección 9 de COR-029 su resultado (`verificada`) y la nota de §1.2.

k-1 y k-2 no impiden el cierre.

---

## 9. Huecos, excesos y contradicciones, por gravedad

**Huecos**: ninguno abierto.

**Excesos**: ninguno. COR-029 no tocó nada fuera de su lista (§1.1).

**Contradicciones**:
- Menor: ninguna entre specs, arquitectura y planes.
- Interna de COR-029: §6 (`:82`, «4 filas») contra §5 (3 filas). Se resuelve a favor de §5 (§1.2). Ya está anotada en
  §9 de la propuesta (`:110`).

**Menores (no bloquean)**:
- **k-1.** Cierre de comentario duplicado en `docs/interfaz/tokens.css:208-209` y `app/estaticos/tokens.css:210-211`
  (§4).
- **k-2.** La copia de `tokens.css` en `egm-despliegue` está desactualizada en un comentario (§7).

**Observaciones**:
- **q-1.** `invariantes.md:89` («sueño a los 15 min», «memoria del plan gratuito») sigue sin marca de dato no
  verificado. COR-029 §4 (`:48`) lo dejó a la sesión principal.
- **q-2.** La regla de `trazabilidad.md:5` sobre anotar cada SC en la fila de su requisito solo se aplicó a SC-002-01
  a 05. Ningún `SC-000-…` ni `SC-001-…` aparece anotado con su ID en «Prueba»; por ejemplo, SC-000-10 en la fila de
  NFR-000-10 (`:18`). Esto es anterior y ajeno a este cierre (COR-024 trató solo los SC-002). No afecta a los estados.
- **q-3.** El §6 de COR-029 se escribió antes de aplicar la corrección y contó la fila de un SC (§1.2). No hace falta
  acción.
- **q-4.** T-002-50 (`plan.md:553`) sigue en `[ ]`. Esta verificación es la que pide esa tarea.
- **q-5.** NFR-000-11 está en `implementado` solo con tareas del plan 001 (`trazabilidad.md:19`). Queda fuera de esta
  verificación.
- **q-6.** o-6 y o-7 del informe previo siguen igual.

---

## 10. `[NEEDS CLARIFICATION]` abiertos

Los mismos de §11 del informe previo, con un cambio: el #6 (512 MB) ya lleva su marca en `ADR-004…md:8` y se une al
#5 (unidad «MB»). Sigue sin marca la cifra equivalente de `invariantes.md:89` (q-1).

---

## 11. Lo que NO se verificó

- Las pruebas de navegador en esta pasada (§5).
- La construcción y el arranque de la imagen Docker y el despliegue real.
- Los archivos fuera de los siete de COR-029, salvo el `diff` necesario para comprobar que no los tocó.
- El análisis de §4 sobre `tokens.css` se basa en la sintaxis de CSS y en cómo se carga la hoja. No se abrió la hoja en
  navegadores reales ni en un validador.

---

Lectura: todo directo sobre los archivos, `git`, `diff` y las herramientas; no se consultó el grafo (verificador, regla 12 c).
