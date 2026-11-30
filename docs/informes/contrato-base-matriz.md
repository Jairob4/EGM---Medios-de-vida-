# Contrato base de la matriz bibliográfica

**Versión:** 2026-11-30  
**Dirigido a:** equipo de investigación (Amanda Vargas Prieto, Lina Martínez)  
**Autor de la herramienta:** Jairo de Jesús Blanco Pérez

## 1. Para qué sirve este documento

Este documento dice **qué condiciones debe cumplir su matriz bibliográfica para que la herramienta la lea
completa** y para que todas sus filas entren al análisis. La herramienta se adapta a su matriz: nunca la
modifica, nunca la corrige y nunca le pide cambios. Lo que aquí se describe son condiciones de lectura, no
valoraciones de su trabajo.

Puede usarlo de dos maneras:

- como referencia, para saber cuándo una matriz «cumple siempre»;
- pegándolo en una IA junto con su archivo, cada vez que cambie la matriz, para que la IA compruebe si
  cumple (sección 7).

El documento es autocontenido: no necesita nada más para comprobar una matriz.

Dos principios generales:

1. Las categorías (intervenciones, dimensiones, niveles, tipos) **no están fijas en la herramienta**: las
   toma de su archivo. Si usted agrega una, la herramienta la incorpora sin más.
2. Una celda en 0 en el mapa significa **«ningún estudio registrado»**, nunca «no investigado». Las
   cifras son **conteos** de estudios, no porcentajes.

## 2. Qué lee la herramienta

### 2.1 El archivo

- Debe ser un libro de hoja de cálculo `.xlsx` (se comprueba por su contenido, no solo por la extensión).
- Debe pesar como máximo **15 MiB** (15 728 640 bytes). Uno de ese tamaño exacto se acepta; uno mayor se
  rechaza.
- Su contenido, una vez descomprimido, debe sumar como máximo **256 MiB** (268 435 456 bytes). Un libro de
  hoja de cálculo es un paquete comprimido; la herramienta suma lo que el paquete declara sin abrirlo.
- Un archivo de otro tipo, dañado, demasiado grande o cuyo contenido descomprimido supere ese límite se
  rechaza con un mensaje, sin resultados parciales.
- La herramienta lo abre siempre en modo lectura; su archivo original no se escribe.

### 2.2 Las hojas

| Hoja | Para qué la usa la herramienta | Si falta |
|---|---|---|
| `Matriz bibliográfica` | Es la fuente de todo: una fila por documento | La herramienta se detiene y lo dice |
| `EGM` | Solo para comprobar que sus conteos coinciden con los de la herramienta; nunca aporta datos | La comprobación queda como «no verificable», con un aviso; el resto funciona |
| `Instrucciones` y `Guía por tipo de documento` | Consulta del equipo | Sin efecto |

### 2.3 Las columnas

La herramienta reconoce cada columna por el **texto exacto de su encabezado en la fila 1**, no por su letra.
Cambiar el orden de las columnas no afecta; **renombrar un encabezado equivale a que falte**, y entonces la
herramienta se detiene indicando cuál falta.

| Encabezado exacto | Qué debe contener | Obligatoria | Cómo se usa |
|---|---|---|---|
| `N°` | Número del documento | Sí (la columna); cada fila debería traerlo | Identifica la fila en todas las cifras |
| `Referencia APA` | Referencia completa; si incluye DOI o enlace, se muestra como enlace | Sí | Detalle del estudio |
| `Año` | Número entero (por ejemplo, 2024) | Sí (la columna) | Filtro y composición |
| `Tipo de documento` | Un valor de su lista | Sí | Decide si la fila puede entrar al mapa |
| `País y población` | Texto libre | Sí (la columna) | Solo se muestra |
| `Tipo de fuente` | Un valor de su lista | Sí (la columna) | Filtro y composición |
| `Tipo de intervención (EGM)` | Un valor de su lista | Sí | Filas del mapa |
| `Intervención secundaria (opcional)` | Un valor de su lista, o vacío | Sí (la columna); la celda es opcional | Filas del mapa |
| `Metodología` | Un valor de su lista | Sí (la columna) | Filtro y composición |
| `Nivel de evidencia` | Un valor de su lista | Sí | Color, filtro y conteos |
| `Dimensiones evaluadas / propuestas` | Texto libre | Sí | Marca dónde empieza el bloque de dimensiones |
| *(columnas de dimensiones)* | `1`, `0` o vacío | Ver 2.4 | Columnas del mapa |
| `Indicadores o categorías analíticas` | Texto libre | Sí | Marca dónde termina el bloque de dimensiones |
| `Enfoque de género/diferencial` | Texto que empiece por Sí, No o Parcial | Sí (la columna) | Clasificación (ver 3.7) |
| `Principales hallazgos / tesis central` | Texto libre | Sí (la columna) | Solo se muestra |
| `Vacío de conocimiento identificado` | Texto libre | Sí (la columna) | Se lista por celda |
| `Limitaciones` | Texto libre | Sí (la columna) | Se lista por celda |
| `Aporte al proyecto` | Texto libre | Sí (la columna) | Solo se muestra |

