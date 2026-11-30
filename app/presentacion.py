"""M17 `app.presentacion`: los modelos de vista de la capa web (arquitectura §6.2, M17).

Convierte los resultados del núcleo en modelos de vista **inmutables** que las plantillas
(`app/plantillas`, M18) dibujan sin calcular ni formatear nada: los textos los arma `egm.textos`
(M10), el colofón lo compone `app.colofon` (M21) y aquí solo se ordenan y se reúnen. Esta parte
(plan 001, Fase 7) cubre el inicio (V0), los mensajes de carga (V1), la cabecera corrida, los avisos
de lectura (V2, antes de cualquier cifra) y el colofón. El plan 002 agrega el mapa (`vista_mapa`,
T-002-13; su contrato está en la clase `VistaMapa`), que desde T-002-16 es lo que dibuja
`GET /vista/resultado`; la vista provisional del resultado (NC-P001-1) ya no existe. La historia 4
del plan 002 agrega los filtros y la leyenda (`vista_filtros`, T-002-22; su contrato está en
`VistaFiltros`). Los planes 002 y 003 agregan además la ficha y el tablero.

Los nombres `Vista*` y sus campos son los que declaran en su cabecera las plantillas del
`disenador-front`; cada campo está descrito allí. La arquitectura no fija estos nombres.
"""

import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Final, Literal, cast

from app.colofon import ConfiguracionColofon, VistaColofon, componer
from app.sesiones import AVISO_INACTIVIDAD, INACTIVIDAD, CausaFin, Sesion
from egm import conteo, textos
from egm.archivo import LIMITE_BYTES
from egm.definiciones import Definiciones
from egm.filtros import Filtro, activos, opciones
from egm.modelo import (
    SIN_NIVEL,
    AnioNoReconocido,
    Conteo,
    Documento,
    Enfoque,
    Esquema,
    FalloContrato,
    Rechazo,
    RefFila,
    ResultadoLectura,
    Rol,
)
from egm.verificacion import Verificacion

__all__ = [
    "CAMPO_DESDE",
    "CAMPO_HASTA",
    "CAMPO_METODOLOGIA",
    "CAMPO_NIVEL",
    "CAMPO_TIPO_FUENTE",
    "CLASE_NIVEL_DERIVADO",
    "CLASE_SIN_NIVEL",
    "DESTINO_RESULTADO",
    "EJE_COLUMNA",
    "EJE_FILA",
    "NIVELES_CON_ESTILO",
    "RADIO_BASE",
    "RADIO_MAXIMO",
    "RUTA_ACTUALIZAR",
    "RUTA_RESTABLECER",
    "VARIANTES_DERIVADAS",
    "VistaAvisoInactividad",
    "VistaAnios",
    "VistaAvisos",
    "VistaBurbuja",
    "VistaCabecera",
    "VistaCajon",
    "VistaCelda",
    "VistaControl",
    "VistaDato",
    "VistaDefinicion",
    "VistaEncabezado",
    "VistaEnfoque",
    "VistaEnlace",
    "VistaEstudio",
    "VistaFicha",
    "VistaFila",
    "VistaFiltros",
    "VistaInicio",
    "VistaLimite",
    "VistaMapa",
    "VistaMensaje",
    "VistaNivel",
    "VistaOpcion",
    "VistaPagina",
    "VistaTexto",
    "burbuja_saturada",
    "cabecera_de",
    "clase_derivada",
    "colofon_de",
    "enlace_de_referencia",
    "radio_de_burbuja",
    "ruta_cajon",
    "ruta_definicion",
    "ruta_ficha",
    "ruta_mapa",
    "vista_avisos",
    "vista_cajon",
    "vista_definicion",
    "vista_ficha",
    "vista_filtros",
    "vista_inicio",
    "vista_mapa",
    "vista_mensaje_error_contrato",
    "vista_mensaje_fin_de_sesion",
    "vista_mensaje_rechazo",
    "vista_pagina",
]

DESTINO_RESULTADO: Final = "/vista/resultado"
"""Ruta de la página del mapa (`GET /vista/resultado`): destino de «Volver al mapa» y la recarga."""

_BYTES_POR_MB: Final = 1024 * 1024


@dataclass(frozen=True, slots=True)
class VistaEnlace:
    """Un enlace que htmx resuelve con un GET del fragmento `destino` (`cabecera.html`)."""

    rotulo: str
    destino: str
    actual: bool = False


@dataclass(frozen=True, slots=True)
class VistaAvisoInactividad:
    """E7 (`aviso-inactividad.html`): lo que dice el aviso; el guion lo muestra a los 43 minutos."""

    texto: str
    tiempo: str
    boton: str


@dataclass(frozen=True, slots=True)
class VistaCabecera:
    """La cabecera corrida con matriz: el texto de NFR-000-12, la navegación (vacía en el 001) y
    el aviso de inactividad (E7), que solo existe mientras hay una matriz abierta."""

    corte: str
    vistas: tuple[VistaEnlace, ...] = ()
    aviso: VistaAvisoInactividad | None = None


@dataclass(frozen=True, slots=True)
class VistaMensaje:
    """Un mensaje de carga o de sesión (`mensaje.html`): rol, título y párrafos por separado."""

    rol: Literal["alert", "status"]
    titulo: str | None
    parrafos: tuple[str, ...]
    enlace: VistaEnlace | None = None


@dataclass(frozen=True, slots=True)
class VistaLimite:
    """El límite de tamaño ya formateado, a partir de `LIMITE_BYTES` (`inicio.html`)."""

    mb: str
    bytes: str


@dataclass(frozen=True, slots=True)
class VistaAvisos:
    """V2, «Antes de leer los resultados»: verificación, advertencias, notas y, en el mapa, el
    texto de los estudios empíricos que aún no entran a él (F-001-2), en ese orden."""

    verificacion: textos.TextoVerificacion
    rotulo_advertencias: str
    advertencias: tuple[str, ...]
    notas: tuple[str, ...]
    pendientes: str | None = None
    """«6 estudios empíricos aún no entran al mapa: N.º 10, …» (FR-002-17, COR-018); `None` si no
    hay ninguno o si la vista no es la del mapa. Es el último párrafo de V2."""


@dataclass(frozen=True, slots=True)
class VistaInicio:
    """V0: lo que dibuja `inicio.html`. Sin matriz, `cabecera` es `None` y no hay cifras."""

    mensaje: VistaMensaje | None
    limite: VistaLimite
    volver: VistaEnlace | None
    cabecera: VistaCabecera | None
    colofon: VistaColofon


@dataclass(frozen=True, slots=True)
class VistaPagina:
    """La página base (`GET /`): cabecera vacía y colofón sin matriz, sin datos."""

    cabecera: VistaCabecera | None
    colofon: VistaColofon


