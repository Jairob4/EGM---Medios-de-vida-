# Feature Specification: Mapa interactivo de evidencias y brechas

**Created**: 2026-11-01  
**Estado**: v0 — propuesta, alcance por acordar

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ver el mapa (Priority: P1)

Una persona del equipo abre el mapa y ve, de un vistazo, dónde hay estudios y dónde no: intervenciones en filas,
dimensiones en columnas, y en cada cruce una burbuja con su número.

**Why this priority**: es el producto del Objetivo 2 del proyecto y la pieza central de la herramienta.

**Independent Test**: se comprueba con la instancia de ejemplo y con matrices sintéticas, leyendo el mapa contra
los conteos del contrato.

**Acceptance Scenarios**:

1. **Scenario**: US-002-1.1 Mapa de la matriz vigente
   - **Given** la instancia de ejemplo del apéndice A del contrato
   - **When** la persona abre el mapa
   - **Then** ve 6 filas y 8 columnas, 6 celdas con 1 estudio cada una y 42 celdas con el rótulo «ningún estudio registrado»

2. **Scenario**: US-002-1.2 Tamaño de burbuja
   - **Given** una matriz sintética con una celda de 1 estudio y otra de 5
   - **When** la persona abre el mapa
   - **Then** la burbuja de 5 es mayor y cada celda muestra su número escrito

3. **Scenario**: US-002-1.3 Niveles dentro de una celda
   - **Given** una matriz sintética con una celda de 3 estudios: 2 evaluaciones de impacto y 1 estudio de caso
   - **When** la persona abre el mapa
   - **Then** la celda deja distinguir los 2 y el 1, por color y por texto

4. **Scenario**: US-002-1.4 Filas y columnas del archivo
   - **Given** una matriz sintética con 7 intervenciones y 9 dimensiones
   - **When** la persona abre el mapa
   - **Then** ve 7 filas y 9 columnas, sin ningún cambio en la herramienta

5. **Scenario**: US-002-1.5 Advertencias de la lectura
   - **Given** una matriz cuya verificación quedó «no verificable»
   - **When** la persona abre el mapa
   - **Then** ve una advertencia que lo indica, en lenguaje llano

6. **Scenario**: US-002-1.6 Verificación con diferencias
   - **Given** una matriz sintética cuya verificación quedó «difiere»
   - **When** la persona abre el mapa
   - **Then** ve, en lenguaje llano, qué tablas verificadas difieren y la explicación conocida, sin mencionar ninguna tabla no comparable

7. **Scenario**: US-002-1.7 Orden de filas y columnas
   - **Given** una matriz sintética cuya lista de intervenciones y cuyas columnas de dimensión tienen un orden distinto del alfabético
   - **When** la persona abre el mapa
   - **Then** las filas siguen el orden de la lista y las columnas, el de la matriz

---

### User Story 2 - Ver los estudios de una celda (Priority: P2)

Al seleccionar una celda, la persona ve qué estudios la componen y puede comprobar el número.

**Why this priority**: sin esto, el mapa no es trazable.

**Independent Test**: se comprueba seleccionando celdas y comparando su lista con los N.º esperados.

**Acceptance Scenarios**:

1. **Scenario**: US-002-2.1 Detalle de una celda con estudios
   - **Given** la instancia de ejemplo
   - **When** la persona selecciona Acompañamiento técnico × Humano
   - **Then** ve 1 estudio: N.º 7, con su referencia, su año y su nivel de evidencia

2. **Scenario**: US-002-2.2 Enlace a la fuente
   - **Given** un estudio cuya referencia contiene un DOI o una URL
   - **When** la persona ve su detalle
   - **Then** la referencia ofrece un enlace

3. **Scenario**: US-002-2.3 Detalle de una celda en 0
   - **Given** la instancia de ejemplo
   - **When** la persona selecciona una celda sin estudios
   - **Then** ve «ningún estudio registrado», con la nota de que nadie ha estudiado ese cruce o no se ha encontrado

4. **Scenario**: US-002-2.4 Textos completos del estudio
   - **Given** la instancia de ejemplo
   - **When** la persona abre el N.º 7
   - **Then** ve tal cual sus textos de país y población, dimensiones evaluadas, indicadores, hallazgos, vacío, limitaciones y aporte