Cualquier **otra columna** fuera del bloque de dimensiones se ignora y se informa como «columnas no
usadas», sin que sea un problema. Si esa columna tiene una lista `1,0`, la herramienta emite un aviso.

### 2.4 El bloque de dimensiones

Las dimensiones son **todas las columnas que están entre** `Dimensiones evaluadas / propuestas` e
`Indicadores o categorías analíticas` (ambas excluidas), en el orden del archivo. El nombre de cada
dimensión es el texto de su encabezado. Condiciones:

- Los dos encabezados que delimitan el bloque deben existir; si falta uno, la herramienta se detiene.
- Debe haber al menos una columna entre ellos y `Indicadores o categorías analíticas` debe quedar después
  de `Dimensiones evaluadas / propuestas`. Si no, el bloque no tiene dimensiones, la herramienta avisa,
  ningún estudio entra al mapa y los estudios empíricos quedan pendientes.
- Cada columna del bloque debería tener una lista de validación `1,0`; si no la tiene, aviso. Una columna
  con lista `1,0` fuera del bloque también da aviso.
- Una columna dentro del bloque cuyo encabezado sea uno de los de la tabla 2.3 se toma con su función
  propia y no como dimensión, con aviso.
- Agregar o retirar una dimensión es posible: la herramienta toma las que haya en el bloque.

## 3. Listas de valores y cómo se leen

### 3.1 De dónde salen las listas

Las listas de valores válidos se leen de las **validaciones de datos (listas desplegables)** de su archivo,
ya estén escritas en la validación o remitan a un rango. La herramienta no tiene listas propias. Por eso es
indispensable que estas columnas conserven su lista desplegable:

| Columna | Si no tiene lista desplegable |
|---|---|
| `Tipo de intervención (EGM)`, `Intervención secundaria (opcional)`, `Nivel de evidencia` | La herramienta se detiene e indica la columna |
| `Tipo de documento`, `Tipo de fuente`, `Metodología` | Aviso; se usan los valores presentes, y no se puede detectar un valor mal escrito |

La validación debe cubrir todas las filas con datos; aun así, la herramienta comprueba el valor en **todas**
las filas, tengan o no validación.

### 3.2 Tres valores que la herramienta reconoce por su texto

| Valor | Dónde | Para qué lo usa | Si no existe |
|---|---|---|---|
| Un valor que **empiece por** `Estudio empírico` | Lista de `Tipo de documento` | Define qué documentos son estudios empíricos y pueden entrar al mapa | La herramienta se detiene, indicando el valor esperado y los encontrados |
| `Evaluación de impacto` (texto exacto) | Lista de `Nivel de evidencia` | Conteos de evaluaciones de impacto | Aviso; esos conteos quedan «no disponibles» |
| Un valor que **empiece por** `No aplica` | Listas de intervención y de nivel | Indica «no es una categoría» (ver 3.5) | Aviso; todos los valores se toman como categorías |

Si más de un valor de `Tipo de documento` empieza por `Estudio empírico`, hay aviso y todos se toman como
estudio empírico.

### 3.3 Comparación de textos

La comparación es **exacta**, una vez quitados los espacios en los extremos. Se distingue por tanto entre
mayúsculas y minúsculas, tildes y signos. La herramienta **no corrige** errores de escritura.

