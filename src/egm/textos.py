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

from egm.conclusiones import (
    ANIO_NO_RECONOCIDO_FILA,
    C4_DIMENSIONES_JUNTAS,
    C4_DIMENSIONES_NUNCA,
    C4_DIMENSIONES_SIN_ESTUDIOS,
    C4_INTERVENCIONES_JUNTAS,
    C5_ANIO,
    C5_TIPO_FUENTE,
    CAMPOS_DE_TEXTO,
    SIN_DILIGENCIAR_FILA,
    SIN_TIPO_VALIDO_FILA,
    Conclusion,
    ItemConclusion,
)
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
    Conteo,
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
    "CIFRAS_DEL_TABLERO",
    "ROTULOS",
    "TextoCampoCelda",
    "TextoCeldaConclusion",
    "TextoConclusion",
    "TextoFilaConclusion",
    "TextoMensaje",
    "TextoTablaConclusion",
    "TextoVerificacion",
    "aclaracion_estudios_distintos",
    "aclaracion_lo_que_el_mapa_no_dice",
    "advertencia",
    "anuncio_de_cajon",
    "aviso_inactividad",
    "aviso_filtros_sin_estudios",
    "aviso_mapa_sin_estudios",
    "cabecera_corrida",
    "conclusion",
    "cuenta_en_el_mapa",
    "numero_o_fila",
    "error_contrato",
    "etiqueta_cajon",
    "fecha",
    "fijo",
    "igualdad_de_lista",
    "lista_vacia",
    "mensaje_error_contrato",
    "mensaje_rechazo",
    "muestra_cajon_vacio",
    "nota",
    "nota_cajon_vacio",
    "nota_tamano_maximo",
    "numero_de_cifra",
    "pendientes_del_mapa",
    "rechazo",
    "resumen_de_filtros",
    "resumen_de_filtros_del_tablero",
    "rotulo_de_cifra",
    "titulo_de_lista_de_cifra",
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
            "el año no se reconoce como número. El documento se cuenta igual."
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
            "abrir un cajón o la definición de una columna. En pantallas angostas, el mapa "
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
            "Todavía no hay estudios registrados en el mapa. Las filas y columnas son las de la "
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
        # --- Tablero (plan 003, historia 1; flujos.md F-003-1): título, cifras clave y su lista.
        "tablero.titulo": "Tablero de conclusiones",
        "tablero.cifras.titulo": "Cifras clave",
        "tablero.mapa.titulo": "Mapa",
        "navegacion.mapa": "Mapa",
        "navegacion.tablero": "Tablero",
        "tablero.cifra.documentos.una": "documento",
        "tablero.cifra.documentos.varias": "documentos",
        "tablero.cifra.empiricos.una": "estudio empírico registrado",
        "tablero.cifra.empiricos.varias": "estudios empíricos registrados",
        "tablero.cifra.mapa.una": "estudio en el mapa",
        "tablero.cifra.mapa.varias": "estudios en el mapa",
        "tablero.cifra.con.una": "celda con estudios, de %(total)s",
        "tablero.cifra.con.varias": "celdas con estudios, de %(total)s",
        "tablero.cifra.sin.una": "celda sin ningún estudio registrado, de %(total)s",
        "tablero.cifra.sin.varias": "celdas sin ningún estudio registrado, de %(total)s",
        "tablero.cifra.pendientes.una": "estudio empírico que aún no entra al mapa",
        "tablero.cifra.pendientes.varias": "estudios empíricos que aún no entran al mapa",
        "tablero.lista.igualdad": "La lista tiene %(n)s N.º, igual que la cifra.",
        "tablero.lista.igualdad.con.una": (
            "La cifra cuenta celdas, no estudios: un mismo estudio puede ocupar varias celdas. "
            "Todas estas celdas las ocupa 1 estudio, el de la lista."
        ),
        "tablero.lista.igualdad.con.varias": (
            "La cifra cuenta celdas, no estudios: un mismo estudio puede ocupar varias celdas. "
            "La lista tiene los N.º de los %(n)s estudios que ocupan estas celdas."
        ),
        "tablero.lista.igualdad.con.ninguno": (
            "La cifra cuenta celdas, no estudios. Ninguna celda tiene un estudio registrado."
        ),
        "tablero.lista.igualdad.sin.una": (
            "La cifra cuenta celdas, no estudios: un mismo estudio puede ocupar varias celdas. "
            "Se revisó 1 estudio del mapa, el de la lista, y no ocupa ninguna de estas celdas."
        ),
        "tablero.lista.igualdad.sin.varias": (
            "La cifra cuenta celdas, no estudios: un mismo estudio puede ocupar varias celdas. "
            "Se revisaron los %(n)s estudios del mapa de la lista, y ninguno ocupa estas celdas."
        ),
        "tablero.lista.igualdad.sin.ninguno": (
            "La cifra cuenta celdas, no estudios. Todavía no hay estudios registrados en el mapa."
        ),
        "tablero.lista.vacia": "Ningún estudio en esta cifra.",
        "tablero.lista.vacia.documentos": "Ningún documento en esta cifra.",
        # === Tablero, historia 4 (T-003-32): aclaraciones de confianza (FR-003-18, FR-003-19) ===
        "tablero.aclaracion.celdas.una": "La celda con estudios",
        "tablero.aclaracion.celdas.varias": "Las %(celdas)s celdas con estudios",
        "tablero.aclaracion.verbo.una": "proviene",
        "tablero.aclaracion.verbo.varias": "provienen",
        "tablero.aclaracion.estudios.uno": "1 estudio",
        "tablero.aclaracion.estudios.varios": "%(estudios)s estudios distintos",
        "tablero.aclaracion.estudios_distintos": (
            "%(celdas)s %(verbo)s de %(estudios)s (%(lista)s). "
            "Un mismo estudio puede ocupar varias celdas."
        ),
        "tablero.aclaracion.mapa_no_dice": (
            "El mapa indica dónde hay evidencia y dónde falta; no indica qué ayuda funciona."
        ),
        # === Fin del bloque de la historia 4 ===
        # === Tablero, historia 2 parte A (T-003-25): conclusiones 1 a 3 (FR-003-05, FR-003-11) ===
        "tablero.conclusiones.titulo": "Lo que dicen los datos",
        "tablero.revisados.uno": "Se revisó 1 estudio del mapa.",
        "tablero.revisados.varios": "Se revisaron %(n)s estudios del mapa.",
        "tablero.revisados.ninguno": (
            "No se revisó ningún estudio: todavía no hay estudios registrados en el mapa."
        ),
        "tablero.nota.revisados.uno": "Se revisó 1 estudio del mapa: %(quienes)s.",
        "tablero.nota.revisados.varios": "Se revisaron %(n)s estudios del mapa: %(quienes)s.",
        "tablero.nota.revisados.ninguno": "No se revisó ningún estudio del mapa.",
        "tablero.cruces.uno": "Ver el cruce",
        "tablero.cruces.varios": "Ver los %(n)s cruces",
        "tablero.c1.titulo": "Cruces sin ningún estudio registrado",
        "tablero.c1.con.una": (
            "%(n)s de %(total)s cruces no tiene ningún estudio registrado en la matriz leída el "
            "%(fecha)s. Es una brecha provisional: puede que nadie haya estudiado ese cruce o que "
            "el estudio aún no se haya encontrado."
        ),
        "tablero.c1.con.varias": (
            "%(n)s de %(total)s cruces no tienen ningún estudio registrado en la matriz leída el "
            "%(fecha)s. Son brechas provisionales: puede que nadie haya estudiado esos cruces o "
            "que el estudio aún no se haya encontrado."
        ),
        "tablero.c1.sin": (
            "Ningún cruce está sin estudios registrados en la matriz leída el %(fecha)s. "
        ),
        "tablero.c2.titulo": "Cruces con estudios y sin evaluación de impacto",
        "tablero.c2.con.una": (
            "1 cruce con estudios no tiene ninguna evaluación de impacto registrada."
        ),
        "tablero.c2.con.varias": (
            "%(n)s cruces con estudios no tienen ninguna evaluación de impacto registrada."
        ),
        "tablero.c2.cruce": (
            "%(cruce)s: %(estudios)s (%(quienes)s), ninguno es evaluación de impacto; %(niveles)s."
        ),
        "tablero.c2.sin": (
            "Ningún cruce está en esa situación: todos los cruces con estudios tienen al menos "
            "una evaluación de impacto registrada. "
        ),
        "tablero.c2.no_disponible": (
            "No disponible con esta matriz: esta conclusión necesita el nivel "
            "«Evaluación de impacto»."
        ),
        "tablero.c2.nota.una": "Estos cruces los ocupa 1 estudio: %(quienes)s.",
        "tablero.c2.nota.varias": "Estos cruces los ocupan %(n)s estudios: %(quienes)s.",
        "tablero.c3.titulo": "Enfoque de género o diferencial por intervención",
        "tablero.c3.con": (
            "Sobre los estudios del mapa, la tabla muestra de cada intervención cuántos "
            "estudios incorporan el enfoque de género o diferencial."
        ),
        "tablero.c3.leyenda": (
            "Enfoque de género o diferencial por intervención, sobre los estudios del mapa"
        ),
        "tablero.c3.col.intervencion": "Intervención",
        "tablero.c3.col.estudios": "Estudios",
        "tablero.c3.col.si": "Lo incorporan",
        "tablero.c3.col.parcial": "De forma parcial",
        "tablero.c3.col.no": "No lo incorporan",
        "tablero.c3.col.sin_clasificar": "Sin clasificar",
        "tablero.c3.col.sin_diligenciar": "Sin diligenciar",
        "tablero.c3.fila.vacia": "ningún estudio registrado",
        "tablero.c3.lectura": (
            "«Sin clasificar» agrupa los estudios cuyo texto de enfoque no empieza por Sí, No "
            "ni Parcial: la herramienta no deduce la categoría del resto del texto. «Sin "
            "diligenciar» agrupa los estudios que no traen texto de enfoque."
        ),
        "tablero.c3.sin": (
            "Todavía no hay estudios registrados en el mapa: no hay enfoque que mostrar."
        ),
        "tablero.lista.cruces.cuenta": (
            "El número cuenta cruces, no estudios: un mismo estudio puede ocupar varios cruces."
        ),
        "tablero.c1.lista.una": (
            "Se revisó 1 estudio del mapa, el de la lista, y no ocupa ninguno de estos cruces."
        ),
        "tablero.c1.lista.varias": (
            "Se revisaron los %(n)s estudios del mapa de la lista, y ninguno ocupa estos cruces."
        ),
        "tablero.c2.lista.una": "Todos estos cruces los ocupa 1 estudio, el de la lista.",
        "tablero.c2.lista.varias": (
            "La lista tiene los N.º de los %(n)s estudios que ocupan estos cruces."
        ),
        "tablero.lista.revisados": (
            "La lista tiene %(n)s N.º: los estudios del mapa que se revisaron."
        ),
        "tablero.lista.revisados.ninguno": "Todavía no hay estudios registrados en el mapa.",
        "tablero.lista.titulo.revisados.uno": "1 estudio revisado",
        "tablero.lista.titulo.revisados.varios": "%(n)s estudios revisados",
        "tablero.lista.titulo.cruces.uno": "1 estudio en estos cruces",
        "tablero.lista.titulo.cruces.varios": "%(n)s estudios en estos cruces",
        "tablero.lista.conclusion.vacia": "Ningún estudio registrado en esta conclusión.",
        # === Fin del bloque de las conclusiones 1 a 3 ===
        # === Tablero, historia 2 parte B (T-003-47): conclusiones 4 a 6 (FR-003-08 a FR-003-12) ===
        "tablero.c4.titulo": "Qué aparece junto",
        "tablero.c4.juntas.una": (
            "1 estudio (%(quienes)s) analiza %(primero)s junto con %(segundo)s."
        ),
        "tablero.c4.juntas.varias": (
            "%(n)s estudios (%(quienes)s) analizan %(primero)s junto con %(segundo)s."
        ),
        "tablero.c4.ninguna_interv": (
            "Ningún estudio registrado analiza dos intervenciones a la vez."
        ),
        "tablero.c4.dim.una": "%(dimensiones)s se miden juntas en 1 estudio (%(quienes)s).",
        "tablero.c4.dim.varias": (
            "%(dimensiones)s se miden juntas en %(n)s estudios (%(quienes)s)."
        ),
        "tablero.c4.ninguna_dim": "Ningún estudio registrado marca dos o más dimensiones a la vez.",
        "tablero.c4.nunca": ("Ningún estudio registrado mide juntas estas dimensiones: %(pares)s."),
        "tablero.c4.nunca.par": "%(a)s con %(b)s",
        "tablero.c4.sin_estudios.una": (
            "%(dimensiones)s no se mide en ningún estudio registrado del mapa, ni sola ni junto "
            "con otras. Esto se refiere solo a los estudios registrados en la matriz."
        ),
        "tablero.c4.sin_estudios.varias": (
            "%(dimensiones)s no se miden en ningún estudio registrado del mapa, ni solas ni junto "
            "con otras. Esto se refiere solo a los estudios registrados en la matriz."
        ),
        "tablero.c4.sin": (
            "Todavía no hay estudios registrados en el mapa: no hay nada que mostrar sobre lo que "
            "aparece junto."
        ),
        "tablero.c5.titulo": "Composición de las fuentes",
        "tablero.c5.docs.uno": "La matriz tiene 1 documento.",
        "tablero.c5.docs.varios": "La matriz tiene %(n)s documentos.",
        "tablero.c5.fuente.ninguno": "Todos los documentos tienen el tipo de fuente diligenciado.",
        "tablero.c5.fuente.uno": "1 no tiene el tipo de fuente diligenciado (%(quienes)s).",
        "tablero.c5.fuente.varios": (
            "%(n)s no tienen el tipo de fuente diligenciado (%(quienes)s)."
        ),
        "tablero.c5.anios.rango": (
            "Los años van de %(desde)s a %(hasta)s; el más reciente es de %(hasta)s."
        ),
        "tablero.c5.anios.uno": "Todos los años reconocidos son de %(anio)s.",
        "tablero.c5.anios.ninguno": "Ningún documento tiene un año reconocido.",
        "tablero.c5.leyenda.tipo_documento": "Tipo de documento",
        "tablero.c5.leyenda.tipo_fuente": "Tipo de fuente",
        "tablero.c5.leyenda.metodologia": "Metodología",
        "tablero.c5.leyenda.anio": "Año",
        "tablero.c5.fila.sin_diligenciar": "Sin diligenciar",
        "tablero.c5.fila.sin_dato": "Sin dato",
        "tablero.c5.lectura": (
            "«Sin diligenciar» agrupa los documentos que no traen ese dato en la matriz. "
            "Cada documento cuenta una sola vez en cada tabla."
        ),
        "tablero.c5.sin": "Todavía no hay documentos en la matriz.",
        "tablero.c5.nota.uno": "Se revisó 1 documento.",
        "tablero.c5.nota.varios": "Se revisaron %(n)s documentos.",
        "tablero.c5.nota.ninguno": "No se revisó ningún documento.",
        "tablero.c5.lista": "La lista tiene %(n)s N.º: los documentos de la matriz.",
        "tablero.c5.lista.ninguno": "Todavía no hay documentos en la matriz.",
        "tablero.c5.lista.vacia": "Ningún documento en esta conclusión.",
        "tablero.lista.titulo.documentos.uno": "1 documento",
        "tablero.lista.titulo.documentos.varios": "%(n)s documentos",
        "tablero.c6.titulo": "Indicadores, vacíos y limitaciones, reunidos por celda",
        "tablero.c6.con.una": "1 celda tiene al menos un estudio registrado.",
        "tablero.c6.con.varias": "%(n)s celdas tienen al menos un estudio registrado.",
        "tablero.c6.tal_cual": (
            "Los textos van tal como están en la matriz, sin resumir ni interpretar."
        ),
        "tablero.c6.sin": (
            "Todavía no hay estudios registrados en el mapa: no hay textos que reunir."
        ),
        "tablero.c6.celda": "%(cruce)s: %(estudios)s (%(quienes)s)",
        "tablero.c6.texto.rotulo": "%(campo)s, %(quien)s",
        "tablero.c6.sin_diligenciar": "sin diligenciar",
        "tablero.c6.nota.una": "Estas celdas las ocupa 1 estudio: %(quienes)s.",
        "tablero.c6.nota.varias": "Estas celdas las ocupan %(n)s estudios: %(quienes)s.",
        "tablero.lista.celdas.cuenta": (
            "El número cuenta celdas, no estudios: un mismo estudio puede ocupar varias celdas."
        ),
        "tablero.c6.lista.una": "Todas estas celdas las ocupa 1 estudio, el de la lista.",
        "tablero.c6.lista.varias": (
            "La lista tiene los N.º de los %(n)s estudios que ocupan estas celdas."
        ),
        "tablero.lista.titulo.celdas.uno": "1 estudio en estas celdas",
        "tablero.lista.titulo.celdas.varios": "%(n)s estudios en estas celdas",
        # === Fin del bloque de las conclusiones 4 a 6 ===
        # === Tablero, historia 3 (T-003-55): variantes con filtro activo (FR-003-14 a FR-003-16).
        # Las claves terminan en «.filtro» y no dicen «brecha» ni «no investigado» (NFR-000-08).
        "tablero.cifra.n_de_n": "%(n)s de %(total)s",
        "tablero.cifra.sin.una.filtro": (
            "celda sin ningún estudio registrado con los filtros activos, de %(total)s"
        ),
        "tablero.cifra.sin.varias.filtro": (
            "celdas sin ningún estudio registrado con los filtros activos, de %(total)s"
        ),
        "tablero.filtros.resumen": (
            "Mostrando solo %(criterios)s: %(n)s de %(total)s estudios del mapa; documentos: "
            "%(docs)s de %(totaldocs)s."
        ),
        "tablero.filtros.resumen.sin_filtros": (
            "Ningún filtro activo: el tablero muestra todos los estudios y documentos."
        ),
        "tablero.lista.igualdad.con.ninguno.filtro": (
            "La cifra cuenta celdas, no estudios. Ninguna celda tiene un estudio registrado con "
            "los filtros activos."
        ),
        "tablero.lista.igualdad.sin.ninguno.filtro": (
            "La cifra cuenta celdas, no estudios. Ningún estudio cumple estos filtros."
        ),
        "tablero.lista.vacia.filtro": "Ningún estudio de esta cifra cumple estos filtros.",
        "tablero.lista.vacia.documentos.filtro": (
            "Ningún documento de esta cifra cumple estos filtros."
        ),
        "tablero.sin_estudios_filtro": "Ningún estudio cumple estos filtros.",
        "tablero.sin_estudios_filtro.documentos": "Ningún documento cumple estos filtros.",
        "tablero.revisados.uno.filtro": "Se revisó 1 estudio del mapa que cumple los filtros.",
        "tablero.revisados.varios.filtro": (
            "Se revisaron %(n)s estudios del mapa que cumplen los filtros."
        ),
        "tablero.nota.revisados.uno.filtro": (
            "Se revisó 1 estudio del mapa que cumple los filtros: %(quienes)s."
        ),
        "tablero.nota.revisados.varios.filtro": (
            "Se revisaron %(n)s estudios del mapa que cumplen los filtros: %(quienes)s."
        ),
        "tablero.nota.revisados.ninguno.filtro": (
            "No se revisó ningún estudio: ningún estudio del mapa cumple los filtros."
        ),
        "tablero.c1.con.una.filtro": (
            "%(n)s de %(total)s cruces no tiene ningún estudio registrado con los filtros "
            "activos, en la matriz leída el %(fecha)s. Esto describe solo los estudios que "
            "cumplen los filtros."
        ),
        "tablero.c1.con.varias.filtro": (
            "%(n)s de %(total)s cruces no tienen ningún estudio registrado con los filtros "
            "activos, en la matriz leída el %(fecha)s. Esto describe solo los estudios que "
            "cumplen los filtros."
        ),
        "tablero.c1.sin.filtro": (
            "Ningún cruce está sin estudios registrados con los filtros activos, en la matriz "
            "leída el %(fecha)s. "
        ),
        "tablero.c2.con.una.filtro": (
            "Con los filtros activos, 1 cruce con estudios no tiene ninguna evaluación de impacto "
            "registrada."
        ),
        "tablero.c2.con.varias.filtro": (
            "Con los filtros activos, %(n)s cruces con estudios no tienen ninguna evaluación de "
            "impacto registrada."
        ),
        "tablero.c2.sin.filtro": (
            "Con los filtros activos, ningún cruce está en esa situación: todos los cruces con "
            "estudios tienen al menos una evaluación de impacto registrada. "
        ),
        "tablero.c3.con.filtro": (
            "Sobre los estudios del mapa que cumplen los filtros, la tabla muestra de cada "
            "intervención cuántos estudios incorporan el enfoque de género o diferencial."
        ),
        "tablero.c3.leyenda.filtro": (
            "Enfoque de género o diferencial por intervención, sobre los estudios del mapa que "
            "cumplen los filtros"
        ),
        "tablero.c3.fila.vacia.filtro": "ningún estudio registrado con los filtros activos",
        "tablero.c4.juntas.una.filtro": (
            "Con los filtros activos, 1 estudio (%(quienes)s) analiza %(primero)s junto con "
            "%(segundo)s."
        ),
        "tablero.c4.juntas.varias.filtro": (
            "Con los filtros activos, %(n)s estudios (%(quienes)s) analizan %(primero)s junto con "
            "%(segundo)s."
        ),
        "tablero.c4.ninguna_interv.filtro": (
            "Ningún estudio registrado con los filtros activos analiza dos intervenciones a la vez."
        ),
        "tablero.c4.dim.una.filtro": (
            "Con los filtros activos, %(dimensiones)s se miden juntas en 1 estudio (%(quienes)s)."
        ),
        "tablero.c4.dim.varias.filtro": (
            "Con los filtros activos, %(dimensiones)s se miden juntas en %(n)s estudios "
            "(%(quienes)s)."
        ),
        "tablero.c4.ninguna_dim.filtro": (
            "Ningún estudio registrado con los filtros activos marca dos o más dimensiones a la "
            "vez."
        ),
        "tablero.c4.nunca.filtro": (
            "Con los filtros activos, ningún estudio registrado mide juntas estas dimensiones: "
            "%(pares)s. Esto se refiere solo a los estudios registrados que cumplen los filtros."
        ),
        "tablero.c4.sin_estudios.una.filtro": (
            "Con los filtros activos, %(dimensiones)s no se mide en ningún estudio registrado "
            "del mapa, ni sola ni junto con otras. Esto se refiere solo a los estudios "
            "registrados que cumplen los filtros."
        ),
        "tablero.c4.sin_estudios.varias.filtro": (
            "Con los filtros activos, %(dimensiones)s no se miden en ningún estudio registrado "
            "del mapa, ni solas ni junto con otras. Esto se refiere solo a los estudios "
            "registrados que cumplen los filtros."
        ),
        "tablero.c5.docs.uno.filtro": "Con los filtros activos, queda 1 documento de la matriz.",
        "tablero.c5.docs.varios.filtro": (
            "Con los filtros activos, quedan %(n)s documentos de la matriz."
        ),
        "tablero.c5.nota.uno.filtro": "Se revisó 1 documento que cumple los filtros.",
        "tablero.c5.nota.varios.filtro": "Se revisaron %(n)s documentos que cumplen los filtros.",
        "tablero.c5.lista.filtro": (
            "La lista tiene %(n)s N.º: los documentos de la matriz que cumplen los filtros."
        ),
        "tablero.c6.con.una.filtro": (
            "Con los filtros activos, 1 celda tiene al menos un estudio registrado."
        ),
        "tablero.c6.con.varias.filtro": (
            "Con los filtros activos, %(n)s celdas tienen al menos un estudio registrado."
        ),
        "tablero.lista.revisados.filtro": (
            "La lista tiene %(n)s N.º: los estudios del mapa que se revisaron con los filtros "
            "activos."
        ),
        "tablero.c1.lista.una.filtro": (
            "Se revisó 1 estudio del mapa que cumple los filtros, el de la lista, y no ocupa "
            "ninguno de estos cruces."
        ),
        "tablero.c1.lista.varias.filtro": (
            "Se revisaron los %(n)s estudios del mapa que cumplen los filtros, los de la lista, "
            "y ninguno ocupa estos cruces."
        ),
        # === Fin del bloque de las variantes con filtro ===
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


