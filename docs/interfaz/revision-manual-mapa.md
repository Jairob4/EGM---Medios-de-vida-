# Guion de revisión manual del mapa (plan 002, Fase 8)

Cubre las pruebas manuales P-002-65 (lector de pantalla) y P-002-66 (capturas). Requisitos: NFR-000-04, NFR-000-13,
SC-000-13. Decisión de Jairo (NC-P002-2, 22-nov-2026): el lector de pantalla es **NVDA en Windows**.

Las comprobaciones que sí se pueden automatizar (axe-core, 360 px, escala de grises, movimiento reducido, foco visible,
solo teclado) están en `tests/navegador/test_accesibilidad_mapa.py` (P-002-61 a P-002-64, P-002-67 y P-002-68). Este
guion es lo que queda para una persona.

## Preparación

1. Arrancar la herramienta como siempre y cargar, según el paso, una de estas matrices sintéticas de `data/fixtures/`:
   FX-02 `002_niveles_celda.xlsx` (un cajón con 3 estudios de dos niveles) o FX-06 `002_fuentes.xlsx` (tres tipos de
   fuente, para los filtros). Para la definición de una columna, arrancar con un archivo de definiciones (FX-17
   `002_definiciones.txt`, clave `definiciones` en `egm.toml`) y cargar FX-14 `002_referencias.xlsx`.
2. NVDA activo, con la voz en español. Navegador de uso habitual del equipo.
3. Anotar en la tabla de resultados (al final) el navegador y la versión de NVDA.

## P-002-65: lector de pantalla (NVDA)

Para cada paso se anota lo que NVDA dijo, tal cual, y si coincide con lo esperado.

| Paso | Qué se hace | Qué debe anunciarse |
|---|---|---|
| 1 | Cargar FX-02 con «Cargar la matriz». | La línea «Matriz: …, leída el …, 3 documentos» y el foco en el título «Mapa de evidencias». |
| 2 | Pulsar Tab hasta entrar a la cajonera. | Un solo Tab entra; NVDA dice «tabla» o «cuadrícula» y el nombre del primer cajón, por ejemplo «Intervención A por Dimensión 1: 3 estudios, 2 de evaluación de impacto y 1 de estudio de caso». |
| 3 | Recorrer con las flechas varios cajones, vacíos y con estudios. | Cada cajón dice su nombre completo; un cajón vacío dice «ningún estudio registrado» y nunca «no investigado». |
| 4 | Pulsar Intro en el cajón con estudios. | El foco pasa al título del margen y NVDA lo lee junto con «Fichas de … abiertas en el margen». Después, con Tab, «Abrir la ficha completa del N.º …». |
| 5 | Con Ctrl+flecha arriba desde un cajón, llegar al nombre de la columna y pulsar Intro (con el archivo de definiciones). | El foco pasa al título del margen y NVDA lee el nombre y la definición. Con una columna sin definición: «Definición no disponible.» |
| 6 | Cargar FX-06. En «Filtros y leyenda» desmarcar «Académica» con Espacio y pulsar «Actualizar vista». | NVDA dice «Vista actualizada.» y lee la frase de resumen («Mostrando solo tipo de fuente …: 2 de 3 estudios del mapa.»). |
| 7 | Pulsar «Restablecer». | Igual: «Vista actualizada.» y la frase «Ningún filtro activo: el mapa muestra todos los estudios.». |
| 8 | En «Descargar», pulsar un botón con Intro. | «Preparando la descarga.» mientras se prepara; al terminar, el foco vuelve al botón. |

Se considera aprobado solo si los ocho pasos coinciden. Cualquier diferencia se registra como hallazgo con el paso,
lo que se oyó y lo esperado, y se corrige en las plantillas (M18) o en el guion del navegador (M19), sin cambiar el
modelo de vista.

## P-002-66: capturas y aprobación

Las capturas se generan con el comando siguiente (la carpeta de destino es la que se elija; las pruebas solo guardan
imágenes, no comparan nada):

```
EGM_CAPTURAS=<carpeta> .venv/Scripts/python.exe -m pytest tests/navegador/test_accesibilidad_mapa.py -m navegador -k p_002_66 --no-cov
```

Salen 24 imágenes con el nombre `<vista>-<ancho>-<tema>.png`.

| Vista | Matriz | Estado de la página |
|---|---|---|
| `mapa` | FX-02 | Mapa sin selección |
| `cajon_abierto` | FX-02 | Cajón de 3 estudios abierto en el margen |
| `ficha` | FX-14 | Ficha completa del N.º 2 |
| `definicion` | FX-14 con FX-17 | Definición de la primera columna en el margen |
| `mapa_vacio` | FX-05 | Mapa sin ningún estudio (estado E5) |
| `mapa_con_filtros` | FX-06 | Con «Académica» desmarcada y la vista actualizada |

Cada vista se mira a **360 px** y **1440 px**, en **claro** y **oscuro**. Para cada imagen, quien revisa comprueba:

1. La página no se desplaza en horizontal; la cajonera se desplaza dentro de su recuadro (a 360 px).
2. Ningún texto se corta ni se superpone; el rayado de las fichas no cruza el texto.
3. El número de cada cajón se lee, y el nivel se distingue por el borde y el número aunque se quite el color
   (opcional: en DevTools, «Rendering», «Emulate vision deficiencies», «Achromatopsia»).
4. El rojo aparece solo en la selección actual (línea de la ficha y del cajón); un cajón vacío nunca es rojo.
5. Los textos son de usted, sin jerga, y ninguno dice «brecha» con filtros activos ni «no investigado».
6. El colofón dice solo «Datos» y la referencia de diseño.

Jairo aprueba cada imagen; la aprobación se anota en la tabla de resultados.

## Resultados

| Fecha | Quién | Prueba | Resultado | Hallazgos |
|---|---|---|---|---|
| 30-nov-2026 | `disenador-front` (revisión visual de 6 de las 24 capturas (una por vista) y pruebas automáticas) | P-002-66, parte automática | Dos hallazgos corregidos | 1) En la ficha completa, el rayado de fondo cruzaba la referencia como una tachadura: ahora ocupa solo una banda vacía sobre el texto. 2) En el margen, las líneas del rayado caían a media altura de los renglones: ahora arrancan donde empieza el texto y caen entre renglones. Corregido en `app/estaticos/egm.css`. |
| 30-nov-2026 | `disenador-front` | P-002-61 a P-002-64, P-002-67, P-002-68 | Sin hallazgos de axe-core, 360 px, escala de grises, movimiento reducido, foco ni teclado | Ninguno |
| 2026-11-30 | — | P-002-65 | No se ejecuta en esta entrega, por decisión de Jairo: la revisión con lector de pantalla la harán después las personas que usen la herramienta; si hace falta, se agregará en una fase futura. Sin resultado registrado | — |
| 2026-11-30 | Jairo | P-002-66, aprobación de cada vista | Aprobadas las 24 capturas (seis vistas, 360 y 1440 px, claro y oscuro), según lo dicho por Jairo en la sesión del 30-nov-2026 | — |