### 3.4 Valor fuera de lista, vacío o con espacios

| Situación | Qué hace la herramienta |
|---|---|
| Valor que no está en la lista | Aviso con el `N°`, la columna y el valor; ese valor no se cuenta |
| Valor con espacios al inicio o al final | Lo lee quitando los espacios, pero avisa, porque la hoja `EGM` podría no contarlo |
| Celda vacía | No es error. Se toma como «sin diligenciar» y nunca equivale a 0 |
| Guiones, `N/A` y marcas en texto libre | Son contenido: se muestran tal cual |

### 3.5 Valores que empiezan por «No aplica»

Cualquier valor de lista que **empiece por** `No aplica` (el texto completo puede traer un paréntesis) no
es una categoría: no crea fila en el mapa ni un nivel de evidencia.

### 3.6 Valores de las dimensiones

En la columna de una dimensión, solo son válidos el número `1`, el número `0` o la celda vacía.
`1` marca la dimensión; `0` y vacío no la marcan (en el mapa ambos dan «no marcada»; en los avisos, vacío es
«sin diligenciar» y `0` es «no evaluada»). Un `1` escrito como **texto**, o cualquier otro valor, da aviso
y **no marca** la dimensión.

### 3.7 Enfoque de género/diferencial

La celda debe **empezar por una palabra completa**: `Sí`, `No` o `Parcial` (sin distinguir mayúsculas),
seguida de la frase que el equipo quiera. La herramienta clasifica solo por esa primera palabra y nunca
deduce nada del resto del texto.

| Celda | Categoría |
|---|---|
| Vacía o solo espacios | Sin diligenciar |
| Empieza por `Sí`, `No` o `Parcial` | Esa categoría |
| `Si` sin tilde («Si bien…») u otro comienzo («Nota:…») | Sin clasificar, con aviso que remite a la regla de la hoja `Instrucciones` |

### 3.8 Año

`Año` debe ser un número entero. Un año escrito como texto da aviso: el documento se cuenta, no cumple un
filtro de año activo y en la composición por año aparece como «año no reconocido» (distinto de «sin
diligenciar»).

## 4. Cuándo una fila entra al mapa

### 4.1 Filas leídas

- Se leen **todas** las filas, sin límite de cantidad.
- Una fila **vacía** es la que tiene todas sus celdas vacías; se ignora.
- Una fila con `N°` vacío pero con contenido se procesa con aviso y se identifica por su número de fila del
  archivo. Un `N°` repetido también da aviso.

### 4.2 Regla de inclusión

Una fila entra al mapa solo si cumple **las tres condiciones**:

1. su `Tipo de documento` es el valor que empieza por `Estudio empírico`;
2. tiene al menos una intervención válida (principal o secundaria, que no sea `No aplica…`);
3. tiene al menos una dimensión en `1`.

Si es un estudio empírico y le falta la condición 2 o la 3, no entra al mapa y queda en la lista de
**«estudios empíricos pendientes de entrar al mapa»**. Una fila con la intervención principal vacía y la
secundaria diligenciada **sí** cumple la condición 2 por su secundaria, sin aviso.

### 4.3 Estado de cada documento

Todo documento leído queda en uno solo de estos estados:

| Estado | Condición |
|---|---|
| En el mapa | Cumple las tres condiciones |
| Empírico pendiente | Estudio empírico que no cumple la condición 2 o la 3 |
| No empírico | Tipo de documento válido y distinto de estudio empírico; no se espera en el mapa y no genera aviso por eso |
| Sin tipo de documento válido | `Tipo de documento` vacío o fuera de su lista (incluye la fila solo con referencia) |

Estos estados describen la relación del documento con el mapa. No miden cuánto falta por leer o codificar.
Un documento no empírico con pocos datos sigue siendo no empírico.

### 4.4 Ubicación en los cruces intervención × dimensión

- Las filas del mapa son las intervenciones; las columnas, las dimensiones. Se ordenan como en el archivo
  (las intervenciones, como en su lista de validación).
- Un estudio del mapa aparece en el cruce de **cada** intervención suya (principal y secundaria) con **cada**
  dimensión que tenga en `1`. Si tiene 2 intervenciones y 3 dimensiones, aparece en 6 cajones.