def _criterios(
    tipos_fuente: Sequence[str] | None,
    metodologias: Sequence[str] | None,
    niveles: Sequence[str] | None,
    anios: tuple[int, int] | None,
) -> list[str]:
    """Una frase por cada control activo, en el orden de los controles."""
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
    return criterios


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
    criterios = _criterios(tipos_fuente, metodologias, niveles, anios)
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


# --------------------------------------------------------------------------------------------
# Tablero: cifras clave y su lista (plan 003, historia 1, T-003-14)
# --------------------------------------------------------------------------------------------

CIFRAS_DEL_TABLERO: Final = ("documentos", "empiricos", "mapa", "con", "sin", "pendientes")
"""Las seis cifras clave, en el orden del boceto y de F-003-1; su posición es la de la URL."""


def _clave(clave: str, filtro: bool) -> str:
    """La variante con filtro de una plantilla (`<clave>.filtro`) si hay filtro y existe."""
    variante = f"{clave}.filtro"
    return variante if filtro and variante in CATALOGO else clave


def _t(clave: str, filtro: bool = False, **datos: object) -> str:
    """La plantilla del catálogo (su variante con filtro, si corresponde) con sus datos."""
    return _armar(_clave(clave, filtro), **datos)


def rotulo_de_cifra(
    cifra: str, n: int, total_celdas: int = 0, *, filtro_activo: bool = False
) -> str:
    """El rótulo de una cifra clave, sin su número: «estudios empíricos registrados» (FR-003-01).

    `cifra` es uno de `CIFRAS_DEL_TABLERO`; con `n = 1`, el singular. Las cifras de celdas
    nombran el total de celdas del archivo (`total_celdas`): «celdas con estudios, de 48». Con
    filtro activo, la cifra de celdas en 0 dice «sin ningún estudio registrado con los filtros
    activos» (FR-003-15).
    """
    clave = f"tablero.cifra.{cifra}." + ("una" if n == 1 else "varias")
    return _t(clave, filtro_activo, total=total_celdas)