def _limite() -> VistaLimite:
    """«15» y «15 728 640», calculados de `LIMITE_BYTES` (nunca escritos a mano)."""
    return VistaLimite(
        mb=str(LIMITE_BYTES // _BYTES_POR_MB), bytes=f"{LIMITE_BYTES:,}".replace(",", " ")
    )


def _aviso_de_inactividad() -> VistaAvisoInactividad:
    """E7; los minutos que restan al aviso son los de la sesión menos los del aviso (45 − 43)."""
    minutos = (INACTIVIDAD - AVISO_INACTIVIDAD) // timedelta(minutes=1)
    return VistaAvisoInactividad(
        texto=textos.aviso_inactividad(minutos),
        tiempo=textos.fijo("sesion.e7.tiempo"),
        boton=textos.fijo("sesion.e7.boton"),
    )


def _cabecera_con_matriz(resultado: ResultadoLectura) -> VistaCabecera:
    return VistaCabecera(
        textos.cabecera_corrida(resultado.identificacion, len(resultado.corpus.documentos)),
        aviso=_aviso_de_inactividad(),
    )


def cabecera_de(resultado: ResultadoLectura | None) -> VistaCabecera | None:
    """La cabecera corrida de la matriz cargada (NFR-000-12), o `None` sin matriz."""
    if resultado is None:
        return None
    return _cabecera_con_matriz(resultado)


def colofon_de(config: ConfiguracionColofon, resultado: ResultadoLectura | None) -> VistaColofon:
    """El colofón con el bloque «Datos» de la matriz cargada, o sin matriz y sin cifras."""
    if resultado is None:
        return componer(config, None, None)
    return componer(config, resultado.identificacion, len(resultado.corpus.documentos))


def vista_avisos(resultado: ResultadoLectura, *, con_pendientes: bool = False) -> VistaAvisos:
    """Los avisos de V2: la verificación, las advertencias (en el orden del núcleo) y las notas.

    Con `con_pendientes` (la vista del mapa), agrega al final el texto de los estudios empíricos que
    aún no entran al mapa: la lista $P$ de `conteo.conjuntos(corpus)` SIN filtro, porque es un aviso
    de lectura y no una cifra filtrada (FR-002-17, COR-018, COR-021); nada si $P$ está vacío.
    """
    verificacion = textos.verificacion(cast(Verificacion, resultado.verificacion))
    advertencias = tuple(textos.advertencia(a) for a in resultado.advertencias)
    pendientes = conteo.conjuntos(resultado.corpus).p.filas if con_pendientes else ()
    return VistaAvisos(
        verificacion=verificacion,
        rotulo_advertencias=textos.rotulo_advertencias(len(advertencias)),
        advertencias=advertencias,
        notas=tuple(textos.nota(n) for n in resultado.notas),
        pendientes=textos.pendientes_del_mapa(pendientes) if pendientes else None,
    )


def _enlace_volver() -> VistaEnlace:
    return VistaEnlace(textos.fijo("mensaje.volver"), DESTINO_RESULTADO)


def vista_mensaje_rechazo(rechazo: Rechazo, conservada: ResultadoLectura | None) -> VistaMensaje:
    """E2, E3 o E10; con matriz previa agrega su cabecera y el enlace «Volver al mapa»."""
    cabecera = cabecera_de(conservada)
    texto = textos.mensaje_rechazo(rechazo, cabecera.corte if cabecera else None)
    return VistaMensaje(
        rol="alert",
        titulo=texto.titulo,
        parrafos=texto.parrafos,
        enlace=_enlace_volver() if cabecera else None,
    )


def vista_mensaje_error_contrato(fallo: FalloContrato, sesion_terminada: bool) -> VistaMensaje:
    """E4, con o sin matriz previa (con ella, la sesión terminó)."""
    texto = textos.mensaje_error_contrato(fallo, sesion_terminada)
    return VistaMensaje(rol="alert", titulo=texto.titulo, parrafos=texto.parrafos)


def vista_mensaje_fin_de_sesion(causa: CausaFin) -> VistaMensaje:
    """E8 (flujos.md §2): «Descartó el archivo…» o «La sesión terminó porque pasaron 45 minutos…».

    Sin título y sin cifras; se anuncia como estado, no como alerta. Solo hay texto para el descarte
    y la inactividad: las otras dos formas de terminar no muestran este mensaje.
    """
    clave = {CausaFin.DESCARTE: "sesion.e8.descarte", CausaFin.INACTIVIDAD: "sesion.e8.inactividad"}
    return VistaMensaje(rol="status", titulo=None, parrafos=(textos.fijo(clave[causa]),))


def vista_inicio(
    config: ConfiguracionColofon,
    mensaje: VistaMensaje | None = None,
    resultado: ResultadoLectura | None = None,
) -> VistaInicio:
    """V0 con la opción de cargar y el límite indicado.

    `resultado` es la matriz de la sesión abierta, si la hay (cuando la persona pulsa «Cargar otro
    archivo»): entonces lleva su cabecera, su colofón y el enlace para volver. Sin él, sin cifras.
    """
    return VistaInicio(
        mensaje=mensaje,
        limite=_limite(),
        volver=_enlace_volver() if resultado is not None else None,
        cabecera=cabecera_de(resultado),
        colofon=colofon_de(config, resultado),
    )


def vista_pagina(config: ConfiguracionColofon) -> VistaPagina:
    """La página base, sin datos (`GET /`)."""
    return VistaPagina(cabecera=None, colofon=colofon_de(config, None))


# --------------------------------------------------------------------------------------------
# El mapa de evidencias (plan 002, historia 1, T-002-13)
# --------------------------------------------------------------------------------------------

RADIO_BASE: Final = 10.0
"""Radio, en px, de la burbuja de un estudio ($r_{base}$): `--burbuja-base` de `tokens.css`."""

LADO_MENOR_DEL_CAJON: Final = 80
"""Lado menor del cajón, en px: el menor de `--cajon-ancho` y `--cajon-alto` de `tokens.css`."""

FRACCION_DEL_TOPE: Final = 35
"""Por ciento del lado menor del cajón que fija el radio máximo (COR-017)."""

RADIO_MAXIMO: Final = FRACCION_DEL_TOPE * LADO_MENOR_DEL_CAJON / 100
"""Radio máximo, en px ($r_{max}$ = 35 % del lado menor del cajón = 28): `--burbuja-max`.

M17 lleva los mismos valores que declara la hoja de estilo y P-002-69 comprueba que coinciden."""

NIVELES_CON_ESTILO: Final = 4
"""Niveles con estilo propio en `tokens.css` (`--nivel-1-…` a `--nivel-4-…`). Un nivel que está en
una posición posterior de la lista del archivo usa el estilo derivado (NFR-000-06)."""

CLASE_SIN_NIVEL: Final = "sin-nivel"
VARIANTES_DERIVADAS: Final = 4
"""$K$: variantes de muestra derivada (`nivel-derivado-1` … `nivel-derivado-4`, COR-025). El nivel
de la posición $p \\ge 5$ usa la variante $((p - 5) \\bmod K) + 1$: con más de $K$ niveles nuevos
las variantes se repiten en orden. Las muestras de `tokens.css` y las tramas de la cajonera y del
SVG llevan el mismo número; P-002-63 lo comprueba."""
CLASE_NIVEL_DERIVADO: Final = "nivel-derivado"
"""Prefijo de la clase de un nivel derivado: la clase completa es `nivel-derivado-<k>`."""

RUTA_ACTUALIZAR: Final = "/filtros/actualizar"
"""`POST` de «Actualizar vista» (T-002-23): aplica la selección y devuelve la vista."""
RUTA_RESTABLECER: Final = "/filtros/restablecer"
"""`POST` de «Restablecer» (T-002-23): quita los filtros y devuelve de inmediato la vista."""
CAMPO_TIPO_FUENTE: Final = "fuente"
CAMPO_METODOLOGIA: Final = "metodologia"
CAMPO_NIVEL: Final = "nivel"
CAMPO_DESDE: Final = "desde"
CAMPO_HASTA: Final = "hasta"
"""Los campos del formulario de «Actualizar vista»: tres casillas con posiciones y dos años."""
_MARGEN_DEL_SVG: Final = 2
"""Px a cada lado de la burbuja dentro de su SVG, para que no se corte el borde."""


def radio_de_burbuja(n: int) -> float:
    r"""$r = \min(r_{base}\sqrt{n},\ r_{max})$, en px, para una burbuja de $n \ge 1$ estudios.

    Solo depende de $n$: no del resto de la vista ni de los filtros (COR-017, R-5). Por encima del
    tope, el número escrito da el valor exacto y la leyenda lo explica.
    """
    if n < 1:
        raise ValueError("una burbuja tiene al menos un estudio")
    return min(RADIO_BASE * math.sqrt(n), RADIO_MAXIMO)


def burbuja_saturada(n: int) -> bool:
    r"""Si la burbuja de $n$ estudios llega al tope: $r_{base}\sqrt{n} \ge r_{max}$ (desde $n =
    8$)."""
    if n < 1:
        raise ValueError("una burbuja tiene al menos un estudio")
    return RADIO_BASE * math.sqrt(n) >= RADIO_MAXIMO


@dataclass(frozen=True, slots=True)
class VistaBurbuja:
    """Una burbuja: los estudios de un nivel en un cajón. Las plantillas solo la dibujan.

    SVG: `<svg width="{tamano}" height="{tamano}" viewBox="{caja}"><circle class="{clase_nivel}"
    cx="{centro}" cy="{centro}" r="{radio}"/></svg>` y, al lado o debajo, el número escrito.
    """

    nivel: str
    """Nombre del nivel tal como está en el archivo, o «Sin nivel»."""
    clase_nivel: str
    """`nivel-1` … `nivel-4` por la posición del nivel en la lista del archivo,
    `nivel-derivado-1` … `nivel-derivado-4` (en ciclo) si es posterior a la cuarta y `sin-nivel`
    para «Sin nivel»."""
    estudios: Conteo
    """Los N.º de los estudios de ese nivel en el cajón."""
    numero: int
    """El número escrito: la longitud de `estudios`."""
    radio: float
    """Atributo `r` del círculo, en px: $\\min(10\\sqrt{n},\\ 28)$ con dos decimales."""
    tamano: int
    """Atributos `width` y `height` del SVG, en px: $2(\\lceil r \\rceil + 2)$."""
    centro: int
    """Atributos `cx` y `cy` del círculo: la mitad de `tamano`."""
    caja: str
    """Atributo `viewBox` del SVG: «0 0 <tamano> <tamano>»."""
    saturada: bool
    """Si la burbuja llegó al tamaño máximo: su radio ya no refleja el número."""


@dataclass(frozen=True, slots=True)
class VistaCelda:
    """Un cajón: el cruce de una intervención y una dimensión."""

    fila: int
    """Posición de la intervención (de 0), para las URL por posición (M14)."""
    columna: int
    """Posición de la dimensión (de 0)."""
    intervencion: str
    dimension: str
    estudios: Conteo
    """$S_\\varphi(i, j)$: los N.º de los estudios distintos del cajón."""
    numero: int
    """La longitud de `estudios`."""
    vacia: bool
    """Si el cajón está en 0 (se dibuja con contorno discontinuo y `rotulo`)."""
    rotulo: str | None
    """El texto visible del cajón vacío («ningún estudio registrado»); `None` si tiene estudios."""
    etiqueta: str
    """El nombre accesible del cajón (`aria-label`)."""
    burbujas: tuple[VistaBurbuja, ...]
    """Una por nivel con estudios, en el orden de la lista de niveles y «Sin nivel» al final."""
    seleccionada: bool = False
    """Si es el cajón abierto en el margen (`VistaMapa.margen`): la celda lleva `aria-selected`."""


@dataclass(frozen=True, slots=True)
class VistaEncabezado:
    """El encabezado de una columna (dimensión)."""

    nombre: str
    posicion: int


@dataclass(frozen=True, slots=True)
class VistaFila:
    """Una fila de la cajonera: una intervención y sus cajones, uno por dimensión."""

    nombre: str
    posicion: int
    celdas: tuple[VistaCelda, ...]


@dataclass(frozen=True, slots=True)
class VistaNivel:
    """Una entrada de la leyenda, que es también una casilla del control de nivel de evidencia.

    La leyenda y el filtro de nivel son un solo control (FR-002-12): la plantilla dibuja cada
    entrada como una casilla (`input type="checkbox"`, `name` = `VistaFiltros.campo_nivel`,
    `value` = `valor`, `id` = `identificador`, marcada si `marcado`) con su rótulo: la muestra
    (`span` con `class="muestra <clase>"`), el `nombre` y la `cuenta`. El `valor` es la POSICIÓN de
    la entrada, nunca su texto.
    """

    nombre: str
    clase: str
    """La misma clase que usan sus burbujas: la muestra de la leyenda lleva `muestra <clase>`."""
    estudios: Conteo
    """Los estudios del mapa (con el filtro aplicado) de ese nivel."""
    numero: int
    posicion: int
    """Posición de la entrada en el control (de 0): la de `opciones(...).niveles`."""
    valor: str
    """Lo que viaja en el formulario si la casilla está marcada: la posición, como texto."""
    identificador: str
    """`id` de la casilla, para su rótulo: «filtro-nivel-<posición>»."""
    marcado: bool
    """Si el nivel pasa el filtro aplicado (sin filtro de nivel, todos). Es lo último aplicado."""
    cuenta: str
    """«1 estudio en el mapa» o «<n> estudios en el mapa» (M10), para el rótulo de la entrada."""


@dataclass(frozen=True, slots=True)
class VistaOpcion:
    """Una casilla de un control de lista (tipo de fuente o metodología)."""

    valor: str
    """Lo que viaja en el formulario si está marcada: la posición de la opción, como texto."""
    rotulo: str
    """El texto de la matriz de esa opción, solo para mostrarlo."""
    marcada: bool
    """Si la opción pasa el filtro aplicado (sin filtro en ese control, todas)."""
    identificador: str
    """`id` de la casilla, para su rótulo: «filtro-<campo>-<posición>»."""


@dataclass(frozen=True, slots=True)
class VistaControl:
    """Un control de lista: un grupo de casillas con el mismo `name`."""

    campo: str
    """`name` de las casillas («fuente» o «metodologia»)."""
    titulo: str
    """Nombre del grupo («Tipo de fuente», «Metodología»), para su `legend`."""
    opciones: tuple[VistaOpcion, ...]


@dataclass(frozen=True, slots=True)
class VistaAnios:
    """El control de año: «Desde» y «Hasta», ambos incluidos, con los límites de la matriz."""

    titulo: str
    rotulo_desde: str
    rotulo_hasta: str
    campo_desde: str
    """`name` del campo «Desde»."""
    campo_hasta: str
    """`name` del campo «Hasta»."""
    minimo: int
    """Menor año reconocido de la matriz (atributo `min` de los dos campos)."""
    maximo: int
    """Mayor año reconocido de la matriz (atributo `max` de los dos campos)."""
    desde: int
    """Valor aplicado de «Desde»; sin filtro de año, `minimo`."""
    hasta: int
    """Valor aplicado de «Hasta»; sin filtro de año, `maximo`."""


@dataclass(frozen=True, slots=True)
class VistaFiltros:
    """El bloque «Filtros y leyenda» (V7, F-002-4). Contrato con las plantillas de M18.

    La plantilla dibuja este modelo y no calcula, cuenta ni formatea nada. Todo lo que muestra es
    lo ÚLTIMO APLICADO (E6): las selecciones sin aplicar viven solo en los controles de la página y
    se pierden al cambiar de vista. Se dibuja siempre, también sin filtros activos.

    Formulario único (ADR-003, puntos 2 y 4): un `form` con método POST que contiene los controles y
    los dos botones. «Actualizar vista» envía el formulario a `ruta_actualizar`; «Restablecer» es un
    botón del mismo formulario que lo envía a `ruta_restablecer` (por ejemplo con su propio
    `hx-post`), sin depender de lo marcado. Ambos con htmx hacia `#contenido`, con la ficha de
    sesión que pone el guion. Una casilla sin marcar no viaja: lo que no llega es lo que no está
    marcado, de modo que cada control debe estar presente en el formulario.

    Campos que viajan (nombres en las constantes `CAMPO_*`): `fuente`, `metodologia` y `nivel`, una
    vez por casilla marcada, con la POSICIÓN de la opción (`VistaOpcion.valor`, `VistaNivel.valor`);
    nunca el texto de la matriz. `desde` y `hasta` con el año.

    Orden sugerido (flujos.md F-002-4): título (`titulo`), tipo de fuente, metodología, nivel de
    evidencia = leyenda (`niveles`, con `nota_sin_nivel` si no es `None`), año, la muestra del cajón
    vacío (`VistaMapa.muestra_vacio`), los botones, el texto de E6 (`texto_e6`) y la frase de
    `resumen`, siempre visible: es el elemento al que M19 pasa el foco y que anuncia tras cada
    «Actualizar vista» o «Restablecer».
    """

    titulo: str
    """«Filtros y leyenda (ningún filtro activo | 1 filtro activo | n filtros activos)»."""
    numero_de_activos: int
    """Cuántos controles están activos (los que dejan fuera algo de lo que ofrecen)."""
    resumen: str
    """Con filtros activos, «Mostrando solo …: n de N estudios del mapa.»; sin ellos, «Ningún filtro
    activo: …» y nunca «n de N» (FR-002-13, US-002-4.13)."""
    tipo_fuente: VistaControl
    metodologia: VistaControl
    titulo_niveles: str
    """Nombre del grupo de la leyenda («Nivel de evidencia»), para su `legend`."""
    campo_nivel: str
    """`name` de las casillas de la leyenda («nivel»)."""
    niveles: tuple[VistaNivel, ...]
    """La leyenda = el control de nivel: una entrada por nivel del archivo y, si corresponde, «Sin
    nivel» al final."""
    nota_sin_nivel: str | None
    """La nota sobre el tablero junto a la entrada «Sin nivel»; `None` si esa entrada no existe."""
    anios: VistaAnios | None
    """El control de año; `None` si la matriz no tiene ningún año reconocido (se omite)."""
    texto_e6: str
    """El texto fijo junto a los botones (E6)."""
    boton_actualizar: str
    boton_restablecer: str
    ruta_actualizar: str
    """`POST` de «Actualizar vista» (`RUTA_ACTUALIZAR`)."""
    ruta_restablecer: str
    """`POST` de «Restablecer» (`RUTA_RESTABLECER`)."""


# --------------------------------------------------------------------------------------------
# El detalle de un cajón, la ficha de un estudio y las definiciones (plan 002, historias 2 y 3)
# --------------------------------------------------------------------------------------------

EJE_FILA: Final = "fila"
EJE_COLUMNA: Final = "columna"
"""Los dos ejes de la cajonera: una definición es de una intervención (fila) o de una dimensión
(columna)."""

type Eje = Literal["fila", "columna"]

RUTA_CAJON: Final = "/cajon"
RUTA_FICHA: Final = "/estudio"
RUTA_DEFINICION: Final = "/definicion"


def ruta_cajon(fila: int, columna: int) -> str:
    """`GET /cajon/<fila>/<columna>`: el fragmento del margen con las fichas del cajón."""
    return f"{RUTA_CAJON}/{fila}/{columna}"


def ruta_ficha(posicion: int, cajon: tuple[int, int] | None = None) -> str:
    """`GET /estudio/<posición>[?fila=<f>&columna=<c>]`: la página de la ficha completa.

    `posicion` es la del documento en el archivo (de 0); el cajón de origen es opcional y sirve para
    «Volver al mapa». Solo posiciones numéricas: nunca texto de la matriz (NFR-000-17).
    """
    ruta = f"{RUTA_FICHA}/{posicion}"
    return ruta if cajon is None else f"{ruta}?fila={cajon[0]}&columna={cajon[1]}"


def ruta_definicion(eje: Eje, posicion: int) -> str:
    """`GET /definicion/<fila|columna>/<posición>`: el fragmento del margen con una definición."""
    return f"{RUTA_DEFINICION}/{eje}/{posicion}"


def ruta_mapa(cajon: tuple[int, int] | None = None) -> str:
    """`GET /vista/resultado[?fila=<f>&columna=<c>]`: el mapa, con ese cajón seleccionado."""
    if cajon is None:
        return DESTINO_RESULTADO
    return f"{DESTINO_RESULTADO}?fila={cajon[0]}&columna={cajon[1]}"


_URL: Final = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)
_DOI: Final = re.compile(r"\b10\.\d{4,9}/[^\s<>\"']+")
_CIERRES: Final = {")": "(", "]": "[", "}": "{"}
_PUNTUACION_FINAL: Final = ".,;:!?"
_CON_CONTENIDO: Final = re.compile(r"https?://\S*[^\W_]\S*", re.IGNORECASE)
DOMINIO_DE_DOI: Final = "https://doi.org/"