- El mismo estudio **cuenta una vez como estudio** (en el total del mapa), aunque aparezca en varios
  cajones. Por eso la suma de todos los cajones puede ser mayor que el número de estudios.
- Si la intervención principal y la secundaria son iguales, la herramienta cuenta el estudio una vez (y
  avisa). La hoja `EGM` suma dos veces en ese caso; la herramienta explica esa diferencia al comprobar.
- Un documento no empírico con una intervención distinta de `No aplica…` no entra al mapa y genera aviso.
- Un estudio del mapa sin nivel de evidencia, con un nivel que empiece por `No aplica` o con un nivel fuera
  de lista, se muestra como «Sin nivel».

## 5. Cómo se calculan las cifras que se muestran

Todas son conteos, y cada cifra se puede rastrear hasta la lista de filas (`N°`) que la producen.

- **Cajón (intervención × dimensión):** número de estudios distintos del mapa que tienen esa intervención
  (como principal o secundaria) y esa dimensión en `1`. Una celda en 0 significa «ningún estudio
  registrado».
- **Total de estudios del mapa:** número de filas que cumplen la regla de la sección 4.2. Cada estudio se
  cuenta una vez.
- **Total por intervención:** estudios empíricos distintos que tienen esa intervención, hayan marcado o no
  alguna dimensión.
- **Solo evaluaciones de impacto:** los mismos conteos, limitados a los estudios cuyo nivel de evidencia es
  `Evaluación de impacto`.
- **Por nivel de evidencia:** estudios empíricos con cada nivel de la lista (sin los valores `No aplica…`).
- **Con filtros:** la herramienta combina los filtros activos (todos deben cumplirse) y muestra «n de N»,
  donde N es el total sin filtrar y n el total con filtros. Una celda vacía no cumple un filtro activo, salvo
  la opción «Sin nivel» del filtro de nivel de evidencia. Un filtro con todos sus valores seleccionados no
  está activo.
- **Enfoque, tipo de fuente, metodología, año:** conteos de documentos por categoría; las celdas vacías se
  muestran como «sin diligenciar».
- **Comprobación con la hoja `EGM`:** si la hoja existe y trae valores calculados guardados, la herramienta
  compara sus tablas con sus propios conteos y dice «coincide», «difiere» (con las celdas y la explicación)
  o «no verificable». Un valor ausente nunca se toma como 0. Si el archivo no trae valores calculados,
  la comprobación queda «no verificable», con aviso, y no afecta al mapa.
- **Porcentajes:** esta versión no los muestra; todas las cifras son conteos.

## 6. Lista de comprobación: su matriz cumple siempre si…

Marque cada casilla. Un ítem «No» significa que la herramienta se detendrá (**D**), avisará (**A**) o
excluirá la fila de alguna cifra (**X**).

**Archivo y hojas**

- [ ] El archivo es un libro `.xlsx` válido, pesa como máximo 15 MiB y su contenido descomprimido no supera
  256 MiB. (D)
- [ ] Existe la hoja `Matriz bibliográfica`. (D)
- [ ] La fila 1 de esa hoja contiene todos los encabezados de la sección 2.3, escritos exactamente así. (D)
- [ ] La hoja `EGM`, si existe, conserva sus valores calculados guardados (si no, solo se pierde la
  comprobación). (A)

**Listas**

- [ ] `Tipo de intervención (EGM)`, `Intervención secundaria (opcional)` y `Nivel de evidencia` tienen lista
  desplegable. (D)
- [ ] `Tipo de documento`, `Tipo de fuente` y `Metodología` tienen lista desplegable. (A)
- [ ] La lista de `Tipo de documento` tiene exactamente un valor que empieza por `Estudio empírico`. (D si
  no hay; A si hay más de uno)
- [ ] La lista de `Nivel de evidencia` tiene el valor exacto `Evaluación de impacto`. (A)
- [ ] Las listas de intervención y de nivel tienen un valor que empieza por `No aplica` para los documentos
  que no son estudios. (A)
- [ ] Todo valor escrito en las columnas con lista es exactamente uno de los de su lista. (A, X)
- [ ] Ningún valor tiene espacios al inicio o al final. (A)

**Bloque de dimensiones**

