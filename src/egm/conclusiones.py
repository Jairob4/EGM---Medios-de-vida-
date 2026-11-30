"""M09 `egm.conclusiones`: cifras clave y las seis conclusiones como datos (arquitectura §6.1, M09).

Plan 003, Fase 2 (T-003-08): solo los tipos públicos, sin lógica de cálculo. `cifras_clave` y
`conclusiones` llegan con las historias 1 y 2.

Todo número que estos tipos exponen es un `Conteo` (ADR-001, P2): su valor es la longitud
de su lista de filas, de modo que cada número se abre en sus N.º (NFR-000-02). La excepción es
el número de cruces, que es la longitud de una tupla de `Cruce` (NC-P003-2), y `Conclusion.numero`,
que identifica la conclusión (1 a 6) y no es una cifra. Los tipos son inmutables.

[NEEDS CLARIFICATION: la arquitectura §6.1 fija los campos de `Conclusion` (`numero`, `caso`,
`sosten`, `revisados`, `detalle`) pero no los de `CifrasClave` ni los de `ItemConclusion`; los
nombres de este módulo son una propuesta del plan 003 que sigue la lista de «Interfaz pública»
de M09 y los comentarios de T-003-08 y NC-P003-2.]
"""

from dataclasses import dataclass
from typing import Final, Literal, get_args

from egm.modelo import Conteo, Enfoque, RefFila

__all__ = [
    "CASOS",
    "Caso",
    "Cifra",
    "CifraCeldas",
    "CifrasClave",
    "Conclusion",
    "Cruce",
    "ItemConclusion",
]

Caso = Literal["con_casos", "sin_casos", "sin_estudios_filtro", "no_disponible"]
"""Los cuatro casos de una conclusión (arquitectura §6.1, M09)."""

CASOS: Final[tuple[str, ...]] = get_args(Caso)
"""Los mismos cuatro casos como valores, para validar."""


@dataclass(frozen=True, slots=True)
class Cifra:
    """Una cifra clave de documentos o de estudios: $n$ con el filtro aplicado y $N$ sin filtrar.

    Sin filtro, $n = N$ (contrato §5).
    """

    n: Conteo
    total: Conteo
    """$N$: el total sin filtrar del mismo elemento."""


@dataclass(frozen=True, slots=True)
class Cruce:
    """Un cruce intervención × dimensión (una celda del mapa) con los estudios que lo ocupan."""

    intervencion: str
    dimension: str
    estudios: Conteo
    """Los estudios de la celda; sin estudios es un `Conteo` vacío."""


@dataclass(frozen=True, slots=True)
class CifraCeldas:
    """Una cifra de celdas: la lista de cruces (su número es la longitud de la tupla, NC-P003-2).

    `estudios` son los N.º de los estudios que ocupan esos cruces (celdas con estudios) o los
    estudios revisados (celdas sin ningún estudio registrado).
    """

    cruces: tuple[Cruce, ...]
    estudios: Conteo

    @property
    def n(self) -> int:
        """Cuántas celdas: la longitud de `cruces`."""
        return len(self.cruces)


@dataclass(frozen=True, slots=True)
class CifrasClave:
    """Las cifras clave del tablero (FR-003-01, FR-003-02, FR-003-21), cada una con $n$ y $N$."""

    documentos: Cifra
    """$R$: los documentos."""
    empiricos: Cifra
    """$E$: los estudios empíricos registrados."""
    mapa: Cifra
    """$M$: los estudios del mapa."""
    pendientes: Cifra
    """$P$: los estudios empíricos que aún no entran al mapa (FR-003-21)."""
    celdas_con_estudios: CifraCeldas
    celdas_sin_estudios: CifraCeldas

    @property
    def total_celdas(self) -> int:
        """El total de celdas, $|\\mathcal{I}| \\cdot |\\mathcal{J}|$ (FR-003-02)."""
        return self.celdas_con_estudios.n + self.celdas_sin_estudios.n


@dataclass(frozen=True, slots=True)
class ItemConclusion:
    """Un renglón de detalle de una conclusión; solo se llenan las partes que su conclusión usa.

    Una conclusión llena `rotulo` y `conteo` y, según sea, `cruce` (conclusiones 1, 2 y 6),
    `por_nivel` (2), `por_enfoque` (3), `par` (4), `composicion` (5) o `textos` (6).
    """

    rotulo: str
    conteo: Conteo
    cruce: tuple[str, str] | None = None
    """(intervención, dimensión) del cruce."""
    por_nivel: tuple[tuple[str, Conteo], ...] = ()
    por_enfoque: tuple[tuple[Enfoque, Conteo], ...] = ()
    par: tuple[str, str] | None = None
    """El par de intervenciones o de dimensiones de la conclusión 4."""
    composicion: tuple[tuple[str, Conteo], ...] = ()
    textos: tuple[tuple[RefFila, tuple[tuple[str, str | None], ...]], ...] = ()
    """Por estudio, los textos tal cual: (campo, texto); un campo vacío es `None`."""


@dataclass(frozen=True, slots=True)
class Conclusion:
    """Una de las seis conclusiones, como datos (FR-003-04)."""

    numero: int
    """1 a 6."""
    caso: Caso
    sosten: Conteo
    """Los estudios o los documentos que la sostienen."""
    revisados: Conteo
    detalle: tuple[ItemConclusion, ...] = ()

    def __post_init__(self) -> None:
        if not 1 <= self.numero <= 6:
            raise ValueError("el número de la conclusión debe ser de 1 a 6")
        if self.caso not in CASOS:
            raise ValueError("el caso de la conclusión no es uno de los cuatro de M09")
