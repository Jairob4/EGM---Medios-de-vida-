# Informe de conformidad: cierre del plan 003 (tablero y conclusiones) y del plan de corrección COR-031 a COR-035

**Fecha**: 2026-12-01 · **Tarea**: T-003-96 · **Auditor**: `verificador` (no participó en producir lo auditado)
**Alcance**: plan 003 completo (T-003-01 a T-003-98), COR-031 a COR-035 en una sola pasada y su efecto conjunto,
decisión de Jairo del 1-dic-2026 de dejar el mapa y el tablero como están.
**Método**: lectura directa de los archivos, sin grafo (regla 12 c: el `verificador` usa el archivo como evidencia).

Documento interno, para Jairo. Solo la sección 9 está pensada para el equipo, y está **no aprobada por Jairo**.

---

## 1. Resumen y veredicto

**Veredicto: conforme con una no conformidad acotada (NC-01) y 13 observaciones.** Las cinco correcciones
(COR-031 a COR-035) quedan **verificadas**. El código, las pruebas, las plantillas y los documentos son coherentes
entre sí, salvo lo que se detalla. NC-01 no afecta al funcionamiento ni a ninguna corrección; solo impide pasar
NFR-000-02 a `verificado` hasta que Jairo decida.

| Concepto | Resultado | Evidencia |
|---|---|---|
| Matriz intacta | SHA-256 `7E1714DE…52C3A1`, igual al del contrato | `sha256sum` de `data/raw/matriz_bibliografica_estado_del_arte_v4.xlsx` = `docs/specs/contrato-datos.md:374`; `git status` sin cambios en `data/raw/` ni en `docs/fuentes/` |
| Lint y formato | sin errores | `ruff check .` «All checks passed!»; `ruff format --check .` «129 files already formatted» (ejecutados en esta auditoría) |
| Tipado | sin errores | `mypy --strict src/egm` «Success: no issues found in 14 source files» (ejecutado) |
| Suite completa | 1486 pasan / 24 omitidas; cobertura `src/egm` 99,46 % | dato que dio la sesión principal; no se volvió a derivar |
| 24 omitidas | las 24 son P-002-66, ayuda de capturas manuales (ver §1.1) | ejecutado: `pytest -rs -k p_002_66 tests/navegador/test_accesibilidad_mapa.py` → «SKIPPED [24] …:851» |
| `mypy -p app` | 22 errores de importación (conocido) | fuera de la regla: `calidad-python` exige `--strict` solo en `src/egm/` |
| Requisitos del plan | 36 (22 FR-003, 7 NFR-000 propios, 7 de otros planes que el plan comprueba) | `docs/planes/003-tablero-conclusiones/plan.md:75-109` |
| Con tarea y prueba | 36 de 36 | `docs/specs/trazabilidad.md`; todas las pruebas citadas existen (comprobado archivo por archivo y P-003-01 a P-003-90 por ID en `tests/`) |
| Sin cubrir | 0 | — |

### 1.1 Las 24 pruebas omitidas

Son las 24 combinaciones de `test_p_002_66_capturas_de_cada_vista_del_mapa`
(`tests/navegador/test_accesibilidad_mapa.py:851-861`): 6 vistas (`VISTAS`, líneas 178-185: mapa, cajón abierto, ficha,
definición, mapa vacío, mapa con filtros) × 2 anchos (360 y 1440 px) × 2 temas (claro y oscuro). Se omiten siempre que no
esté definida la variable `EGM_CAPTURAS`, porque solo sirven para producir las capturas de la revisión manual
(P-002-66, SC-000-13). No comprueban nada por sí mismas y no son un hueco: la aprobación es humana y está registrada
(24 capturas aprobadas el 30-nov-2026, `trazabilidad.md:21`; capturas `definicion` regeneradas y aprobadas en T-003-98,
`trazabilidad.md:64`). No son las `omitir_sin_v4`, que pasan porque la v4 está en `data/raw/`.

---

## 2. Reglas inviolables de `CLAUDE.md`

