"""M10 `egm.textos`: catálogo único de los textos dirigidos al equipo (arquitectura §6.1, M10).

Todo texto de la interfaz vive aquí y en ningún otro módulo: en español, de usted, sin jerga
técnica, sin fórmulas y sin preguntas (NFR-000-03). Este módulo no calcula: recibe datos ya
calculados y devuelve cadenas (arquitectura §4.1, regla 4). Solo importa la biblioteca estándar,
`egm.modelo` y los tipos de resultado de `egm.verificacion` (M08), que no importa este módulo.

Base (plan 001, T-001-17): los textos de rechazo (estados E2, E3 y E10 de `docs/interfaz/flujos.md`
§2), `fecha()` y `ROTULOS` vacío. Historia 2 (T-001-34): `advertencia()`, `nota()` y
`error_contrato()`, cuyos textos viven también en el catálogo con las claves `advertencia.<codigo>`,
`nota.<codigo>` y `error.<codigo>`. Historia 3 (T-001-46): `verificacion()` con los textos de
F-001-3 (claves `verificacion.*`) y los cuerpos de las advertencias propias de M08
(`advertencia.<codigo>`). Plan 002, historia 1 (T-002-12): los rótulos del mapa (claves `mapa.*`;
cajón vacío con y sin filtros, «Sin nivel», aviso de mapa sin estudios, etiqueta accesible del
cajón,
nota del tamaño máximo de la burbuja y estudios empíricos que aún no entran al mapa). Historia 4
(T-002-21): los textos de los filtros (claves `filtros.*`: título del bloque, rótulos de los
controles y de los botones, texto fijo de E6, nota de «Sin nivel», cuenta de cada entrada de la
leyenda, resumen de los filtros aplicados y mensaje de mapa vacío por filtros). Los planes
siguientes agregan al catálogo las conclusiones y el resto de los rótulos.

Las plantillas del catálogo marcan los datos con `%(nombre)s` (nombres sin guion bajo) y no con
llaves, para que la revisión de estilo, que rechaza símbolos de fórmula, siga vigilando todo el
catálogo. Ningún texto lleva el nombre del archivo ni el contenido de otras celdas de la fila: solo
el N.º (o la fila), la columna y el valor señalado (FR-001-12, FR-001-29).
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType
from typing import Final, Literal

from egm.modelo import (
    ANIO_NO_RECONOCIDO,
    BLOQUE_SIN_DIMENSIONES,
    COLUMNA_SIN_LISTA,
    COLUMNAS_NO_USADAS,
    DIMENSION_SIN_LISTA_1_0,
    DIMENSION_VALOR_INVALIDO,
    ENFOQUE_SIN_CLASIFICAR,
    ESPACIOS_EN_LOS_EXTREMOS,
    LISTA_1_0_FUERA_DEL_BLOQUE,
    LISTA_SIN_NO_APLICA,
    NO_EMPIRICO_CON_INTERVENCION,
    NUMERO_REPETIDO,
    NUMERO_VACIO,
    PRINCIPAL_IGUAL_SECUNDARIA,
    ROL_DENTRO_DEL_BLOQUE,
    SIN_ANCLA_EVALUACION_IMPACTO,
    SIN_NIVEL,
    TIPO_DOCUMENTO_FUERA_DE_LISTA,
    VALOR_FUERA_DE_LISTA,
    VARIOS_EMPIRICOS,
    Advertencia,
    ErrorContrato,
    FalloContrato,
    Identificacion,
    Nota,
    Rechazo,
    RefFila,
)
from egm.verificacion import (
    COMPARACION_INCOMPLETA,
    HOJA_ABARCA_MENOS_FILAS,
    HOJA_EGM,
    HOJA_EGM_AUSENTE,
    TABLA_DIFIERE,
    TABLA_NO_RECONOCIDA,
    CausaDiferencia,
    Diferencia,
    EstadoTabla,
    ResultadoTabla,
    Verificacion,
)

__all__ = [
    "CATALOGO",
    "ROTULOS",
    "TextoMensaje",
    "TextoVerificacion",
    "advertencia",
    "anuncio_de_cajon",
    "aviso_inactividad",
    "aviso_filtros_sin_estudios",
    "aviso_mapa_sin_estudios",
    "cabecera_corrida",
    "cuenta_en_el_mapa",
    "numero_o_fila",
    "error_contrato",
    "etiqueta_cajon",
    "fecha",
    "fijo",
    "mensaje_error_contrato",
    "mensaje_rechazo",
    "muestra_cajon_vacio",
    "nota",
    "nota_cajon_vacio",
    "nota_tamano_maximo",
    "pendientes_del_mapa",
    "rechazo",
    "resumen_de_filtros",
    "rotulo_advertencias",
    "rotulo_cajon_vacio",
    "rotulo_sin_nivel",
    "titulo_de_filtros",
    "resumen_de_cajon",
    "rotulo_abrir_ficha",
    "rotulo_volver_al_mapa",
    "titulo_de_cajon",
    "titulo_de_ficha",
    "verificacion",
]

CATALOGO: Final[Mapping[str, str]] = MappingProxyType(
    {
        # E2: archivo que no es un libro .xlsx, o .xlsx dañado (US-001-4.3, SC-000-19).
        "rechazo.tipo": (
            "No se pudo cargar el archivo. El archivo elegido no es un archivo de Excel (.xlsx) "
            "que la herramienta pueda abrir, o está dañado. No se leyó y no se muestra ningún "
            "resultado. Elija la matriz bibliográfica en formato .xlsx."
        ),
        # E3: más de 15 728 640 bytes (US-001-4.4, SC-000-19).
        "rechazo.tamano": (
            "No se pudo cargar el archivo. El archivo pesa más de 15 MB (15 728 640 bytes), el "
            "máximo que admite la herramienta. No se leyó y no se muestra ningún resultado de ese "
            "archivo."
        ),
        # E10: contenido descomprimido declarado por encima del límite; sin cifras (US-001-4.13).
        "rechazo.contenido": (
            "No se pudo cargar el archivo. El contenido del libro es demasiado grande para "
            "abrirlo. No se leyó y no se muestra ningún resultado de ese archivo."
        ),
        # --- Advertencias de fila: «N.º 7, columna «…», valor «…»: <mensaje>» (F-001-2, FR-001-12).
        "advertencia.ref.numero": "N.º %(numero)s",
        "advertencia.ref.fila": "Fila %(fila)s",  # N.º vacío: el documento se señala por su fila
        "advertencia.ref.columna": ", columna «%(columna)s»",
        "advertencia.ref.valor": ", valor «%(valor)s»",
        "advertencia.ref.cierre": ": ",
        "advertencia.valor_fuera_de_lista": (
            "el valor no está en la lista de esa columna. La herramienta no lo cuenta y no lo "
            "corrige."
        ),
        "advertencia.espacios_en_los_extremos": (
            "el valor trae espacios al comienzo o al final. La herramienta los ignora al "
            "compararlo y no modifica la matriz."
        ),
        "advertencia.dimension_valor_invalido.texto": (
            "el número está escrito como texto y no como número. No marca la dimensión."
        ),
        "advertencia.dimension_valor_invalido.fuera": (
            "el valor no es 1 ni 0. No marca la dimensión."
        ),
        "advertencia.anio_no_reconocido": (
            "el año no se reconoce como número. El documento se cuenta igual y su año se muestra "
            "como año no reconocido."
        ),
        "advertencia.numero_vacio": (
            "la celda del N.º está vacía y la fila tiene contenido. El documento se lee y se "
            "identifica por su número de fila."
        ),
        "advertencia.numero_repetido.una": (
            "este N.º ya aparece en la fila %(anteriores)s. Este documento, en la fila %(fila)s, "
            "se lee aparte y se identifica también por su número de fila."
        ),
        "advertencia.numero_repetido.varias": (
            "este N.º ya aparece en las filas %(anteriores)s. Este documento, en la fila "
            "%(fila)s, se lee aparte y se identifica también por su número de fila."
        ),
        "advertencia.principal_igual_secundaria": (
            "la intervención «%(intervencion)s» está en la principal y también en la secundaria "
            "(columna «%(secundaria)s»). La hoja EGM la cuenta dos veces y esta herramienta, una."
        ),
        "advertencia.no_empirico_con_intervencion": (
            "el documento es de tipo «%(tipo)s» y trae una intervención. No es un estudio "
            "empírico, así que no cuenta en el mapa."
        ),
        "advertencia.no_empirico_con_intervencion.sin_tipo": (
            "el documento no es un estudio empírico y trae una intervención. No cuenta en el mapa."
        ),
        "advertencia.tipo_documento_fuera_de_lista": (
            "el tipo de documento no está en la lista de esa columna. El documento se cuenta entre "
            "los leídos, queda sin tipo válido y no cuenta como estudio empírico."
        ),
        "advertencia.enfoque_sin_clasificar": (
            "no empieza por Sí, No o Parcial, como pide la hoja Instrucciones. Queda como «Sin "
            "clasificar»."
        ),
        # --- Advertencias de estructura (sin fila: dicen la hoja, la columna o el valor).
        "advertencia.bloque_sin_dimensiones.vacio": (
            "En la hoja «Matriz bibliográfica» no hay columnas de dimensiones entre las dos "
            "columnas que delimitan el bloque. Ningún estudio entra al mapa y los estudios "
            "empíricos quedan pendientes."
        ),
        "advertencia.bloque_sin_dimensiones.invertido": (
            "En la hoja «Matriz bibliográfica», la columna que cierra el bloque de dimensiones "
            "está antes de la que lo inicia, así que el bloque no tiene dimensiones. Ningún "
            "estudio entra al mapa y los estudios empíricos quedan pendientes."
        ),
        "advertencia.rol_dentro_del_bloque": (
            "La columna «%(columna)s» está dentro del bloque de dimensiones, pero es una columna "
            "propia de la matriz. La herramienta la lee con su función y no como dimensión."
        ),
        "advertencia.lista_1_0_fuera_del_bloque": (
            "La columna «%(columna)s» está fuera del bloque de dimensiones y tiene lista de "
            "valores 1 y 0. La herramienta no la toma como dimensión."
        ),
        "advertencia.dimension_sin_lista_1_0": (
            "La columna «%(columna)s», dentro del bloque de dimensiones, no tiene la lista de "
            "valores 1 y 0. La herramienta la toma como dimensión de todos modos."
        ),
        "advertencia.lista_sin_no_aplica": (
            "La lista de la columna «%(columna)s» no tiene ningún valor que empiece por "
            "«%(valor)s». La herramienta toma todos sus valores como categorías."
        ),
        "advertencia.varios_empiricos": (
            "La lista de la columna «%(columna)s» tiene más de un valor que empieza por «Estudio "
            "empírico»: %(valores)s. La herramienta toma todos como estudio empírico."
        ),
        "advertencia.sin_ancla_evaluacion_impacto": (
            "La lista de la columna «%(columna)s» no tiene el valor «%(valor)s». La herramienta "
            "calcula el mapa, pero lo que depende de ese nivel queda como no disponible."
        ),
        "advertencia.sin_ancla_evaluacion_impacto.niveles": (" Niveles de la lista: %(niveles)s."),
        "advertencia.columna_sin_lista": (
            "La columna «%(columna)s» no tiene lista de valores. La herramienta toma los valores "
            "presentes en la matriz: %(valores)s."
        ),
        # --- Nota informativa: «Columnas no usadas: Observaciones» (F-001-2, FR-001-21).
        "nota.columnas_no_usadas": "Columnas no usadas: %(columnas)s.",
        # --- Errores de contrato, estado E4 de flujos.md §2: inicio, una frase por error y cierre.
        "error.inicio": "No se pudo leer la matriz.",
        "error.hoja_ausente": "Se esperaba la hoja %(esperado)s, y %(encontrado)s.",
        "error.encabezado_ausente": "Se esperaba la columna %(esperado)s, y %(encontrado)s.",
        "error.encabezado_ausente.varios": (
            "Se esperaban las columnas %(esperado)s, y %(encontrado)s."
        ),
        "error.ancla_empirica_ausente": (
            "Se esperaba un valor que empiece por %(esperado)s en la lista de la columna de tipo "
            "de documento, y %(encontrado)s."
        ),
        "error.lista_obligatoria_ausente": (
            "Se esperaba una lista de valores en la columna %(esperado)s, y %(encontrado)s."
        ),
        "error.lista_obligatoria_ausente.varios": (
            "Se esperaba una lista de valores en cada una de las columnas %(esperado)s, y "
            "%(encontrado)s."
        ),
        "error.encontrado.ninguno": "no se encontró",
        "error.encontrado.ninguno.varios": "no se encontraron",
        "error.encontrado.uno": "se encontró: %(valores)s",
        "error.encontrado.varios": "se encontraron: %(valores)s",
        "error.cierre": (
            "No se muestra ninguna cifra. Revise que el archivo sea la matriz bibliográfica del "
            "proyecto y vuelva a cargarlo."
        ),
        # --- Advertencias propias de la verificación (M08): sin fila; dicen la hoja y la tabla.
        "advertencia.hoja_egm_ausente": (
            "El archivo no trae la hoja «%(hoja)s». Los conteos no se pueden contrastar con ella; "
            "el mapa se calcula igual desde la hoja «Matriz bibliográfica»."
        ),
        "advertencia.tabla_no_reconocida": (
            "En la hoja «%(hoja)s» no se reconoció una única tabla cuyo título tenga un número "
            "y la frase «%(frase)s». Esa tabla no se contrasta con los conteos."
        ),
        "advertencia.comparacion_incompleta.sin_pareja": (
            "Tabla %(tabla)s de la hoja «%(hoja)s»: no se pudieron comparar %(faltantes)s valores. "
            "Sin pareja: %(nombres)s. Un valor que falta no se toma como cero."
        ),
        "advertencia.comparacion_incompleta.sin_numero.uno": (
            "Tabla %(tabla)s de la hoja «%(hoja)s»: no se pudo comparar 1 valor, porque la hoja no "
            "trae un número guardado en esa celda. Un valor que falta no se toma como cero."
        ),
        "advertencia.comparacion_incompleta.sin_numero.varios": (
            "Tabla %(tabla)s de la hoja «%(hoja)s»: no se pudieron comparar %(faltantes)s valores, "
            "porque la hoja no trae un número guardado en esas celdas. Un valor que falta no se "
            "toma como cero."
        ),
        "advertencia.tabla_difiere.uno": (
            "Tabla %(tabla)s de la hoja «%(hoja)s»: 1 valor difiere del conteo de esta herramienta."
        ),
        "advertencia.tabla_difiere.varios": (
            "Tabla %(tabla)s de la hoja «%(hoja)s»: %(celdas)s valores difieren de los conteos de "
            "esta herramienta."
        ),
        "advertencia.hoja_abarca_menos_filas": (
            "Las fórmulas de la hoja «%(hoja)s» abarcan de la fila %(desde)s a la fila "
            "%(hasta)s de la hoja «Matriz bibliográfica», y la herramienta leyó hasta la fila "
            "%(leida)s. La comparación se hace solo con las filas que abarca la hoja."
        ),
        # --- Resultado de la verificación (F-001-3, FR-001-18, FR-001-25).
        "verificacion.coincide": "Los conteos coinciden con la hoja EGM del archivo.",
        "verificacion.difiere": (
            "Los conteos difieren de la hoja EGM en la tabla %(tabla)s: %(celdas)s."
        ),
        "verificacion.sin_causa": "No se identificó la causa de la diferencia en %(celdas)s.",
        "verificacion.celda": "«%(fila)s» con «%(columna)s»",
        "verificacion.mas_celdas": "%(celdas)s y otras %(cuantas)s celdas",
        "verificacion.causa.principal_igual_secundaria.una": (
            "Causa conocida: %(sujeto)s tiene la misma intervención como principal y como "
            "secundaria; la hoja lo cuenta dos veces y esta herramienta, una."
        ),
        "verificacion.causa.principal_igual_secundaria.varias": (
            "Causa conocida: %(sujeto)s tienen la misma intervención como principal y como "
            "secundaria; la hoja los cuenta dos veces y esta herramienta, una."
        ),
        "verificacion.causa.dimension_valor_invalido.una": (
            "Causa conocida: %(sujeto)s tiene una dimensión con el número 1 escrito como texto; "
            "la hoja lo cuenta y esta herramienta, no."
        ),
        "verificacion.causa.dimension_valor_invalido.varias": (
            "Causa conocida: %(sujeto)s tienen una dimensión con el número 1 escrito como texto; "
            "la hoja los cuenta y esta herramienta, no."
        ),
        "verificacion.causa.espacios_en_los_extremos.una": (
            "Causa conocida: %(sujeto)s tiene espacios al comienzo o al final de un valor; la "
            "hoja los toma en cuenta y esta herramienta los ignora."
        ),
        "verificacion.causa.espacios_en_los_extremos.varias": (
            "Causa conocida: %(sujeto)s tienen espacios al comienzo o al final de un valor; la "
            "hoja los toma en cuenta y esta herramienta los ignora."
        ),
        "verificacion.sujeto.numero": "el N.º %(numero)s",
        "verificacion.sujeto.fila": "el documento de la fila %(fila)s",
        "verificacion.sujeto.varios": "los documentos %(filas)s",
        "verificacion.referencia.numero": "N.º %(numero)s",
        "verificacion.referencia.fila": "fila %(fila)s",
        "verificacion.tablas_verificadas": "Tablas verificadas: %(tablas)s.",
        "verificacion.parcial": (
            "Una o más tablas no se pudieron contrastar por completo; las advertencias de lectura "
            "dicen por qué."
        ),
        # F-001-3, «No verificable» (v4): sin lista de tablas verificadas.
        "verificacion.no_verificable.sin_valores": (
            "No se pudieron contrastar los conteos con la hoja EGM del archivo, porque el archivo "
            "no trae guardados los resultados de esa hoja. Los conteos de esta herramienta se "
            "calculan directamente de la hoja «Matriz bibliográfica»."
        ),
        "verificacion.no_verificable.sin_hoja": (
            "No se pudieron contrastar los conteos con la hoja EGM del archivo, porque el archivo "
            "no trae esa hoja. Los conteos de esta herramienta se calculan directamente de la hoja "
            "«Matriz bibliográfica»."
        ),
        "verificacion.no_verificable.sin_tablas": (
            "No se pudieron contrastar los conteos con la hoja EGM del archivo, porque en esa hoja "
            "no se reconocieron las tablas que se contrastan. Los conteos de esta herramienta se "
            "calculan directamente de la hoja «Matriz bibliográfica»."
        ),
        "verificacion.no_verificable.incompleta": (
            "No se pudieron contrastar los conteos con la hoja EGM del archivo, porque en sus "
            "tablas faltan valores o categorías. Los conteos de esta herramienta se calculan "
            "directamente de la hoja «Matriz bibliográfica»."
        ),
        # --- Carga (historia 4, flujos.md §2 y §3): título y párrafos de cada mensaje por separado.
        "mensaje.rechazo.titulo": "No se pudo cargar el archivo",
        "mensaje.e4.titulo": "No se pudo leer la matriz",
        "mensaje.e4.titulo.previa": "No se pudo leer la matriz y la sesión terminó",
        "mensaje.e4.borro_todo": (
            "La herramienta borró todo: la matriz que tenía cargada y sus resultados ya no están "
            "disponibles. Para volver a verlos, cárguela otra vez."
        ),
        "mensaje.sigue_disponible": (
            "La matriz que tenía cargada sigue disponible con sus resultados: %(cabecera)s."
        ),
        "mensaje.volver": "Volver al mapa",
        # [NEEDS CLARIFICATION: nombre que se muestra si la carga llega sin nombre de archivo;
        # flujos.md no lo fija.]
        "carga.sin_nombre": "archivo sin nombre",
        # [NEEDS CLARIFICATION: texto propuesto para un fallo interno; flujos.md no lo fija.
        # Lo revisa Jairo en T-001-93.]
        "mensaje.problema": (
            "No se pudo completar la operación. No se muestra ningún resultado nuevo. Vuelva a "
            "intentarlo."
        ),
        # --- Terminar la sesión (historia 5, flujos.md §2 y §3): E7, E8, E9 y el texto fijo de la
        # cabecera. Los «45 minutos» y los «2 minutos» son los valores fijos de NFR-000-17 y de
        # WCAG 2.2.1; los 2 minutos del aviso salen de la capa web (45 menos 43).
        "sesion.e7.aviso": (
            "Su sesión se cerrará en %(minutos)s minutos por falta de actividad. Al cerrarse, la "
            "matriz deja de estar disponible."
        ),
        "sesion.e7.tiempo": "Tiempo restante:",
        "sesion.e7.boton": "Seguir con la sesión",
        "sesion.e8.descarte": (
            "Descartó el archivo. La sesión terminó y la herramienta no guarda ninguna copia del "
            "archivo ni de sus resultados."
        ),
        "sesion.e8.inactividad": (
            "La sesión terminó porque pasaron 45 minutos sin actividad. La herramienta no guarda "
            "ninguna copia del archivo. Para seguir, cargue de nuevo la matriz."
        ),
        "sesion.e9.recuperando": "Recuperando su sesión.",
        "cabecera.sesion": (
            "La sesión se cierra sola tras 45 minutos sin actividad. El archivo solo se lee: no "
            "se modifica ni se guarda."
        ),
        # --- Cabecera corrida (NFR-000-12): «Matriz: <nombre>, leída el <fecha>, <n> documentos».
        "cabecera.corte": "Matriz: %(nombre)s, leída el %(fecha)s, %(n)s documentos",
        # --- Avisos de lectura (V2).
        "avisos.advertencias.una": "1 advertencia de lectura",
        "avisos.advertencias.varias": "%(n)s advertencias de lectura",
        # --- Colofón (flujos.md §6; ADR-005): los dos bloques siempre presentes.
        "colofon.datos.rotulo": "Datos",
        "colofon.datos.sin_matriz": "Aún no se ha cargado ninguna matriz.",
        "colofon.referencia.rotulo": "Referencia de diseño",
        "colofon.referencia.texto": (
            "International Initiative for Impact Evaluation (3ie). Building Peaceful Societies "
            "Evidence Gap Map (2019). Licencia CC BY-NC-SA 4.0. Se toma solo como referencia de "
            "diseño; no se reproduce su contenido."
        ),
        # --- Mapa de evidencias (plan 002, historia 1; flujos.md F-001-2, F-002-1, F-002-2, F-002-4
        # y
        # E5). Las plantillas usan `%(nombre)s`, sin guion bajo en el nombre.
        "mapa.titulo": "Mapa de evidencias",
        "mapa.ayuda": (
            "Con el teclado: entre al mapa con Tab, muévase con las flechas y pulse Intro para "
            "abrir un cajón o la definición de una fila o columna. En pantallas angostas, el mapa "
            "se desplaza hacia los lados dentro de su recuadro."
        ),
        "mapa.vacio.rotulo": "ningún estudio registrado",
        "mapa.vacio.nota": (
            "nadie ha estudiado ese cruce o no se ha encontrado. Es una brecha provisional."
        ),
        "mapa.vacio.filtros": "ningún estudio registrado con los filtros activos",
        "mapa.sin_nivel": "Sin nivel",
        # E5: matriz aceptada sin ningún estudio en el mapa.
        "mapa.sin_estudios": (
            "Todavía no hay estudios codificados en el mapa. Las filas y columnas son las de la "
            "matriz; cuando haya estudios empíricos con intervención y dimensiones marcadas, "
            "aparecerán aquí."
        ),
        "mapa.tamano_maximo": (
            "Desde cierto número de estudios, las burbujas ya no crecen. El número escrito al lado "
            "de cada burbuja siempre indica cuántos estudios hay."
        ),
        # Etiqueta accesible del cajón: «<fila> por <columna>: 1 estudio, de evaluación de impacto».
        "mapa.etiqueta.cajon": "%(fila)s por %(columna)s: %(detalle)s",
        "mapa.etiqueta.un_estudio": "1 estudio",
        "mapa.etiqueta.varios_estudios": "%(n)s estudios",
        "mapa.etiqueta.de_nivel": "de %(nivel)s",
        "mapa.etiqueta.cuantos_de_nivel": "%(n)s de %(nivel)s",
        "mapa.etiqueta.cuantos_sin_nivel": "%(n)s sin nivel",
        "mapa.etiqueta.sin_nivel": "sin nivel",
        # F-001-2: «1 estudio empírico aún no entra al mapa: N.º 10.»; sin N.º, «fila 12».
        "mapa.pendientes.uno": "1 estudio empírico aún no entra al mapa: %(quienes)s. %(regla)s",
        "mapa.pendientes.varios": (
            "%(n)s estudios empíricos aún no entran al mapa: %(quienes)s. %(regla)s"
        ),
        "mapa.pendientes.regla": (
            "Según la regla de la hoja Instrucciones, un estudio empírico entra al mapa cuando "
            "tiene la intervención y al menos una dimensión marcada."
        ),
        "mapa.pendientes.numeros": "N.º %(numeros)s",
        "mapa.pendientes.filas_una": "fila %(filas)s",
        "mapa.pendientes.filas_varias": "filas %(filas)s",
        # --- Filtros y leyenda (plan 002, historia 4; flujos.md F-002-4 y estado E6). Los textos
        # que flujos.md fija van tal cual; los demás son la redacción de M10 y no dicen «brecha».
        "filtros.titulo.ninguno": "Filtros y leyenda (ningún filtro activo)",
        "filtros.titulo.uno": "Filtros y leyenda (1 filtro activo)",
        "filtros.titulo.varios": "Filtros y leyenda (%(n)s filtros activos)",
        "filtros.control.tipo_fuente": "Tipo de fuente",
        "filtros.control.metodologia": "Metodología",
        "filtros.control.nivel": "Nivel de evidencia",
        "filtros.control.anio": "Año",
        "filtros.anio.desde": "Desde",
        "filtros.anio.hasta": "Hasta",
        "filtros.boton.actualizar": "Actualizar vista",
        "filtros.boton.restablecer": "Restablecer",
        # E6: texto fijo junto a los botones.
        "filtros.e6": (
            "Los cambios en los filtros se aplican al pulsar «Actualizar vista». «Restablecer» "
            "quita todos los filtros de inmediato, en el mapa y en el tablero."
        ),
        "filtros.nota_sin_nivel": (
            "En el tablero, «Sin nivel» incluye también los documentos que no son estudios "
            "empíricos."
        ),
        "filtros.cuenta.una": "1 estudio en el mapa",
        "filtros.cuenta.varias": "%(n)s estudios en el mapa",
        "filtros.resumen.sin_filtros": "Ningún filtro activo: el mapa muestra todos los estudios.",
        "filtros.resumen.con_filtros": (
            "Mostrando solo %(criterios)s: %(n)s de %(total)s estudios del mapa."
        ),
        "filtros.criterio.tipo_fuente": "tipo de fuente %(valores)s",
        "filtros.criterio.metodologia": "metodología %(valores)s",
        "filtros.criterio.nivel": "nivel de evidencia %(valores)s",
        "filtros.criterio.anios": "años de %(desde)s a %(hasta)s",
        "filtros.criterio.un_anio": "año %(anio)s",
        "filtros.criterio.sin_valores": "sin ningún valor marcado",
        "filtros.sin_estudios": (
            "Ningún estudio del mapa cumple los filtros activos. Para volver a ver los estudios, "
            "pulse «Restablecer» o cambie la selección y pulse «Actualizar vista»."
        ),
        # --- Detalle de un cajón, ficha y definiciones (plan 002, historias 2 y 3; F-002-2 y
        # F-002-3). Los textos que flujos.md fija van tal cual.
        "cajon.titulo": "%(fila)s por %(columna)s",
        "cajon.anuncio": "Fichas de %(fila)s por %(columna)s abiertas en el margen",
        "cajon.resumen.uno": "1 estudio: %(quienes)s.",
        "cajon.resumen.varios": "%(n)s estudios: %(quienes)s.",
        "cajon.numeros": "N.º %(numeros)s",
        "cajon.filas_una": "fila %(filas)s",
        "cajon.filas_varias": "filas %(filas)s",
        "ficha.abrir_fuente": "Abrir la fuente",
        "ficha.abrir_completa.numero": "Abrir la ficha completa del N.º %(numero)s",
        "ficha.abrir_completa.fila": "Abrir la ficha completa de la fila %(fila)s",
        "ficha.titulo.numero": "N.º %(numero)s",
        "ficha.titulo.fila": "Fila %(fila)s",
        "ficha.volver": "Volver al mapa",
        "ficha.volver.cajon": "Volver al mapa: %(fila)s por %(columna)s",
        "ficha.sin_texto": "Sin texto en la matriz.",
        "ficha.dato.tipo_documento": "Tipo de documento",
        "ficha.dato.tipo_fuente": "Tipo de fuente",
        "ficha.dato.intervenciones": "Intervenciones",
        "ficha.dato.metodologia": "Metodología",
        "ficha.dato.dimensiones": "Dimensiones marcadas",
        "ficha.dato.anio": "Año",
        "ficha.dato.nivel": "Nivel de evidencia",
        "ficha.texto.pais_poblacion": "País y población",
        "ficha.texto.dimensiones_evaluadas": "Dimensiones evaluadas / propuestas",
        "ficha.texto.indicadores": "Indicadores o categorías analíticas",
        "ficha.texto.hallazgos": "Principales hallazgos / tesis central",
        "ficha.texto.vacio": "Vacío de conocimiento identificado",
        "ficha.texto.limitaciones": "Limitaciones",
        "ficha.texto.aporte": "Aporte al proyecto",
        "ficha.enfoque.rotulo": "Enfoque de género o diferencial",
        "ficha.enfoque.si": "Sí",
        "ficha.enfoque.no": "No",
        "ficha.enfoque.parcial": "Parcial",
        "ficha.enfoque.sin_clasificar": (
            "Sin clasificar: el texto no empieza por Sí, No o Parcial, como pide la hoja "
            "Instrucciones."
        ),
        "ficha.enfoque.sin_diligenciar": "Sin diligenciar",
        "definicion.no_disponible": "Definición no disponible.",
        # --- Descargas del mapa (plan 002, historia 5; flujos.md F-002-5): rótulos del encabezado
        # y de la tabla del libro de conteos y de la cabecera de la imagen.
        "exportacion.rotulo.filtros": "Filtros",
        "exportacion.rotulo.archivo": "Archivo",
        "exportacion.rotulo.fecha": "Fecha de lectura",
        "exportacion.hoja": "Conteos",
        "exportacion.col.intervencion": "Intervención",
        "exportacion.col.dimension": "Dimensión",
        "exportacion.col.estudios": "Estudios",
        "exportacion.col.numeros": "N.º de los estudios",
        "exportacion.col.nota": "Nota",
    }
)
"""Catálogo único: clave del texto → texto. Los planes 001, 002 y 003 lo amplían."""

ROTULOS: Final[Mapping[str, str]] = MappingProxyType({})
"""Rótulos cortos de la interfaz. Vacío en la base; los planes 002 y 003 lo amplían."""

# Meses en una tabla propia: el resultado no depende de la configuración regional del equipo.
_MESES: Final = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)


def rechazo(r: Rechazo) -> str:
    """Texto de la interfaz para un archivo rechazado antes de leerlo (E2, E3 o E10)."""
    return CATALOGO[f"rechazo.{r.motivo}"]


def fecha(d: datetime) -> str:
    """Fecha en español, por ejemplo «21 de noviembre de 2026» (día sin cero a la izquierda)."""
    return f"{d.day} de {_MESES[d.month - 1]} de {d.year}"


# --------------------------------------------------------------------------------------------
# Advertencias, notas y errores de contrato (historia 2)
# --------------------------------------------------------------------------------------------


def _armar(clave: str, **datos: object) -> str:
    """La plantilla del catálogo con sus datos."""
    return CATALOGO[clave] % datos


def _citar(valores: Sequence[str]) -> str:
    """Los valores entre comillas angulares: «A», «B» y «C» (la comilla evita «y» ante «i»)."""
    citados = [f"«{valor}»" for valor in valores]
    if len(citados) <= 1:
        return "".join(citados)
    return f"{', '.join(citados[:-1])} y {citados[-1]}"


def _como_tupla(dato: object) -> tuple[str, ...]:
    """Los textos de un dato que M04 o M05 entregan como tupla de valores; vacío si no lo es."""
    if isinstance(dato, tuple | list):
        return tuple(str(elemento) for elemento in dato)
    return ()


def _prefijo_de_fila(a: Advertencia) -> str:
    """«N.º 7, columna «…», valor «…»: » (o «Fila 7, …» si el N.º está vacío)."""
    if a.ref is None:
        return ""
    if a.ref.numero is None:
        prefijo = _armar("advertencia.ref.fila", fila=a.ref.fila)
    else:
        prefijo = _armar("advertencia.ref.numero", numero=a.ref.numero)
    if a.columna:
        prefijo += _armar("advertencia.ref.columna", columna=a.columna)
    if a.valor is not None and a.valor.strip():
        prefijo += _armar("advertencia.ref.valor", valor=a.valor.strip())
    return prefijo + CATALOGO["advertencia.ref.cierre"]


def _dimension_invalida(a: Advertencia) -> str:
    texto = a.datos.get("numero_en_texto") is True
    return CATALOGO[f"advertencia.dimension_valor_invalido.{'texto' if texto else 'fuera'}"]


def _numero_repetido(a: Advertencia) -> str:
    anteriores = _como_tupla(a.datos.get("filas_anteriores"))
    clave = "advertencia.numero_repetido." + ("una" if len(anteriores) <= 1 else "varias")
    fila = a.ref.fila if a.ref is not None else ""
    if len(anteriores) <= 1:
        junto = "".join(anteriores)
    else:
        junto = f"{', '.join(anteriores[:-1])} y {anteriores[-1]}"
    return _armar(clave, anteriores=junto, fila=fila)


def _principal_igual_secundaria(a: Advertencia) -> str:
    return _armar(
        "advertencia.principal_igual_secundaria",
        intervencion=a.datos.get("intervencion", a.valor or ""),
        secundaria=a.datos.get("columna_secundaria", ""),
    )


def _no_empirico_con_intervencion(a: Advertencia) -> str:
    tipo = a.datos.get("tipo_documento")
    if tipo is None:
        return CATALOGO["advertencia.no_empirico_con_intervencion.sin_tipo"]
    return _armar("advertencia.no_empirico_con_intervencion", tipo=tipo)


def _bloque_sin_dimensiones(a: Advertencia) -> str:
    invertido = a.datos.get("motivo") == "invertido"
    return CATALOGO[f"advertencia.bloque_sin_dimensiones.{'invertido' if invertido else 'vacio'}"]


def _de_la_columna(codigo: str) -> Callable[[Advertencia], str]:
    """Texto que solo nombra la columna de la advertencia."""
    return lambda a: _armar(f"advertencia.{codigo}", columna=a.columna or "")


def _lista_sin_no_aplica(a: Advertencia) -> str:
    return _armar(
        "advertencia.lista_sin_no_aplica", columna=a.columna or "", valor=a.valor or "No aplica"
    )


def _varios_empiricos(a: Advertencia) -> str:
    valores = _citar(_como_tupla(a.datos.get("valores")))
    return _armar("advertencia.varios_empiricos", columna=a.columna or "", valores=valores)


def _sin_ancla_evaluacion_impacto(a: Advertencia) -> str:
    texto = _armar(
        "advertencia.sin_ancla_evaluacion_impacto", columna=a.columna or "", valor=a.valor or ""
    )
    niveles = _como_tupla(a.datos.get("niveles"))
    if niveles:
        texto += _armar("advertencia.sin_ancla_evaluacion_impacto.niveles", niveles=_citar(niveles))
    return texto


def _columna_sin_lista(a: Advertencia) -> str:
    valores = _citar(_como_tupla(a.datos.get("valores")))
    return _armar("advertencia.columna_sin_lista", columna=a.columna or "", valores=valores)


def _fijo(codigo: str) -> Callable[[Advertencia], str]:
    """Texto sin datos propios: el prefijo de la fila ya dice N.º, columna y valor."""
    return lambda _a: CATALOGO[f"advertencia.{codigo}"]


def _plural(a: Advertencia, clave: str, dato: str) -> str:
    """La clave con «.uno» o «.varios» según el entero que traiga el dato de la advertencia."""
    return f"{clave}.{'uno' if a.datos.get(dato) == 1 else 'varios'}"


def _hoja_egm_ausente(_a: Advertencia) -> str:
    return _armar("advertencia.hoja_egm_ausente", hoja=HOJA_EGM)


def _tabla_no_reconocida(a: Advertencia) -> str:
    return _armar("advertencia.tabla_no_reconocida", hoja=HOJA_EGM, frase=a.datos.get("frase", ""))


def _comparacion_incompleta(a: Advertencia) -> str:
    sin_pareja = _como_tupla(a.datos.get("sin_pareja"))
    tabla = a.datos.get("tabla", "")
    faltantes = a.datos.get("faltantes", "")
    if sin_pareja:
        return _armar(
            "advertencia.comparacion_incompleta.sin_pareja",
            tabla=tabla,
            hoja=HOJA_EGM,
            faltantes=faltantes,
            nombres=_citar(sin_pareja),
        )
    clave = _plural(a, "advertencia.comparacion_incompleta.sin_numero", "faltantes")
    return _armar(clave, tabla=tabla, hoja=HOJA_EGM, faltantes=faltantes)


def _tabla_difiere(a: Advertencia) -> str:
    return _armar(
        _plural(a, "advertencia.tabla_difiere", "celdas"),
        tabla=a.datos.get("tabla", ""),
        hoja=HOJA_EGM,
        celdas=a.datos.get("celdas", ""),
    )


def _hoja_abarca_menos_filas(a: Advertencia) -> str:
    return _armar(
        "advertencia.hoja_abarca_menos_filas",
        hoja=HOJA_EGM,
        desde=a.datos.get("desde", ""),
        hasta=a.datos.get("hasta", ""),
        leida=a.datos.get("leida", ""),
    )


_CUERPOS: Final[Mapping[str, Callable[[Advertencia], str]]] = MappingProxyType(
    {
        ENFOQUE_SIN_CLASIFICAR: _fijo(ENFOQUE_SIN_CLASIFICAR),
        VALOR_FUERA_DE_LISTA: _fijo(VALOR_FUERA_DE_LISTA),
        ESPACIOS_EN_LOS_EXTREMOS: _fijo(ESPACIOS_EN_LOS_EXTREMOS),
        DIMENSION_VALOR_INVALIDO: _dimension_invalida,
        ANIO_NO_RECONOCIDO: _fijo(ANIO_NO_RECONOCIDO),
        NUMERO_VACIO: _fijo(NUMERO_VACIO),
        NUMERO_REPETIDO: _numero_repetido,
        PRINCIPAL_IGUAL_SECUNDARIA: _principal_igual_secundaria,
        NO_EMPIRICO_CON_INTERVENCION: _no_empirico_con_intervencion,
        TIPO_DOCUMENTO_FUERA_DE_LISTA: _fijo(TIPO_DOCUMENTO_FUERA_DE_LISTA),
        BLOQUE_SIN_DIMENSIONES: _bloque_sin_dimensiones,
        ROL_DENTRO_DEL_BLOQUE: _de_la_columna(ROL_DENTRO_DEL_BLOQUE),
        LISTA_1_0_FUERA_DEL_BLOQUE: _de_la_columna(LISTA_1_0_FUERA_DEL_BLOQUE),
        DIMENSION_SIN_LISTA_1_0: _de_la_columna(DIMENSION_SIN_LISTA_1_0),
        LISTA_SIN_NO_APLICA: _lista_sin_no_aplica,
        VARIOS_EMPIRICOS: _varios_empiricos,
        SIN_ANCLA_EVALUACION_IMPACTO: _sin_ancla_evaluacion_impacto,
        COLUMNA_SIN_LISTA: _columna_sin_lista,
        HOJA_EGM_AUSENTE: _hoja_egm_ausente,
        TABLA_NO_RECONOCIDA: _tabla_no_reconocida,
        COMPARACION_INCOMPLETA: _comparacion_incompleta,
        TABLA_DIFIERE: _tabla_difiere,
        HOJA_ABARCA_MENOS_FILAS: _hoja_abarca_menos_filas,
    }
)
"""Cuerpo del texto de cada advertencia, por código: las de lectura y las de verificación."""


def advertencia(a: Advertencia) -> str:
    """Texto legible de una advertencia (FR-001-12, SC-001-04).

    Las de fila empiezan por «N.º <n>, columna «…», valor «…»: » (o «Fila <n>» si el N.º está
    vacío); el valor se muestra sin los espacios de los extremos y sin corregir. Las de estructura
    nombran la hoja, la columna o el valor; las de verificación, la hoja y la tabla. Un código
    desconocido es un error de programación y levanta `KeyError`.
    """
    return _prefijo_de_fila(a) + _CUERPOS[a.codigo](a)


def nota(n: Nota) -> str:
    """Texto legible de una nota informativa (FR-001-21): «Columnas no usadas: …»."""
    if n.codigo != COLUMNAS_NO_USADAS:
        raise KeyError(n.codigo)
    columnas = ", ".join(_como_tupla(n.datos.get("columnas")))
    return _armar("nota.columnas_no_usadas", columnas=columnas)


def _lo_encontrado(valores: Sequence[str], esperados: int) -> str:
    """«no se encontró», «se encontró: «A»» o «se encontraron: «A» y «B»» (estado E4)."""
    if not valores:
        return CATALOGO["error.encontrado.ninguno" + (".varios" if esperados > 1 else "")]
    clave = "error.encontrado." + ("uno" if len(valores) == 1 else "varios")
    return _armar(clave, valores=_citar(valores))


def _frase_de_error(e: ErrorContrato) -> str:
    clave = f"error.{e.codigo}"
    if len(e.esperado) > 1 and f"{clave}.varios" in CATALOGO:
        clave += ".varios"
    return _armar(
        clave,
        esperado=_citar(e.esperado),
        encontrado=_lo_encontrado(e.encontrado, len(e.esperado)),
    )


def error_contrato(f: FalloContrato) -> str:
    """Texto del estado E4 (flujos.md §2) con todo lo esperado y lo encontrado de cada error.

    «No se pudo leer la matriz. Se esperaba …, y no se encontró / se encontraron: …. No se muestra
    ninguna cifra. Revise que el archivo sea la matriz bibliográfica del proyecto y vuelva a
    cargarlo.» Nunca trae el nombre del archivo ni filas de datos (FR-001-29).
    """
    frases = [_frase_de_error(e) for e in f.errores]
    return " ".join([CATALOGO["error.inicio"], *frases, CATALOGO["error.cierre"]])


# --------------------------------------------------------------------------------------------
# Carga de la matriz (historia 4, flujos.md §2 y §3)
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TextoMensaje:
    """Un mensaje de carga: el título y sus párrafos por separado (E2, E3, E10 y E4)."""

    titulo: str
    parrafos: tuple[str, ...]


def fijo(clave: str) -> str:
    """Un texto fijo del catálogo, sin datos (por ejemplo, `mensaje.volver` o `colofon.*`)."""
    return CATALOGO[clave]


def cabecera_corrida(ident: Identificacion, n_documentos: int) -> str:
    """«Matriz: <nombre tal como llegó>, leída el <fecha>, <n> documentos» (NFR-000-12).

    El nombre se escribe tal como llegó; nunca se deduce una versión. El plural es el del texto
    fijado en NFR-000-12.
    """
    return _armar(
        "cabecera.corte",
        nombre=ident.nombre_archivo,
        fecha=fecha(ident.fecha_lectura),
        n=n_documentos,
    )


def aviso_inactividad(minutos: int) -> str:
    """E7: «Su sesión se cerrará en <minutos> minutos por falta de actividad…» (flujos.md §2)."""
    return _armar("sesion.e7.aviso", minutos=minutos)


def rotulo_advertencias(n: int) -> str:
    """«1 advertencia de lectura» o «<n> advertencias de lectura» (desplegable de V2)."""
    if n == 1:
        return CATALOGO["avisos.advertencias.una"]
    return _armar("avisos.advertencias.varias", n=n)


def mensaje_rechazo(r: Rechazo, matriz_previa: str | None = None) -> TextoMensaje:
    """E2, E3 o E10 con título y párrafos por separado (flujos.md §2).

    El título es «No se pudo cargar el archivo» y el cuerpo es el texto de `rechazo()` sin ese
    título. Con `matriz_previa` (la cabecera corrida de la matriz que sigue abierta) agrega el
    párrafo «La matriz que tenía cargada sigue disponible con sus resultados: …». Nunca trae el
    nombre del archivo rechazado.
    """
    titulo = CATALOGO["mensaje.rechazo.titulo"]
    cuerpo = rechazo(r).removeprefix(f"{titulo}. ")
    parrafos = [cuerpo]
    if matriz_previa is not None:
        parrafos.append(_armar("mensaje.sigue_disponible", cabecera=matriz_previa))
    return TextoMensaje(titulo, tuple(parrafos))


def mensaje_error_contrato(f: FalloContrato, sesion_terminada: bool) -> TextoMensaje:
    """E4 con título y párrafos por separado (flujos.md §2).

    Párrafos: lo esperado y lo encontrado de cada error; el cierre («No se muestra ninguna cifra.
    Revise …»); y, si `sesion_terminada` (había una matriz cargada), «La herramienta borró todo…».
    Nunca trae el nombre del archivo ni filas de datos (FR-001-29).
    """
    frases = " ".join(_frase_de_error(e) for e in f.errores)
    parrafos = [frases, CATALOGO["error.cierre"]]
    if sesion_terminada:
        parrafos.append(CATALOGO["mensaje.e4.borro_todo"])
    clave = "mensaje.e4.titulo.previa" if sesion_terminada else "mensaje.e4.titulo"
    return TextoMensaje(CATALOGO[clave], tuple(parrafos))


# --------------------------------------------------------------------------------------------
# Resultado de la verificación (historia 3, F-001-3)
# --------------------------------------------------------------------------------------------

_MAXIMO_DE_CELDAS: Final = 10
"""Cuántas celdas nombra el texto de una tabla que difiere; las demás se cuentan."""


@dataclass(frozen=True, slots=True)
class TextoVerificacion:
    """El texto de F-001-3: el resultado y el mensaje completo para el equipo."""

    resultado: Literal["coincide", "difiere", "no verificable"]
    mensaje: str


def _unir(piezas: Sequence[str]) -> str:
    """«A», «A y B» o «A, B y C»."""
    if len(piezas) <= 1:
        return "".join(piezas)
    return f"{', '.join(piezas[:-1])} y {piezas[-1]}"


def _celdas_de(diferencias: Sequence[Diferencia]) -> str:
    """Las celdas como «Fila» con «Columna»; pasadas las diez, el resto solo se cuenta."""
    piezas = [
        _armar("verificacion.celda", fila=d.celda[0], columna=d.celda[1]) for d in diferencias
    ]
    if len(piezas) <= _MAXIMO_DE_CELDAS:
        return _unir(piezas)
    return _armar(
        "verificacion.mas_celdas",
        celdas=", ".join(piezas[:_MAXIMO_DE_CELDAS]),
        cuantas=len(piezas) - _MAXIMO_DE_CELDAS,
    )


def _referencia(ref: RefFila) -> str:
    if ref.numero is None:
        return _armar("verificacion.referencia.fila", fila=ref.fila)
    return _armar("verificacion.referencia.numero", numero=ref.numero)


def _sujeto(filas: Sequence[RefFila]) -> str:
    """«el N.º 6», «el documento de la fila 7» o «los documentos N.º 6 y N.º 9»."""
    if len(filas) == 1:
        (ref,) = filas
        if ref.numero is None:
            return _armar("verificacion.sujeto.fila", fila=ref.fila)
        return _armar("verificacion.sujeto.numero", numero=ref.numero)
    return _armar("verificacion.sujeto.varios", filas=_unir([_referencia(r) for r in filas]))


def _frase_de_causa(tabla: ResultadoTabla, causa: CausaDiferencia) -> str | None:
    """«Causa conocida: …» con las filas de todas las celdas de la tabla que tienen esa causa."""
    por_fila = {
        ref.fila: ref for d in tabla.diferencias if d.explicacion is causa for ref in d.filas
    }
    if not por_fila:
        return None
    filas = [por_fila[fila] for fila in sorted(por_fila)]
    numero = "una" if len(filas) == 1 else "varias"
    return _armar(f"verificacion.causa.{causa.value}.{numero}", sujeto=_sujeto(filas))


def _frases_de_tabla(tabla: ResultadoTabla) -> list[str]:
    """«Los conteos difieren…», cada causa conocida y, si queda alguna, las celdas sin causa."""
    frases = [
        _armar("verificacion.difiere", tabla=tabla.numero, celdas=_celdas_de(tabla.diferencias))
    ]
    for causa in CausaDiferencia:
        frase = _frase_de_causa(tabla, causa)
        if frase is not None:
            frases.append(frase)
    sin_causa = [d for d in tabla.diferencias if d.explicacion is None]
    if sin_causa:
        frases.append(_armar("verificacion.sin_causa", celdas=_celdas_de(sin_causa)))
    return frases


def _sin_numeros_guardados(v: Verificacion) -> bool:
    """Toda tabla que quedó a medias no trae ningún número ni nombre sin pareja."""
    incompletas = [a for a in v.advertencias if a.codigo == COMPARACION_INCOMPLETA]
    return bool(incompletas) and all(
        a.datos.get("comparadas") == 0 and not a.datos.get("sin_pareja") for a in incompletas
    )


def _clave_de_no_verificable(v: Verificacion) -> str:
    """Por qué no se pudo contrastar nada: hoja ausente, tablas sin reconocer, sin números..."""
    if any(a.codigo == HOJA_EGM_AUSENTE for a in v.advertencias):
        return "verificacion.no_verificable.sin_hoja"
    if all(t.numero is None for t in v.tablas):
        return "verificacion.no_verificable.sin_tablas"
    if _sin_numeros_guardados(v):
        return "verificacion.no_verificable.sin_valores"
    return "verificacion.no_verificable.incompleta"


def verificacion(v: Verificacion) -> TextoVerificacion:
    """El texto de F-001-3 para el resultado de la verificación (FR-001-18, FR-001-25).

    - Coincide: «Los conteos coinciden con la hoja EGM del archivo. Tablas verificadas: 1, 2 y 4.»
    - Difiere: «Los conteos difieren de la hoja EGM en la tabla <n>: <celdas>. Causa conocida: …»,
      con la causa de cada celda cuando se conoce.
    - No verificable: «No se pudieron contrastar los conteos con la hoja EGM del archivo, porque …»,
      sin lista de tablas verificadas.

    Solo nombra las tablas comparables, por el número de su título; nunca otra tabla de la hoja.
    """
    difieren = [t for t in v.tablas if t.estado is EstadoTabla.DIFIERE]
    partes: list[str] = []
    if difieren:
        resultado: Literal["coincide", "difiere", "no verificable"] = "difiere"
        for tabla in difieren:
            partes.extend(_frases_de_tabla(tabla))
    elif v.verificadas:
        resultado = "coincide"
        partes.append(CATALOGO["verificacion.coincide"])
    else:
        return TextoVerificacion("no verificable", CATALOGO[_clave_de_no_verificable(v)])
    partes.append(
        _armar("verificacion.tablas_verificadas", tablas=_unir([str(n) for n in v.verificadas]))
    )
    if any(t.estado is EstadoTabla.NO_VERIFICABLE for t in v.tablas):
        partes.append(CATALOGO["verificacion.parcial"])
    return TextoVerificacion(resultado, " ".join(partes))


# --------------------------------------------------------------------------------------------
# Rótulos del mapa (plan 002, historia 1, T-002-12)
# --------------------------------------------------------------------------------------------


def _con_mayuscula(texto: str) -> str:
    """El texto con su primera letra en mayúscula (el resto, tal cual)."""
    return texto[:1].upper() + texto[1:]


def _en_minuscula_inicial(nombre: str) -> str:
    """«Evaluación de impacto» → «evaluación de impacto»; una sigla («DNP…») se deja como está."""
    if len(nombre) > 1 and nombre[1].isupper():
        return nombre
    return nombre[:1].lower() + nombre[1:]


def rotulo_cajon_vacio(con_filtros: bool) -> str:
    """El rótulo de un cajón en 0: «ningún estudio registrado» (FR-002-04); con filtros activos,
    «ningún estudio registrado con los filtros activos» (FR-002-14). Nunca «no investigado»."""
    return CATALOGO["mapa.vacio.filtros" if con_filtros else "mapa.vacio.rotulo"]


def nota_cajon_vacio(con_filtros: bool) -> str:
    """La nota del cajón vacío en el margen (F-002-2): «Ningún estudio registrado. Nadie ha
    estudiado ese cruce o no se ha encontrado. Es una brecha provisional.» Con filtros activos,
    solo «Ningún estudio registrado con los filtros activos.», nunca «brecha» (FR-002-14)."""
    if con_filtros:
        return f"{_con_mayuscula(CATALOGO['mapa.vacio.filtros'])}."
    return (
        f"{_con_mayuscula(CATALOGO['mapa.vacio.rotulo'])}. "
        f"{_con_mayuscula(CATALOGO['mapa.vacio.nota'])}"
    )


def muestra_cajon_vacio(con_filtros: bool) -> str:
    """El texto de la muestra del cajón vacío en la leyenda (F-002-4): «Ningún estudio registrado:
    nadie ha estudiado ese cruce o no se ha encontrado. Es una brecha provisional.»; con filtros
    activos, «Ningún estudio registrado con los filtros activos.»."""
    if con_filtros:
        return f"{_con_mayuscula(CATALOGO['mapa.vacio.filtros'])}."
    return f"{_con_mayuscula(CATALOGO['mapa.vacio.rotulo'])}: {CATALOGO['mapa.vacio.nota']}"


def rotulo_sin_nivel() -> str:
    """«Sin nivel» (FR-002-12): el mismo valor con que el núcleo agrupa los estudios sin nivel."""
    return CATALOGO["mapa.sin_nivel"]


def aviso_mapa_sin_estudios() -> str:
    """El aviso de E5: matriz aceptada sin ningún estudio en el mapa (flujos.md §2)."""
    return CATALOGO["mapa.sin_estudios"]


def nota_tamano_maximo() -> str:
    """La nota de la leyenda cuando alguna burbuja llega al tamaño máximo (F-002-1, FR-002-02)."""
    return CATALOGO["mapa.tamano_maximo"]


def _estudios(n: int) -> str:
    """«1 estudio» o «<n> estudios»."""
    if n == 1:
        return CATALOGO["mapa.etiqueta.un_estudio"]
    return _armar("mapa.etiqueta.varios_estudios", n=n)


def _pieza_de_nivel(nombre: str, n: int, *, con_cuenta: bool) -> str:
    """«de <nivel>» (un solo nivel) o «<n> de <nivel>» (varios); «Sin nivel» se lee «sin nivel»."""
    if nombre == SIN_NIVEL:
        if con_cuenta:
            return _armar("mapa.etiqueta.cuantos_sin_nivel", n=n)
        return CATALOGO["mapa.etiqueta.sin_nivel"]
    nivel = _en_minuscula_inicial(nombre)
    if con_cuenta:
        return _armar("mapa.etiqueta.cuantos_de_nivel", n=n, nivel=nivel)
    return _armar("mapa.etiqueta.de_nivel", nivel=nivel)


def etiqueta_cajon(
    fila: str,
    columna: str,
    por_nivel: Sequence[tuple[str, int]],
    *,
    con_filtros: bool = False,
) -> str:
    """La etiqueta accesible de un cajón (F-002-1, NFR-000-10).

    `por_nivel` son los niveles con estudios del cajón y su número, en el orden de la jerarquía.
    Sin estudios: «<fila> por <columna>: ningún estudio registrado» (con filtros activos, «… con los
    filtros activos»). Con un nivel: «Acompañamiento técnico por Humano: 1 estudio, de evaluación
    de impacto». Con varios: «<fila> por <columna>: 3 estudios, 2 de evaluación de impacto y 1 de
    estudio de caso» (F-002-1).
    """
    total = sum(n for _, n in por_nivel)
    if total == 0:
        detalle = rotulo_cajon_vacio(con_filtros)
    elif len(por_nivel) == 1:
        (nombre, n) = por_nivel[0]
        detalle = f"{_estudios(n)}, {_pieza_de_nivel(nombre, n, con_cuenta=False)}"
    else:
        piezas = [_pieza_de_nivel(nombre, n, con_cuenta=True) for nombre, n in por_nivel]
        detalle = f"{_estudios(total)}, {_unir(piezas)}"
    return _armar("mapa.etiqueta.cajon", fila=fila, columna=columna, detalle=detalle)


def pendientes_del_mapa(refs: Sequence[RefFila]) -> str:
    """«6 estudios empíricos aún no entran al mapa: N.º 10, 11, 13, 15, 16 y 24. Según la regla de
    la hoja Instrucciones, un estudio empírico entra al mapa cuando tiene la intervención y al menos
    una dimensión marcada.» (F-001-2, FR-002-17).

    Los N.º van en el orden en que llegan (el del archivo); un documento sin N.º se nombra por su
    fila. Sin estudios pendientes no hay texto: `ValueError` (la vista no llama a esta función).
    """
    if not refs:
        raise ValueError("no hay estudios empíricos pendientes: no hay texto de pendientes")
    numeros = [r.numero for r in refs if r.numero is not None]
    filas = [str(r.fila) for r in refs if r.numero is None]
    quienes: list[str] = []
    if numeros:
        quienes.append(_armar("mapa.pendientes.numeros", numeros=_unir(numeros)))
    if filas:
        clave = "mapa.pendientes.filas_una" if len(filas) == 1 else "mapa.pendientes.filas_varias"
        quienes.append(_armar(clave, filas=_unir(filas)))
    datos = {"quienes": " y ".join(quienes), "regla": CATALOGO["mapa.pendientes.regla"]}
    if len(refs) == 1:
        return _armar("mapa.pendientes.uno", **datos)
    return _armar("mapa.pendientes.varios", n=len(refs), **datos)


# --------------------------------------------------------------------------------------------
# Filtros y leyenda (plan 002, historia 4, T-002-21)
# --------------------------------------------------------------------------------------------


def titulo_de_filtros(activos: int) -> str:
    """El título del bloque: «Filtros y leyenda (ningún filtro activo | 1 filtro activo | n filtros
    activos)» (F-002-4)."""
    if activos == 0:
        return CATALOGO["filtros.titulo.ninguno"]
    if activos == 1:
        return CATALOGO["filtros.titulo.uno"]
    return _armar("filtros.titulo.varios", n=activos)


def cuenta_en_el_mapa(n: int) -> str:
    """«1 estudio en el mapa» o «<n> estudios en el mapa» (también «0 estudios en el mapa»): la
    cuenta de cada entrada de la leyenda (F-002-4)."""
    if n == 1:
        return CATALOGO["filtros.cuenta.una"]
    return _armar("filtros.cuenta.varias", n=n)


def _criterio(clave: str, valores: Sequence[str]) -> str:
    """«tipo de fuente «A» y «B»»; sin ningún valor marcado, «tipo de fuente sin ningún valor
    marcado»."""
    texto = _citar(valores) if valores else CATALOGO["filtros.criterio.sin_valores"]
    return _armar(clave, valores=texto)


def resumen_de_filtros(
    *,
    tipos_fuente: Sequence[str] | None,
    metodologias: Sequence[str] | None,
    niveles: Sequence[str] | None,
    anios: tuple[int, int] | None,
    n: int,
    total: int,
) -> str:
    """La frase de resumen de los filtros aplicados (FR-002-13, F-002-4).

    Cada control es `None` si no está activo, o los valores que deja pasar (en el orden de sus
    opciones) o el rango de años. Con algún control activo: «Mostrando solo tipo de fuente
    «Territorial»; años de 2012 a 2020: 2 de 3 estudios del mapa.», con `n` estudios del mapa que
    cumplen el filtro y `total` sin filtrar. Sin ningún control activo no hay «n de N»: «Ningún
    filtro activo: el mapa muestra todos los estudios.» (US-002-4.13).
    """
    criterios: list[str] = []
    if tipos_fuente is not None:
        criterios.append(_criterio("filtros.criterio.tipo_fuente", tipos_fuente))
    if metodologias is not None:
        criterios.append(_criterio("filtros.criterio.metodologia", metodologias))
    if niveles is not None:
        criterios.append(_criterio("filtros.criterio.nivel", niveles))
    if anios is not None:
        desde, hasta = anios
        if desde == hasta:
            criterios.append(_armar("filtros.criterio.un_anio", anio=desde))
        else:
            criterios.append(_armar("filtros.criterio.anios", desde=desde, hasta=hasta))
    if not criterios:
        return CATALOGO["filtros.resumen.sin_filtros"]
    return _armar("filtros.resumen.con_filtros", criterios="; ".join(criterios), n=n, total=total)


def numero_o_fila(ref: RefFila) -> str:
    """El N.º de la matriz de un documento, o «fila <n>» si su celda de N.º está vacía (la
    trazabilidad de una cifra exportada nunca queda sin nombrar al documento)."""
    if ref.numero is not None:
        return ref.numero
    return _armar("mapa.pendientes.filas_una", filas=ref.fila)


def aviso_filtros_sin_estudios() -> str:
    """El mensaje de mapa vacío por filtros («0 de N»): orienta a quitar el filtro (P-002-22)."""
    return CATALOGO["filtros.sin_estudios"]


# --------------------------------------------------------------------------------------------
# Detalle de un cajón, ficha de estudio y definiciones (plan 002, historias 2 y 3)
# --------------------------------------------------------------------------------------------


def titulo_de_cajon(fila: str, columna: str) -> str:
    """«Acompañamiento técnico por Humano»: el título del margen y del cajón."""
    return _armar("cajon.titulo", fila=fila, columna=columna)


def anuncio_de_cajon(fila: str, columna: str) -> str:
    """«Fichas de Acompañamiento técnico por Humano abiertas en el margen» (F-002-2, paso 2)."""
    return _armar("cajon.anuncio", fila=fila, columna=columna)


def _quienes(refs: Sequence[RefFila]) -> str:
    """«N.º 7», «N.º 1, 2 y 3» o «fila 12»: un documento sin N.º se nombra por su fila."""
    numeros = [r.numero for r in refs if r.numero is not None]
    filas = [str(r.fila) for r in refs if r.numero is None]
    piezas: list[str] = []
    if numeros:
        piezas.append(_armar("cajon.numeros", numeros=_unir(numeros)))
    if filas:
        clave = "cajon.filas_una" if len(filas) == 1 else "cajon.filas_varias"
        piezas.append(_armar(clave, filas=_unir(filas)))
    return " y ".join(piezas)


def resumen_de_cajon(refs: Sequence[RefFila], con_filtros: bool) -> str:
    """«1 estudio: N.º 7.» o «3 estudios: N.º 1, 2 y 3.» (F-002-2, paso 3).

    Sin estudios, la nota del cajón vacío (`nota_cajon_vacio`): con filtros activos, «Ningún estudio
    registrado con los filtros activos.» y nunca «brecha» (FR-002-14).
    """
    if not refs:
        return nota_cajon_vacio(con_filtros)
    if len(refs) == 1:
        return _armar("cajon.resumen.uno", quienes=_quienes(refs))
    return _armar("cajon.resumen.varios", n=len(refs), quienes=_quienes(refs))


def rotulo_abrir_ficha(ref: RefFila) -> str:
    """«Abrir la ficha completa del N.º 7» (o, sin N.º, «… de la fila 12»)."""
    if ref.numero is not None:
        return _armar("ficha.abrir_completa.numero", numero=ref.numero)
    return _armar("ficha.abrir_completa.fila", fila=ref.fila)


def titulo_de_ficha(ref: RefFila) -> str:
    """«N.º 7» (o, sin N.º, «Fila 12»): el título de la ficha de un estudio."""
    if ref.numero is not None:
        return _armar("ficha.titulo.numero", numero=ref.numero)
    return _armar("ficha.titulo.fila", fila=ref.fila)


def rotulo_volver_al_mapa(fila: str | None = None, columna: str | None = None) -> str:
    """«Volver al mapa: Acompañamiento técnico por Humano»; sin cajón, «Volver al mapa»."""
    if fila is None or columna is None:
        return CATALOGO["ficha.volver"]
    return _armar("ficha.volver.cajon", fila=fila, columna=columna)