- [ ] `Dimensiones evaluadas / propuestas` e `Indicadores o categorías analíticas` existen, en ese orden y con
  al menos una columna entre ambas. (D, o A si no hay columnas entre ellas)
- [ ] Cada columna entre ellas tiene lista `1,0` y contiene solo el número `1`, el número `0` o vacío. (A, X)
- [ ] Ningún encabezado de la sección 2.3 aparece dentro del bloque como si fuera una dimensión. (A)

**Filas**

- [ ] Toda fila con contenido tiene `N°`, y no se repite. (A)
- [ ] `Año` es un número entero en todas las filas que lo traen. (A)
- [ ] Todo estudio empírico que se quiera ver en el mapa tiene una intervención válida y al menos una dimensión
  en `1`; si no, queda en «empíricos pendientes». (X)
- [ ] Los documentos que no son estudios empíricos tienen `No aplica…` como intervención, o la dejan vacía. (A)
- [ ] La intervención principal y la secundaria de una misma fila no son el mismo valor. (A)
- [ ] `Enfoque de género/diferencial` empieza por `Sí`, `No` o `Parcial` (palabra completa, con tilde en
  `Sí`) o está vacío. (A)

## 7. Cómo pedirle a una IA que verifique su matriz

1. Abra una conversación con una IA que acepte archivos.
2. Adjunte el archivo `.xlsx` de su matriz.
3. Pegue **este documento completo** y, debajo, el texto siguiente:

```text
Le comparto un documento llamado «Contrato base de la matriz bibliográfica» y un archivo de hoja de
cálculo (.xlsx) con la matriz. Su tarea es verificar si la matriz cumple las condiciones del contrato,
sección por sección, con la lista de comprobación de la sección 6.

Reglas para su trabajo:
1. Abra el archivo solo para leerlo. No lo modifique, no lo guarde, no lo «corrija» ni me proponga
   reescribirlo.
2. No invente valores, listas ni encabezados. Si algo no se puede comprobar con el archivo y el contrato,
   dígalo como «no verificable» y explique por qué.
3. Lea las listas de valores válidas de las validaciones de datos (listas desplegables) del archivo,
   no de su memoria. Compare los textos de forma exacta, quitando solo los espacios de los extremos.
4. Revise, en este orden: hojas y encabezados de la fila 1; listas desplegables; los tres valores que
   se reconocen por su texto (los que empiezan por «Estudio empírico» y «No aplica», y «Evaluación de
   impacto»); el bloque de dimensiones; y después fila por fila.
5. Devuélvame el resultado en lenguaje llano, sin tecnicismos, en esta estructura:
   a) Veredicto: «La matriz cumple siempre» o «La matriz tiene condiciones que la herramienta
      tratará con avisos, exclusiones o detención».
   b) Casillas de la lista de comprobación, cada una marcada como cumple, no cumple o no verificable.
   c) Tabla por fila, con el N.º (o el número de fila del archivo si no hay N.º), la columna, el valor
      encontrado, la condición del contrato que no cumple y qué hará la herramienta (detenerse,
      avisar o dejar la fila fuera de una cifra).
   d) Cuántos estudios empíricos entrarían al mapa y cuáles quedarían como «empíricos pendientes»,
      con sus N.º, aplicando la regla de inclusión de la sección 4.2.
6. Use conteos, no porcentajes. Si una celda queda en 0, diga «ningún estudio registrado».
7. No juzgue la calidad de la matriz ni sugiera cambiar sus categorías: limítese a describir qué hará la
   herramienta con cada fila.
```

Quien reciba la respuesta puede contrastarla con la sección 6. Si la IA indica algo que este documento no
cubre, trátelo como «no verificable».

## 8. Nota de versión

- **Fecha:** 2026-11-30.
- **Deriva de:** `contrato-datos.md` (versión v0 del contrato de datos, creada el 2026-11-01, con las
  decisiones vigentes hasta el 2026-11-21) y de la skill del proyecto `contrato-matriz`.
- **Alcance:** vale para cualquier versión de la matriz del estado del arte de este proyecto. No describe
  una versión concreta del archivo ni sus cifras.
- Si el contrato de datos cambia, este documento se vuelve a emitir con nueva fecha.