| Regla | Resultado | Evidencia |
|---|---|---|
| 1. `data/raw/` de solo lectura | Cumple | Hash igual; P-003-15 abre la v4 en `rb` y comprueba el hash antes y después (`tests/integracion/test_tablero_matriz_vigente.py:47-63`); P-003-67 comprueba la huella de FX-A tras pedir todas las vistas |
| 2. Sin cambios en el área del equipo | Cumple | Ninguna corrección toca matriz, listas, dimensiones ni intervenciones; COR-034 limita lo que la herramienta **muestra**, no la matriz |
| 3. Sin datos no verificados | Cumple | `data/definiciones.txt` (8 dimensiones, con fuente) entregado por el equipo y declarado confiable por Jairo (COR-034, «Decisión», línea 11); no se agregan NC sobre su contenido |
| 4. Cada número trazable | **Cumple en los datos; en la vista, ver NC-01** | Todo número es un `Conteo` con sus filas (ADR-001, punto 3); las excepciones de COR-031/COR-032 están registradas |
| 5. Brechas provisionales | Cumple | «Es una brecha provisional…» solo sin filtro (`src/egm/textos.py:645-654`); ningún «no investigado» en catálogo ni plantillas (búsqueda sin coincidencias en `src/egm/textos.py`, `app/plantillas/`) |
| 6. Conteos, no porcentajes | Cumple | HTML del tablero de FX-A sin «%» (renderizado en esta auditoría); `vista_tablero` recibe la política y la descarta (`app/presentacion.py:1655-1675`); P-003-30 y P-003-36 |
| 7. Sin cifras de la lámina 7 | Cumple | Esperados de FX-A desde el apéndice A (`contrato-datos.md:368-410`); P-003-15 con valores escritos a mano (docstring, líneas 1-6) |
| 8. Textos de usted, sin preguntas | Cumple | Sin «¿», sin formas de tú en `src/egm/textos.py` ni `app/plantillas/*.html`; revisión manual T-003-92 aprobada (`trazabilidad.md:11`) |
| 9. Inconsistencias de la matriz | Cumple | Ninguna referencia a `hallazgos-matriz`, «grupo A/B» ni «inconsistencia» en `src/` ni `app/`; las únicas menciones de «tabla 3» son comentarios internos de `src/egm/verificacion.py:7, 669`, que no llegan a la interfaz; P-003-34 comprueba que el tablero no nombra tablas no comparables |
| 10. Fuera de alcance (red, no supervisado) | Cumple | Sin código de red ni de agrupamiento en `src/` ni `app/`; `coocurrencias` queda como PE-4 sin vista de red |
| 11. Flujo de correcciones | Cumple | COR-031 a COR-035 con aprobación de Jairo, aplicación del `corrector` y esta auditoría única |

---

## 3. No conformidades

### NC-01 · Números internos de las conclusiones 2, 4 y 5 que no se abren en su propia lista de N.º (SC-000-02, NFR-000-02, regla 4)

- **Qué pasa.** En el tablero hay números que no son ni la cifra de la conclusión ni los cruces o celdas de la
  excepción, y que se muestran sin sus N.º ni un control que abra su lista:
  - conclusión 2: el número de estudios de cada cruce y su reparto por nivel («<cruce>: 3 estudios, ninguno es
    evaluación de impacto; 2 … y 1 …»), `src/egm/textos.py:665-667` y `:1931-1944` (usa `_estudios`, sin N.º);
  - conclusión 4: los estudios de cada par de intervenciones y de cada grupo de dimensiones («1 estudio analiza … junto
    con …», «… se miden juntas en 1 estudio»), `src/egm/textos.py:727-733`;
  - conclusión 5: el conteo de cada fila de las cuatro tablas de composición («Documento metodológico 9»),
    `src/egm/textos.py:2040-2055` y `app/plantillas/tablero.html:125`.
  La conclusión 3, en cambio, sí escribe los N.º junto a cada conteo (`_celda_de_estudios`, `src/egm/textos.py:1920-1924`;
  en FX-A, «1 (N.º 7)»), y la 6 también («1 estudio (N.º 7)»).
