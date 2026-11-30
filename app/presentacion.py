"""M17 `app.presentacion`: los modelos de vista de la capa web (arquitectura §6.2, M17).

Convierte los resultados del núcleo en modelos de vista **inmutables** que las plantillas
(`app/plantillas`, M18) dibujan sin calcular ni formatear nada: los textos los arma `egm.textos`
(M10), el colofón lo compone `app.colofon` (M21) y aquí solo se ordenan y se reúnen. Esta parte
(plan 001, Fase 7) cubre el inicio (V0), los mensajes de carga (V1), la cabecera corrida, los avisos
de lectura (V2, antes de cualquier cifra) y el colofón. El plan 002 agrega el mapa (`vista_mapa`,
T-002-13; su contrato está en la clase `VistaMapa`), que desde T-002-16 es lo que dibuja
`GET /vista/resultado`; la vista provisional del resultado (NC-P001-1) ya no existe. Los planes
002 y 003 agregan además la ficha, los filtros y el tablero.

Los nombres `Vista*` y sus campos son los que declaran en su cabecera las plantillas del
`disenador-front`; cada campo está descrito allí. La arquitectura no fija estos nombres.
"""

import math
from dataclasses import dataclass
from datetime import timedelta
from typing import Final, Literal, cast

from app.colofon import ConfiguracionColofon, VistaColofon, componer
from app.sesiones import AVISO_INACTIVIDAD, INACTIVIDAD, CausaFin, Sesion
from egm import conteo, textos
from egm.archivo import LIMITE_BYTES
from egm.filtros import SIN_FILTRO
from egm.modelo import (
    SIN_NIVEL,
    Conteo,
    FalloContrato,
    Rechazo,
    RefFila,
    ResultadoLectura,
)
from egm.verificacion import Verificacion

__all__ = [
    "CLASE_NIVEL_DERIVADO",
    "CLASE_SIN_NIVEL",
    "DESTINO_RESULTADO",
    "NIVELES_CON_ESTILO",
    "RADIO_BASE",
    "RADIO_MAXIMO",
    "VistaAvisoInactividad",
    "VistaAvisos",
    "VistaBurbuja",
    "VistaCabecera",
    "VistaCelda",
    "VistaEncabezado",
    "VistaEnlace",
    "VistaFila",
    "VistaInicio",
    "VistaLimite",
    "VistaMapa",
    "VistaMensaje",
    "VistaNivel",
    "VistaPagina",
    "burbuja_saturada",
    "cabecera_de",
    "colofon_de",
    "radio_de_burbuja",
    "vista_avisos",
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
CLASE_NIVEL_DERIVADO: Final = "nivel-derivado"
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
    """`nivel-1` … `nivel-4` por la posición del nivel en la lista del archivo, `nivel-derivado`
    si es posterior a la cuarta y `sin-nivel` para «Sin nivel»."""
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
    """Una entrada de la leyenda: un nivel de evidencia, con su muestra y su cuenta en el mapa."""

    nombre: str
    clase: str
    """La misma clase que usan sus burbujas: la muestra de la leyenda lleva `muestra <clase>`."""
    estudios: Conteo
    """Los estudios del mapa (con el filtro aplicado) de ese nivel."""
    numero: int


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

    Leyenda: `niveles` (una entrada por nivel del archivo y «Sin nivel» al final, con su clase y su
    cuenta en el mapa), `muestra_vacio` (la muestra del cajón vacío), y `nota_tamano`, que solo
    existe cuando alguna burbuja llegó al tamaño máximo (`hay_burbuja_saturada`).

    Estado del filtro: `con_filtros` es verdadero cuando hay un filtro aplicado; entonces los
    rótulos
    de cajón vacío son los de «con los filtros activos» y ningún texto dice «brecha». `estudios` es
    $n$ (estudios del mapa que cumplen el filtro) y `total` es $N$; los muestra el resumen de
    filtros
    (historia 4).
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


def _clase_de_nivel(nivel: str, niveles: tuple[str, ...]) -> str:
    """La clase de estilo de un nivel: por su posición en la lista del archivo (NFR-000-06)."""
    if nivel == SIN_NIVEL:
        return CLASE_SIN_NIVEL
    posicion = niveles.index(nivel) + 1
    return f"nivel-{posicion}" if posicion <= NIVELES_CON_ESTILO else CLASE_NIVEL_DERIVADO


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
    )


def _leyenda(resultado: ResultadoLectura, estudios: Conteo) -> tuple[VistaNivel, ...]:
    """Una entrada por nivel del archivo y «Sin nivel» al final, con los estudios del mapa de cada
    uno. Un nivel que no está en la lista se cuenta en «Sin nivel», como en el mapa."""
    niveles = resultado.esquema.niveles
    por_ref = {d.ref: d for d in resultado.corpus.documentos}
    grupos: dict[str, list[RefFila]] = {nivel: [] for nivel in (*niveles, SIN_NIVEL)}
    for ref in estudios.filas:
        nivel = por_ref[ref].nivel
        grupos[nivel if nivel in niveles else SIN_NIVEL].append(ref)
    return tuple(
        VistaNivel(
            nombre=nivel,
            clase=_clase_de_nivel(nivel, niveles),
            estudios=Conteo(tuple(refs)),
            numero=len(refs),
        )
        for nivel, refs in grupos.items()
    )


def vista_mapa(sesion: Sesion, config: ConfiguracionColofon) -> VistaMapa:
    """La vista del mapa de la sesión, con el filtro aplicado (FR-002-01 a FR-002-04, FR-002-17).

    Convierte `conteo.mapa(esquema, corpus, filtro)` en la cajonera: filas y columnas en el orden
    del archivo, una burbuja por nivel con estudios y, en los cajones en 0, el rótulo de
    «ningún estudio registrado» (con filtros activos, «… con los filtros activos»). El radio de
    cada burbuja es $\\min(10\\sqrt{n},\\ 28)$ y no depende del resto de la vista. Los avisos de
    lectura incluyen los estudios empíricos que aún no entran al mapa, calculados sin filtro para
    que
    el aviso no desaparezca al filtrar (COR-021). Ver `VistaMapa` para el contrato con las
    plantillas.
    """
    resultado = sesion.resultado
    esquema = resultado.esquema
    con_filtros = sesion.filtro != SIN_FILTRO
    m = conteo.mapa(esquema, resultado.corpus, sesion.filtro)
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
        niveles=_leyenda(resultado, m.estudios),
        muestra_vacio=textos.muestra_cajon_vacio(con_filtros),
        rotulo_vacio=textos.rotulo_cajon_vacio(con_filtros),
        nota_tamano=textos.nota_tamano_maximo() if hay_saturada else None,
        hay_burbuja_saturada=hay_saturada,
        con_filtros=con_filtros,
        estudios=m.estudios,
        total=m.total,
    )