def _sin_cola(texto: str) -> str:
    """Quita la puntuación que cierra la frase y los paréntesis que no abrieron en el texto."""
    while texto:
        ultimo = texto[-1]
        sobra = ultimo in _PUNTUACION_FINAL or (
            ultimo in _CIERRES and texto.count(ultimo) > texto.count(_CIERRES[ultimo])
        )
        if not sobra:
            break
        texto = texto[:-1]
    return texto


def enlace_de_referencia(referencia: str | None) -> str | None:
    """El destino del enlace «Abrir la fuente» de una referencia, o `None` si no hay (FR-002-06).

    NC-P002-4 (decisión de Jairo, 22-nov-2026): una URL escrita (`http://` o `https://`) se enlaza
    tal cual; una referencia con DOI y sin URL enlaza a `https://doi.org/` seguido del DOI. Con las
    dos, vale la URL. Solo esquemas web: nada más es un enlace. Se descarta la puntuación que cierra
    la frase («… /x.»). La referencia no se altera: el enlace se arma aparte.
    """
    if not referencia:
        return None
    for coincidencia in _URL.finditer(referencia):
        url = _sin_cola(coincidencia.group())
        if _CON_CONTENIDO.fullmatch(url):
            return url
    doi = _DOI.search(referencia)
    if doi is not None:
        return DOMINIO_DE_DOI + _sin_cola(doi.group())
    return None