- **Por qué es no conformidad.** SC-000-02 (`docs/specs/000-vision-alcance.md:99`) pide que, en una muestra de números
  de cada vista, el 100 % se abra en su lista de N.º y que la lista reproduzca el número; las únicas excepciones son las
  dos cifras de celdas y los números de cruces o celdas de las conclusiones 1, 2 y 6. Los números de arriba no están en
  la excepción: la única lista que se abre es la de la conclusión entera (sostén = $M_\varphi$ en la 4, $R_\varphi$ en la
  5, la unión de los estudios de los cruces en la 2), que en general no reproduce el número del par, del cruce o de la
  fila. Con FX-A no se nota, porque el mapa tiene un solo estudio.
- **Qué sí se cumple.** En los datos cada uno de esos números es un `Conteo` con sus filas (ADR-001, nota COR-032:
  «el conteo de cada `ItemConclusion` sigue el punto 3 sin excepción», `ADR-001…md:92`); P-003-44 comprueba ahora que las
  filas de cada tabla de la 5 son disjuntas y su unión es el sostén (`tests/unit/test_conclusiones_4_6.py:283-313`).
  NFR-000-02 («poder descomponerse», `000-vision-alcance.md:75`) se cumple en el núcleo; falla la parte de la vista que mide SC-000-02.
- **Pruebas.** Ninguna prueba lo exige: P-003-28 y P-003-49 comprueban la lista de cada conclusión, no la de sus
  números internos (`plan.md:302, 394`).
- **No es regresión** de COR-031 a COR-035: existía desde T-003-25 y T-003-47.
- **Efecto en el cierre.** No bloquea las correcciones ni el resto de los requisitos. Bloquea solo el paso de
  NFR-000-02 a `verificado`. Corresponde a Jairo decidir, por el flujo de la regla 11, entre registrar una excepción
  (como COR-031/COR-032) o mostrar los N.º junto a esos números (como ya hace la conclusión 3).

No hay otras no conformidades.

---

## 4. Observaciones (no bloquean)

