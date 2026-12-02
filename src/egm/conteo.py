"""M07 `egm.conteo`: conjuntos y conteos del contrato §5 (arquitectura §6.1, M07).

Parte del plan 001 (T-001-25): `conjuntos` ($R$, $E$, $M$, $P$), `mapa` ($S$, $n$ y $N$),
`evaluacion_impacto` ($S^{IE}$), `por_intervencion` ($u$, $u^{IE}$), `por_nivel` ($T_4$) y
`semantica_hoja` ($T_1$, $T_2$, $t$, $t^{IE}$ y $T_4$ de la hoja `EGM`, solo para la
verificación; T-001-45 le agrega las variantes que explican las diferencias, ADR-002 punto 3).

Plan 002 (T-002-07): `conjuntos`, `mapa` y `evaluacion_impacto` reciben `filtro: Filtro =
SIN_FILTRO` (con `SIN_FILTRO` dan lo mismo que en el plan 001) y cada celda del mapa trae el
desglose por nivel (FR-002-03). Con filtro, $S_\\varphi(i, j)$ cuenta los estudios que cumplen
`egm.filtros.cumple_estudio`; $n = |\\{r \\in M : \\varphi(r)\\}|$ y $N = |M|$ sin filtro
(contrato §5). Plan 003 (T-003-54): `conjuntos` filtra también $R$ con
`egm.filtros.cumple_documento` (COR-021).

Plan 003 (T-003-43): `coocurrencias` (pares de intervenciones y de dimensiones que comparten
estudios del mapa, para la conclusión 4; es también la matriz de adyacencia a la que se conectaría
una vista de red, que este plan no construye, PE-4).

Reglas (NFR-000-02, FR-001-11): todo número que muestra la herramienta es un `Conteo` armado con
las filas que lo producen, en el orden del archivo y sin repetidos, y siempre cuenta **estudios
distintos** (ADR-001). $n$ y $N$ son el número de estudios del mapa, nunca la suma de las celdas:
un estudio con dos intervenciones y dos dimensiones aparece en cuatro celdas y cuenta una vez. La
única excepción son $T_1$, $T_2$, $t$ y $t^{IE}$, que reproducen la semántica de la hoja (cuenta
dos veces una fila con $G_r = H_r$) y por eso son enteros: nunca se muestran, solo se comparan.

Las categorías, las dimensiones y los valores ancla salen del `Esquema` y de los documentos que
leyó M05; este módulo no escribe ningún nombre de categoría. Los conjuntos se derivan del estado de
cada documento (contrato §4): $E$ son los estados «En el mapa» y «Empírico pendiente», $M$ el
primero y $P$ el segundo.

Reglas del núcleo (arquitectura §4.1): importa solo `egm.modelo`; no importa la biblioteca de
lectura de libros ni la capa web; sin entrada ni salida y sin estado global.
"""

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from enum import Enum, auto
from types import MappingProxyType

from egm.filtros import SIN_FILTRO, Filtro, cumple_documento, cumple_estudio
from egm.modelo import (
    ESPACIOS_EN_LOS_EXTREMOS,
    SIN_NIVEL,
    Conteo,
    Corpus,
    Documento,
    Esquema,
    EstadoDocumento,
    RefFila,
    Rol,
)

__all__ = [
    "Celda",
    "Clave",
    "Coocurrencias",
    "Conjuntos",
    "ConteosHoja",
    "Mapa",
    "GrupoDeDimensiones",
    "Par",
    "VarianteHoja",
    "conjuntos",
    "coocurrencias",
    "evaluacion_impacto",
    "mapa",
    "por_intervencion",
    "por_nivel",
    "semantica_hoja",
]

type Clave = tuple[str, str]
"""Una celda del mapa: (intervención, dimensión)."""


# --------------------------------------------------------------------------------------------
# Tipos de M07
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Conjuntos:
    """Los conjuntos del contrato §5, cada uno con las filas que lo forman."""

    r: Conteo
    """$R$: todas las filas no vacías (documentos)."""
    e: Conteo
    """$E$: estudios empíricos registrados."""
    m: Conteo
    """$M$: estudios empíricos con intervención y al menos una dimensión en 1."""
    p: Conteo
    """$P = E \\setminus M$: estudios empíricos que aún no entran al mapa."""