def numero_de_cifra(n: int, total: int, *, filtro_activo: bool = False) -> str:
    """Lo que se lee en grande: «7»; con filtro activo, «n de N» (FR-003-14)."""
    if filtro_activo:
        return _armar("tablero.cifra.n_de_n", n=n, total=total)
    return str(n)


def titulo_de_lista_de_cifra(
    cifra: str, n: int, total_celdas: int = 0, *, filtro_activo: bool = False
) -> str:
    """El título del margen con la lista de una cifra: «7 estudios empíricos registrados»."""
    return f"{n} {rotulo_de_cifra(cifra, n, total_celdas, filtro_activo=filtro_activo)}"


def igualdad_de_lista(cifra: str, n: int, *, filtro_activo: bool = False) -> str:
    """La frase entre la lista y la cifra (F-003-1; FR-003-18).

    Cifras de documentos o de estudios: «La lista tiene 7 N.º, igual que la cifra.». Las de celdas
    cuentan celdas y no estudios, y lo dicen, porque un estudio puede ocupar varias celdas. Con
    filtro activo y sin estudios, dice que ningún estudio cumple los filtros.
    """
    if cifra in ("con", "sin"):
        variante = "ninguno" if n == 0 else "una" if n == 1 else "varias"
        return _t(f"tablero.lista.igualdad.{cifra}.{variante}", filtro_activo, n=n)
    return _armar("tablero.lista.igualdad", n=n)