---

### User Story 4 - Filtrar el mapa (Priority: P2)

La persona restringe el mapa por tipo de fuente, metodología, nivel de evidencia o año, para ver una parte de
los estudios.

**Why this priority**: permite responder preguntas específicas.

**Independent Test**: se comprueba con una matriz sintética de categorías conocidas.

**Acceptance Scenarios**:

1. **Scenario**: US-002-4.1 Filtro por tipo de fuente
   - **Given** una matriz sintética con 3 estudios, 2 de fuente Territorial y 1 Académica
   - **When** la persona deja seleccionada solo Territorial y pulsa «Actualizar vista»
   - **Then** el mapa recuenta con 2 estudios, el filtro queda visible y se muestra «2 de 3»

2. **Scenario**: US-002-4.2 Celda sin estudios por el filtro
   - **Given** una celda con estudios que el filtro deja en 0
   - **When** el filtro está activo
   - **Then** se rotula «ningún estudio registrado con los filtros activos», nunca «brecha»

3. **Scenario**: US-002-4.3 Filtros combinados
   - **Given** una matriz sintética con estudios de varias fuentes y metodologías
   - **When** la persona selecciona un valor en cada filtro y pulsa «Actualizar vista»
   - **Then** el mapa cuenta solo los estudios que cumplen ambos

4. **Scenario**: US-002-4.4 Rango de años
   - **Given** una matriz sintética con estudios de 2010, 2015 y 2020
   - **When** la persona elige desde 2012 hasta 2020 y pulsa «Actualizar vista»
   - **Then** cuenta los estudios de 2015 y 2020, ambos extremos incluidos

5. **Scenario**: US-002-4.5 Ocultar un nivel desde la leyenda
   - **Given** una matriz sintética con estudios de dos niveles
   - **When** la persona oculta un nivel en la leyenda y pulsa «Actualizar vista»
   - **Then** el filtro de nivel refleja el cambio, y cifras y notas se recalculan sin ese nivel; antes de pulsarlo, no cambian

6. **Scenario**: US-002-4.6 Quitar los filtros
   - **Given** filtros activos
   - **When** la persona pulsa «Restablecer»
   - **Then** el mapa y el tablero vuelven de inmediato a sus conteos sin filtrar, sin pulsar «Actualizar vista», y ningún filtro queda activo

7. **Scenario**: US-002-4.7 Filtro conservado
   - **Given** un filtro activado en el mapa
   - **When** la persona abre el detalle de una celda y vuelve al mapa
   - **Then** el mismo filtro sigue activo

8. **Scenario**: US-002-4.8 Varios valores en un filtro
   - **Given** una matriz sintética con estudios de fuente Académica, Institucional y Territorial, y de tres metodologías
   - **When** la persona deja seleccionadas Académica y Territorial y pulsa «Actualizar vista», y luego selecciona dos metodologías y vuelve a pulsarlo
   - **Then** el mapa cuenta primero los estudios con cualquiera de las dos fuentes, y luego solo los que además tienen una de las dos metodologías

9. **Scenario**: US-002-4.9 Filtro sin lista en el archivo
   - **Given** una matriz sintética sin lista de validación en tipo de fuente
   - **When** la persona abre ese filtro
   - **Then** ve los valores presentes en esa columna

10. **Scenario**: US-002-4.10 Mover un control no filtra
    - **Given** el mapa sin filtros aplicados
    - **When** la persona deja seleccionada solo una fuente y no pulsa «Actualizar vista»
    - **Then** el mapa conserva sus conteos sin filtrar

11. **Scenario**: US-002-4.11 «Sin nivel» en la leyenda
    - **Given** una matriz sintética con estudios del mapa de dos niveles y uno sin nivel de evidencia
    - **When** la persona oculta uno de los dos niveles en la leyenda y pulsa «Actualizar vista»
    - **Then** la leyenda muestra la entrada «Sin nivel», el estudio sin nivel sigue contado y solo sale cuando se oculta esa entrada

12. **Scenario**: US-002-4.12 Nivel «No aplica»
    - **Given** una matriz sintética con un estudio del mapa cuyo nivel empieza por «No aplica»
    - **When** la persona abre el mapa
    - **Then** la leyenda muestra la entrada «Sin nivel» y ese estudio se cuenta en ella

