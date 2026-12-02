"""M06 `egm.filtros`: semántica de los cuatro filtros del mapa (arquitectura §6.1; contrato §5).

Plan 002. Fase 2 (T-002-06 y lo que T-002-07 necesita de ella): el tipo `Filtro`, el valor
`SIN_FILTRO` y el predicado `cumple_estudio`. Historia 4 (T-002-20): las opciones de cada control
(`opciones`), la selección de la persona (`Seleccion`), la regla de «activo» (`normalizar`) y los
controles activos (`activos`). Plan 003 (T-003-53): `cumple_documento`, el predicado de los
documentos de las cifras del tablero.

Un filtro es un predicado sobre las filas (contrato §5). Cada uno de sus cuatro controles vale
`None` cuando no está activo (no deja fuera a nadie) o lo que deja pasar cuando lo está:

- `tipos_fuente`, `metodologias`, `niveles`: los valores de la lista que pasan. Una fila los cumple
  si su valor es uno de ellos. `niveles` puede contener `SIN_NIVEL` (FR-002-12);
- `anios`: el rango de años, con los dos extremos incluidos (FR-002-10).

Varios controles activos se combinan por conjunción y un control admite varios valores (FR-002-11).
Una celda vacía no cumple un filtro activo y el estudio no aparece; la única excepción es la entrada
«Sin nivel» del filtro de nivel, que sí recoge la celda vacía, el valor «No aplica…» y el que no
está en la lista (el lector ya los deja como `SIN_NIVEL`, contrato §9). Un año que no es entero
(`AnioNoReconocido`) o vacío no cumple un filtro de año activo (contrato §4, regla 12).

**Regla de «activo»** (contrato §5, FR-002-19): lo que la persona marca en los controles es una
`Seleccion`, y solo `normalizar` decide qué queda activo. Un control queda activo si, al aplicarse,
deja fuera alguno de los valores que ofrece (`opciones`) o estrecha el rango de años que ofrece; un
control sin tocar, con todos sus valores o con el rango completo queda en `None` y no deja fuera a
los estudios de celda vacía. Un conjunto vacío es un control activo que no deja pasar a nadie.

Las opciones de cada control salen del archivo: la lista de validación o, sin lista, los valores
presentes (los fija M04 en el `Esquema`); el nivel agrega «Sin nivel» al final cuando hay estudios
del mapa sin nivel (vacío, «No aplica…» o fuera de la lista; M05 los lee todos como `SIN_NIVEL`) o
documentos no empíricos (FR-002-12, decisión de Jairo, 21-nov-2026); el año ofrece el mínimo y el
máximo de los años reconocidos de todos los documentos.

Reglas del núcleo (arquitectura §4.1): importa solo `egm.modelo`; sin entrada ni salida y sin estado
global. Las categorías vienen de la matriz: este módulo no escribe ninguna.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Final

from egm.modelo import SIN_NIVEL, Corpus, Documento, Esquema, EstadoDocumento

__all__ = [
    "CONTROLES",
    "SIN_FILTRO",
    "Filtro",
    "OpcionesFiltro",
    "Seleccion",
    "activos",
    "cumple_documento",
    "cumple_estudio",
    "normalizar",
    "opciones",
]


@dataclass(frozen=True, slots=True)
class Filtro:
    """Los cuatro filtros del mapa; `None` es «control no activo» (contrato §5)."""

    tipos_fuente: frozenset[str] | None = None
    """Tipos de fuente que pasan."""
    metodologias: frozenset[str] | None = None
    """Metodologías que pasan."""
    niveles: frozenset[str] | None = None
    """Niveles de evidencia que pasan; puede contener `SIN_NIVEL`."""
    anios: tuple[int, int] | None = None
    """Rango de años, con los dos extremos incluidos."""


SIN_FILTRO: Final = Filtro()
"""Ningún control activo: todo estudio cumple (FR-002-19)."""


def _en_lista(valor: str | None, elegidos: frozenset[str] | None) -> bool:
    """El valor es uno de los elegidos; una celda vacía no cumple un control activo."""
    if elegidos is None:
        return True
    return valor is not None and valor in elegidos


_ESTADOS_SIN_NIVEL_NO_CUMPLE: Final = frozenset(
    {EstadoDocumento.EMPIRICO_PENDIENTE, EstadoDocumento.SIN_TIPO_VALIDO}
)
"""Estados cuyo documento sin nivel no cumple un filtro de nivel activo."""


def _en_nivel(documento: Documento, niveles: frozenset[str] | None) -> bool:
    """El nivel del documento es uno de los elegidos; `SIN_NIVEL` cubre vacío y «No aplica…».

    Un estudio empírico pendiente sin nivel **no** se trata como «Sin nivel» (decisión de Jairo,
    21-nov-2026, NC-INT-2): no cumple un filtro de nivel activo, ni siquiera con `SIN_NIVEL`.
    Lo mismo vale para un documento «Sin tipo de documento válido» con nivel vacío o «No aplica…»
    (contrato §5; decisión de Jairo, 1-dic-2026; COR-033); con un nivel de la lista, cumple si está
    entre los elegidos.
    """
    if niveles is None:
        return True
    if documento.nivel == SIN_NIVEL and documento.estado in _ESTADOS_SIN_NIVEL_NO_CUMPLE:
        return False
    return documento.nivel in niveles


def _en_rango(anio: object, rango: tuple[int, int] | None) -> bool:
    """El año es un entero dentro del rango, extremos incluidos; vacío o no reconocido, no."""
    if rango is None:
        return True
    desde, hasta = rango
    return isinstance(anio, int) and desde <= anio <= hasta


def cumple_estudio(doc: Documento, filtro: Filtro) -> bool:
    """Si el estudio pasa los cuatro controles del filtro: conjunción (FR-002-11).

    Un control no activo (`None`) deja pasar a todos, también a los de celda vacía. Con un control
    activo, una celda vacía no cumple, salvo «Sin nivel» en el de nivel de evidencia (FR-002-12).
    """
    return (
        _en_lista(doc.tipo_fuente, filtro.tipos_fuente)
        and _en_lista(doc.metodologia, filtro.metodologias)
        and _en_nivel(doc, filtro.niveles)
        and _en_rango(doc.anio, filtro.anios)
    )


def cumple_documento(doc: Documento, filtro: Filtro) -> bool:
    """Si el documento pasa el filtro en las cifras de documentos del tablero (FR-003-14).

    Igual que `cumple_estudio`, salvo en el control de nivel: un documento no empírico se trata como
    «Sin nivel», de modo que cumple un filtro de nivel activo si y solo si «Sin nivel» está entre
    los niveles que pasan (decisión de Jairo, 21-nov-2026). Un empírico pendiente sin nivel no
    cumple un filtro de nivel activo (NC-INT-2), como en `cumple_estudio`.

    Un documento «Sin tipo de documento válido» cumple un filtro de nivel activo solo si su nivel es
    uno de los elegidos de la lista; vacío o «No aplica…» no lo cumple (COR-033).
    """
    if doc.estado is EstadoDocumento.NO_EMPIRICO:
        if filtro.niveles is not None and SIN_NIVEL not in filtro.niveles:
            return False
        return (
            _en_lista(doc.tipo_fuente, filtro.tipos_fuente)
            and _en_lista(doc.metodologia, filtro.metodologias)
            and _en_rango(doc.anio, filtro.anios)
        )
    return cumple_estudio(doc, filtro)


# --------------------------------------------------------------------------------------------
# Opciones, selección y regla de «activo» (historia 4, T-002-20)
# --------------------------------------------------------------------------------------------

CONTROLES: Final = ("tipos_fuente", "metodologias", "niveles", "anios")
"""Los nombres de los cuatro controles de `Filtro`, en el orden en que se muestran y se nombran."""


@dataclass(frozen=True, slots=True)
class OpcionesFiltro:
    """Lo que ofrece cada control, en el orden del archivo (contrato §4.2 y §5; FR-002-09)."""

    tipos_fuente: tuple[str, ...]
    """Los tipos de fuente de la lista o, sin lista, los presentes en su orden de aparición."""
    metodologias: tuple[str, ...]
    """Las metodologías de la lista o, sin lista, las presentes en su orden de aparición."""
    niveles: tuple[str, ...]
    """Los niveles de la lista, sin «No aplica…», y `SIN_NIVEL` al final si corresponde."""
    anios: tuple[int, int] | None
    """Mínimo y máximo de los años reconocidos de todos los documentos; `None` si no hay ninguno."""


@dataclass(frozen=True, slots=True)
class Seleccion:
    """Lo que la persona marcó en los controles al pulsar «Actualizar vista»; sin aplicar todavía.

    `None` es un control que no se tocó: equivale a tenerlo todo marcado. Un conjunto vacío es un
    control sin ningún valor marcado. `normalizar` la convierte en el `Filtro` que se aplica.
    """

    tipos_fuente: frozenset[str] | None = None
    metodologias: frozenset[str] | None = None
    niveles: frozenset[str] | None = None
    anios: tuple[int, int] | None = None


def opciones(esquema: Esquema, corpus: Corpus) -> OpcionesFiltro:
    """Las opciones de los cuatro controles para esa matriz (FR-002-09, FR-002-12).

    «Sin nivel» se ofrece si algún estudio del mapa quedó sin nivel o si hay documentos no
    empíricos (aunque ningún estudio del mapa esté sin nivel, el control es uno solo para el mapa y
    el tablero).
    Un estudio empírico pendiente sin nivel no cuenta: no se trata como «Sin nivel» (NC-INT-2).
    """
    documentos = corpus.documentos
    hay_sin_nivel = any(
        (d.estado is EstadoDocumento.EN_EL_MAPA and d.nivel == SIN_NIVEL)
        or d.estado is EstadoDocumento.NO_EMPIRICO
        for d in documentos
    )
    anios = [d.anio for d in documentos if isinstance(d.anio, int)]
    return OpcionesFiltro(
        tipos_fuente=esquema.tipos_fuente.valores,
        metodologias=esquema.metodologias.valores,
        niveles=(*esquema.niveles, SIN_NIVEL) if hay_sin_nivel else esquema.niveles,
        anios=(min(anios), max(anios)) if anios else None,
    )


def _de_lista(marcadas: frozenset[str] | None, ofrecidas: Iterable[str]) -> frozenset[str] | None:
    """Lo marcado que el control ofrece, o `None` si no deja fuera ninguna opción."""
    if marcadas is None:
        return None
    todas = frozenset(ofrecidas)
    elegidas = marcadas & todas
    return None if todas <= elegidas else elegidas


def _de_anios(
    rango: tuple[int, int] | None, limites: tuple[int, int] | None
) -> tuple[int, int] | None:
    """El rango recortado a los límites del control, o `None` si no estrecha el que se ofrece."""
    if rango is None or limites is None:
        return None
    minimo, maximo = limites
    desde, hasta = rango
    if desde <= minimo and hasta >= maximo:
        return None
    return (max(desde, minimo), min(hasta, maximo))


def normalizar(seleccion: Seleccion, opciones: OpcionesFiltro) -> Filtro:
    """El `Filtro` que resulta de aplicar la selección, con la regla de «activo» del contrato §5.

    Cada control queda en `None` si no deja fuera ningún valor de los que ofrece (o si el rango de
    años cubre el que ofrece); si no, queda con lo marcado que el control ofrece, o con el rango
    recortado a sus límites (FR-002-19). Con todos los controles en `None` el resultado es igual a
    `SIN_FILTRO`.
    """
    return Filtro(
        tipos_fuente=_de_lista(seleccion.tipos_fuente, opciones.tipos_fuente),
        metodologias=_de_lista(seleccion.metodologias, opciones.metodologias),
        niveles=_de_lista(seleccion.niveles, opciones.niveles),
        anios=_de_anios(seleccion.anios, opciones.anios),
    )


def activos(filtro: Filtro) -> tuple[str, ...]:
    """Los nombres de los controles activos (los que no son `None`), en el orden de `CONTROLES`.

    Es lo que decide si se muestra «n de N» y cuántos filtros dice el bloque de filtros (FR-002-13).
    """
    return tuple(nombre for nombre in CONTROLES if getattr(filtro, nombre) is not None)