def lista_vacia(cifra: str, *, filtro_activo: bool = False) -> str:
    """La frase de una lista vacía: «documento» en la cifra de documentos; si no, «estudio»."""
    if cifra == "documentos":
        return _t("tablero.lista.vacia.documentos", filtro_activo)
    return _t("tablero.lista.vacia", filtro_activo)


def resumen_de_filtros_del_tablero(
    *,
    tipos_fuente: Sequence[str] | None,
    metodologias: Sequence[str] | None,
    niveles: Sequence[str] | None,
    anios: tuple[int, int] | None,
    n: int,
    total: int,
    documentos: int,
    total_documentos: int,
) -> str:
    """El resumen de los filtros en el tablero: «n de N» de estudios del mapa y de documentos.

    Igual que `resumen_de_filtros`, con los documentos que cumplen el filtro (FR-003-14). Sin
    ningún control activo no hay «n de N» (US-002-4.13).
    """
    criterios = _criterios(tipos_fuente, metodologias, niveles, anios)
    if not criterios:
        return CATALOGO["tablero.filtros.resumen.sin_filtros"]
    return _armar(
        "tablero.filtros.resumen",
        criterios="; ".join(criterios),
        n=n,
        total=total,
        docs=documentos,
        totaldocs=total_documentos,
    )