13. **Scenario**: US-002-4.13 Filtro que no deja nada fuera
    - **Given** una matriz sintética con 3 estudios del mapa, 2 con tipo de fuente diligenciado y 1 con esa celda vacía
    - **When** la persona deja seleccionados todos los valores de tipo de fuente y pulsa «Actualizar vista»
    - **Then** el filtro no queda activo, el mapa cuenta los 3 estudios y no se muestra «n de N»

14. **Scenario**: US-002-4.14 «Sin nivel» solo por documentos no empíricos
    - **Given** una matriz sintética con dos estudios del mapa, ambos de nivel «Estudio de caso», y un documento no empírico
    - **When** la persona abre el mapa y el tablero, oculta «Sin nivel» en la leyenda y pulsa «Actualizar vista»
    - **Then** antes de ocultarla, la leyenda muestra la entrada «Sin nivel» en el mapa y en el tablero, con 0 estudios en el mapa; después, el mapa sigue contando los 2 estudios y la cifra de documentos del tablero muestra «2 de 3»

---

### User Story 3 - Consultar definiciones (Priority: P3)

Al seleccionar el nombre de una dimensión (columna), la persona ve qué significa. Las intervenciones (filas) no llevan definición, porque su lista puede crecer.

**Why this priority**: ayuda a leer el mapa, pero el mapa funciona sin ella.

**Independent Test**: se comprueba seleccionando cada encabezado.

**Acceptance Scenarios**:

1. **Scenario**: US-002-3.1 Definición disponible
   - **Given** una columna con definición en el archivo de definiciones
   - **When** la persona selecciona su nombre
   - **Then** ve ese texto, sin alteraciones

2. **Scenario**: US-002-3.2 Categoría sin definición
   - **Given** una dimensión nueva de la matriz sin definición en el archivo
   - **When** la persona selecciona su nombre
   - **Then** ve «definición no disponible», y el mapa sigue funcionando

3. **Scenario**: US-002-3.3 Sin archivo de definiciones
   - **Given** ningún archivo de definiciones suministrado
   - **When** la persona selecciona el nombre de cualquier columna
   - **Then** ve «definición no disponible», y el mapa sigue funcionando

4. **Scenario**: US-002-3.4 Intervención con texto en el archivo
   - **Given** un archivo de definiciones que trae un encabezado con el nombre de una intervención
   - **When** la persona ve el mapa
   - **Then** el nombre de esa fila no es un control y ese texto no aparece en ninguna vista

---

### User Story 5 - Exportar (Priority: P3)

La persona descarga el mapa para llevarlo a un documento o presentación.

**Why this priority**: es útil para reportar, pero no cambia el análisis.

**Independent Test**: se comprueba descargando ambos formatos.

**Acceptance Scenarios**:

1. **Scenario**: US-002-5.1 Exportar imagen
   - **Given** el mapa visible
   - **When** la persona pide la imagen
   - **Then** descarga una imagen con el mapa tal como lo ve, que indica los filtros, el archivo y la fecha de lectura

2. **Scenario**: US-002-5.2 Exportar conteos
   - **Given** el mapa con un filtro activo
   - **When** la persona pide la tabla de conteos
   - **Then** descarga la tabla con esos conteos, y la exportación indica los filtros, el archivo y la fecha de lectura

### Edge Cases