@dataclass(frozen=True, slots=True)
class VistaEstudio:
    """Un estudio de un cajón, en el margen (V4): los datos que pide FR-002-05 y sus enlaces.

    Contrato con la plantilla del margen: título (`titulo`, «N.º 7»), `referencia` TAL CUAL (texto
    escapado por la plantilla, sin alterarlo), el enlace «Abrir la fuente» si `enlace` no es `None`
    (`a` con `href` = `enlace.destino`, `target="_blank"` y `rel="noopener noreferrer"`), año,
    nivel con su muestra (`span` con `class="muestra <clase_nivel>"`) y tipo de fuente, y el enlace
    «Abrir la ficha completa del N.º 7» (`ficha`).

    El enlace de `ficha` es de la aplicación (`ruta_ficha`, solo posiciones). Para abrir la ficha en
    la página: `hx-get="{{ ficha.destino }}"` con destino `#contenido` (o un enlace común).
    """

    posicion: int
    """Posición del documento en el archivo (de 0): la que lleva la URL de su ficha."""
    ref: RefFila
    numero: str | None
    """N.º tal como está en la matriz; `None` si la celda está vacía."""
    titulo: str
    """«N.º 7»; sin N.º, «Fila 12»."""
    referencia: str | None
    """La referencia APA tal cual; `None` si la celda está vacía."""
    enlace: VistaEnlace | None
    """«Abrir la fuente» hacia un DOI (`https://doi.org/…`) o una URL de la referencia; si no
    hay, `None`. Es un enlace EXTERNO: la única URL con texto de la matriz, y es un dato, no una
    ruta de la aplicación."""
    anio: str | None
    """El año como texto; un año que no es un número se muestra como está escrito."""
    nivel: str
    """Nombre del nivel de evidencia o «Sin nivel»."""
    clase_nivel: str
    """La clase de la muestra de nivel (la misma de las burbujas y de la leyenda)."""
    tipo_fuente: str | None
    ficha: VistaEnlace
    """«Abrir la ficha completa del N.º 7»: `destino` = `ruta_ficha(posicion, cajon)`."""