# --------------------------------------------------------------------------------------------
# Tablero, historia 4: aclaraciones de confianza (plan 003, T-003-32)
# --------------------------------------------------------------------------------------------


def aclaracion_estudios_distintos(celdas: int, estudios: Sequence[RefFila]) -> str | None:
    """«Las 6 celdas con estudios provienen de 1 estudio (N.º 7). Un mismo estudio puede ocupar
    varias celdas.» (FR-003-18). `celdas` son las celdas con estudios y `estudios`, los estudios
    distintos que las ocupan; sin celdas con estudios no hay aclaración que dar (`None`).
    """
    if celdas == 0:
        return None
    una = celdas == 1
    solo = len(estudios) == 1
    return _armar(
        "tablero.aclaracion.estudios_distintos",
        celdas=_armar("tablero.aclaracion.celdas." + ("una" if una else "varias"), celdas=celdas),
        verbo=CATALOGO["tablero.aclaracion.verbo." + ("una" if una else "varias")],
        estudios=_armar(
            "tablero.aclaracion.estudios." + ("uno" if solo else "varios"), estudios=len(estudios)
        ),
        lista=_unir([_referencia(r) for r in estudios]),
    )


def aclaracion_lo_que_el_mapa_no_dice() -> str:
    """Que el mapa muestra dónde hay evidencia y dónde falta, no qué ayuda funciona (FR-003-19)."""
    return CATALOGO["tablero.aclaracion.mapa_no_dice"]


