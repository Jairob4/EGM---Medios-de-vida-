# Matriz de trazabilidad

Fuente → requisito → componente → tarea → prueba. Cada fase llena su columna; ninguna borra lo de la anterior.

**Estados** (skill `trazabilidad`): `especificado` → `diseñado` → `planificado` → `implementado` → `verificado`. Quién los cambia: a `diseñado`, COR-013 (arquitectura aprobada el 22-nov-2026); a `planificado`, la sesión principal, cuando Jairo aprueba los planes que citan el requisito en «Tarea»; a `implementado`, el `implementador`, en la tarea de cierre del último plan que tenga tareas del requisito; a `verificado`, la sesión principal, cuando el informe del `verificador` de ese plan no deja hallazgos abiertos sobre el requisito. La columna «Tarea» se llenó en la Fase 3 y solo cambia por una corrección; la columna «Prueba» la llena el `implementador`. Los criterios de revisión humana (SC-000-03, SC-003-05) se anotan en «Prueba» como «revisión manual (T-…)». Los criterios SC no tienen fila propia: cada uno se anota en la columna «Prueba» del requisito que verifica según la tabla «Cobertura de la fase de specs», con su ID delante de sus pruebas (por ejemplo, «SC-002-05: P-002-60»); su tarea es la de ese requisito.