- ¿Qué pasa si un estudio tiene vacío el campo que se filtra? No cumple ningún valor de ese filtro y no aparece mientras el filtro esté activo; «n de N» lo refleja. En el nivel de evidencia rige la excepción de «Sin nivel» (FR-002-12).
- ¿Qué pasa si no hay ningún estudio en el mapa? Se muestran todas las filas y columnas con el rótulo de celda en 0 y una advertencia de que aún no hay estudios registrados. [Fuente: decisión de Jairo, 1-dic-2026]
- ¿Qué pasa si los filtros dejan el mapa sin estudios? Se muestra «0 de N» y el rótulo con filtros activos en todas las celdas.
- ¿Qué pasa si un nivel de evidencia nuevo se agrega a la lista? Aparece en la leyenda y en el filtro con su propia muestra (relleno y borde), distinta de la de los demás niveles; si se agregan más niveles nuevos que muestras derivadas tiene el diseño, las muestras se repiten en el mismo orden y el nivel se distingue por su nombre en la leyenda, por el número escrito y por la etiqueta de cada celda.
- ¿Qué pasa si un estudio del mapa no tiene nivel de evidencia, o tiene un nivel que empieza por «No aplica» o que no está en la lista? Un estudio con un nivel que empieza por «No aplica», o que no está en la lista, se trata como «Sin nivel»: se cuenta y se muestra así, sin asignarle ningún nivel. La leyenda agrega la entrada «Sin nivel», y el estudio solo sale al ocultarla (FR-002-12). Es provisional.
- ¿Qué pasa si solo hay documentos no empíricos sin nivel y ningún estudio del mapa sin nivel? La entrada «Sin nivel» aparece igual en la leyenda del mapa y en la del tablero, porque el control es uno solo, y en el mapa cuenta 0 estudios (FR-002-12). [Fuente: decisión de Jairo, 21-nov-2026]
- ¿Qué pasa con un estudio con año no reconocido? No cumple un filtro de año activo; sin ese filtro, se cuenta normalmente.
- ¿Y con muchas filas y pantallas de 360 px? El mapa conserva sus nombres legibles y se puede recorrer dentro de su propio contenedor.
- ¿Qué pasa con un estudio con dos intervenciones? Aparece en ambas filas, y el número de estudios no suma celdas.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-002-01**: El mapa MUST mostrar las intervenciones en filas y las dimensiones en columnas, en el orden del archivo que define el contrato. [Fuente: lámina 5; doc. general §2.2; decisión de Jairo, 3-nov-2026]
- **FR-002-02**: Cada cruce MUST mostrar una burbuja cuyo tamaño crece con el número de estudios, con el número escrito. [Fuente: doc. general §3; doc. técnico §4.1]
- **FR-002-03**: El color MUST representar el nivel de evidencia, y una celda con varios niveles MUST permitir distinguir el conteo de cada uno. [Fuente: lámina 5; doc. general §2.2]
- **FR-002-04**: Una celda en 0 MUST rotularse «ningún estudio registrado», con la nota de que nadie ha estudiado ese cruce o no se ha encontrado. [Fuente: doc. general §7; lámina 5]
- **FR-002-05**: Al seleccionar una celda, la herramienta MUST mostrar sus estudios con N.º, referencia, año y nivel de evidencia. [Fuente: doc. general §4.2; doc. técnico §4.1]
- **FR-002-06**: La herramienta MUST ofrecer un enlace cuando la referencia contenga un DOI o una URL. [Fuente: doc. técnico §4.1]
- **FR-002-07**: El detalle de un estudio MUST mostrar tal cual sus textos de país y población, dimensiones evaluadas, indicadores, hallazgos, vacío, limitaciones y aporte. [Fuente: doc. técnico §4.1 RF4]
- **FR-002-08**: Al seleccionar el nombre de una columna (dimensión), la herramienta MUST mostrar su definición, tal cual, desde un archivo de texto aparte, y si no existe, MUST indicar «definición no disponible». Los nombres de las filas (intervenciones) MUST NOT ofrecer definición, aunque el archivo traiga un texto con ese nombre. [Fuente: doc. general §3; decisión de Jairo, 2-nov-2026; decisión de Jairo, 1-dic-2026]
- **FR-002-09**: El mapa MUST poder filtrarse por tipo de fuente, metodología, nivel de evidencia y año, tomando los valores de las listas del archivo o, sin lista, los valores presentes. [Fuente: doc. general §4.3; decisión de Jairo, 2-nov-2026]
- **FR-002-10**: El filtro de año MUST ser por rango, desde y hasta, con ambos extremos incluidos. [Fuente: decisión de Jairo, 1-nov-2026]
- **FR-002-11**: Varios filtros MUST combinarse por conjunción, y los filtros de tipo de fuente, metodología y nivel de evidencia MUST admitir más de un valor. [Fuente: doc. técnico §4.1 RF2; decisión de Jairo, 2-nov-2026]
- **FR-002-12**: El filtro por nivel de evidencia y el mostrar u ocultar de la leyenda MUST ser un solo control. Ocultar o mostrar una entrada de la leyenda cambia la selección de ese control y, como en los demás filtros, MUST recalcular cifras y notas solo cuando se aplica con «Actualizar vista» (FR-002-19). [Fuente: decisión de Jairo, 1-nov-2026; decisión de Jairo, 21-nov-2026, para la espera a «Actualizar vista»] Cuando existan estudios del mapa sin nivel de evidencia, o documentos no empíricos (FR-003-14), la leyenda MUST agregar «Sin nivel» como una entrada más, y esos estudios solo salen al ocultar esa entrada. La entrada es la misma en la leyenda del mapa y en la del tablero, porque el control es uno solo; si solo existe por los documentos no empíricos, en el mapa cuenta 0 estudios. Un estudio con un nivel que empieza por «No aplica», o que no está en la lista, se trata como «Sin nivel». Es una excepción, solo para este control, a la regla de que una celda vacía no cumple un filtro activo. [Fuente: decisión de Jairo, 3-nov-2026. Decisión provisional, a discutir con el equipo. Decisión de Jairo, 21-nov-2026, para los documentos no empíricos y la entrada común al mapa y al tablero.]
- **FR-002-13**: Con un filtro activo, la herramienta MUST mantenerlo siempre visible y mostrar «n de N» estudios. [Fuente: decisión de Jairo, 1-nov-2026]
- **FR-002-14**: Con un filtro activo, una celda en 0 MUST rotularse «ningún estudio registrado con los filtros activos», nunca «brecha». [Fuente: decisión de Jairo, 1-nov-2026]
- **FR-002-15**: El estado de los filtros MUST compartirse entre el mapa y el tablero. [Fuente: decisión de Jairo, 1-nov-2026]
- **FR-002-16**: La herramienta MUST permitir descargar el mapa como imagen y los conteos como tabla, indicando los filtros activos, el archivo y la fecha de lectura. [Fuente: doc. general §3; doc. técnico §4.1]
- **FR-002-17**: La herramienta MUST mostrar las advertencias de lectura y verificación que afecten a la confianza en el mapa. [Fuente: doc. general §4.1]
- **FR-002-18**: La herramienta MUST permitir quitar los filtros activos en una sola acción y volver a los conteos sin filtrar. Lo cumple el botón «Restablecer» (FR-002-19). [Fuente: decisión de Jairo, 21-nov-2026]
- **FR-002-19**: Un filtro MUST activarse solo cuando se aplica con el botón «Actualizar vista» y deja fuera algún valor de los que ofrece su control o estrecha el rango de años que ofrece el control, conforme a `contrato-datos.md` §5; mover un control no lo activa. La herramienta MUST ofrecer un solo botón «Actualizar vista» y un solo botón «Restablecer», comunes al mapa y al tablero, y mientras haya selecciones sin aplicar, ambas vistas MUST mostrar lo último aplicado. «Restablecer» MUST aplicar de inmediato la vista sin filtros en el mapa y en el tablero, sin pulsar «Actualizar vista», y dejar los controles en ese estado. [Fuente: decisión de Jairo, 2-nov-2026; decisión de Jairo, 21-nov-2026]

### Key Entities

- **Celda del mapa**: cruce de una intervención y una dimensión, con su conteo total, su conteo por nivel y su lista de N.º.
- **Estudio empírico**: estudio del mapa, con sus datos y textos para el detalle.
- **Nivel de evidencia**: categoría de la leyenda, con su muestra y su estado visible u oculto.
- **Filtro**: selección de valores o rango de años activa, compartida con el tablero.
- **Definición**: texto de una dimensión, tomado de un archivo de texto aparte.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-002-01**: En el 100 % de las celdas, el número mostrado coincide con $S(i,j)$ o $S_\varphi(i,j)$ del contrato, y con la longitud de su lista de N.º.
- **SC-002-02**: Una persona del equipo llega desde una celda a la referencia de un estudio en un máximo de dos acciones.
- **SC-002-03**: En todas las combinaciones de filtros de una matriz sintética, «n de N» y los conteos coinciden con un recálculo independiente.
- **SC-002-04**: Todas las funciones del mapa se pueden usar solo con teclado.
- **SC-002-05**: La tabla exportada coincide celda a celda con el mapa visible, con y sin filtros.