| ID | Observación | Evidencia |
|---|---|---|
| OBS-01 | Los textos del tablero que fijan `flujos.md` y el boceto no son los del catálogo tras las redacciones R1 a R3 (aprobadas por Jairo, `invariantes.md:140`). Conclusión 2, «sin casos»: el flujo dice «…al menos una evaluación de impacto.» y el código «…evaluación de impacto registrada.»; conclusión 5: el flujo y el boceto dicen «Ninguno es de fuente territorial y 20 no tienen…», y el código no tiene esa frase (el 0 de «Territorial» se ve en la tabla); aclaración de estudios distintos: el flujo y el boceto dicen «…de 1 solo estudio, el N.º 7: … y por eso los estudios no se suman por celdas.» y el código «…de 1 estudio (N.º 7). Un mismo estudio puede ocupar varias celdas.» El comentario del catálogo dice que los textos que fija `flujos.md` van tal cual. COR-035 solo ajustó el boceto para R2 | `docs/interfaz/flujos.md:265-266, 275, 295-296`; `docs/interfaz/bocetos/tablero.html:79, 136`; `src/egm/textos.py:485, 624-627, 668-671, 750-754` |
| OBS-02 | Medición de memoria y tamaño de página del tablero con una matriz grande: **sin medir**. El plan pide anotarla en este informe; queda anotada como no hecha. Es condición antes de publicar el tablero en el alojamiento; la versión local no cambia | `docs/arquitectura/arquitectura.md:796`; `docs/planes/003-tablero-conclusiones/plan.md:607` (COR-033, P4 a) |
| OBS-03 | La arquitectura §10 dice «Ninguno queda pendiente» y §9 conserva un `[NEEDS CLARIFICATION]` abierto (la memoria del tablero) | `docs/arquitectura/arquitectura.md:796` frente a `:802` |
| OBS-04 | Columna «Componente» incompleta (O-6 de COR-033, sigue abierta): FR-003-01 solo `egm.conclusiones` (el plan cita M09, M10, M17, M18, M14); FR-003-17 sin `app.configuracion` (M22); FR-003-21 sin `egm.textos` (M10) | `docs/specs/trazabilidad.md:76, 92, 96` frente a `plan.md:77, 93, 97` |
| OBS-05 | Firma de M17 distinta del código (O-5 de COR-033, sigue abierta): la arquitectura dice `vista_ficha(sesion, k)` y el código recibe además `config` | `docs/arquitectura/arquitectura.md:620`; `app/presentacion.py:1316-1319` |
| OBS-06 | La regla de `trazabilidad.md` pide anotar cada SC con su ID delante de sus pruebas; faltan «SC-003-01:» (FR-003-04, P-003-47), «SC-003-03:» (FR-003-14, P-003-55) y «SC-003-06:» (FR-003-12, P-003-27, P-003-48) | `docs/specs/trazabilidad.md:5, 79, 87, 89` |
| OBS-07 | P-003-44 dice «sin diligenciar» visible «en cada reparto», pero en la tabla de tipo de documento un tipo vacío va a «Sin dato» (estado «Sin tipo de documento válido», contrato) y no hay fila «Sin diligenciar»; la prueba lo hace bien, pero su docstring repite «en cada reparto» | `plan.md:389`; `contrato-datos.md:119`; `spec.md` 003 `:227`; `tests/unit/test_conclusiones_4_6.py:225-242` |
| OBS-08 | Las marcas de las filas especiales de la conclusión 5 son texto y comparten espacio con los valores de las listas (O-3 de COR-033): un valor de lista igual a «sin diligenciar», «año no reconocido» o «Sin tipo de documento válido» se fundiría con la fila especial. Caso hipotético; la v4 no lo tiene | `src/egm/conclusiones.py:339-341` |
| OBS-09 | El archivo de hallazgos está desactualizado: su estado es del 30-nov-2026 y A-03 dice que la parte del tablero «queda para el plan 003». Propuesta de actualización (la hace la sesión principal): A-03 «Implementada en `egm.conclusiones` (conclusión 5, «Sin diligenciar» visible; P-003-43, P-003-44) y en `egm.filtros.cumple_documento` (no empíricos como «Sin nivel» y pendientes sin nivel fuera con el filtro de nivel; P-003-50, P-003-51). Verificada en `conformidad-cierre-plan-003-2026-12-01.md`»; y el párrafo de estado con el plan 003 | `docs/informes/hallazgos-matriz-para-equipo.md:19-20, 28` |
| OBS-10 | SC-003-02 con la matriz vigente solo se comprueba para las seis cifras clave; los valores de las conclusiones del apéndice A se comprueban sobre la réplica FX-A (P-003-24, P-003-40, P-003-43) y en la revisión manual de Jairo (T-003-93) | `tests/integracion/test_tablero_matriz_vigente.py:54-63` |
| OBS-11 | `invariantes.md` conserva «definiciones de filas y columnas» en dos líneas; la línea 140 dice que las modifica. Correcto como historia; conviene marcarlas | `.claude/skills/analisis-impacto/references/invariantes.md:30, 85, 140` |
| OBS-12 | La «Definición de terminado» del plan tiene sus diez casillas sin marcar; con este informe se pueden marcar todas salvo «Informe del `verificador` sin huecos ni excesos abiertos», que depende de NC-01 | `plan.md:621-630` |
| OBS-13 | `mypy -p app` da 22 errores de importación; no lo exige ninguna regla (`--strict` es solo para `src/egm/`), pero queda sin vigilancia de tipos la capa web | dato de la sesión principal; skill `calidad-python` |

Cerradas por el código (evidencia de que ya no aplican): O-1 (`__all__` de M10 incluye `CIFRAS_DEL_TABLERO`,
`TextoCampoCelda`, `TextoCeldaConclusion` y las funciones del tablero, `src/egm/textos.py:91-131`), O-2 (comentarios
de `tests/unit/test_fixtures_003.py:7` y de M17/M10 al día) y O-4 (`_navegacion` usa `DESTINO_RESULTADO` y
`RUTA_TABLERO`, `app/presentacion.py:231-236`).

---

## 5. Huecos, excesos y contradicciones

- **Huecos**: ninguno. Los 36 requisitos tienen tarea y prueba; cada tarea `[x]` del plan tiene su prueba en `tests/` con
  el ID en el docstring. T-003-96 es esta auditoría.
- **Excesos**: ninguno de alcance. Las dos rutas `POST /tablero/filtros/…`, los tipos de coocurrencias y las constantes
  de M09 y M10 que agregó el código quedaron registrados por COR-033 en plan y arquitectura.
