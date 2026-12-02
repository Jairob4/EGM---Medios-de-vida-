"""M09 `egm.conclusiones`: cifras clave y las seis conclusiones como datos (arquitectura §6.1, M09).

Plan 003: los tipos públicos (Fase 2, T-003-08), `cifras_clave` (historia 1), `conclusiones`
(historia 2) y, con la historia 3 (T-003-54), el filtro aplicado: cada cifra trae $n$ con el filtro
y $N$ sin él, y una conclusión sin estudios que cumplan el filtro queda en `sin_estudios_filtro`.

Todo número que estos tipos exponen es un `Conteo` (ADR-001, P2): su valor es la longitud
de su lista de filas, de modo que cada número se abre en sus N.º (NFR-000-02). La excepción es
el número de cruces, que es la longitud de una tupla de `Cruce` (NC-P003-2), y `Conclusion.numero`,
que identifica la conclusión (1 a 6) y no es una cifra. Los tipos son inmutables.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Final, Literal, get_args

from egm.conteo import Mapa, conjuntos, coocurrencias, evaluacion_impacto, mapa
from egm.filtros import SIN_FILTRO, Filtro, activos
from egm.modelo import (
    AnioNoReconocido,
    Conteo,
    Corpus,
    Documento,
    Enfoque,
    Esquema,
    EstadoDocumento,
    RefFila,
    Rol,
)

__all__ = [
    "ANIO_NO_RECONOCIDO_FILA",
    "C4_DIMENSIONES_JUNTAS",
    "C4_DIMENSIONES_NUNCA",
    "C4_DIMENSIONES_SIN_ESTUDIOS",
    "C4_INTERVENCIONES_JUNTAS",
    "C5_ANIO",
    "C5_METODOLOGIA",
    "C5_TIPO_DOCUMENTO",
    "C5_TIPO_FUENTE",
    "CAMPOS_DE_TEXTO",
    "CASOS",
    "SIN_DILIGENCIAR_FILA",
    "SIN_TIPO_VALIDO_FILA",
    "Caso",
    "Cifra",
    "CifraCeldas",
    "CifrasClave",
    "Conclusion",
    "Cruce",
    "ItemConclusion",
    "ENFOQUES_EN_ORDEN",
    "cifras_clave",
    "conclusiones",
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

    @property
    def estudios_distintos(self) -> Conteo:
        """Los estudios distintos que ocupan las celdas con estudios (FR-003-18, NFR-000-02)."""
        return self.celdas_con_estudios.estudios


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


def cifras_clave(esquema: Esquema, corpus: Corpus, filtro: Filtro = SIN_FILTRO) -> CifrasClave:
    """Las seis cifras clave del tablero, con el filtro aplicado (FR-003-01, FR-003-02, FR-003-21).

    Documentos $R$, estudios empíricos $E$, estudios del mapa $M$ y empíricos pendientes $P$ salen
    de `egm.conteo.conjuntos`; las celdas, de `egm.conteo.mapa`: una celda tiene estudios si
    $S(i, j) > 0$. El total de celdas es $|\\mathcal{I}| \\cdot |\\mathcal{J}|$ de las categorías
    del archivo, sin ninguna lista escrita en el código. Sin filtro, $n = N$ en cada cifra. Con
    `filtro`, $n$ es el total que lo cumple y $N$, el total sin filtrar del mismo elemento
    (FR-003-14); las celdas se recalculan con $S_\\varphi$ y las celdas sin ningún estudio traen
    los estudios revisados con el filtro, $M_\\varphi$ (COR-031).

    Las celdas con estudios traen los estudios distintos que las ocupan; las celdas sin ningún
    estudio registrado traen los estudios revisados ($M$), para que su cifra también se abra en
    N.º de la matriz (NFR-000-02).
    """
    k = conjuntos(corpus)
    k_f = conjuntos(corpus, filtro)
    m = mapa(esquema, corpus, filtro)
    con: list[Cruce] = []
    sin: list[Cruce] = []
    ocupantes: set[RefFila] = set()
    for intervencion in m.intervenciones:
        for dimension in m.dimensiones:
            estudios = m.celdas[(intervencion, dimension)].conteo
            ocupantes.update(estudios.filas)
            (con if estudios.valor else sin).append(Cruce(intervencion, dimension, estudios))
    return CifrasClave(
        documentos=Cifra(k_f.r, k.r),
        empiricos=Cifra(k_f.e, k.e),
        mapa=Cifra(m.estudios, m.total),
        pendientes=Cifra(k_f.p, k.p),
        celdas_con_estudios=CifraCeldas(
            tuple(con), Conteo(tuple(sorted(ocupantes, key=lambda ref: ref.fila)))
        ),
        celdas_sin_estudios=CifraCeldas(tuple(sin), m.estudios),
    )


# --------------------------------------------------------------------------------------------
# Conclusiones 1 a 3 (plan 003, historia 2 parte A, T-003-22 a T-003-24)
# --------------------------------------------------------------------------------------------

ENFOQUES_EN_ORDEN: Final[tuple[Enfoque, ...]] = (
    Enfoque.SI,
    Enfoque.PARCIAL,
    Enfoque.NO,
    Enfoque.SIN_CLASIFICAR,
    Enfoque.SIN_DILIGENCIAR,
)
"""Las cinco categorías de la conclusión 3, en el orden de la tabla (contrato §6, NC-P003-1)."""


def _union(conteos: Iterable[Conteo]) -> Conteo:
    """Los estudios distintos de varios conteos, en el orden del archivo."""
    refs = {ref for conteo in conteos for ref in conteo.filas}
    return Conteo(tuple(sorted(refs, key=lambda ref: ref.fila)))


def _sin_estudios(numero: int, caso: Caso) -> Conclusion:
    """Una conclusión sin nada que mostrar: sin sostén, sin revisados y sin detalle."""
    return Conclusion(numero=numero, caso=caso, sosten=Conteo(()), revisados=Conteo(()))


def _caso_vacio(m: Mapa, filtro: Filtro) -> Caso:
    """Por qué no hay estudios: el filtro los deja fuera, o el mapa no tiene ninguno (FR-003-16).

    Solo cuenta como «sin estudios del filtro» si el filtro está activo y el mapa sin filtrar sí
    tiene estudios; si no, es «sin casos» (todavía no hay estudios codificados, FR-003-11).
    """
    return "sin_estudios_filtro" if activos(filtro) and m.total.valor else "sin_casos"


def _conclusion_1(m: Mapa) -> Conclusion:
    """Conclusión 1 (FR-003-05): los cruces sin ningún estudio registrado.

    El número de cruces es la longitud del detalle; la lista de N.º trae los estudios revisados
    ($M$), que son también su sostén (COR-032). Sin estudios en el mapa no hay nada que revisar:
    «sin casos» con 0 revisados y sin detalle (FR-003-11).
    """
    revisados = m.estudios
    detalle = (
        tuple(
            ItemConclusion(i, celda.conteo, cruce=(i, j))
            for i in m.intervenciones
            for j in m.dimensiones
            if not (celda := m.celdas[(i, j)]).conteo.valor
        )
        if revisados.valor
        else ()
    )
    return Conclusion(
        numero=1,
        caso="con_casos" if detalle else "sin_casos",
        sosten=revisados,
        revisados=revisados,
        detalle=detalle,
    )


def _conclusion_2(m: Mapa, impacto: Mapping[tuple[str, str], Conteo] | None) -> Conclusion:
    """Conclusión 2 (FR-003-06, FR-003-22): cruces con estudios y sin evaluación de impacto.

    Sin ancla de evaluación de impacto, «no disponible» y nada revisado. Con casos, el sostén son
    los estudios distintos que ocupan los cruces del detalle (COR-032).
    """
    if impacto is None:
        return Conclusion(numero=2, caso="no_disponible", sosten=Conteo(()), revisados=Conteo(()))
    detalle = tuple(
        ItemConclusion(i, celda.conteo, cruce=(i, j), por_nivel=celda.por_nivel)
        for i in m.intervenciones
        for j in m.dimensiones
        if (celda := m.celdas[(i, j)]).conteo.valor and not impacto[(i, j)].valor
    )
    return Conclusion(
        numero=2,
        caso="con_casos" if detalle else "sin_casos",
        sosten=_union(item.conteo for item in detalle),
        revisados=m.estudios,
        detalle=detalle,
    )


def _conclusion_3(m: Mapa, corpus: Corpus) -> Conclusion:
    """Conclusión 3 (FR-003-07): enfoque por intervención, sobre los estudios del mapa.

    Cada estudio entra en una sola de las cinco categorías, de modo que la suma de las categorías
    de una intervención es el número de sus estudios (NC-P003-1).
    """
    del_mapa = set(m.estudios.filas)
    estudios = [d for d in corpus.documentos if d.ref in del_mapa]
    detalle = tuple(
        ItemConclusion(
            i,
            Conteo(tuple(d.ref for d in propios)),
            por_enfoque=tuple(
                (e, Conteo(tuple(d.ref for d in propios if d.enfoque is e)))
                for e in ENFOQUES_EN_ORDEN
            ),
        )
        for i in m.intervenciones
        for propios in [[d for d in estudios if i in d.intervenciones]]
    )
    return Conclusion(
        numero=3,
        caso="con_casos" if m.estudios.valor else "sin_casos",
        sosten=m.estudios,
        revisados=m.estudios,
        detalle=detalle if m.estudios.valor else (),
    )


# --------------------------------------------------------------------------------------------
# Conclusiones 4 a 6 (plan 003, historia 2 parte B, T-003-44 a T-003-46)
# --------------------------------------------------------------------------------------------

C4_INTERVENCIONES_JUNTAS: Final = "intervenciones_juntas"
"""`rotulo` de un renglón de la conclusión 4: dos intervenciones con estudios en común (`par`)."""
C4_DIMENSIONES_JUNTAS: Final = "dimensiones_juntas"
"""Un grupo de dos o más dimensiones que marcan los mismos estudios (`composicion`)."""
C4_DIMENSIONES_NUNCA: Final = "dimensiones_nunca"
"""Un par de dimensiones, cada una con estudios propios, sin ningún estudio en común (`par`)."""
C4_DIMENSIONES_SIN_ESTUDIOS: Final = "dimensiones_sin_estudios"
"""Las dimensiones sin ningún estudio del mapa (`composicion`, cada una con un `Conteo` vacío)."""

C5_TIPO_DOCUMENTO: Final = "tipo_documento"
C5_TIPO_FUENTE: Final = "tipo_fuente"
C5_METODOLOGIA: Final = "metodologia"
C5_ANIO: Final = "anio"
"""`rotulo` de los cuatro repartos de la conclusión 5; su `composicion` es (valor, `Conteo`)."""

SIN_DILIGENCIAR_FILA: Final = "sin diligenciar"
ANIO_NO_RECONOCIDO_FILA: Final = "año no reconocido"
SIN_TIPO_VALIDO_FILA: Final = "Sin tipo de documento válido"
"""Valores que marcan las filas especiales de un reparto de la conclusión 5 (M10 las escribe)."""

CAMPOS_DE_TEXTO: Final[tuple[tuple[str, Rol], ...]] = (
    ("indicadores", Rol.DELIMITADOR_FINAL),
    ("vacio", Rol.VACIO),
    ("limitaciones", Rol.LIMITACIONES),
)
"""Los tres campos de la conclusión 6, en su orden, con la columna de la que salen."""


def _conclusion_4(esquema: Esquema, corpus: Corpus, m: Mapa, filtro: Filtro) -> Conclusion:
    """Conclusión 4 (FR-003-08, NC-P003-3): qué aparece junto y qué nunca, en el mapa.

    Intervenciones: los pares con estudios en común. Dimensiones: los grupos de estudios con el
    mismo conjunto de dos o más dimensiones; «nunca juntas» son los pares con estudios propios y
    ninguno en común; las dimensiones sin estudios van aparte.
    """
    if not m.estudios.valor:
        return Conclusion(
            numero=4, caso="sin_casos", sosten=m.estudios, revisados=m.estudios, detalle=()
        )
    cooc = coocurrencias(esquema, corpus, filtro)
    detalle: list[ItemConclusion] = [
        ItemConclusion(C4_INTERVENCIONES_JUNTAS, p.estudios, par=(p.a, p.b))
        for p in cooc.intervenciones
        if p.estudios.valor
    ]
    detalle += [
        ItemConclusion(
            C4_DIMENSIONES_JUNTAS,
            g.estudios,
            composicion=tuple((d, g.estudios) for d in g.dimensiones),
        )
        for g in cooc.grupos_de_dimensiones
    ]
    detalle += [
        ItemConclusion(C4_DIMENSIONES_NUNCA, p.estudios, par=(p.a, p.b))
        for p in cooc.dimensiones
        if not p.estudios.valor and cooc.por_dimension[p.a].valor and cooc.por_dimension[p.b].valor
    ]
    sin = tuple((d, Conteo(())) for d in esquema.dimensiones if not cooc.por_dimension[d].valor)
    if sin:
        detalle.append(ItemConclusion(C4_DIMENSIONES_SIN_ESTUDIOS, Conteo(()), composicion=sin))
    return Conclusion(
        numero=4,
        caso="con_casos",
        sosten=m.estudios,
        revisados=m.estudios,
        detalle=tuple(detalle),
    )


def _reparto_de_lista(
    docs: tuple[Documento, ...], valores: tuple[str, ...], rotulo: str
) -> ItemConclusion:
    """Tipo de fuente o metodología: una fila por valor de la lista y «sin diligenciar»."""

    def campo(d: Documento) -> str | None:
        return d.tipo_fuente if rotulo == C5_TIPO_FUENTE else d.metodologia

    filas = [(v, Conteo(tuple(d.ref for d in docs if campo(d) == v))) for v in valores]
    filas.append((SIN_DILIGENCIAR_FILA, Conteo(tuple(d.ref for d in docs if campo(d) is None))))
    return ItemConclusion(rotulo, Conteo(tuple(d.ref for d in docs)), composicion=tuple(filas))


def _reparto_de_tipos(docs: tuple[Documento, ...], valores: tuple[str, ...]) -> ItemConclusion:
    """Los valores de la lista y «Sin tipo de documento válido» (vacío o fuera de la lista)."""
    validos = [d for d in docs if d.estado is not EstadoDocumento.SIN_TIPO_VALIDO]
    filas = [(v, Conteo(tuple(d.ref for d in validos if d.tipo_documento == v))) for v in valores]
    sin = Conteo(tuple(d.ref for d in docs if d.estado is EstadoDocumento.SIN_TIPO_VALIDO))
    filas.append((SIN_TIPO_VALIDO_FILA, sin))
    return ItemConclusion(
        C5_TIPO_DOCUMENTO, Conteo(tuple(d.ref for d in docs)), composicion=tuple(filas)
    )


def _reparto_de_anios(docs: tuple[Documento, ...]) -> ItemConclusion:
    """Los años reconocidos de menor a mayor, y aparte «sin diligenciar» y «año no reconocido»."""
    por_anio: dict[int, list[RefFila]] = {}
    sin: list[RefFila] = []
    no_reconocido: list[RefFila] = []
    for d in docs:
        if d.anio is None:
            sin.append(d.ref)
        elif isinstance(d.anio, AnioNoReconocido):
            no_reconocido.append(d.ref)
        else:
            por_anio.setdefault(d.anio, []).append(d.ref)
    filas = [(str(a), Conteo(tuple(refs))) for a, refs in sorted(por_anio.items())]
    filas.append((SIN_DILIGENCIAR_FILA, Conteo(tuple(sin))))
    filas.append((ANIO_NO_RECONOCIDO_FILA, Conteo(tuple(no_reconocido))))
    return ItemConclusion(C5_ANIO, Conteo(tuple(d.ref for d in docs)), composicion=tuple(filas))


def _conclusion_5(esquema: Esquema, corpus: Corpus, filtro: Filtro) -> Conclusion:
    """Conclusión 5 (FR-003-09): la composición de los documentos, con «sin diligenciar» visible.

    Con filtro, los documentos son $R_\\varphi$ (`cumple_documento`, FR-003-14); si ninguno lo
    cumple y la matriz tiene documentos, «sin estudios del filtro» (FR-003-16).
    """
    refs = set(conjuntos(corpus, filtro).r.filas)
    docs = tuple(d for d in corpus.documentos if d.ref in refs)
    todos = Conteo(tuple(d.ref for d in docs))
    if not docs and activos(filtro) and corpus.documentos:
        return _sin_estudios(5, "sin_estudios_filtro")
    detalle = (
        _reparto_de_tipos(docs, esquema.tipos_documento.valores),
        _reparto_de_lista(docs, esquema.tipos_fuente.valores, C5_TIPO_FUENTE),
        _reparto_de_lista(docs, esquema.metodologias.valores, C5_METODOLOGIA),
        _reparto_de_anios(docs),
    )
    return Conclusion(
        numero=5,
        caso="con_casos" if todos.valor else "sin_casos",
        sosten=todos,
        revisados=todos,
        detalle=detalle if todos.valor else (),
    )


def _conclusion_6(m: Mapa, corpus: Corpus) -> Conclusion:
    """Conclusión 6 (FR-003-10, NC-P003-4): por celda con estudios, los textos tal cual.

    El número de celdas es la longitud del detalle y el sostén son los estudios distintos que las
    ocupan (COR-032). Los textos son las mismas cadenas del documento, sin copias; un campo vacío
    es `None`.
    """
    por_ref = {d.ref: d for d in corpus.documentos if d.estado is EstadoDocumento.EN_EL_MAPA}
    detalle = tuple(
        ItemConclusion(
            i,
            celda.conteo,
            cruce=(i, j),
            textos=tuple(
                (
                    ref,
                    tuple((campo, por_ref[ref].textos.get(rol)) for campo, rol in CAMPOS_DE_TEXTO),
                )
                for ref in celda.conteo.filas
            ),
        )
        for i in m.intervenciones
        for j in m.dimensiones
        if (celda := m.celdas[(i, j)]).conteo.valor
    )
    return Conclusion(
        numero=6,
        caso="con_casos" if detalle else "sin_casos",
        sosten=_union(item.conteo for item in detalle),
        revisados=m.estudios,
        detalle=detalle,
    )


def conclusiones(
    esquema: Esquema, corpus: Corpus, filtro: Filtro = SIN_FILTRO
) -> tuple[Conclusion, ...]:
    """Las seis conclusiones calculadas como datos, en orden (FR-003-04).

    Se recalculan con el filtro aplicado (FR-003-14): las conclusiones de estudios parten de
    $M_\\varphi$ y la 5, de $R_\\varphi$. Cuando el filtro no deja ningún estudio (o documento) y la
    matriz sí los tiene, la conclusión queda «sin_estudios_filtro» (FR-003-16). La conclusión 2
    usa `egm.conteo.evaluacion_impacto`; la 4, `egm.conteo.coocurrencias`; sin ancla de evaluación
    de impacto sigue «no disponible», con o sin filtro (FR-003-22).
    """
    m = mapa(esquema, corpus, filtro)
    impacto = evaluacion_impacto(esquema, corpus, filtro)
    todas = (
        _conclusion_1(m),
        _conclusion_2(m, impacto),
        _conclusion_3(m, corpus),
        _conclusion_4(esquema, corpus, m, filtro),
        _conclusion_5(esquema, corpus, filtro),
        _conclusion_6(m, corpus),
    )
    if m.estudios.valor or _caso_vacio(m, filtro) != "sin_estudios_filtro":
        return todas
    # Ningún estudio cumple el filtro: las conclusiones de estudios quedan sin estudios del filtro.
    return tuple(
        x
        if x.numero == 5 or x.caso == "no_disponible"
        else _sin_estudios(x.numero, "sin_estudios_filtro")
        for x in todas
    )