@dataclass(frozen=True, slots=True)
class VistaCajon:
    """El margen de un cajón (V4, F-002-2): las fichas de sus estudios, con el filtro aplicado.

    Fragmento que devuelve `GET /cajon/<fila>/<columna>` (`margen_cajon.html`, contexto `vista`) y
    que `GET /vista/resultado?fila=&columna=` incluye en `VistaMapa.margen`. htmx lo pide al evento
    `egm:cajon` de la cajonera (`detail.fila` y `detail.columna`, ver `app/cliente/cajonera.js`) y
    lo coloca en el margen. El título (`titulo`) es lo que recibe el foco y `anuncio` es lo que se
    anuncia al abrirlo (F-002-2, paso 2).

    Con estudios: `resumen` («3 estudios: N.º 1, 2 y 3.») y una `VistaEstudio` por estudio, en el
    orden del archivo. Sin estudios (`vacio`): `fichas` es `()` y `resumen` es la nota del cajón
    vacío («Ningún estudio registrado. Nadie ha estudiado ese cruce o no se ha encontrado. Es una
    brecha provisional.»); con filtros activos, «Ningún estudio registrado con los filtros activos.»
    y nunca «brecha» (FR-002-14, `con_filtros`).

    `numero` es la longitud de `estudios` (NFR-000-02): el mismo número del cajón en el mapa.
    """

    fila: int
    """Posición de la intervención (de 0)."""
    columna: int
    """Posición de la dimensión (de 0)."""
    intervencion: str
    dimension: str
    titulo: str
    """«Acompañamiento técnico por Humano»."""
    anuncio: str
    """«Fichas de … abiertas en el margen»."""
    estudios: Conteo
    """Los estudios de la celda con el filtro aplicado, con los N.º que los producen."""
    numero: int
    vacio: bool
    con_filtros: bool
    resumen: str
    fichas: tuple[VistaEstudio, ...]


@dataclass(frozen=True, slots=True)
class VistaDato:
    """Un dato de la ficha («Tipo de fuente: Académica»); `valor` es `None` si no hay."""

    rotulo: str
    valor: str | None


@dataclass(frozen=True, slots=True)
class VistaTexto:
    """Uno de los siete textos del estudio (FR-002-07), tal cual; `texto` es `None` si no hay."""

    rotulo: str
    texto: str | None


@dataclass(frozen=True, slots=True)
class VistaEnfoque:
    """El enfoque de género o diferencial: su categoría (contrato §6) y su texto tal cual."""

    rotulo: str
    categoria: str
    """«Sí», «No», «Parcial», «Sin clasificar: …» o «Sin diligenciar»."""
    texto: str | None


@dataclass(frozen=True, slots=True)
class VistaFicha:
    """La ficha completa de un estudio (V5, `estudio.html`; F-002-2, pasos 4 y 5).

    Página: `cabecera` y `colofon` (NFR-000-12), `volver` («Volver al mapa: <fila> por <columna>»
    hacia `/vista/resultado?fila=&columna=`; sin cajón de origen, «Volver al mapa») y `filtros`
    (el resumen de lo aplicado, que el mapa conserva al volver). Estudio: `titulo`, `referencia` tal
    cual con su `enlace`, `anio`, `nivel` con su `clase_nivel`, `datos` (tipo de documento, tipo de
    fuente, intervenciones, metodología y dimensiones marcadas), los siete `textos` en el orden de
    FR-002-07 (si `texto` es `None`, la plantilla escribe `sin_texto`) y el `enfoque` con su
    categoría. Los textos no están escapados: lo hace la plantilla (autoescape de Jinja2).
    """

    cabecera: VistaCabecera
    colofon: VistaColofon
    posicion: int
    ref: RefFila
    titulo: str
    referencia: str | None
    enlace: VistaEnlace | None
    anio: str | None
    nivel: str
    clase_nivel: str
    datos: tuple[VistaDato, ...]
    textos: tuple[VistaTexto, ...]
    enfoque: VistaEnfoque
    sin_texto: str
    volver: VistaEnlace
    filtros: str


@dataclass(frozen=True, slots=True)
class VistaDefinicion:
    """La definición de una fila o columna en el margen (V6, F-002-3).

    Fragmento que devuelve `GET /definicion/<fila|columna>/<posición>` (`margen_definicion.html`,
    contexto `vista`). La plantilla muestra `titulo` (el nombre; recibe el foco) y, debajo, `texto`
    TAL CUAL del equipo, o `no_disponible` si `disponible` es falso («Definición no disponible.»).
    Sin archivo de definiciones, todas son no disponibles y el mapa sigue funcionando.
    """

    eje: str
    """«fila» (una intervención) o «columna» (una dimensión)."""
    posicion: int
    nombre: str
    titulo: str
    texto: str | None
    disponible: bool
    no_disponible: str


@dataclass(frozen=True, slots=True)
class VistaMapa:
    """La vista del mapa (V3). Contrato con las plantillas de `disenador-front` (M18).

    Las plantillas dibujan estos campos y no calculan, cuentan ni formatean nada: cada número ya es
    la longitud de su lista de N.º (NFR-000-02) y cada texto ya está escrito por M10.

    Página: `titulo` (h1), `cabecera` y `colofon` (NFR-000-12, NFR-000-16), `avisos` (V2, antes de
    la
    cajonera; con `avisos.pendientes` como último párrafo) y, si no hay estudios en el mapa,
    `aviso_sin_estudios` (E5) encima de la cajonera. `ayuda` es el párrafo de ayuda del teclado.

    Cajonera: `columnas` (encabezados, en el orden de la matriz) y `filas` (cada una con sus
    `celdas`, en el orden de la lista de intervenciones). `numero_de_dimensiones` y
    `numero_de_intervenciones` dan el ancho y el alto de la cajonera sin fijar un número de
    columnas.
    Cada `VistaCelda` trae su posición `(fila, columna)` para las URL por posición, su `etiqueta`
    accesible, su `rotulo` si está vacía y una `VistaBurbuja` por nivel con estudios.

    Leyenda: `niveles` (una entrada por nivel del archivo y, si corresponde, «Sin nivel» al final,
    con su clase y su cuenta en el mapa; es el mismo control de nivel de `filtros.niveles`),
    `muestra_vacio` (la muestra del cajón vacío), y `nota_tamano`, que solo existe cuando alguna
    burbuja llegó al tamaño máximo (`hay_burbuja_saturada`).

    Filtros (historia 4): `filtros` es el bloque «Filtros y leyenda» (`VistaFiltros`: controles
    marcados con lo aplicado, leyenda, resumen, texto de E6, botones y rutas). `con_filtros` es
    verdadero cuando hay algún control activo; entonces los rótulos de cajón vacío son los de «con
    los filtros activos» y ningún texto dice «brecha». `estudios` es $n$ (estudios del mapa que
    cumplen el filtro) y `total` es $N$; «n de N» solo se muestra con filtros activos y ya viene
    escrito en `filtros.resumen`. `aviso_filtros_sin_estudios` es el mensaje de «0 de N» (los
    filtros dejan el mapa sin estudios; orienta a quitarlos) y es `None` en cualquier otro caso; no
    se confunde con `aviso_sin_estudios` (E5: la matriz no tiene ningún estudio en el mapa).
    """

    titulo: str
    cabecera: VistaCabecera
    colofon: VistaColofon
    avisos: VistaAvisos
    aviso_sin_estudios: str | None
    ayuda: str
    columnas: tuple[VistaEncabezado, ...]
    filas: tuple[VistaFila, ...]
    numero_de_dimensiones: int
    numero_de_intervenciones: int
    niveles: tuple[VistaNivel, ...]
    muestra_vacio: str
    rotulo_vacio: str
    nota_tamano: str | None
    hay_burbuja_saturada: bool
    con_filtros: bool
    estudios: Conteo
    total: Conteo
    filtros: VistaFiltros
    aviso_filtros_sin_estudios: str | None
    archivo: str
    """Nombre del archivo tal como llegó (NFR-000-12), para las descargas (FR-002-16)."""
    fecha_lectura: datetime
    """Fecha de lectura dada al procesar el archivo (NFR-000-09); nunca el reloj del momento."""
    margen: VistaCajon | None = None
    """El cajón abierto en el margen, si la página se pidió con `?fila=&columna=` (volver de la
    ficha); la celda correspondiente trae `seleccionada`. `None` si no hay cajón seleccionado."""