@dataclass(frozen=True, slots=True)
class Celda:
    """Una celda del mapa: $S_\\varphi(i, j)$ con los estudios distintos que la producen.

    Sin filtro es $S(i, j)$ (FR-001-11). `por_nivel` reparte esos mismos estudios por nivel de
    evidencia (FR-002-03): una entrada por cada nivel del esquema, en el orden de su lista, y
    «Sin nivel» al final; los niveles sin estudios traen un `Conteo` vacío. Cada estudio está en
    una sola entrada, de modo que la suma de las entradas es igual al conteo de la celda.
    """

    conteo: Conteo
    por_nivel: tuple[tuple[str, Conteo], ...] = ()
    """Desglose por nivel: (nivel, conteo); `()` si la celda se armó sin desglose."""


@dataclass(frozen=True, slots=True)
class Mapa:
    """El mapa de evidencias: una celda por cada intervención y dimensión del esquema."""

    intervenciones: tuple[str, ...]
    """Filas del mapa, en el orden del archivo."""
    dimensiones: tuple[str, ...]
    """Columnas del mapa, en el orden del archivo."""
    celdas: Mapping[Clave, Celda] = field(hash=False)
    """Todas las combinaciones (intervención, dimensión), también las que valen 0."""
    estudios: Conteo
    """$n = |\\{r \\in M : \\varphi(r)\\}|$: estudios distintos del mapa que cumplen el filtro
    (sin filtro, $n = N$)."""
    total: Conteo
    """$N = |M|$: total sin filtrar de estudios del mapa."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "celdas", MappingProxyType(dict(self.celdas)))


@dataclass(frozen=True, slots=True)
class Par:
    """Un par de intervenciones o de dimensiones, con los estudios del mapa que comparten.

    `a` va antes que `b` en el orden del archivo; un par nunca es de un elemento consigo mismo.
    """

    a: str
    b: str
    estudios: Conteo


@dataclass(frozen=True, slots=True)
class GrupoDeDimensiones:
    """Los estudios del mapa que marcan exactamente el mismo conjunto de dos o más dimensiones."""

    dimensiones: tuple[str, ...]
    """En el orden del archivo."""
    estudios: Conteo


@dataclass(frozen=True, slots=True)
class Coocurrencias:
    """Qué aparece junto en los estudios del mapa (FR-003-08): pares, propios y grupos.

    Cada par se guarda una sola vez, con sus miembros en el orden del archivo;
    `intervenciones_juntas` y `dimensiones_juntas` lo encuentran en cualquier orden. Siempre
    estudios distintos (ADR-001).
    """

    intervenciones: tuple[Par, ...]
    """Todos los pares de intervenciones, también los de 0, en el orden del archivo."""
    dimensiones: tuple[Par, ...]
    por_intervencion: Mapping[str, Conteo] = field(hash=False)
    """Los estudios del mapa de cada intervención."""
    por_dimension: Mapping[str, Conteo] = field(hash=False)
    grupos_de_dimensiones: tuple[GrupoDeDimensiones, ...]
    """Estudios agrupados por su conjunto de dimensiones (solo conjuntos de dos o más), en el orden
    de su primer estudio."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "por_intervencion", MappingProxyType(dict(self.por_intervencion)))
        object.__setattr__(self, "por_dimension", MappingProxyType(dict(self.por_dimension)))

    def intervenciones_juntas(self, a: str, b: str) -> Conteo:
        """Los estudios que analizan las dos intervenciones; `ValueError` con una sola."""
        return _buscar_par(self.intervenciones, a, b)

    def dimensiones_juntas(self, a: str, b: str) -> Conteo:
        """Los estudios que miden las dos dimensiones; `ValueError` con una sola."""
        return _buscar_par(self.dimensiones, a, b)