- **Contradicciones**: NC-01 (SC-000-02 frente a la vista); OBS-01 (flujos y boceto frente al catálogo); OBS-03
  (arquitectura §9 frente a §10); OBS-05 (firma de M17); OBS-07 (texto de P-003-44).

---

## 6. Estado de cada corrección

| COR | Resultado | Evidencia principal |
|---|---|---|
| COR-031 | **verificada** | Excepción de las dos cifras de celdas en SC-000-02, spec 003 «Cifra clave», ADR-001 nota COR-031 y plan; tipos de M09 en el código (`CifraCeldas.n = len(self.cruces)`, `src/egm/conclusiones.py:98-100`; `total_celdas`, `:119`; validación de `numero` y `caso`, `:164-166`): su `[NEEDS CLARIFICATION]` de §8 queda cerrado; frases aclaratorias en `textos.py:593-614`; rutas `GET /tablero` y `/lista/cifra/<k>` |
| COR-032 | **verificada** | Excepción de las conclusiones 1, 2 y 6 en SC-000-02, US-003-2.8, SC-003-01 y ADR-001 nota COR-032; frases «El número cuenta cruces/celdas…» (`textos.py:702-714, 793-799`); `vista_lista_conclusion` (`app/presentacion.py:1738`); P-003-28, P-003-47, P-003-49 |
| COR-033 | **verificada** | Lista A1 a F1 registrada en arquitectura M06, M07, M09, M10, M14, M17, M23 y §9; rutas `POST` en `plan.md:167-170`; T-003-02 con el catálogo 003; P3 (a) implementado (`src/egm/filtros.py:83-103, 127-146`) y probado (`tests/unit/test_filtros_documentos.py:116-139`); P2 (a): conclusión 1 «sin casos» en P-003-27 (`tests/unit/test_textos_conclusiones.py:222-249`); P4 (a): riesgo de memoria registrado y sin medir (OBS-02). O-5 y O-6 siguen abiertas (OBS-04, OBS-05) |
| COR-034 | **verificada** | FR-002-08 y US-002-3.4 en el spec 002 (`:197, :247`); spec 000 `:128`; ADR-004 nota del 1-dic-2026 y punto 4; arquitectura M12/M14/M17/V6; flujos, bocetos y plan 002; la ruta rechaza el eje `fila` con 404 (`app/servidor.py:477-493`); `vista_definicion(sesion, definiciones, posicion)` solo consulta dimensiones (`app/presentacion.py:1378-1401`); nombres de fila como texto (`app/plantillas/_cajonera.html:68`); `mapa.ayuda` (`textos.py:443-447`); `data/definiciones.txt` solo con las 8 dimensiones; P-002-51 y P-002-52 (`tests/integracion/test_definiciones.py:130-175`); capturas aprobadas (T-003-98) |
| COR-035 | **verificada** | D1: `tablero.c2.no_disponible` (`textos.py:672-675`), igual en flujos `:267` y boceto `:178`; D2: «Sin dato» solo en la presentación (`textos.py:765, 2032-2037`; marcas del núcleo sin cambio, `conclusiones.py:339-341`), `tablero.c5.lectura` sin la frase retirada (`:766-769`), `advertencia.anio_no_reconocido` acortada (`:183-185`); prueba nueva de tablas disjuntas que suman el sostén, con y sin filtro (`test_conclusiones_4_6.py:283-313`); aviso del mapa «registrados» (`textos.py:455-459`, flujos `:60`, boceto `mapa.html:154`); contrato regla 12 y caso borde del spec 003 `:227` |

**Efecto conjunto**: las cinco correcciones no se contradicen entre sí. La excepción de COR-031/COR-032 y la regla de
«Sin dato» de COR-035 conviven: las filas «Sin dato» de la conclusión 5 son `Conteo` y suman el sostén. COR-034 y el
aviso de COR-035 tocan el mapa sin cambiar ningún conteo. NC-01 es anterior a las correcciones y ninguna lo agrava.

---

## 7. Propuesta de estados en `trazabilidad.md` (no aplicada)

