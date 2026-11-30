"""M11 `egm.porcentajes`: política de porcentajes, inactiva por defecto (arquitectura §6.1, M11).

Plan 003 (T-003-06; NFR-000-07, FR-003-17). La herramienta muestra conteos, no porcentajes, mientras
el número de estudios sea pequeño. Esta capacidad existe pero está apagada: la política trae el
interruptor apagado y $n_{min} = 100$, ambos configurables (`app.configuracion`). Un porcentaje solo
se permite si el interruptor está encendido y su denominador cumple $n \\ge n_{min}$; el denominador
nunca es el total de documentos, sino el conjunto sobre el que se calcula (un
`Conteo`). Ninguna vista
de esta versión pide porcentajes.
"""

from dataclasses import dataclass

from egm.modelo import Conteo

__all__ = ["PoliticaPorcentajes", "permitido"]


@dataclass(frozen=True, slots=True)
class PoliticaPorcentajes:
    """El interruptor de porcentajes y su umbral $n_{min}$ (por defecto, apagado y 100)."""

    activo: bool = False
    n_min: int = 100


def permitido(politica: PoliticaPorcentajes, denominador: Conteo) -> bool:
    """Si un porcentaje sobre `denominador` se puede mostrar: encendido y $n \\ge n_{min}$."""
    return politica.activo and denominador.valor >= politica.n_min