def _buscar_par(pares: tuple[Par, ...], a: str, b: str) -> Conteo:
    if a == b:
        raise ValueError("un par necesita dos elementos distintos")
    for par in pares:
        if {par.a, par.b} == {a, b}:
            return par.estudios
    raise KeyError((a, b))


class VarianteHoja(Enum):
    """Cómo se lee una fila para reproducir la semántica de la hoja `EGM`.

    Las variantes son **acumulativas** y siguen el orden de la explicación de diferencias (ADR-002,
    punto 3): cada una conserva lo de la anterior y agrega una particularidad de la hoja.
    """

    ESTANDAR = auto()
    """Como la herramienta: solo el 1 numérico marca una dimensión y los valores van sin espacios
    en los extremos. La hoja cuenta dos veces una fila con $G_r = H_r$."""
    TEXTO_1_COMO_MARCA = auto()
    """Además, el texto «1» marca la dimensión, como lo hace `COUNTIFS(..., 1)` en la hoja."""
    SIN_QUITAR_ESPACIOS = auto()
    """Además, los valores no pierden los espacios en los extremos: la hoja compara el texto exacto,
    de modo que un valor con espacios no coincide con su categoría."""


@dataclass(frozen=True, slots=True)
class ConteosHoja:
    """Conteos con la semántica de la hoja `EGM` sobre un rango de filas (contrato §5).

    Son enteros porque la hoja suma dos conteos (principal y secundaria) y cuenta dos veces una
    fila con $G_r = H_r$: no son estudios distintos ni llevan lista de filas. Solo sirven para
    compararlos con los valores guardados en la hoja. $T_4$ cuenta una vez cada fila, pero con la
    variante de espacios deja fuera una fila cuyo nivel o tipo de documento traiga espacios.
    """

    t1: Mapping[Clave, int] = field(hash=False)
    """$T_1(i, j)$ para cada intervención y dimensión del esquema."""
    t2: Mapping[Clave, int] | None = field(hash=False)
    """$T_2(i, j)$; `None` si el esquema no tiene ancla de evaluación de impacto."""
    t: Mapping[str, int] = field(hash=False)
    """$t(i)$, columna «Total estudios», para cada intervención del esquema."""
    t_ie: Mapping[str, int] | None = field(hash=False)
    """$t^{IE}(i)$; `None` si el esquema no tiene ancla de evaluación de impacto."""
    t4: Mapping[str, int] = field(hash=False, default_factory=dict)
    """$T_4(\\ell)$ de la hoja para cada nivel del esquema (la tabla por nivel)."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "t1", MappingProxyType(dict(self.t1)))
        object.__setattr__(self, "t", MappingProxyType(dict(self.t)))
        object.__setattr__(self, "t4", MappingProxyType(dict(self.t4)))
        if self.t2 is not None:
            object.__setattr__(self, "t2", MappingProxyType(dict(self.t2)))
        if self.t_ie is not None:
            object.__setattr__(self, "t_ie", MappingProxyType(dict(self.t_ie)))


# --------------------------------------------------------------------------------------------
# Ayudas
# --------------------------------------------------------------------------------------------


def _refs(documentos: Iterable[Documento]) -> Conteo:
    """El `Conteo` de esos documentos; llegan en el orden del archivo (el de `Corpus`)."""
    return Conteo(tuple(d.ref for d in documentos))


def _es_empirico(documento: Documento) -> bool:
    """Pertenece a $E$: estado «En el mapa» o «Empírico pendiente» (contrato §4)."""
    return documento.estado in (EstadoDocumento.EN_EL_MAPA, EstadoDocumento.EMPIRICO_PENDIENTE)


def _es_de_impacto(documento: Documento, ancla: str | None) -> bool:
    """$L_r = v_{IE}$; sin ancla ningún documento lo es."""
    return ancla is not None and documento.nivel == ancla


def _claves(esquema: Esquema) -> list[Clave]:
    """Todas las celdas del mapa, intervención por intervención, en el orden del archivo."""
    return [(i, j) for i in esquema.intervenciones for j in esquema.dimensiones]


def _celdas_de_s(
    esquema: Esquema, documentos: Iterable[Documento]
) -> Mapping[Clave, list[RefFila]]:
    """Las filas de cada $S(i, j)$ entre los `documentos` (estudios empíricos, en orden)."""
    filas: dict[Clave, list[RefFila]] = {clave: [] for clave in _claves(esquema)}
    for documento in documentos:
        for i in documento.intervenciones:
            for j in documento.dimensiones:
                if (i, j) in filas:
                    filas[(i, j)].append(documento.ref)
    return filas


def _celdas_por_nivel(
    esquema: Esquema, documentos: Iterable[Documento]
) -> Mapping[Clave, Mapping[str, list[RefFila]]]:
    """Las filas de cada $S(i, j)$ repartidas por nivel: los niveles del esquema y «Sin nivel».

    Desde COR-022 el lector (M05) ya deja como `SIN_NIVEL` el nivel que no está en la lista, de
    modo que `Documento.nivel` coincide con este desglose. La comprobación de abajo es una defensa
    para un `Documento` armado a mano con un nivel ajeno al esquema (lo respalda una prueba de
    M07): no tiene un nivel de evidencia reconocido y se reparte en «Sin nivel».
    """
    niveles = (*esquema.niveles, SIN_NIVEL)
    filas: dict[Clave, dict[str, list[RefFila]]] = {
        clave: {nivel: [] for nivel in niveles} for clave in _claves(esquema)
    }
    for documento in documentos:
        nivel = documento.nivel if documento.nivel in esquema.niveles else SIN_NIVEL
        for i in documento.intervenciones:
            for j in documento.dimensiones:
                if (i, j) in filas:
                    filas[(i, j)][nivel].append(documento.ref)
    return filas


def _sin_ancla_de_impacto() -> ValueError:
    return ValueError("el esquema no tiene ancla de evaluación de impacto")


# --------------------------------------------------------------------------------------------
# Conjuntos y mapa
# --------------------------------------------------------------------------------------------


def conjuntos(corpus: Corpus, filtro: Filtro = SIN_FILTRO) -> Conjuntos:
    """$R$, $E$, $M$ y $P$ del contrato §5 como `Conteo` (FR-001-07, FR-001-13).

    $R$ son todos los documentos; $E$ los de tipo empírico; $M$ los empíricos con intervención y
    al menos una dimensión en 1; $P = E \\setminus M$, los empíricos pendientes.

    Con `filtro`, $E$, $M$ y $P$ quedan en los estudios que cumplen `cumple_estudio` (FR-002-11) y
    $R$, en los documentos que cumplen `cumple_documento`, que trata a un no empírico como «Sin
    nivel» (FR-003-14; COR-021).
    """
    documentos = corpus.documentos
    estudios = [d for d in documentos if cumple_estudio(d, filtro)]
    return Conjuntos(
        r=_refs(d for d in documentos if cumple_documento(d, filtro)),
        e=_refs(d for d in estudios if _es_empirico(d)),
        m=_refs(d for d in estudios if d.estado is EstadoDocumento.EN_EL_MAPA),
        p=_refs(d for d in estudios if d.estado is EstadoDocumento.EMPIRICO_PENDIENTE),
    )


def mapa(esquema: Esquema, corpus: Corpus, filtro: Filtro = SIN_FILTRO) -> Mapa:
    """El mapa: $S_\\varphi(i, j)$ en cada celda, con su desglose por nivel, $n$ y $N$.

    Sin filtro, $S(i, j)$ (FR-001-07, FR-001-08, FR-001-09). Hay una celda por cada intervención y
    dimensión del esquema, también las que valen 0 (un 0 es «ningún estudio registrado»). Un
    estudio entra en todas las celdas de sus intervenciones y sus dimensiones, pero $n$ y $N$
    cuentan estudios distintos y nunca son la suma de las celdas. Con `filtro`, solo entran los
    estudios que lo cumplen: $n = |\\{r \\in M : \\varphi(r)\\}|$, mientras que $N = |M|$ no cambia
    (FR-002-13).
    """
    en_el_mapa = [d for d in corpus.documentos if d.estado is EstadoDocumento.EN_EL_MAPA]
    elegidos = [d for d in en_el_mapa if cumple_estudio(d, filtro)]
    filas = _celdas_de_s(esquema, elegidos)
    por_nivel = _celdas_por_nivel(esquema, elegidos)
    celdas = {
        clave: Celda(
            conteo=Conteo(tuple(refs)),
            por_nivel=tuple((nivel, Conteo(tuple(r))) for nivel, r in por_nivel[clave].items()),
        )
        for clave, refs in filas.items()
    }
    return Mapa(
        intervenciones=esquema.intervenciones,
        dimensiones=esquema.dimensiones,
        celdas=celdas,
        estudios=_refs(elegidos),
        total=_refs(en_el_mapa),
    )


def evaluacion_impacto(
    esquema: Esquema, corpus: Corpus, filtro: Filtro = SIN_FILTRO
) -> Mapping[Clave, Conteo] | None:
    """$S^{IE}_\\varphi(i, j)$: estudios empíricos de nivel «evaluación de impacto» (FR-001-07).

    Sin filtro es $S^{IE}(i, j)$. `None` si el esquema no tiene ancla de evaluación de impacto
    (contrato §4.1): entonces $S^{IE}$ no se calcula, y un `None` nunca es 0. Con ancla hay una
    entrada por cada intervención y dimensión, también las de 0. Con `filtro`, solo cuentan los
    estudios que lo cumplen.
    """
    ancla = esquema.anclas.evaluacion_impacto
    if ancla is None:
        return None
    de_impacto = [
        d
        for d in corpus.documentos
        if _es_empirico(d) and d.nivel == ancla and cumple_estudio(d, filtro)
    ]
    filas = _celdas_de_s(esquema, de_impacto)
    return MappingProxyType({clave: Conteo(tuple(refs)) for clave, refs in filas.items()})


# --------------------------------------------------------------------------------------------
# Coocurrencias (plan 003, T-003-43)
# --------------------------------------------------------------------------------------------


def _pares(nombres: tuple[str, ...], de: Mapping[str, Conteo]) -> tuple[Par, ...]:
    """Todos los pares (a antes que b) con los estudios que están en los dos."""
    pares = []
    for k, a in enumerate(nombres):
        propios_a = set(de[a].filas)
        for b in nombres[k + 1 :]:
            comunes = tuple(ref for ref in de[b].filas if ref in propios_a)
            pares.append(Par(a, b, Conteo(comunes)))
    return tuple(pares)


def coocurrencias(esquema: Esquema, corpus: Corpus, filtro: Filtro = SIN_FILTRO) -> Coocurrencias:
    """Pares de intervenciones y de dimensiones que comparten estudios del mapa (FR-003-08).

    La base son los estudios del mapa que cumplen `filtro` ($M_\\varphi$). Un par $\\{i, i'\\}$ vale
    $|\\{r \\in M_\\varphi : i, i' \\in I_r\\}|$; el de dimensiones, el análogo con $J_r$. Además se
    agrupan los estudios por su conjunto de dimensiones (NC-P003-3). Todo en el orden del archivo.
    """
    elegidos = [
        d
        for d in corpus.documentos
        if d.estado is EstadoDocumento.EN_EL_MAPA and cumple_estudio(d, filtro)
    ]
    por_i = {i: _refs(d for d in elegidos if i in d.intervenciones) for i in esquema.intervenciones}
    por_j = {j: _refs(d for d in elegidos if j in d.dimensiones) for j in esquema.dimensiones}
    grupos: dict[tuple[str, ...], list[Documento]] = {}
    for d in elegidos:
        if len(d.dimensiones) >= 2:
            grupos.setdefault(d.dimensiones, []).append(d)
    return Coocurrencias(
        intervenciones=_pares(esquema.intervenciones, por_i),
        dimensiones=_pares(esquema.dimensiones, por_j),
        por_intervencion=por_i,
        por_dimension=por_j,
        grupos_de_dimensiones=tuple(
            GrupoDeDimensiones(dimensiones, _refs(documentos))
            for dimensiones, documentos in grupos.items()
        ),
    )


# --------------------------------------------------------------------------------------------
# Por intervención y por nivel
# --------------------------------------------------------------------------------------------


def por_intervencion(
    esquema: Esquema, corpus: Corpus, *, solo_ie: bool = False
) -> Mapping[str, Conteo]:
    """$u(i)$, o $u^{IE}(i)$ con `solo_ie`: estudios empíricos de cada intervención (FR-001-07).

    No exige dimensiones marcadas (contrato §5) y cuenta estudios distintos: es el equivalente en
    la herramienta de la columna «Total estudios» de la hoja. Hay una entrada por cada
    intervención del esquema, también las de 0. Con `solo_ie` y sin ancla de evaluación de impacto,
    `ValueError`: no hay nada que contar, y ese caso no se confunde con 0.
    """
    ancla = esquema.anclas.evaluacion_impacto
    if solo_ie and ancla is None:
        raise _sin_ancla_de_impacto()
    estudios = [
        d
        for d in corpus.documentos
        if _es_empirico(d) and (not solo_ie or _es_de_impacto(d, ancla))
    ]
    filas: dict[str, list[RefFila]] = {i: [] for i in esquema.intervenciones}
    for documento in estudios:
        for i in documento.intervenciones:
            if i in filas:
                filas[i].append(documento.ref)
    return MappingProxyType({i: Conteo(tuple(refs)) for i, refs in filas.items()})


def por_nivel(esquema: Esquema, corpus: Corpus) -> Mapping[str, Conteo]:
    """$T_4(\\ell)$: estudios empíricos de cada nivel de evidencia del esquema (FR-001-07).

    Hay una entrada por cada nivel del esquema (los valores «No aplica» no son nivel), también los
    de 0. Un estudio sin nivel, o con un nivel que no está en la lista, no suma en ninguno, de modo
    que $\\sum_\\ell T_4(\\ell) \\le |E|$.
    """
    filas: dict[str, list[RefFila]] = {nivel: [] for nivel in esquema.niveles}
    for documento in corpus.documentos:
        if _es_empirico(documento) and documento.nivel in filas:
            filas[documento.nivel].append(documento.ref)
    return MappingProxyType({nivel: Conteo(tuple(refs)) for nivel, refs in filas.items()})


# --------------------------------------------------------------------------------------------
# Semántica de la hoja
# --------------------------------------------------------------------------------------------


def _veces(documento: Documento) -> int:
    """Cuántos de los dos sumandos de la hoja (principal y secundaria) valen cada $i \\in I_r$.

    2 si $G_r = H_r$ (la hoja cuenta doble); 1 en otro caso.
    """
    return 2 if documento.crudos.principal_igual_secundaria else 1


@dataclass(frozen=True, slots=True)
class _FilaHoja:
    """Lo que la hoja `EGM` ve de un estudio empírico, según la variante."""

    veces: Mapping[str, int]
    """Sumandos (principal y secundaria) que aporta cada intervención del documento."""
    dimensiones: frozenset[str]
    """Dimensiones que la hoja cuenta como marcadas."""
    nivel: str | None
    """Nivel de evidencia tal como lo compara la hoja; `None` si no coincide con ninguno."""


def _espaciadas(corpus: Corpus, filas: range) -> Mapping[RefFila, Counter[str]]:
    """Por documento, cuántas celdas con espacios en los extremos traen cada valor (sin espacios).

    Salen de las advertencias de lectura, que guardan el texto de la celda tal como está: así se
    sabe cuál de las dos celdas de intervención traía los espacios sin guardar más datos por fila.
    """
    encontradas: dict[RefFila, Counter[str]] = {}
    for advertencia in corpus.advertencias:
        if (
            advertencia.codigo == ESPACIOS_EN_LOS_EXTREMOS
            and advertencia.ref is not None
            and advertencia.valor is not None
            and advertencia.ref.fila in filas
        ):
            encontradas.setdefault(advertencia.ref, Counter())[advertencia.valor.strip()] += 1
    return encontradas


def _fila_hoja(
    documento: Documento,
    variante: VarianteHoja,
    espaciadas: Mapping[RefFila, Counter[str]],
) -> _FilaHoja | None:
    """La fila como la lee la hoja con esa variante; `None` si no la cuenta como empírica."""
    veces = dict.fromkeys(documento.intervenciones, _veces(documento))
    dimensiones = set(documento.dimensiones)
    nivel: str | None = documento.nivel
    if variante is not VarianteHoja.ESTANDAR:
        dimensiones |= set(documento.crudos.dimensiones_como_texto)
    if variante is VarianteHoja.SIN_QUITAR_ESPACIOS:
        con_espacios = documento.crudos.con_espacios
        if Rol.TIPO_DOCUMENTO in con_espacios:
            return None  # el tipo de documento con espacios no es igual al valor que pide la hoja
        if Rol.NIVEL_EVIDENCIA in con_espacios:
            nivel = None
        if (
            Rol.INTERVENCION_PRINCIPAL in con_espacios
            or Rol.INTERVENCION_SECUNDARIA in con_espacios
        ):
            for valor, cuantas in espaciadas.get(documento.ref, Counter()).items():
                if valor in veces:
                    veces[valor] = max(0, veces[valor] - cuantas)
    return _FilaHoja(veces, frozenset(dimensiones), nivel)


def semantica_hoja(
    esquema: Esquema, corpus: Corpus, filas: range, variante: VarianteHoja
) -> ConteosHoja:
    """$T_1$, $T_2$, $t$, $t^{IE}$ y $T_4$ de la hoja `EGM` sobre las `filas` (FR-001-14).

    `filas` son números de fila de la hoja de la matriz (`RefFila.fila`): solo cuentan los
    estudios empíricos que están en ese rango, para comparar con las celdas cuyas fórmulas abarcan
    esas filas (contrato §7.3). Cada fila aporta un sumando por su intervención principal y otro por
    la secundaria, de modo que una con $G_r = H_r$ cuenta dos veces. $T_1$ y $T_2$ exigen la
    dimensión marcada; $t$ y $t^{IE}$, no. Sin ancla de evaluación de impacto, `t2` y `t_ie` son
    `None`.

    Con `VarianteHoja.ESTANDAR` la fila se lee como la herramienta la leyó. Con
    `TEXTO_1_COMO_MARCA` el texto «1» también marca la dimensión, y con `SIN_QUITAR_ESPACIOS`,
    además, un valor con espacios en los extremos no coincide con su categoría, con el tipo de
    documento ni con el nivel (T-001-45; ADR-002, punto 3). $T_4$ cuenta, por nivel, los estudios
    empíricos de ese nivel.
    """
    ancla = esquema.anclas.evaluacion_impacto
    espaciadas = _espaciadas(corpus, filas) if variante is VarianteHoja.SIN_QUITAR_ESPACIOS else {}

    t1 = dict.fromkeys(_claves(esquema), 0)
    t2 = dict.fromkeys(t1, 0)
    t = dict.fromkeys(esquema.intervenciones, 0)
    t_ie = dict.fromkeys(t, 0)
    t4 = dict.fromkeys(esquema.niveles, 0)
    for documento in corpus.documentos:
        if not _es_empirico(documento) or documento.ref.fila not in filas:
            continue
        lectura = _fila_hoja(documento, variante, espaciadas)
        if lectura is None:
            continue
        de_impacto = ancla is not None and lectura.nivel == ancla
        if lectura.nivel in t4:
            t4[lectura.nivel] += 1
        for i, veces in lectura.veces.items():
            if i not in t:
                continue
            t[i] += veces
            t_ie[i] += veces if de_impacto else 0
            for j in lectura.dimensiones:
                if (i, j) in t1:
                    t1[(i, j)] += veces
                    t2[(i, j)] += veces if de_impacto else 0
    return ConteosHoja(
        t1=t1,
        t2=None if ancla is None else t2,
        t=t,
        t_ie=None if ancla is None else t_ie,
        t4=t4,
    )