| Pasa a `verificado` | Queda como está |
|---|---|
| FR-003-01 a FR-003-22 (22) | **NFR-000-02**: sigue `implementado` hasta decidir NC-01 |
| NFR-000-03, NFR-000-05, NFR-000-07, NFR-000-08, NFR-000-13 | **NFR-000-04**: sigue `planificado` (P-002-65 sin ejecutar por decisión de Jairo del 30-nov-2026; `trazabilidad.md:12`) |
| NFR-000-01 (P-003-67), FR-001-29 (P-003-66) | — |
| FR-002-08 (COR-034), FR-002-12, FR-002-15, FR-002-18, FR-002-19 | — |

---

## 8. `[NEEDS CLARIFICATION]` abiertos

1. Memoria y tamaño de página del tablero con una matriz de muchas filas, sin medir
   (`docs/arquitectura/arquitectura.md:796`; `docs/planes/003-tablero-conclusiones/plan.md:607`).
2. Cifra de 512 MB del alojamiento, no verificada con el proveedor, y unidad de «MB»
   (`docs/arquitectura/adr/ADR-004-despliegue-y-entrega-de-la-matriz.md:8`).

Ningún otro en specs, arquitectura, plan 003 ni flujos (`flujos.md:370` los da por decididos). Los de
`docs/specs/_plantilla/` son de la plantilla.

---

## 9. Para el equipo

> **Borrador no aprobado por Jairo. No se comparte con el equipo.** Recoge, como condiciones de lectura de la
> herramienta, lo registrado en `hallazgos-matriz-para-equipo.md`. Solo se usa en el informe final, después de la
> aprobación de Jairo.

**Cómo lee la herramienta la matriz**

La herramienta lee la matriz tal como ustedes la diligencian y no la modifica. Estas son las condiciones con las que
lee y presenta los datos.

### Condiciones que cambian lo que la herramienta muestra (grupo A)

1. **Enfoque de género o diferencial.** La herramienta clasifica cada documento por la primera palabra de la columna de
   enfoque: «Sí», «No» o «Parcial», como indica la hoja «Instrucciones». Cuando el texto empieza de otra forma, el
   documento aparece como «Sin clasificar», con su número, y la herramienta no deduce la categoría del resto del texto.
   Con la versión actual, esto ocurre en los documentos N.º 2 y N.º 7.
2. **Estudios empíricos que aún no entran al mapa.** Un estudio empírico entra al mapa cuando tiene la intervención y al
   menos una dimensión marcada, según la regla de la hoja «Instrucciones». Mientras no los tenga, el tablero lo cuenta
   aparte, con su número, entre los estudios que aún no entran al mapa. Con la versión actual son los N.º 10, 11, 13, 15,
   16 y 24.
3. **Campos sin diligenciar.** Cuando un documento no trae tipo de fuente, metodología o año, la composición de las
   fuentes lo muestra en la fila «Sin diligenciar», a la vista. Al aplicar un filtro sobre ese campo, el documento queda
   fuera mientras el filtro esté activo. En el filtro de nivel de evidencia, los documentos que no son estudios empíricos
   se cuentan como «Sin nivel» y solo salen al ocultar esa opción.
4. **Contraste con la hoja EGM.** La herramienta compara sus conteos con los de la hoja EGM cuando el archivo trae
   guardados los resultados de esa hoja. La versión actual se guardó sin ellos, así que la herramienta indica que los
   conteos no se pudieron contrastar y sigue funcionando con normalidad.

### Condiciones que no cambian lo que la herramienta muestra (grupo B)

1. **Tabla de enfoque de la hoja EGM.** La herramienta calcula el enfoque de género o diferencial a partir de la columna
   de enfoque de cada documento. No usa ni compara la tabla de enfoque de la hoja EGM.
2. **Listas desplegables.** La herramienta toma las opciones válidas de las listas desplegables del archivo, incluidas
   las del nivel de evidencia y las de las dimensiones.
3. **Dimensiones en documentos que no son estudios empíricos.** La herramienta solo cuenta dimensiones en los estudios
   empíricos; en los demás documentos, una dimensión vacía no se tiene en cuenta.

---

Lectura de esta auditoría: todo directo de los archivos (specs 000 a 003, contrato, ADR-001 y ADR-004, arquitectura,
flujos y bocetos, plan 003, `trazabilidad.md`, COR-031 a COR-035, `invariantes.md`, código, plantillas, pruebas,
`data/definiciones.txt`, `egm.toml`); sin grafo.