| Requisito | Fuente | Componente (ADR/arquitectura) | Tarea (plan) | Prueba | Estado |
|---|---|---|---|---|---|
| NFR-000-01 | doc. técnico §4.2 RNF1; decisión de Jairo, 2-nov-2026 | `egm.libro`, `app.carga`, `app.exportacion` (ADR-001, ADR-004) | T-001-13, T-001-65, T-002-39, T-003-63 | P-001-06 (`tests/unit/test_libro.py`); P-001-15 (`tests/integracion/test_v4_lectura.py`); P-002-58 (`tests/integracion/test_exportacion.py`); P-003-67 (`tests/integracion/test_tablero_recorrido.py`; SC-000-01) | verificado |
| NFR-000-02 | doc. general §4.2; doc. técnico §4.2 RNF4 | `egm.modelo`, `egm.conteo`, `egm.conclusiones`, `app.presentacion` (ADR-001) | T-001-11, T-001-25, T-003-08, T-003-13, T-003-15, T-003-33, T-003-43, T-003-99, T-003-100, T-003-102 | P-001-03 (`tests/unit/test_modelo.py`); P-001-12 (`tests/integracion/test_v4_lectura.py`); P-001-25 (`tests/propiedades/test_invariantes_conteo.py`); P-002-14 (SC-000-02; `tests/propiedades/test_vista_mapa.py`); P-003-14 (`tests/propiedades/test_tablero_propiedades.py`); P-003-15 (`tests/integracion/test_tablero_matriz_vigente.py`); P-003-04 (`tests/unit/test_conclusiones_tipos.py`); P-003-31 (`tests/unit/test_textos_conclusiones.py`); P-003-91 (SC-000-02; `tests/integracion/test_tablero_rutas.py`); P-003-92 (SC-000-02; `tests/propiedades/test_tablero_propiedades.py`) | verificado |
| NFR-000-03 | estado §5 | `egm.textos`, `app.plantillas` | T-001-17, T-001-34, T-001-46, T-001-67, T-001-70, T-001-85, T-001-93, T-002-49, T-003-14, T-003-25, T-003-32, T-003-47, T-003-92 | P-001-09 (`tests/unit/test_textos.py`); P-001-43 (`tests/unit/test_advertencias.py`); P-001-64 (`tests/unit/test_verificacion.py`); P-001-77, P-001-80, P-001-81 (`tests/integracion/test_carga_web.py`); P-001-89 (`tests/integracion/test_sesion.py`); P-001-93 (`tests/navegador/test_sesion_navegador.py`); revisión manual (T-001-93; aprobada por Jairo, 26-nov-2026); revisión de textos del mapa (T-002-49): `tests/unit/test_revision_textos_mapa.py`; P-003-31, P-003-32, P-003-35 (`tests/unit/test_textos_conclusiones.py`); SC-000-03: revisión manual (T-003-92; aprobada por Jairo, 1-dic-2026) | verificado |
| NFR-000-04 | prompt de la fase 1, T3 | `app.plantillas`, `app.cliente` (ADR-003) | T-001-67, T-001-68, T-001-84, T-001-85, T-002-04, T-002-15, T-002-24, T-002-25, T-002-32, T-002-37, T-002-44, T-002-45, T-002-53, T-003-16, T-003-27, T-003-35, T-003-49, T-003-57, T-003-62, T-003-90, T-003-91 | P-001-85, P-001-86 (`tests/navegador/test_carga_navegador.py`); P-001-93 (`tests/navegador/test_sesion_navegador.py`); P-002-17 (`tests/navegador/test_mapa_teclado.py`); P-002-61, P-002-64, P-002-67, P-002-68 (`tests/navegador/test_accesibilidad_mapa.py`); P-002-65, revisión manual con lector de pantalla (T-002-44; `docs/interfaz/revision-manual-mapa.md`): no se ejecuta en esta entrega, por decisión de Jairo del 30-nov-2026, y no tiene resultado registrado; P-002-74 (`tests/navegador/test_exportacion.py`; estado de fallo de la descarga); SC-002-04: P-002-17, P-002-68; P-003-90 (`tests/navegador/test_tablero_accesibilidad.py`; SC-000-04) | planificado |
| NFR-000-05 | prompt de la fase 1, T3 | `app.plantillas` (ADR-003) | T-001-67, T-002-14, T-002-31, T-002-45, T-003-90, T-003-91 | P-001-86 (`tests/navegador/test_carga_navegador.py`); P-002-62 (`tests/navegador/test_accesibilidad_mapa.py`); P-002-71 (`tests/navegador/test_mapa_burbujas.py`); P-003-90 (`tests/navegador/test_tablero_accesibilidad.py`; SC-000-05) | verificado |
| NFR-000-06 | doc. general §9; decisión de Jairo, 1-nov-2026; decisión de Jairo, 2-nov-2026 | `egm.esquema`, `egm.lectura`, `egm.conteo`, `tests.constructor`, `app.presentacion` (M17), `app.plantillas` (M18) (ADR-001) | T-001-04, T-001-23, T-001-24, T-002-02, T-002-13, T-002-52 | P-001-17, P-001-18, P-001-23 (`tests/unit/test_lectura_conteo.py`); P-001-54, P-001-55 (`tests/unit/test_verificacion.py`); fixtures FX-01 a FX-19 (`tests/unit/test_fixtures_002.py`, `tests/unit/test_estrategias_002.py`; T-002-02, T-002-03); P-002-07 (`tests/integracion/test_mapa.py`); P-002-13, P-002-16 (`tests/unit/test_vista_mapa.py`; P-002-13 incluye las clases derivadas por posición de los niveles nuevos, COR-025); P-002-63 (`tests/navegador/test_accesibilidad_mapa.py`; las variantes derivadas de tokens, plantilla y M17 coinciden, COR-025) | verificado |
| NFR-000-07 | doc. general §7; decisión de Jairo, 1-nov-2026 | `egm.porcentajes`, `app.configuracion` | T-003-06, T-003-07, T-003-36 | P-002-59 (`tests/unit/test_exportacion.py`); P-003-01, P-003-02, P-003-03 (`tests/unit/test_porcentajes.py`); P-003-36 (`tests/integracion/test_tablero_confianza.py`) | verificado |
| NFR-000-08 | doc. general §7; lámina 5 | `egm.textos`, `app.presentacion` | T-002-12, T-002-49, T-003-25, T-003-55 | P-002-11 (`tests/integracion/test_mapa.py`); P-002-15 (`tests/unit/test_vista_mapa.py`, `tests/unit/test_textos_mapa.py`); revisión de textos: `tests/unit/test_revision_textos_mapa.py`; P-003-35 (`tests/unit/test_textos_conclusiones.py`); P-003-54 (`tests/unit/test_conclusiones_filtro.py`) | verificado |
| NFR-000-09 | doc. técnico §4.2 RNF2 | `egm.procesamiento`, `egm.modelo`, `app.presentacion`, `app.exportacion` (ADR-001) | T-001-11, T-001-51, T-002-39 | P-001-04 (`tests/unit/test_modelo.py`); P-001-65 (`tests/integracion/test_v4_procesar.py`); P-001-66 (`tests/unit/test_procesamiento.py`); P-002-55 (`tests/unit/test_exportacion.py`, con la conversión a UTC de la fecha de lectura) | verificado |
| NFR-000-10 | doc. técnico §4.2 RNF5 | `app.presentacion`, `app.plantillas` | T-002-13, T-002-14, T-002-45, T-002-52 | P-002-06, P-002-13 (clases derivadas por posición, COR-025), P-002-69, P-002-70 (`tests/unit/test_vista_mapa.py`; `tests/unit/test_vista_filtros.py`; `tests/unit/test_exportacion.py`); P-002-63 (`tests/navegador/test_accesibilidad_mapa.py`); P-002-71 (`tests/navegador/test_mapa_burbujas.py`) | verificado |
| NFR-000-11 | decisión de Jairo, 31-oct-2026; decisión de Jairo, 2-nov-2026 | `app.colofon`, `app.configuracion`, `app.plantillas` (ADR-005: bloques institucionales apagados por defecto) | T-001-62, T-001-63, T-001-67, T-001-94 | P-001-71, P-001-82, P-001-83 (`tests/integracion/test_carga_web.py`); revisión manual (T-001-94; aprobada por Jairo, 26-nov-2026) | implementado |
| NFR-000-12 | decisión de Jairo, 31-oct-2026; decisión de Jairo, 2-nov-2026; decisión de Jairo, 3-nov-2026 | `app.colofon`, `app.presentacion`, `egm.procesamiento` (ADR-005) | T-001-63, T-001-66 | P-001-65 (`tests/integracion/test_v4_procesar.py`); P-001-71, P-001-72, P-001-82 (`tests/integracion/test_carga_web.py`) | verificado |
| NFR-000-13 | decisión de Jairo, 31-oct-2026 | `app.plantillas` (ADR-003) | T-001-67, T-001-94, T-002-14, T-002-31, T-002-42, T-002-44, T-002-45, T-003-16, T-003-27, T-003-49, T-003-91 | revisión manual (T-001-94; aprobada por Jairo, 26-nov-2026); P-002-66 (T-002-44; `docs/interfaz/revision-manual-mapa.md`; 24 capturas aprobadas por Jairo, 30-nov-2026); revisión de capturas del tablero (T-003-91; aprobada por Jairo, 1-dic-2026) | verificado |
| NFR-000-14 | decisión de Jairo, 31-oct-2026 | núcleo `egm.*` sin dependencias web; `egm.procesamiento`; puntos de extensión PE-1 a PE-7 (arquitectura §7) | T-001-01, T-001-02, T-001-51, T-001-52, T-002-48 | P-001-10 (`tests/unit/test_importaciones.py`); P-001-70 (`tests/unit/test_procesamiento.py`); T-002-48: M06 y M12 (`tests/unit/test_importaciones.py`) | verificado |
| NFR-000-15 | doc. general §4.2; decisión de Jairo, 31-oct-2026 | `app.servidor` (ADR-003, ADR-004) | T-001-02, T-001-69, T-002-54 | P-001-84 (`tests/integracion/test_carga_web.py`, incluidos los casos con `EGM_HOST`/`PORT` y `PORT` inválido, COR-027); P-001-85 (`tests/navegador/test_carga_navegador.py`) | verificado |
| NFR-000-16 | doc. general §3 | `app.colofon`, `app.plantillas` (ADR-005) | T-002-16 | P-002-18 (`tests/integracion/test_mapa.py`, `tests/integracion/test_ruta_mapa.py`) | verificado |
| NFR-000-17 | decisión de Jairo, 2-nov-2026; decisión de Jairo, 3-nov-2026; decisión de Jairo, 21-nov-2026 | `app.sesiones`, `app.carga`, `app.cliente`, `app.servidor`, `app.exportacion` (ADR-003, ADR-004) | T-001-64, T-001-65, T-001-68, T-001-69, T-001-82, T-001-83, T-001-84, T-002-11, T-002-19, T-002-28, T-002-30, T-002-39, T-002-54 | P-001-77, P-001-84 (`tests/integracion/test_carga_web.py`); P-001-89, P-001-90, P-001-91, P-001-92, P-001-95 (`tests/integracion/test_sesion.py`); P-001-90, P-001-92, P-001-93, P-001-94 (`tests/navegador/test_sesion_navegador.py`); P-002-19 (`tests/navegador/test_mapa_teclado.py`); P-002-38 (`tests/navegador/test_filtros.py`, navegador); rutas de filtros como actividad: `tests/integracion/test_filtros_mapa.py`; P-002-47 y la actividad de las rutas del margen (parte del servidor de P-002-48) (`tests/integracion/test_cajon.py`); P-002-48 (`tests/navegador/test_cajon.py`, navegador); P-002-58 y la actividad de las descargas (`tests/integracion/test_exportacion.py`); P-002-57 (`tests/navegador/test_exportacion.py`) | verificado |
| NFR-000-18 | decisión de Jairo, 2-nov-2026 | `app.sesiones` (ADR-003) | T-001-64, T-001-82 | P-001-88 (`tests/integracion/test_carga_web.py`); P-001-95 (`tests/integracion/test_sesion.py`) | verificado |
| NFR-000-19 | decisión de Jairo, 2-nov-2026; decisión de Jairo, 3-nov-2026; decisión de Jairo, 21-nov-2026 | `egm.archivo`, `app.carga` (ADR-003, ADR-004) | T-001-06, T-001-09, T-001-15, T-001-17, T-001-51, T-001-65 | P-001-02 (`tests/unit/test_nc_arq_1.py`); P-001-07, P-001-08 (`tests/unit/test_archivo.py`); P-001-09 (`tests/unit/test_textos.py`); P-001-68 (`tests/unit/test_procesamiento.py`); P-001-73, P-001-74, P-001-75 (`tests/integracion/test_carga_web.py`) | verificado |
| FR-001-01 | doc. técnico §5.1 | `egm.esquema`, `egm.libro` | T-001-13, T-001-23 | P-001-05 (`tests/unit/test_libro.py`); P-001-21, P-001-23 (`tests/unit/test_lectura_conteo.py`); P-001-48 (`tests/unit/test_verificacion.py`) | verificado |
| FR-001-02 | doc. técnico §5.1, §5.3 | `egm.esquema`, `egm.textos` | T-001-32, T-001-34, T-001-51 | P-001-29, P-001-32 (`tests/unit/test_advertencias.py`); P-001-67 (`tests/unit/test_procesamiento.py`) | verificado |
| FR-001-03 | decisión de Jairo, 1-nov-2026 | `egm.esquema` | T-001-23, T-001-32 | P-001-18 (`tests/unit/test_lectura_conteo.py`); P-001-30 (`tests/unit/test_advertencias.py`) | verificado |
| FR-001-04 | decisión de Jairo, 1-nov-2026 | `egm.esquema` | T-001-32 | P-001-31 (`tests/unit/test_advertencias.py`) | verificado |
| FR-001-05 | doc. técnico §12.2 | `egm.libro`, `egm.esquema` (ADR-001) | T-001-05, T-001-13, T-001-23 | P-001-05 (`tests/unit/test_libro.py`); P-001-17 (`tests/unit/test_lectura_conteo.py`); P-001-37 (`tests/unit/test_advertencias.py`) | verificado |
| FR-001-06 | doc. técnico §9.2 | `egm.lectura` (ADR-001) | T-001-24 | P-001-19 (`tests/unit/test_lectura_conteo.py`); P-001-61 (`tests/unit/test_verificacion.py`) | verificado |
| FR-001-07 | Matriz Instrucciones B20; lámina 6; decisión de Jairo, 3-nov-2026 | `egm.conteo` (ADR-001) | T-001-25 | P-001-11, P-001-14 (`tests/integracion/test_v4_lectura.py`); P-001-22 (`tests/unit/test_lectura_conteo.py`) | verificado |
| FR-001-08 | doc. general §7 | `egm.conteo` (ADR-001) | T-001-25 | P-001-11, P-001-14 (`tests/integracion/test_v4_lectura.py`); P-001-16 (`tests/unit/test_lectura_conteo.py`); P-001-27 (`tests/unit/test_advertencias.py`) | verificado |
| FR-001-09 | doc. técnico §2.4 | `egm.conteo` (ADR-001) | T-001-25 | P-001-11, P-001-14 (`tests/integracion/test_v4_lectura.py`); P-001-16 (`tests/unit/test_lectura_conteo.py`) | verificado |
| FR-001-10 | Matriz Instrucciones B14; doc. técnico §6.6; decisión de Jairo, 2-nov-2026 | `egm.lectura`, `egm.textos` | T-001-24, T-001-33, T-001-34 | P-001-20 (`tests/unit/test_lectura_conteo.py`); P-001-39 (`tests/integracion/test_v4_advertencias.py`) | verificado |
| FR-001-11 | doc. general §4.2 | `egm.modelo`, `egm.conteo` (ADR-001) | T-001-11, T-001-25 | P-001-03 (`tests/unit/test_modelo.py`); P-001-12 (`tests/integracion/test_v4_lectura.py`) | verificado |
| FR-001-12 | doc. técnico §9.2 | `egm.lectura`, `egm.esquema`, `egm.verificacion`, `egm.textos` | T-001-32, T-001-33, T-001-34, T-001-44, T-001-66, T-001-93 | P-001-26, P-001-42, P-001-43 (`tests/unit/test_advertencias.py`); P-001-87 (`tests/integracion/test_carga_web.py`); revisión manual (T-001-93; aprobada por Jairo, 26-nov-2026) | verificado |
| FR-001-13 | doc. técnico §9.2; decisión de Jairo, 2-nov-2026 | `egm.lectura`, `egm.conteo` | T-001-24, T-001-25, T-001-33 | P-001-13 (`tests/integracion/test_v4_lectura.py`); P-001-28 (`tests/integracion/test_v4_advertencias.py`); P-001-40, P-001-41 (`tests/unit/test_advertencias.py`) | verificado |
| FR-001-14 | doc. general §4.1; doc. técnico §9.1 | `egm.verificacion`, `egm.conteo`, `tests.constructor` (ADR-002) | T-001-05, T-001-44 | P-001-44 (`tests/unit/test_verificacion.py`); P-001-63 (`tests/propiedades/test_verificacion_propiedades.py`) | verificado |
| FR-001-15 | decisión de Jairo, 1-nov-2026 | `egm.verificacion` (ADR-002) | T-001-43 | P-001-48, P-001-52 (`tests/unit/test_verificacion.py`) | verificado |
| FR-001-16 | decisión de Jairo, 1-nov-2026 | `egm.verificacion` (ADR-002) | T-001-44 | P-001-46 (`tests/integracion/test_v4_verificacion.py`); P-001-47, P-001-49 (`tests/unit/test_verificacion.py`) | verificado |
| FR-001-17 | doc. técnico §9.1 | `egm.verificacion`, `egm.libro` (ADR-002) | T-001-13, T-001-44 | P-001-05 (`tests/unit/test_libro.py`); P-001-46 (`tests/integracion/test_v4_verificacion.py`); P-001-56 (`tests/unit/test_verificacion.py`) | verificado |
| FR-001-18 | doc. general §4.1; doc. técnico §3.2 | `egm.verificacion`, `egm.textos`, `app.presentacion` (ADR-002) | T-001-45, T-001-46, T-001-51, T-001-66 | P-001-45, P-001-51, P-001-60, P-001-64 (`tests/unit/test_verificacion.py`); P-001-69 (`tests/unit/test_procesamiento.py`); P-001-87 (`tests/integracion/test_carga_web.py`) | verificado |
| FR-001-19 | doc. técnico §4.2 RNF2 | `egm.procesamiento`, `app.presentacion` | T-001-51, T-001-66 | P-001-65 (`tests/integracion/test_v4_procesar.py`); P-001-72 (`tests/integracion/test_carga_web.py`) | verificado |
| FR-001-20 | decisión de Jairo, 2-nov-2026; decisión de Jairo, 3-nov-2026 | `app.carga`, `app.cliente`, `app.sesiones`, `egm.archivo` (ADR-004) | T-001-15, T-001-64, T-001-65, T-001-68 | P-001-72, P-001-76 (`tests/integracion/test_carga_web.py`); P-001-85 (`tests/navegador/test_carga_navegador.py`) | verificado |
| FR-001-21 | decisión de Jairo, 2-nov-2026 | `egm.esquema` | T-001-32, T-001-34 | P-001-33 (`tests/unit/test_advertencias.py`) | verificado |
| FR-001-22 | decisión de Jairo, 2-nov-2026 | `egm.esquema` | T-001-23, T-001-32 | P-001-36, P-001-37, P-001-40 (`tests/unit/test_advertencias.py`) | verificado |
| FR-001-23 | decisión de Jairo, 2-nov-2026 | `egm.esquema`, `egm.textos` | T-001-32, T-001-34 | P-001-34, P-001-35 (`tests/unit/test_advertencias.py`); P-001-62 (`tests/unit/test_verificacion.py`) | verificado |
| FR-001-24 | decisión de Jairo, 3-nov-2026 | `egm.lectura` | T-001-33 | P-001-38 (`tests/unit/test_advertencias.py`) | verificado |
| FR-001-25 | decisión de Jairo, 2-nov-2026 | `egm.verificacion`, `app.presentacion` (ADR-002) | T-001-44, T-001-46, T-001-66 | P-001-46 (`tests/integracion/test_v4_verificacion.py`); P-001-50, P-001-64 (`tests/unit/test_verificacion.py`); P-001-87 (`tests/integracion/test_carga_web.py`) | verificado |
| FR-001-26 | decisión de Jairo, 2-nov-2026 | `egm.verificacion` (ADR-002) | T-001-43 | P-001-52, P-001-53, P-001-58, P-001-59 (`tests/unit/test_verificacion.py`) | verificado |
| FR-001-27 | decisión de Jairo, 2-nov-2026 | `egm.verificacion` (ADR-002) | T-001-44 | P-001-54, P-001-55, P-001-56, P-001-57 (`tests/unit/test_verificacion.py`) | verificado |
| FR-001-28 | decisión de Jairo, 2-nov-2026 | `app.sesiones`, `app.cliente`, `app.servidor` | T-001-82, T-001-83, T-001-84, T-001-85 | P-001-89 (`tests/integracion/test_sesion.py`) | verificado |
| FR-001-29 | decisión de Jairo, 3-nov-2026; decisión de Jairo, 21-nov-2026 | `app.carga`, `app.sesiones`, `egm.procesamiento`, `egm.archivo`, `egm.textos` (ADR-004) | T-001-15, T-001-17, T-001-51, T-001-64, T-001-65, T-001-70, T-002-08, T-003-63 | P-001-43 (`tests/unit/test_advertencias.py`); P-001-67, P-001-68 (`tests/unit/test_procesamiento.py`); P-001-75, P-001-77, P-001-78, P-001-79, P-001-80, P-001-81 (`tests/integracion/test_carga_web.py`); P-002-03 (`tests/unit/test_sesiones_filtro.py`, `reemplazar` borra el filtro); P-003-66 (`tests/integracion/test_tablero_recorrido.py`) | verificado |
| FR-002-01 | lámina 5; doc. general §2.2; decisión de Jairo, 3-nov-2026 | `egm.conteo`, `egm.esquema`, `app.presentacion` | T-002-13, T-002-16 | P-002-04, P-002-09 a P-002-11 (`tests/integracion/test_mapa.py`); T-002-16: `tests/integracion/test_ruta_mapa.py`; P-002-07 (`tests/integracion/test_mapa.py`, `tests/unit/test_vista_mapa.py`); P-002-08 (`tests/unit/test_vista_mapa.py`); P-002-12 (caso borde «estudio con dos intervenciones»; `tests/unit/test_vista_mapa.py`) | verificado |
| FR-002-02 | doc. general §3; doc. técnico §4.1 | `app.presentacion`, `app.plantillas` | T-002-13, T-002-14 | P-002-05, P-002-69, P-002-70 (`tests/unit/test_vista_mapa.py`; P-002-69 también `tests/propiedades/test_vista_mapa.py`); P-002-71 (`tests/navegador/test_mapa_burbujas.py`); SC-002-01: P-002-02 (`tests/propiedades/test_mapa_filtro.py`), P-002-14 (`tests/propiedades/test_vista_mapa.py`), P-002-37 (`tests/propiedades/test_filtros.py`) | verificado |
| FR-002-03 | lámina 5; doc. general §2.2 | `egm.conteo`, `app.presentacion`, `app.plantillas` | T-002-07, T-002-13, T-002-14, T-002-52 | P-002-01 (`tests/unit/test_conteo_mapa.py`); P-002-06 (`tests/unit/test_vista_mapa.py`); P-002-71 (`tests/navegador/test_mapa_burbujas.py`); P-002-13 (`tests/unit/test_vista_mapa.py`, `tests/unit/test_exportacion.py`; clases derivadas por posición de los niveles nuevos, COR-025); P-002-63 (`tests/navegador/test_accesibilidad_mapa.py`; variantes derivadas distinguibles en escala de grises) | verificado |
| FR-002-04 | doc. general §7; lámina 5 | `egm.textos`, `app.presentacion` | T-002-12, T-002-13, T-002-29 | P-002-04, P-002-11 (`tests/integracion/test_mapa.py`); P-002-15 (`tests/unit/test_vista_mapa.py`, `tests/unit/test_textos_mapa.py`); revisión de textos: `tests/unit/test_revision_textos_mapa.py` | verificado |
| FR-002-05 | doc. general §4.2; doc. técnico §4.1 | `egm.conteo`, `app.presentacion`, `app.plantillas` | T-002-29, T-002-30, T-002-31 | P-002-39, P-002-42, P-002-44, P-002-45 (`tests/integracion/test_cajon.py`); P-002-40 (`tests/unit/test_vista_cajon.py`); P-002-46 (`tests/navegador/test_cajon.py`, navegador); SC-002-02: P-002-46 | verificado |
| FR-002-06 | doc. técnico §4.1 | `app.presentacion` | T-002-29 | P-002-41 (`tests/unit/test_vista_cajon.py`) | verificado |
| FR-002-07 | doc. técnico §4.1 RF4 | `egm.lectura`, `app.presentacion` | T-002-29, T-002-31 | P-002-43 (`tests/unit/test_vista_cajon.py`); P-002-44 (`tests/integracion/test_cajon.py`) | verificado |
| FR-002-08 | doc. general §3; decisión de Jairo, 2-nov-2026; decisión de Jairo, 1-dic-2026 (COR-034) | `egm.definiciones`, `app.configuracion`, `app.presentacion` (ADR-004) | T-002-34, T-002-35, T-002-36, T-002-37, T-003-97, T-003-98 | P-002-49, P-002-50 (`tests/unit/test_definiciones.py`); P-002-51, P-002-52 (`tests/integracion/test_definiciones.py`); P-003-67 (`tests/integracion/test_tablero_recorrido.py`; la ruta de la definición de una columna); revisión de las 4 capturas de la definición (T-003-98; aprobadas por Jairo, 1-dic-2026) | verificado |
| FR-002-09 | doc. general §4.3; decisión de Jairo, 2-nov-2026 | `egm.filtros`, `app.presentacion` | T-002-20, T-002-22 | P-002-28 (`tests/unit/test_filtros.py`); P-002-37 (`tests/propiedades/test_filtros.py`); P-002-20 (`tests/integracion/test_filtros_mapa.py`); modelo de vista: `tests/unit/test_vista_filtros.py` | verificado |
| FR-002-10 | decisión de Jairo, 1-nov-2026 | `egm.filtros` | T-002-06, T-002-20 | P-002-24 (`tests/unit/test_filtros.py`); P-002-37 (`tests/propiedades/test_filtros.py`) | verificado |
| FR-002-11 | doc. técnico §4.1 RF2; decisión de Jairo, 2-nov-2026 | `egm.filtros` | T-002-06, T-002-20 | P-002-02 (`tests/propiedades/test_mapa_filtro.py`); P-002-01 (`tests/unit/test_conteo_mapa.py`); P-002-23 (`tests/unit/test_filtros.py`); P-002-27 (`tests/integracion/test_filtros_mapa.py`); P-002-37 (`tests/propiedades/test_filtros.py`); P-002-33 (caso borde de campo vacío; `tests/unit/test_filtros.py`) | verificado |
| FR-002-12 | decisión de Jairo, 1-nov-2026; decisión de Jairo, 3-nov-2026 (provisional); decisión de Jairo, 21-nov-2026 | `egm.filtros`, `app.presentacion` | T-002-06, T-002-51, T-002-20, T-002-22, T-002-24, T-003-56 | P-002-30, P-002-31 (`tests/unit/test_filtros.py`); P-002-34, P-002-73 (`tests/integracion/test_filtros_mapa.py`); P-002-37 (`tests/propiedades/test_filtros.py`); T-002-51: `tests/unit/test_lectura.py` (nivel fuera de la lista = `SIN_NIVEL`); modelo de vista: `tests/unit/test_vista_filtros.py`; P-002-25 (`tests/navegador/test_filtros.py`, navegador); P-003-58 (`tests/integracion/test_tablero_filtros.py`) | verificado |
| FR-002-13 | decisión de Jairo, 1-nov-2026 | `egm.filtros`, `egm.conteo`, `app.presentacion` | T-002-07, T-002-20, T-002-21, T-002-22, T-002-24 | P-002-01 (`tests/unit/test_conteo_mapa.py`); P-002-02 (`tests/propiedades/test_mapa_filtro.py`); P-002-20, P-002-22 (`tests/integracion/test_filtros_mapa.py`); P-002-37 (`tests/propiedades/test_filtros.py`); textos: `tests/unit/test_textos_filtros.py`; modelo de vista: `tests/unit/test_vista_filtros.py`; SC-002-03: P-002-37 | verificado |
| FR-002-14 | decisión de Jairo, 1-nov-2026 | `egm.textos`, `app.presentacion` | T-002-12, T-002-21, T-002-22, T-002-29, T-002-49 | P-002-21, P-002-22 (`tests/integracion/test_filtros_mapa.py`); P-002-42 (`tests/integracion/test_cajon.py`); textos: `tests/unit/test_textos_filtros.py`; modelo de vista: `tests/unit/test_vista_filtros.py`; revisión de textos: `tests/unit/test_revision_textos_mapa.py` | verificado |
| FR-002-15 | decisión de Jairo, 1-nov-2026 | `app.sesiones` (ADR-003) | T-002-08, T-002-16, T-002-23, T-002-30 | P-002-03 (`tests/unit/test_sesiones_filtro.py`); T-002-16: `tests/integracion/test_ruta_mapa.py`; P-002-36 (`tests/integracion/test_filtros_mapa.py`); rutas de filtros: `tests/integracion/test_filtros_mapa.py`; P-002-45 (`tests/integracion/test_cajon.py`); P-003-56 (`tests/integracion/test_tablero_filtros.py`); P-003-60, P-003-61 (`tests/integracion/test_tablero_recorrido.py`) | verificado |
| FR-002-16 | doc. general §3; doc. técnico §4.1 | `app.exportacion`, `app.cliente` (M19) (ADR-003) | T-002-39, T-002-40, T-002-41, T-002-42, T-002-53 | P-002-53, P-002-54, P-002-55, P-002-59 (`tests/unit/test_exportacion.py`; P-002-54 incluye el nombre que empieza por «=» guardado como texto); P-002-56, P-002-58 y la sección «Descargar» (`tests/integracion/test_exportacion.py`); P-002-60 (`tests/propiedades/test_exportacion.py`); P-002-57, P-002-74 (`tests/navegador/test_exportacion.py`; P-002-74: estado de fallo de la descarga); la clase y la trama de cada nivel nuevo en el SVG (P-002-53, `tests/unit/test_exportacion.py`); SC-002-05: P-002-60 | verificado |
| FR-002-17 | doc. general §4.1 | `egm.textos`, `app.presentacion` | T-002-13 | P-002-09, P-002-10, P-002-72 (`tests/integracion/test_mapa.py`, `tests/unit/test_vista_mapa.py`) | verificado |
| FR-002-18 | decisión de Jairo, 21-nov-2026 | `egm.filtros`, `app.servidor`, `app.sesiones` | T-002-23, T-003-63 | P-002-26 (`tests/integracion/test_filtros_mapa.py`); P-002-25 (`tests/navegador/test_filtros.py`, navegador); P-003-65 (`tests/integracion/test_tablero_recorrido.py`) | verificado |
| FR-002-19 | decisión de Jairo, 2-nov-2026; decisión de Jairo, 21-nov-2026 | `egm.filtros`, `app.servidor`, `app.sesiones` (ADR-003) | T-002-06, T-002-08, T-002-20, T-002-21, T-002-23, T-002-24, T-003-63 | P-002-02 (`tests/propiedades/test_mapa_filtro.py`); P-002-03 (`tests/unit/test_sesiones_filtro.py`); P-002-32, P-002-35 (`tests/unit/test_filtros.py`); P-002-26 (`tests/integracion/test_filtros_mapa.py`); P-002-29 (`tests/navegador/test_filtros.py`, navegador); textos: `tests/unit/test_textos_filtros.py`; P-003-63, P-003-64, P-003-65 (`tests/integracion/test_tablero_recorrido.py`) | verificado |
| FR-003-01 | doc. general §9 | `egm.conclusiones`, `egm.textos`, `app.presentacion`, `app.plantillas`, `app.servidor` | T-003-13, T-003-14, T-003-15, T-003-16 | P-003-10, P-003-11 (`tests/unit/test_conclusiones_cifras.py`); P-003-14 (`tests/propiedades/test_tablero_propiedades.py`); P-003-15 (`tests/integracion/test_tablero_matriz_vigente.py`); P-003-16 (`tests/integracion/test_tablero_rutas.py`); SC-003-02: P-003-15 | verificado |
| FR-003-02 | decisión de Jairo, 1-nov-2026 | `egm.conclusiones` | T-003-13 | P-003-12 (`tests/unit/test_conclusiones_cifras.py`; fixture FX-003-01, `tests/unit/test_fixtures_003.py`) | verificado |
| FR-003-03 | doc. general §9 | `app.presentacion`, `app.plantillas` | T-003-16, T-003-48, T-003-49, T-003-61, T-003-62 | P-003-49 (`tests/integracion/test_tablero_rutas.py`); P-003-62 (`tests/integracion/test_tablero_recorrido.py`) | verificado |
| FR-003-04 | doc. general §5, §7 | `egm.conclusiones`, `app.presentacion`, `app.servidor` (ADR-001) | T-003-08, T-003-15, T-003-22, T-003-26, T-003-27, T-003-48, T-003-49, T-003-93 | P-003-16 (`tests/integracion/test_tablero_rutas.py`; parte de las cifras); P-003-47 (`tests/propiedades/test_tablero_propiedades.py`); P-003-49 (`tests/integracion/test_tablero_rutas.py`; conclusiones 4 a 6); P-003-28 (`tests/integracion/test_tablero_rutas.py`; conclusiones 1 a 3); SC-003-01: P-003-28, P-003-47; SC-003-05: revisión manual (T-003-93; comprobada por Jairo con la matriz vigente, 1-dic-2026) | verificado |
| FR-003-05 | doc. general §5.1 | `egm.conclusiones`, `egm.textos` | T-003-22, T-003-25 | P-003-20, P-003-26 (`tests/unit/test_conclusiones_1_3.py`); P-003-27 (`tests/unit/test_textos_conclusiones.py`); P-003-28 (`tests/integracion/test_tablero_rutas.py`) | verificado |
| FR-003-06 | doc. general §5.2 | `egm.conclusiones`, `egm.conteo` | T-002-07, T-003-23, T-003-99, T-003-102 | P-003-21 (`tests/unit/test_conclusiones_1_3.py`); P-003-28 (`tests/integracion/test_tablero_rutas.py`) | verificado |
| FR-003-07 | doc. general §5.3; doc. técnico §6.6; decisión de Jairo, 22-nov-2026 | `egm.conclusiones`, `egm.lectura` | T-003-24 | P-003-24, P-003-25 (`tests/unit/test_conclusiones_1_3.py`); P-003-28 (`tests/integracion/test_tablero_rutas.py`) | verificado |
| FR-003-08 | doc. general §5.4 | `egm.conclusiones`, `egm.conteo` | T-003-43, T-003-44, T-003-99, T-003-102 | P-003-40, P-003-41 (`tests/unit/test_conclusiones_4_6.py`); P-003-42 (`tests/propiedades/test_tablero_propiedades.py`) | verificado |
| FR-003-09 | doc. general §5.5; doc. técnico §6.9 | `egm.conclusiones` | T-003-45, T-003-99, T-003-102 | P-003-43, P-003-44 (`tests/unit/test_conclusiones_4_6.py`) | verificado |
| FR-003-10 | doc. general §5.6; doc. técnico §6.11 | `egm.conclusiones` | T-003-46 | P-003-46 (`tests/unit/test_conclusiones_4_6.py`); P-003-45 (`tests/integracion/test_tablero_rutas.py`) | verificado |
| FR-003-11 | doc. general §7 | `egm.conclusiones`, `egm.textos` | T-003-22, T-003-23, T-003-24, T-003-25, T-003-44, T-003-47 | P-003-22, P-003-26 (`tests/unit/test_conclusiones_1_3.py`); P-003-28, P-003-49 (`tests/integracion/test_tablero_rutas.py`) | verificado |
| FR-003-12 | doc. general §5 | `egm.textos` | T-003-25, T-003-47, T-003-92 | SC-003-06: P-003-27, P-003-48 (`tests/unit/test_textos_conclusiones.py`); SC-003-04: P-003-35 (`tests/unit/test_textos_conclusiones.py`), revisión manual (T-003-92; aprobada por Jairo, 1-dic-2026) | verificado |
| FR-003-13 | decisión de Jairo, 1-nov-2026 | `egm.filtros`, `app.sesiones`, `app.presentacion`, `app.servidor` | T-003-54, T-003-56, T-003-57, T-003-61, T-003-63 | P-003-52 (`tests/unit/test_conclusiones_filtro.py`); P-003-56, P-003-57 (`tests/integracion/test_tablero_filtros.py`); P-003-60, P-003-61, P-003-63 (`tests/integracion/test_tablero_recorrido.py`) | verificado |
| FR-003-14 | decisión de Jairo, 1-nov-2026; doc. general §9; decisión de Jairo, 21-nov-2026 | `egm.filtros`, `egm.conteo`, `egm.conclusiones`, `app.presentacion` | T-002-07, T-003-53, T-003-54, T-003-56 | P-003-50, P-003-51 (`tests/unit/test_filtros_documentos.py`); P-003-52 (`tests/unit/test_conclusiones_filtro.py`); P-003-55 (`tests/propiedades/test_tablero_propiedades.py`); P-003-57, P-003-58 (`tests/integracion/test_tablero_filtros.py`); SC-003-03: P-003-55 | verificado |
| FR-003-15 | decisión de Jairo, 1-nov-2026 | `egm.textos`, `app.presentacion` | T-003-55, T-003-57 | P-003-54 (`tests/unit/test_conclusiones_filtro.py`); P-003-35 (`tests/unit/test_textos_conclusiones.py`) | verificado |
| FR-003-16 | decisión de Jairo, 1-nov-2026 | `egm.conclusiones`, `egm.textos` | T-003-54, T-003-55 | P-003-53 (`tests/unit/test_conclusiones_filtro.py`) | verificado |
| FR-003-17 | doc. general §7; decisión de Jairo, 1-nov-2026 | `egm.porcentajes`, `egm.conclusiones`, `app.configuracion` | T-003-06, T-003-36 | P-003-01, P-003-02 (`tests/unit/test_porcentajes.py`); P-003-30, P-003-36 (`tests/integracion/test_tablero_confianza.py`) | verificado |
| FR-003-18 | doc. general §7 | `egm.conclusiones`, `egm.textos` (ADR-001) | T-003-14, T-003-25, T-003-32, T-003-33, T-003-47 | P-003-31 (`tests/unit/test_textos_conclusiones.py`; `tests/integracion/test_tablero_confianza.py`); P-003-28 (`tests/integracion/test_tablero_rutas.py`; frase aclaratoria de las conclusiones 1 y 2) | verificado |
| FR-003-19 | doc. general §2.3 | `egm.textos`, `app.presentacion` | T-003-32, T-003-34, T-003-35 | P-003-32 (`tests/unit/test_textos_conclusiones.py`; `tests/integracion/test_tablero_confianza.py`) | verificado |
| FR-003-20 | doc. general §7 | `egm.verificacion`, `egm.textos`, `app.presentacion` (ADR-002) | T-003-34, T-003-35 | P-003-33, P-003-34 (`tests/integracion/test_tablero_confianza.py`) | verificado |
| FR-003-21 | Matriz Instrucciones B20; decisión de Jairo, 2-nov-2026; decisión de Jairo, 21-nov-2026 | `egm.conclusiones`, `egm.conteo`, `egm.textos` | T-003-13, T-003-14 | P-003-13 (`tests/unit/test_conclusiones_cifras.py`); P-003-16 (`tests/integracion/test_tablero_rutas.py`) | verificado |
| FR-003-22 | decisión de Jairo, 2-nov-2026 | `egm.conclusiones`, `egm.esquema` | T-003-23 | P-003-23 (`tests/unit/test_conclusiones_1_3.py`); P-003-28 (`tests/integracion/test_tablero_rutas.py`) | verificado |