def _clase_de_nivel(nivel: str, niveles: tuple[str, ...]) -> str:
    """La clase de estilo de un nivel: por su posición en la lista del archivo (NFR-000-06)."""
    if nivel == SIN_NIVEL:
        return CLASE_SIN_NIVEL
    posicion = niveles.index(nivel) + 1
    return f"nivel-{posicion}" if posicion <= NIVELES_CON_ESTILO else clase_derivada(posicion)


def clase_derivada(posicion: int) -> str:
    r"""La clase del nivel de la posición $p \ge 5$ (de 1) de la lista del archivo:
    `nivel-derivado-<k>` con $k = ((p - 5) \bmod K) + 1$ (COR-025, NFR-000-06)."""
    if posicion <= NIVELES_CON_ESTILO:
        raise ValueError("la posición de un nivel derivado es posterior a la cuarta")
    variante = (posicion - NIVELES_CON_ESTILO - 1) % VARIANTES_DERIVADAS + 1
    return f"{CLASE_NIVEL_DERIVADO}-{variante}"


def _burbuja(nivel: str, estudios: Conteo, niveles: tuple[str, ...]) -> VistaBurbuja:
    n = estudios.valor
    radio = round(radio_de_burbuja(n), 2)
    tamano = 2 * (math.ceil(radio) + _MARGEN_DEL_SVG)
    return VistaBurbuja(
        nivel=nivel,
        clase_nivel=_clase_de_nivel(nivel, niveles),
        estudios=estudios,
        numero=n,
        radio=radio,
        tamano=tamano,
        centro=tamano // 2,
        caja=f"0 0 {tamano} {tamano}",
        saturada=burbuja_saturada(n),
    )


def _celda(
    i: int,
    j: int,
    intervencion: str,
    dimension: str,
    celda: conteo.Celda,
    niveles: tuple[str, ...],
    con_filtros: bool,
    seleccionada: bool = False,
) -> VistaCelda:
    con_estudios = [(nivel, c) for nivel, c in celda.por_nivel if c.valor > 0]
    return VistaCelda(
        fila=i,
        columna=j,
        intervencion=intervencion,
        dimension=dimension,
        estudios=celda.conteo,
        numero=celda.conteo.valor,
        vacia=celda.conteo.valor == 0,
        rotulo=textos.rotulo_cajon_vacio(con_filtros) if celda.conteo.valor == 0 else None,
        etiqueta=textos.etiqueta_cajon(
            intervencion,
            dimension,
            tuple((nivel, c.valor) for nivel, c in con_estudios),
            con_filtros=con_filtros,
        ),
        burbujas=tuple(_burbuja(nivel, c, niveles) for nivel, c in con_estudios),
        seleccionada=seleccionada,
    )


def _leyenda(
    resultado: ResultadoLectura,
    ofrecidos: tuple[str, ...],
    estudios: Conteo,
    marcados: frozenset[str] | None,
) -> tuple[VistaNivel, ...]:
    """La leyenda = el control de nivel: una entrada por nivel que el control ofrece (los del
    archivo y, si corresponde, «Sin nivel» al final), con los estudios del mapa de cada uno.

    `estudios` son los del mapa que cumplen el filtro aplicado; `marcados` es lo aplicado en el
    control de nivel (`None`: todos). Un estudio sin nivel, con «No aplica…» o con un nivel fuera
    de la lista ya trae `SIN_NIVEL` desde la lectura (contrato §9).
    """
    niveles = resultado.esquema.niveles
    por_ref = {d.ref: d for d in resultado.corpus.documentos}
    grupos: dict[str, list[RefFila]] = {nivel: [] for nivel in ofrecidos}
    for ref in estudios.filas:
        grupos[por_ref[ref].nivel].append(ref)
    return tuple(
        VistaNivel(
            nombre=nivel,
            clase=_clase_de_nivel(nivel, niveles),
            estudios=Conteo(tuple(refs)),
            numero=len(refs),
            posicion=posicion,
            valor=str(posicion),
            identificador=f"filtro-{CAMPO_NIVEL}-{posicion}",
            marcado=marcados is None or nivel in marcados,
            cuenta=textos.cuenta_en_el_mapa(len(refs)),
        )
        for posicion, (nivel, refs) in enumerate(grupos.items())
    )


def _control_de_lista(
    campo: str,
    clave_del_titulo: str,
    ofrecidas: tuple[str, ...],
    marcadas: frozenset[str] | None,
) -> VistaControl:
    """Un control de lista con sus opciones por posición; sin filtro en él, todas marcadas."""
    return VistaControl(
        campo=campo,
        titulo=textos.fijo(clave_del_titulo),
        opciones=tuple(
            VistaOpcion(
                valor=str(posicion),
                rotulo=rotulo,
                marcada=marcadas is None or rotulo in marcadas,
                identificador=f"filtro-{campo}-{posicion}",
            )
            for posicion, rotulo in enumerate(ofrecidas)
        ),
    )


def _control_de_anios(
    limites: tuple[int, int] | None, aplicado: tuple[int, int] | None
) -> VistaAnios | None:
    """El control de año con los límites de la matriz y lo aplicado (los límites sin filtro)."""
    if limites is None:
        return None
    minimo, maximo = limites
    desde, hasta = aplicado if aplicado is not None else limites
    return VistaAnios(
        titulo=textos.fijo("filtros.control.anio"),
        rotulo_desde=textos.fijo("filtros.anio.desde"),
        rotulo_hasta=textos.fijo("filtros.anio.hasta"),
        campo_desde=CAMPO_DESDE,
        campo_hasta=CAMPO_HASTA,
        minimo=minimo,
        maximo=maximo,
        desde=desde,
        hasta=hasta,
    )


def _de_las_ofrecidas(
    ofrecidas: tuple[str, ...], marcadas: frozenset[str] | None
) -> list[str] | None:
    """Lo marcado en el orden en que el control lo ofrece; `None` si el control no está activo."""
    if marcadas is None:
        return None
    return [valor for valor in ofrecidas if valor in marcadas]