# --------------------------------------------------------------------------------------------
# Tablero, historia 2 parte A: conclusiones 1 a 3 (plan 003, T-003-25)
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TextoFilaConclusion:
    """Una fila de la tabla de una conclusión: su rótulo, sus celdas ya escritas o `vacia`."""

    rotulo: str
    celdas: tuple[str, ...]
    vacia: str | None


@dataclass(frozen=True, slots=True)
class TextoTablaConclusion:
    """La tabla de una conclusión (la 3), toda en texto."""

    leyenda: str
    leyenda_oculta: bool
    columnas: tuple[str, ...]
    filas: tuple[TextoFilaConclusion, ...]


@dataclass(frozen=True, slots=True)
class TextoCampoCelda:
    """Un texto de la conclusión 6: su rótulo, el texto tal cual y el rótulo del campo vacío.

    `texto` es `None` cuando el campo está vacío; entonces solo se muestra `vacio` (NC-P003-4).
    """

    rotulo: str
    texto: str | None
    vacio: str


@dataclass(frozen=True, slots=True)
class TextoCeldaConclusion:
    """Una celda con estudios de la conclusión 6: su resumen y los textos de sus estudios."""

    resumen: str
    textos: tuple[TextoCampoCelda, ...]


@dataclass(frozen=True, slots=True)
class TextoConclusion:
    """Los textos de una conclusión: lo que la vista dibuja, sin cálculo (arquitectura M10)."""

    titulo: str
    parrafos: tuple[str, ...]
    cruces_titulo: str | None
    cruces: tuple[str, ...]
    tabla: TextoTablaConclusion | None
    notas_de_lectura: tuple[str, ...]
    nota: str | None
    """La nota al margen; `None` cuando la conclusión no está disponible."""
    titulo_lista: str
    frase_lista: str
    """La frase entre la lista y el número (COR-032 en las conclusiones 1, 2 y 6)."""
    lista_vacia: str
    tablas: tuple[TextoTablaConclusion, ...] = ()
    """Las cuatro tablas de la conclusión 5; la conclusión 3 usa `tabla`."""
    celdas: tuple[TextoCeldaConclusion, ...] = ()
    """Las celdas de la conclusión 6, una por celda con estudios."""


def _frase_de_revisados(n: int, filtro: bool = False) -> str:
    if n == 0:
        return CATALOGO["tablero.revisados.ninguno"]
    if n == 1:
        return _t("tablero.revisados.uno", filtro)
    return _t("tablero.revisados.varios", filtro, n=n)


def _nota_de_revisados(refs: Sequence[RefFila], filtro: bool = False) -> str:
    if not refs:
        return _t("tablero.nota.revisados.ninguno", filtro)
    if len(refs) == 1:
        return _t("tablero.nota.revisados.uno", filtro, quienes=_quienes(refs))
    return _t("tablero.nota.revisados.varios", filtro, n=len(refs), quienes=_quienes(refs))


def _nota_de_documentos(n: int, filtro: bool = False) -> str:
    if n == 0:
        return CATALOGO["tablero.c5.nota.ninguno"]
    if n == 1:
        return _t("tablero.c5.nota.uno", filtro)
    return _t("tablero.c5.nota.varios", filtro, n=n)


def _titulo_de_cruces(n: int) -> str:
    if n == 1:
        return CATALOGO["tablero.cruces.uno"]
    return _armar("tablero.cruces.varios", n=n)


def _celda_de_estudios(refs: Sequence[RefFila]) -> str:
    """«0» o «1 (N.º 7)»: el conteo con los N.º que lo producen."""
    if not refs:
        return "0"
    return f"{len(refs)} ({_quienes(refs)})"


def _cruce(par: tuple[str, str]) -> str:
    return titulo_de_cajon(par[0], par[1])


def _linea_del_cruce(item: ItemConclusion) -> str:
    if item.cruce is None:
        raise ValueError("el renglón de la conclusión 2 no trae su cruce")
    niveles = [
        f"{_pieza_de_nivel(nombre, conteo.valor, con_cuenta=True)} ({_quienes(conteo.filas)})"
        for nombre, conteo in item.por_nivel
        if conteo.valor
    ]
    return _armar(
        "tablero.c2.cruce",
        cruce=_cruce(item.cruce),
        estudios=_estudios(item.conteo.valor),
        quienes=_quienes(item.conteo.filas),
        niveles=_unir(niveles),
    )


def _tabla_de_enfoque(c: Conclusion, filtro: bool = False) -> TextoTablaConclusion:
    categorias = ("si", "parcial", "no", "sin_clasificar", "sin_diligenciar")
    columnas = (
        CATALOGO["tablero.c3.col.intervencion"],
        CATALOGO["tablero.c3.col.estudios"],
        *(CATALOGO[f"tablero.c3.col.{nombre}"] for nombre in categorias),
    )
    filas = tuple(
        TextoFilaConclusion(item.rotulo, (), _t("tablero.c3.fila.vacia", filtro))
        if not item.conteo.valor
        else TextoFilaConclusion(
            item.rotulo,
            (
                _celda_de_estudios(item.conteo.filas),
                *(_celda_de_estudios(conteo.filas) for _, conteo in item.por_enfoque),
            ),
            None,
        )
        for item in c.detalle
    )
    return TextoTablaConclusion(_t("tablero.c3.leyenda", filtro), True, columnas, filas)


def _frase_de_lista(c: Conclusion, n: int, filtro: bool = False) -> str:
    """La frase entre la lista y el número (F-003-2; COR-032 en las conclusiones 1, 2 y 6)."""
    if c.numero in (1, 2, 6) and c.caso == "con_casos":
        palabra = "celdas" if c.numero == 6 else "cruces"
        variante = "una" if n == 1 else "varias"
        segunda = _t(f"tablero.c{c.numero}.lista.{variante}", filtro, n=n)
        return f"{CATALOGO[f'tablero.lista.{palabra}.cuenta']} {segunda}"
    if c.numero == 5:
        if n == 0:
            return CATALOGO["tablero.c5.lista.ninguno"]
        return _t("tablero.c5.lista", filtro, n=n)
    if n == 0:
        return CATALOGO["tablero.lista.revisados.ninguno"]
    return _t("tablero.lista.revisados", filtro, n=n)