## Cobertura de la fase de specs

Escenario o criterio que verifica cada requisito.

| Requisito | Verificado por |
|---|---|
| NFR-000-01 | SC-000-01, US-001-4.6 |
| NFR-000-02 | SC-000-02 |
| NFR-000-03 | SC-000-03 |
| NFR-000-04 | SC-000-04, SC-002-04 |
| NFR-000-05 | SC-000-05 |
| NFR-000-06 | SC-000-06, US-001-3.11, US-001-3.12 |
| NFR-000-07 | SC-000-07 |
| NFR-000-08 | SC-000-08 |
| NFR-000-09 | SC-000-09 |
| NFR-000-10 | SC-000-10 |
| NFR-000-11 | SC-000-11 |
| NFR-000-12 | SC-000-12 |
| NFR-000-13 | SC-000-13 |
| NFR-000-14 | SC-000-14 |
| NFR-000-15 | SC-000-15 |
| NFR-000-16 | SC-000-16 |
| NFR-000-17 | SC-000-17, US-001-5.1, US-001-5.2, US-001-5.3, US-001-5.4, US-001-5.5, US-001-5.6, US-001-4.7 |
| NFR-000-18 | SC-000-18 |
| NFR-000-19 | SC-000-19, US-001-4.3, US-001-4.4, US-001-4.13 |
| FR-001-01 | US-001-1.8, US-001-3.5, SC-001-05 |
| FR-001-02 | US-001-2.4, US-001-2.7, SC-001-02 |
| FR-001-03 | US-001-1.4, US-001-2.5 |
| FR-001-04 | US-001-2.6 |
| FR-001-05 | US-001-1.3, US-001-2.12 |
| FR-001-06 | US-001-1.5 |
| FR-001-07 | US-001-1.1, US-001-1.10, SC-001-01 |
| FR-001-08 | US-001-1.2, US-001-2.2, SC-001-01, SC-001-03 |
| FR-001-09 | US-001-1.2, SC-001-01, SC-001-03 |
| FR-001-10 | US-001-1.6, US-001-2.14 |
| FR-001-11 | US-001-1.7 |
| FR-001-12 | US-001-2.1, SC-001-02, SC-001-04 |
| FR-001-13 | US-001-1.9, US-001-2.3, US-001-2.15, US-001-2.16 |
| FR-001-14 | US-001-3.1, US-001-3.2 |
| FR-001-15 | US-001-3.5, US-001-3.9 |
| FR-001-16 | US-001-3.3, US-001-3.4, US-001-3.6 |
| FR-001-17 | US-001-3.3, US-001-3.13 |
| FR-001-18 | US-001-3.2, US-001-3.8, US-001-3.17 |
| FR-001-19 | US-001-1.7 |
| FR-001-20 | US-001-4.1, US-001-4.2, US-001-4.5 |
| FR-001-21 | US-001-2.8 |
| FR-001-22 | US-001-2.11, US-001-2.12, US-001-2.15, SC-001-02 |
| FR-001-23 | US-001-2.9, US-001-2.10 |
| FR-001-24 | US-001-2.13 |
| FR-001-25 | US-001-3.3, US-001-3.7 |
| FR-001-26 | US-001-3.9, US-001-3.10, US-001-3.15, US-001-3.16 |
| FR-001-27 | US-001-3.11, US-001-3.12, US-001-3.13, US-001-3.14 |
| FR-001-28 | US-001-5.1 |
| FR-001-29 | US-001-4.7, US-001-4.8, US-001-4.9, US-001-4.10, US-001-4.11, US-001-4.12, US-001-4.13 |
| FR-002-01 | US-002-1.1, US-002-1.4, US-002-1.7 |
| FR-002-02 | US-002-1.2, SC-002-01 |
| FR-002-03 | US-002-1.3 |
| FR-002-04 | US-002-2.3 |
| FR-002-05 | US-002-2.1, SC-002-02 |
| FR-002-06 | US-002-2.2 |
| FR-002-07 | US-002-2.4 |
| FR-002-08 | US-002-3.1, US-002-3.2, US-002-3.3, US-002-3.4 |
| FR-002-09 | US-002-4.1, US-002-4.9 |
| FR-002-10 | US-002-4.4 |
| FR-002-11 | US-002-4.3, US-002-4.8 |
| FR-002-12 | US-002-4.5, US-002-4.11, US-002-4.12, US-002-4.14 |
| FR-002-13 | US-002-4.1, SC-002-03 |
| FR-002-14 | US-002-4.2 |
| FR-002-15 | US-002-4.7, US-003-3.4, US-003-5.1, US-003-5.2 |
| FR-002-16 | US-002-5.1, US-002-5.2, SC-002-05 |
| FR-002-17 | US-002-1.5, US-002-1.6 |
| FR-002-18 | US-002-4.6 |
| FR-002-19 | US-002-4.6, US-002-4.10, US-002-4.13, US-003-5.4, US-003-5.5 |
| FR-003-01 | US-003-1.1, SC-003-02 |
| FR-003-02 | US-003-1.3 |
| FR-003-03 | US-003-1.4, US-003-5.3 |
| FR-003-04 | US-003-1.2, US-003-2.8, SC-003-01, SC-003-05 |
| FR-003-05 | US-003-2.1 |
| FR-003-06 | US-003-2.2 |
| FR-003-07 | US-003-2.4 |
| FR-003-08 | US-003-2.5, US-003-2.9 |
| FR-003-09 | US-003-2.6 |
| FR-003-10 | US-003-2.7 |
| FR-003-11 | US-003-2.3 |
| FR-003-12 | SC-003-04, SC-003-06 |
| FR-003-13 | US-003-3.1 |
| FR-003-14 | US-002-4.14, US-003-3.1, US-003-3.5, SC-003-03 |
| FR-003-15 | US-003-3.3 |
| FR-003-16 | US-003-3.2 |
| FR-003-17 | US-003-4.1 |
| FR-003-18 | US-003-4.2 |
| FR-003-19 | US-003-4.3 |
| FR-003-20 | US-003-4.4, US-003-4.5 |
| FR-003-21 | US-003-1.5 |
| FR-003-22 | US-003-2.10 |