def vista_filtros(sesion: Sesion, m: conteo.Mapa) -> VistaFiltros:
    """El bloque «Filtros y leyenda» de la sesión: lo último aplicado (FR-002-09 a FR-002-13).

    `m` es el mapa de la sesión con su filtro aplicado (`conteo.mapa(esquema, corpus, filtro)`):
    de él salen las cuentas de la leyenda y el «n de N» del resumen. Los controles se dibujan con lo
    aplicado, no con lo que la persona movió sin aplicar (E6). Ver `VistaFiltros` para el contrato
    con las plantillas.
    """
    resultado = sesion.resultado
    filtro: Filtro = sesion.filtro
    ofrecidas = opciones(resultado.esquema, resultado.corpus)
    niveles = _leyenda(resultado, ofrecidas.niveles, m.estudios, filtro.niveles)
    activos_ahora = activos(filtro)
    return VistaFiltros(
        titulo=textos.titulo_de_filtros(len(activos_ahora)),
        numero_de_activos=len(activos_ahora),
        resumen=textos.resumen_de_filtros(
            tipos_fuente=_de_las_ofrecidas(ofrecidas.tipos_fuente, filtro.tipos_fuente),
            metodologias=_de_las_ofrecidas(ofrecidas.metodologias, filtro.metodologias),
            niveles=_de_las_ofrecidas(ofrecidas.niveles, filtro.niveles),
            anios=filtro.anios,
            n=m.estudios.valor,
            total=m.total.valor,
        ),
        tipo_fuente=_control_de_lista(
            CAMPO_TIPO_FUENTE,
            "filtros.control.tipo_fuente",
            ofrecidas.tipos_fuente,
            filtro.tipos_fuente,
        ),
        metodologia=_control_de_lista(
            CAMPO_METODOLOGIA,
            "filtros.control.metodologia",
            ofrecidas.metodologias,
            filtro.metodologias,
        ),
        titulo_niveles=textos.fijo("filtros.control.nivel"),
        campo_nivel=CAMPO_NIVEL,
        niveles=niveles,
        nota_sin_nivel=(
            textos.fijo("filtros.nota_sin_nivel") if SIN_NIVEL in ofrecidas.niveles else None
        ),
        anios=_control_de_anios(ofrecidas.anios, filtro.anios),
        texto_e6=textos.fijo("filtros.e6"),
        boton_actualizar=textos.fijo("filtros.boton.actualizar"),
        boton_restablecer=textos.fijo("filtros.boton.restablecer"),
        ruta_actualizar=RUTA_ACTUALIZAR,
        ruta_restablecer=RUTA_RESTABLECER,
    )


def vista_mapa(
    sesion: Sesion,
    config: ConfiguracionColofon,
    seleccion: tuple[int, int] | None = None,
) -> VistaMapa:
    """La vista del mapa de la sesión, con el filtro aplicado (FR-002-01 a FR-002-04, FR-002-17).

    Convierte `conteo.mapa(esquema, corpus, filtro)` en la cajonera: filas y columnas en el orden
    del archivo, una burbuja por nivel con estudios y, en los cajones en 0, el rótulo de
    «ningún estudio registrado» (con filtros activos, «… con los filtros activos»). El radio de
    cada burbuja es $\\min(10\\sqrt{n},\\ 28)$ y no depende del resto de la vista. Los avisos de
    lectura incluyen los estudios empíricos que aún no entran al mapa, calculados sin filtro para
    que
    el aviso no desaparezca al filtrar (COR-021). El bloque de filtros y la leyenda salen de
    `vista_filtros`. Ver `VistaMapa` para el contrato con las plantillas.

    `seleccion` es el cajón (fila, columna) que se abre en el margen al volver de la ficha
    (F-002-2, paso 5): su celda sale `seleccionada` y `margen` trae sus fichas. Una posición que no
    existe se ignora.
    """
    resultado = sesion.resultado
    esquema = resultado.esquema
    con_filtros = bool(activos(sesion.filtro))
    seleccion = seleccion if _cajon_existe(esquema, seleccion) else None
    m = conteo.mapa(esquema, resultado.corpus, sesion.filtro)
    filtros = vista_filtros(sesion, m)
    niveles = esquema.niveles
    filas = tuple(
        VistaFila(
            nombre=intervencion,
            posicion=i,
            celdas=tuple(
                _celda(
                    i,
                    j,
                    intervencion,
                    dimension,
                    m.celdas[(intervencion, dimension)],
                    niveles,
                    con_filtros,
                    seleccionada=seleccion == (i, j),
                )
                for j, dimension in enumerate(m.dimensiones)
            ),
        )
        for i, intervencion in enumerate(m.intervenciones)
    )
    hay_saturada = any(b.saturada for fila in filas for c in fila.celdas for b in c.burbujas)
    return VistaMapa(
        titulo=textos.fijo("mapa.titulo"),
        cabecera=_cabecera_con_matriz(resultado),
        colofon=colofon_de(config, resultado),
        avisos=vista_avisos(resultado, con_pendientes=True),
        aviso_sin_estudios=textos.aviso_mapa_sin_estudios() if m.total.valor == 0 else None,
        ayuda=textos.fijo("mapa.ayuda"),
        columnas=tuple(VistaEncabezado(d, j) for j, d in enumerate(m.dimensiones)),
        filas=filas,
        numero_de_dimensiones=len(m.dimensiones),
        numero_de_intervenciones=len(m.intervenciones),
        niveles=filtros.niveles,
        muestra_vacio=textos.muestra_cajon_vacio(con_filtros),
        rotulo_vacio=textos.rotulo_cajon_vacio(con_filtros),
        nota_tamano=textos.nota_tamano_maximo() if hay_saturada else None,
        hay_burbuja_saturada=hay_saturada,
        con_filtros=con_filtros,
        estudios=m.estudios,
        total=m.total,
        filtros=filtros,
        aviso_filtros_sin_estudios=(
            textos.aviso_filtros_sin_estudios()
            if con_filtros and m.total.valor > 0 and m.estudios.valor == 0
            else None
        ),
        archivo=resultado.identificacion.nombre_archivo,
        fecha_lectura=resultado.identificacion.fecha_lectura,
        margen=None if seleccion is None else vista_cajon(sesion, seleccion[0], seleccion[1]),
    )


# --------------------------------------------------------------------------------------------
# El detalle de un cajón, la ficha de un estudio y las definiciones: las vistas
# --------------------------------------------------------------------------------------------

_TEXTOS_DE_LA_FICHA: Final = (
    (Rol.PAIS_POBLACION, "ficha.texto.pais_poblacion"),
    (Rol.DELIMITADOR_INICIAL, "ficha.texto.dimensiones_evaluadas"),
    (Rol.DELIMITADOR_FINAL, "ficha.texto.indicadores"),
    (Rol.HALLAZGOS, "ficha.texto.hallazgos"),
    (Rol.VACIO, "ficha.texto.vacio"),
    (Rol.LIMITACIONES, "ficha.texto.limitaciones"),
    (Rol.APORTE, "ficha.texto.aporte"),
)
"""Los siete textos de FR-002-07, en su orden, con la clave del catálogo de su rótulo."""

_CATEGORIAS_DE_ENFOQUE: Final = {
    Enfoque.SI: "ficha.enfoque.si",
    Enfoque.NO: "ficha.enfoque.no",
    Enfoque.PARCIAL: "ficha.enfoque.parcial",
    Enfoque.SIN_CLASIFICAR: "ficha.enfoque.sin_clasificar",
    Enfoque.SIN_DILIGENCIAR: "ficha.enfoque.sin_diligenciar",
}