def _titulo_de_la_lista(c: Conclusion, n: int) -> str:
    if c.numero == 5:
        por = "documentos"
    elif c.caso == "con_casos" and c.numero in (2, 6):
        por = "celdas" if c.numero == 6 else "cruces"
    else:
        por = "revisados"
    return _armar(f"tablero.lista.titulo.{por}." + ("uno" if n == 1 else "varios"), n=n)


# --- Conclusiones 4 a 6 (T-003-47) ---


def _parrafos_de_la_4(c: Conclusion, filtro: bool = False) -> tuple[str, ...]:
    """Las frases de lo que aparece junto, grupos de dimensiones, nunca juntas y sin estudios."""
    juntas = [i for i in c.detalle if i.rotulo == C4_INTERVENCIONES_JUNTAS]
    grupos = [i for i in c.detalle if i.rotulo == C4_DIMENSIONES_JUNTAS]
    nunca = [i for i in c.detalle if i.rotulo == C4_DIMENSIONES_NUNCA]
    sin = [i for i in c.detalle if i.rotulo == C4_DIMENSIONES_SIN_ESTUDIOS]
    frases: list[str] = []
    for item in juntas:
        # La segunda de la pareja en el archivo va primero: así lo escribe el spec (US-003-2.5).
        a, b = item.par or ("", "")
        n = item.conteo.valor
        clave = "tablero.c4.juntas." + ("una" if n == 1 else "varias")
        frases.append(
            _t(clave, filtro, n=n, primero=b, segundo=a, quienes=_quienes(item.conteo.filas))
        )
    if not juntas:
        frases.append(_t("tablero.c4.ninguna_interv", filtro))
    for item in grupos:
        n = item.conteo.valor
        clave = "tablero.c4.dim." + ("una" if n == 1 else "varias")
        frases.append(
            _t(
                clave,
                filtro,
                n=n,
                dimensiones=_unir([d for d, _ in item.composicion]),
                quienes=_quienes(item.conteo.filas),
            )
        )
    if not grupos:
        frases.append(_t("tablero.c4.ninguna_dim", filtro))
    if nunca:
        pares = "; ".join(
            _armar("tablero.c4.nunca.par", a=i.par[0], b=i.par[1]) for i in nunca if i.par
        )
        frases.append(_t("tablero.c4.nunca", filtro, pares=pares))
    for item in sin:
        nombres = [d for d, _ in item.composicion]
        clave = "tablero.c4.sin_estudios." + ("una" if len(nombres) == 1 else "varias")
        frases.append(_t(clave, filtro, dimensiones=_unir(nombres)))
    return tuple(frases)


def _rotulo_de_fila_de_composicion(valor: str) -> str:
    if valor == SIN_DILIGENCIAR_FILA:
        return CATALOGO["tablero.c5.fila.sin_diligenciar"]
    if valor in (ANIO_NO_RECONOCIDO_FILA, SIN_TIPO_VALIDO_FILA):
        return CATALOGO["tablero.c5.fila.sin_dato"]
    return valor


def _tablas_de_la_5(c: Conclusion) -> tuple[TextoTablaConclusion, ...]:
    """Una tabla por reparto: sin encabezado, una fila por valor y una sola celda numérica."""
    return tuple(
        TextoTablaConclusion(
            CATALOGO[f"tablero.c5.leyenda.{item.rotulo}"],
            False,
            (),
            tuple(
                TextoFilaConclusion(
                    _rotulo_de_fila_de_composicion(valor), (_celda_de_estudios(conteo.filas),), None
                )
                for valor, conteo in item.composicion
            ),
        )
        for item in c.detalle
    )


def _parrafo_de_la_5(c: Conclusion, filtro: bool = False) -> str:
    """«La matriz tiene 27 documentos. 20 no tienen el tipo de fuente diligenciado. Los años…»."""
    n = c.sosten.valor
    docs = "tablero.c5.docs.uno" if n == 1 else "tablero.c5.docs.varios"
    frases = [_t(docs, filtro, n=n)]
    sin_fuente: Conteo | None = None
    anios: list[int] = []
    for item in c.detalle:
        if item.rotulo == C5_TIPO_FUENTE:
            sin_fuente = dict(item.composicion)[SIN_DILIGENCIAR_FILA]
        elif item.rotulo == C5_ANIO:
            anios = [
                int(valor)
                for valor, conteo in item.composicion
                if conteo.valor and valor not in (SIN_DILIGENCIAR_FILA, ANIO_NO_RECONOCIDO_FILA)
            ]
    if sin_fuente is None or sin_fuente.valor == 0:
        frases.append(CATALOGO["tablero.c5.fuente.ninguno"])
    else:
        clave = "tablero.c5.fuente." + ("uno" if sin_fuente.valor == 1 else "varios")
        frases.append(_armar(clave, n=sin_fuente.valor, quienes=_quienes(sin_fuente.filas)))
    if not anios:
        frases.append(CATALOGO["tablero.c5.anios.ninguno"])
    elif min(anios) == max(anios):
        frases.append(_armar("tablero.c5.anios.uno", anio=min(anios)))
    else:
        frases.append(_armar("tablero.c5.anios.rango", desde=min(anios), hasta=max(anios)))
    return " ".join(frases)


def _celdas_de_la_6(c: Conclusion) -> tuple[TextoCeldaConclusion, ...]:
    """Por celda con estudios, el resumen y los tres textos de cada estudio, tal cual."""
    rotulos = {
        "indicadores": CATALOGO["ficha.texto.indicadores"],
        "vacio": CATALOGO["ficha.texto.vacio"],
        "limitaciones": CATALOGO["ficha.texto.limitaciones"],
    }
    if [nombre for nombre, _ in CAMPOS_DE_TEXTO] != list(rotulos):
        raise ValueError("los campos de la conclusión 6 no coinciden con sus rótulos")
    vacio = CATALOGO["tablero.c6.sin_diligenciar"]
    celdas = []
    for item in c.detalle:
        if item.cruce is None:
            raise ValueError("el renglón de la conclusión 6 no trae su celda")
        resumen = _armar(
            "tablero.c6.celda",
            cruce=_cruce(item.cruce),
            estudios=_estudios(item.conteo.valor),
            quienes=_quienes(item.conteo.filas),
        )
        campos = tuple(
            TextoCampoCelda(
                _armar(
                    "tablero.c6.texto.rotulo", campo=rotulos[nombre], quien=titulo_de_ficha(ref)
                ),
                texto,
                vacio,
            )
            for ref, por_campo in item.textos
            for nombre, texto in por_campo
        )
        celdas.append(TextoCeldaConclusion(resumen, campos))
    return tuple(celdas)


