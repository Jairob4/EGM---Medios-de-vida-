"""Plan 002, Fase 2 (T-002-05): invariantes del mapa con filtro (P-002-02; SC-002-01, SC-000-02).

Sobre matrices sintéticas al azar (`tests.constructor.matrices_para_filtros`, con tipos de fuente,
metodologías, niveles con y sin «Sin nivel», años con extremos y no reconocidos y campos vacíos) y
selecciones de filtro al azar sobre las opciones de cada control (`selecciones_de_filtro`), se
comprueba lo que pide P-002-02 con el contrato de datos §5:

- la suma del desglose por nivel de cada celda es igual a su conteo, y cada estudio de la celda está
  en un solo nivel;
- $S_\\varphi(i,j) \\le S(i,j)$, también la de evaluación de impacto: $S^{IE}_\\varphi \\le S^{IE}$;
- $\\sum_{i,j} S(i,j) = \\sum_{r \\in M} |I_r||J_r| \\ge N$, con el lado derecho calculado aquí
  desde lo escrito en la matriz;
- con `SIN_FILTRO`, `mapa`, `conjuntos` y `evaluacion_impacto` dan lo mismo que sin el parámetro
  (el comportamiento del plan 001);
- con cualquier filtro, $|M_\\varphi| \\le |M|$ y `total` ($N$) no cambia.

Las celdas $S$ de referencia salen de un ORÁCULO escrito aquí con las fórmulas del contrato, sobre
lo que escribió la estrategia, sin llamar a `egm.conteo`. Los filtros se arman con las selecciones
tal cual (sin `normalizar`, que llega con la historia 4): las invariantes valen para cualquier
filtro.
"""

from datetime import datetime

from hypothesis import given, settings
from hypothesis import strategies as st

from egm.conteo import conjuntos, evaluacion_impacto, mapa
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import SIN_NIVEL, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 25, 9, 30)
TIPO = "Tipo de documento"
PRINCIPAL = "Tipo de intervención (EGM)"
SECUNDARIA = "Intervención secundaria (opcional)"
NIVEL = "Nivel de evidencia"


def _leer(matriz: c.MatrizSintetica) -> ResultadoLectura:
    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    return resultado


def _filas(conteo: object) -> frozenset[int]:
    return frozenset(ref.fila for ref in conteo.filas)  # type: ignore[attr-defined]


def _filtro_de(seleccion: c.SeleccionDeFiltro) -> Filtro:
    return Filtro(
        tipos_fuente=seleccion.tipos_fuente,
        metodologias=seleccion.metodologias,
        niveles=seleccion.niveles,
        anios=seleccion.anios,
    )


def _opciones(r: ResultadoLectura) -> dict[str, object]:
    """Las opciones de cada control tal como las ofrece el esquema y los años de la matriz."""
    anios = [d.anio for d in r.corpus.documentos if isinstance(d.anio, int)]
    return {
        "tipos_fuente": list(r.esquema.tipos_fuente.valores),
        "metodologias": list(r.esquema.metodologias.valores),
        "niveles": [*r.esquema.niveles, SIN_NIVEL],
        "anios": (min(anios), max(anios)) if anios else None,
    }


@st.composite
def _matriz_y_filtro(draw: st.DrawFn) -> tuple[c.MatrizSintetica, ResultadoLectura, Filtro]:
    matriz = draw(c.matrices_para_filtros(max_documentos=25))
    r = _leer(matriz)
    opciones = _opciones(r)
    seleccion = draw(
        c.selecciones_de_filtro(
            tipos_fuente=opciones["tipos_fuente"],  # type: ignore[arg-type]
            metodologias=opciones["metodologias"],  # type: ignore[arg-type]
            niveles=opciones["niveles"],  # type: ignore[arg-type]
            anios=opciones["anios"],  # type: ignore[arg-type]
        )
    )
    return matriz, r, _filtro_de(seleccion)


def _s_del_contrato(
    matriz: c.MatrizSintetica,
) -> tuple[dict[tuple[str, str], set[int]], set[int], int]:
    """$S(i,j)$, $M$ y $\\sum_{r \\in M} |I_r||J_r|$ desde el contrato, por fila del archivo."""
    intervenciones = [
        v for v in matriz.valores_de_lista(PRINCIPAL) or [] if not v.startswith("No aplica")
    ]
    dimensiones = matriz.dimensiones()
    ancla = next(v for v in matriz.valores_de_lista(TIPO) or [] if v.startswith("Estudio empírico"))
    s: dict[tuple[str, str], set[int]] = {
        (i, j): set() for i in intervenciones for j in dimensiones
    }
    del_mapa: set[int] = set()
    suma = 0
    for posicion, documento in enumerate(matriz.documentos()):
        fila = posicion + 2
        if documento.get(TIPO) != ancla:
            continue
        i_r = {documento.get(PRINCIPAL), documento.get(SECUNDARIA)} & set(intervenciones)
        j_r = [j for j in dimensiones if documento.get(j) == 1]
        if not i_r or not j_r:
            continue
        del_mapa.add(fila)
        suma += len(i_r) * len(j_r)
        for i in i_r:
            for j in j_r:
                s[(i, j)].add(fila)
    return s, del_mapa, suma