def _cajon_existe(esquema: Esquema, cajon: tuple[int, int] | None) -> bool:
    """Si (fila, columna) son posiciones del mapa: de 0 al número de filas y de columnas."""
    if cajon is None:
        return False
    fila, columna = cajon
    return 0 <= fila < len(esquema.intervenciones) and 0 <= columna < len(esquema.dimensiones)


def _anio_de(documento: Documento) -> str | None:
    """El año como texto; uno que no es un número se muestra como está escrito."""
    anio = documento.anio
    if anio is None:
        return None
    if isinstance(anio, AnioNoReconocido):
        return anio.texto
    return str(anio)


def _enlace_a_la_fuente(referencia: str | None) -> VistaEnlace | None:
    destino = enlace_de_referencia(referencia)
    if destino is None:
        return None
    return VistaEnlace(textos.fijo("ficha.abrir_fuente"), destino)


def _estudio(
    posicion: int, documento: Documento, niveles: tuple[str, ...], cajon: tuple[int, int]
) -> VistaEstudio:
    referencia = documento.textos.get(Rol.REFERENCIA)
    return VistaEstudio(
        posicion=posicion,
        ref=documento.ref,
        numero=documento.ref.numero,
        titulo=textos.titulo_de_ficha(documento.ref),
        referencia=referencia,
        enlace=_enlace_a_la_fuente(referencia),
        anio=_anio_de(documento),
        nivel=documento.nivel,
        clase_nivel=_clase_de_nivel(documento.nivel, niveles),
        tipo_fuente=documento.tipo_fuente,
        ficha=VistaEnlace(textos.rotulo_abrir_ficha(documento.ref), ruta_ficha(posicion, cajon)),
    )


def vista_cajon(sesion: Sesion, i: int, j: int) -> VistaCajon | None:
    """El margen del cajón (intervención `i`, dimensión `j`), por posición (FR-002-05).

    Los estudios son los de la celda de `conteo.mapa` con el filtro aplicado de la sesión: los
    mismos N.º que dan el número del cajón en el mapa, en el orden del archivo. Un estudio con dos
    intervenciones aparece en las dos filas. `None` si la posición no existe. Ver `VistaCajon`.
    """
    resultado = sesion.resultado
    esquema = resultado.esquema
    if not _cajon_existe(esquema, (i, j)):
        return None
    con_filtros = bool(activos(sesion.filtro))
    m = conteo.mapa(esquema, resultado.corpus, sesion.filtro)
    intervencion = m.intervenciones[i]
    dimension = m.dimensiones[j]
    estudios = m.celdas[(intervencion, dimension)].conteo
    por_ref = {d.ref: (k, d) for k, d in enumerate(resultado.corpus.documentos)}
    return VistaCajon(
        fila=i,
        columna=j,
        intervencion=intervencion,
        dimension=dimension,
        titulo=textos.titulo_de_cajon(intervencion, dimension),
        anuncio=textos.anuncio_de_cajon(intervencion, dimension),
        estudios=estudios,
        numero=estudios.valor,
        vacio=estudios.valor == 0,
        con_filtros=con_filtros,
        resumen=textos.resumen_de_cajon(estudios.filas, con_filtros),
        fichas=tuple(_estudio(*por_ref[ref], esquema.niveles, (i, j)) for ref in estudios.filas),
    )


def _unido(valores: tuple[str, ...]) -> str | None:
    return ", ".join(valores) if valores else None


def vista_ficha(
    sesion: Sesion,
    k: int,
    config: ConfiguracionColofon,
    cajon: tuple[int, int] | None = None,
) -> VistaFicha | None:
    """La ficha completa del documento en la posición `k` del archivo (FR-002-05, FR-002-07).

    Los textos van tal cual de `Documento.textos`; el escape es de la plantilla. `cajon` es el
    cajón de origen, si lo hay: «Volver al mapa: <fila> por <columna>» regresa al mapa con ese cajón
    seleccionado y con el mismo filtro (que vive en la sesión). `None` si la posición no existe;
    una posición de cajón que no existe se ignora. Ver `VistaFicha`.
    """
    resultado = sesion.resultado
    documentos = resultado.corpus.documentos
    if not 0 <= k < len(documentos):
        return None
    documento = documentos[k]
    esquema = resultado.esquema
    origen = cajon if _cajon_existe(esquema, cajon) else None
    if origen is None:
        volver = VistaEnlace(textos.rotulo_volver_al_mapa(), ruta_mapa())
    else:
        rotulo = textos.rotulo_volver_al_mapa(
            esquema.intervenciones[origen[0]], esquema.dimensiones[origen[1]]
        )
        volver = VistaEnlace(rotulo, ruta_mapa(origen))
    referencia = documento.textos.get(Rol.REFERENCIA)
    m = conteo.mapa(esquema, resultado.corpus, sesion.filtro)
    return VistaFicha(
        cabecera=_cabecera_con_matriz(resultado),
        colofon=colofon_de(config, resultado),
        posicion=k,
        ref=documento.ref,
        titulo=textos.titulo_de_ficha(documento.ref),
        referencia=referencia,
        enlace=_enlace_a_la_fuente(referencia),
        anio=_anio_de(documento),
        nivel=documento.nivel,
        clase_nivel=_clase_de_nivel(documento.nivel, esquema.niveles),
        datos=(
            VistaDato(textos.fijo("ficha.dato.tipo_documento"), documento.tipo_documento),
            VistaDato(textos.fijo("ficha.dato.tipo_fuente"), documento.tipo_fuente),
            VistaDato(textos.fijo("ficha.dato.intervenciones"), _unido(documento.intervenciones)),
            VistaDato(textos.fijo("ficha.dato.metodologia"), documento.metodologia),
            VistaDato(textos.fijo("ficha.dato.dimensiones"), _unido(documento.dimensiones)),
        ),
        textos=tuple(
            VistaTexto(textos.fijo(clave), documento.textos.get(rol))
            for rol, clave in _TEXTOS_DE_LA_FICHA
        ),
        enfoque=VistaEnfoque(
            rotulo=textos.fijo("ficha.enfoque.rotulo"),
            categoria=textos.fijo(_CATEGORIAS_DE_ENFOQUE[documento.enfoque]),
            texto=documento.textos.get(Rol.ENFOQUE),
        ),
        sin_texto=textos.fijo("ficha.sin_texto"),
        volver=volver,
        filtros=vista_filtros(sesion, m).resumen,
    )


def vista_definicion(
    sesion: Sesion, definiciones: Definiciones, eje: Eje, posicion: int
) -> VistaDefinicion | None:
    """La definición del nombre de una fila o columna, por posición (FR-002-08, ADR-004 punto 4).

    `eje` es «fila» (la intervención en esa posición) o «columna» (la dimensión). El texto es el
    del equipo, tal cual; si el archivo no existe o no define ese nombre, `disponible` es falso y la
    plantilla escribe «Definición no disponible.». `None` si la posición o el eje no existen.
    """
    esquema = sesion.resultado.esquema
    if eje == EJE_FILA:
        nombres = esquema.intervenciones
    elif eje == EJE_COLUMNA:
        nombres = esquema.dimensiones
    else:
        return None
    if not 0 <= posicion < len(nombres):
        return None
    nombre = nombres[posicion]
    texto = definiciones.de(nombre)
    return VistaDefinicion(
        eje=eje,
        posicion=posicion,
        nombre=nombre,
        titulo=nombre,
        texto=texto,
        disponible=texto is not None,
        no_disponible=textos.fijo("definicion.no_disponible"),
    )