def _texto_sin_estudios_del_filtro(c: Conclusion) -> TextoConclusion:
    """El texto de una conclusión que el filtro dejó sin estudios (o sin documentos, la 5)."""
    clave = "tablero.sin_estudios_filtro" + (".documentos" if c.numero == 5 else "")
    frase = CATALOGO[clave]
    nota = _nota_de_documentos(0, True) if c.numero == 5 else _nota_de_revisados((), True)
    return TextoConclusion(
        titulo=CATALOGO[f"tablero.c{c.numero}.titulo"],
        parrafos=(frase,),
        cruces_titulo=None,
        cruces=(),
        tabla=None,
        notas_de_lectura=(),
        nota=nota,
        titulo_lista=_titulo_de_la_lista(c, 0),
        frase_lista=frase,
        lista_vacia=frase,
    )


def conclusion(
    c: Conclusion,
    filtro_activo: bool = False,
    *,
    fecha_lectura: datetime,
    total_cruces: int,
) -> TextoConclusion:
    """Los textos de una de las seis conclusiones, por plantilla (FR-003-12, SC-003-06).

    Solo cambian los datos calculados: los nombres, los conteos, los N.º y la fecha de lectura
    (`fecha_lectura`, inyectada; NFR-000-09). `total_cruces` es el total de cruces del archivo.
    Con `filtro_activo`, cada plantilla usa su variante con filtro (rótulo «con los filtros
    activos», sin «brecha»; FR-003-15, NFR-000-08). Una conclusión «sin_estudios_filtro» dice
    «Ningún estudio cumple estos filtros.» (FR-003-16).
    """
    if c.caso == "sin_estudios_filtro":
        return _texto_sin_estudios_del_filtro(c)
    f = filtro_activo
    lista = c.sosten if c.caso == "con_casos" else c.revisados
    fecha_texto = fecha(fecha_lectura)
    revisados = _frase_de_revisados(c.revisados.valor, f)
    nota: str | None = _nota_de_revisados(c.revisados.filas, f)
    parrafos: tuple[str, ...]
    cruces: tuple[str, ...] = ()
    cruces_titulo: str | None = None
    tabla: TextoTablaConclusion | None = None
    tablas: tuple[TextoTablaConclusion, ...] = ()
    celdas: tuple[TextoCeldaConclusion, ...] = ()
    lectura: tuple[str, ...] = ()
    n = len(c.detalle)
    if c.numero == 1:
        if c.caso == "con_casos":
            clave = "tablero.c1.con." + ("una" if n == 1 else "varias")
            parrafos = (_t(clave, f, n=n, total=total_cruces, fecha=fecha_texto),)
            cruces = tuple(_cruce(item.cruce) for item in c.detalle if item.cruce)
            cruces_titulo = _titulo_de_cruces(n)
        elif c.revisados.valor:
            parrafos = (_t("tablero.c1.sin", f, fecha=fecha_texto) + revisados,)
        else:
            parrafos = (revisados,)
    elif c.numero == 2:
        if c.caso == "no_disponible":
            parrafos = (CATALOGO["tablero.c2.no_disponible"],)
            nota = None
        elif c.caso == "con_casos":
            parrafos = (_t("tablero.c2.con." + ("una" if n == 1 else "varias"), f, n=n),)
            cruces = tuple(_linea_del_cruce(item) for item in c.detalle)
            cruces_titulo = _titulo_de_cruces(n)
            quienes = _quienes(c.sosten.filas)
            if c.sosten.valor == 1:
                nota = _armar("tablero.c2.nota.una", quienes=quienes)
            else:
                nota = _armar("tablero.c2.nota.varias", n=c.sosten.valor, quienes=quienes)
        elif c.revisados.valor:
            parrafos = (_t("tablero.c2.sin", f) + revisados,)
        else:
            parrafos = (revisados,)
    elif c.numero == 3:
        if c.caso == "con_casos":
            parrafos = (_t("tablero.c3.con", f),)
            tabla = _tabla_de_enfoque(c, f)
            lectura = (CATALOGO["tablero.c3.lectura"],)
        else:
            parrafos = (CATALOGO["tablero.c3.sin"],)
    elif c.numero == 4:
        if c.caso == "con_casos":
            parrafos = _parrafos_de_la_4(c, f)
        else:
            parrafos = (CATALOGO["tablero.c4.sin"],)
    elif c.numero == 5:
        nota = _nota_de_documentos(c.revisados.valor, f)
        if c.caso == "con_casos":
            parrafos = (_parrafo_de_la_5(c, f),)
            tablas = _tablas_de_la_5(c)
            lectura = (CATALOGO["tablero.c5.lectura"],)
        else:
            parrafos = (CATALOGO["tablero.c5.sin"],)
    elif c.caso == "con_casos":
        clave = "tablero.c6.con." + ("una" if n == 1 else "varias")
        parrafos = (_t(clave, f, n=n), CATALOGO["tablero.c6.tal_cual"])
        celdas = _celdas_de_la_6(c)
        quienes = _quienes(c.sosten.filas)
        if c.sosten.valor == 1:
            nota = _armar("tablero.c6.nota.una", quienes=quienes)
        else:
            nota = _armar("tablero.c6.nota.varias", n=c.sosten.valor, quienes=quienes)
    else:
        parrafos = (CATALOGO["tablero.c6.sin"],)
    return TextoConclusion(
        titulo=CATALOGO[f"tablero.c{c.numero}.titulo"],
        parrafos=parrafos,
        cruces_titulo=cruces_titulo,
        cruces=cruces,
        tabla=tabla,
        notas_de_lectura=lectura,
        nota=nota,
        titulo_lista=_titulo_de_la_lista(c, lista.valor),
        frase_lista=_frase_de_lista(c, lista.valor, f),
        lista_vacia=CATALOGO[
            "tablero.c5.lista.vacia" if c.numero == 5 else "tablero.lista.conclusion.vacia"
        ],
        tablas=tablas,
        celdas=celdas,
    )