@settings(max_examples=60)
@given(_matriz_y_filtro())
def test_p_002_02_invariantes_del_mapa_con_filtro(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Filtro],
) -> None:
    """P-002-02 · SC-002-01, SC-000-02: invariantes del contrato §5 con y sin filtro."""
    matriz, r, filtro = caso
    s_contrato, del_mapa, suma_ir_jr = _s_del_contrato(matriz)

    sin = mapa(r.esquema, r.corpus)
    con = mapa(r.esquema, r.corpus, filtro)
    n_total = sin.total.valor

    # Cada celda sin filtro es S(i, j) del contrato, y el desglose por nivel la reparte entera.
    assert {clave: _filas(celda.conteo) for clave, celda in sin.celdas.items()} == {
        clave: frozenset(filas) for clave, filas in s_contrato.items()
    }
    assert _filas(sin.total) == frozenset(del_mapa)
    for celda in sin.celdas.values():
        por_nivel = [_filas(conteo) for _, conteo in celda.por_nivel]
        assert sum(len(filas) for filas in por_nivel) == celda.conteo.valor
        assert frozenset().union(*por_nivel) == _filas(celda.conteo)
    for celda in con.celdas.values():
        assert sum(conteo.valor for _, conteo in celda.por_nivel) == celda.conteo.valor
    # Niveles en el orden de la lista de la matriz y «Sin nivel» al final.
    for celda in sin.celdas.values():
        assert [nivel for nivel, _ in celda.por_nivel] == [*r.esquema.niveles, SIN_NIVEL]

    # S_φ(i, j) ≤ S(i, j); n ≤ N; N no cambia con el filtro.
    for clave, celda in con.celdas.items():
        assert _filas(celda.conteo) <= _filas(sin.celdas[clave].conteo)
    assert _filas(con.estudios) <= _filas(con.total)
    assert con.estudios.valor <= n_total
    assert _filas(con.total) == _filas(sin.total)

    # Σ S(i, j) = Σ_{r ∈ M} |I_r||J_r| ≥ N: la suma de las celdas no es el número de estudios.
    assert sum(celda.conteo.valor for celda in sin.celdas.values()) == suma_ir_jr
    assert suma_ir_jr >= n_total

    # S^IE_φ ≤ S^IE; sin ancla de evaluación de impacto, ambos son None.
    ie_sin = evaluacion_impacto(r.esquema, r.corpus)
    ie_con = evaluacion_impacto(r.esquema, r.corpus, filtro)
    if ie_sin is None:
        assert ie_con is None
    else:
        assert ie_con is not None
        for clave, conteo in ie_con.items():
            assert _filas(conteo) <= _filas(ie_sin[clave])
            assert _filas(ie_sin[clave]) <= _filas(sin.celdas[clave].conteo)

    # M_φ ≤ M en los conjuntos del contrato.
    k_sin = conjuntos(r.corpus)
    k_con = conjuntos(r.corpus, filtro)
    assert _filas(k_con.m) <= _filas(k_sin.m)
    assert _filas(k_con.e) <= _filas(k_sin.e)
    assert _filas(k_con.p) <= _filas(k_sin.p)
    assert _filas(k_con.m) == _filas(con.estudios)


@settings(max_examples=60)
@given(c.matrices_para_filtros(max_documentos=25))
def test_p_002_02_con_sin_filtro_las_tres_funciones_dan_lo_mismo_que_en_el_plan_001(
    matriz: c.MatrizSintetica,
) -> None:
    """P-002-02 · SC-002-01: `SIN_FILTRO` no cambia `conjuntos`, `mapa` ni `evaluacion_impacto`."""
    r = _leer(matriz)
    assert conjuntos(r.corpus, SIN_FILTRO) == conjuntos(r.corpus)
    assert mapa(r.esquema, r.corpus, SIN_FILTRO) == mapa(r.esquema, r.corpus)
    assert evaluacion_impacto(r.esquema, r.corpus, SIN_FILTRO) == evaluacion_impacto(
        r.esquema, r.corpus
    )
    sin = mapa(r.esquema, r.corpus)
    assert sin.estudios == sin.total
