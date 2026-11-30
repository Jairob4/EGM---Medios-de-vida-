"""M06 `egm.filtros`: semántica de los cuatro filtros del mapa (arquitectura §6.1; contrato §5).

Parte del plan 002 que llega con la Fase 2 (T-002-06 y lo que T-002-07 necesita de ella): el tipo
`Filtro`, el valor `SIN_FILTRO` y el predicado `cumple_estudio`. Las opciones de cada control, la
regla de «activo» (`opciones`, `normalizar`, `activos`) llegan con la historia 4 (T-002-20), y
`cumple_documento`, con el plan 003.

Un filtro es un predicado sobre las filas (contrato §5). Cada uno de sus cuatro controles vale
`None` cuando no está activo (no deja fuera a nadie) o lo que deja pasar cuando lo está:

- `tipos_fuente`, `metodologias`, `niveles`: los valores de la lista que pasan. Una fila los cumple
  si su valor es uno de ellos. `niveles` puede contener `SIN_NIVEL` (FR-002-12);
- `anios`: el rango de años, con los dos extremos incluidos (FR-002-10).

Varios controles activos se combinan por conjunción y un control admite varios valores (FR-002-11).
Una celda vacía no cumple un filtro activo y el estudio no aparece; la única excepción es la entrada
«Sin nivel» del filtro de nivel, que sí recoge la celda vacía y el valor «No aplica…» (el lector ya
los deja como `SIN_NIVEL`). Un año que no es entero (`AnioNoReconocido`) o vacío no cumple un filtro
de año activo (contrato §4, regla 12).

Reglas del núcleo (arquitectura §4.1): importa solo `egm.modelo`; sin entrada ni salida y sin estado
global. Las categorías vienen de la matriz: este módulo no escribe ninguna.
"""

from dataclasses import dataclass
from typing import Final

from egm.modelo import SIN_NIVEL, Documento, EstadoDocumento

__all__ = [
    "SIN_FILTRO",
    "Filtro",
    "cumple_estudio",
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


def _en_nivel(documento: Documento, niveles: frozenset[str] | None) -> bool:
    """El nivel del documento es uno de los elegidos; `SIN_NIVEL` cubre vacío y «No aplica…».

    Un estudio empírico pendiente sin nivel **no** se trata como «Sin nivel» (decisión de Jairo,
    21-nov-2026, NC-INT-2): no cumple un filtro de nivel activo, ni siquiera con `SIN_NIVEL`.
    """
    if niveles is None:
        return True
    if documento.nivel == SIN_NIVEL and documento.estado is EstadoDocumento.EMPIRICO_PENDIENTE:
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
