"""Plan 003, T-003-02: los fixtures FX-003-nn del tablero.

Comprueba que cada fixture de `data/fixtures/003-*` se lee y trae lo que su docstring en
`tests/constructor.py` promete (SC-003-02, SC-003-03 y SC-003-06, soporte). Los esperados están
**escritos a mano** a partir del contrato de datos (§4 a §6) y de la tabla de fixtures del plan
003; ninguno sale de ejecutar el código bajo prueba ni de la lámina 7 del equipo.
FX-003-12a y FX-003-12b son `003-plantillas-a.xlsx` y `003-plantillas-b.xlsx` (COR-033).
"""

import functools
from datetime import datetime

import pytest

from egm.conteo import conjuntos, mapa
from egm.modelo import SIN_NIVEL, AnioNoReconocido, Conteo, Enfoque, ResultadoLectura, Rol
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 30, 9, 0)

NOMBRES = (
    "003-siete-por-nueve.xlsx",
    "003-celda-sin-ie.xlsx",
    "003-dimensiones-nunca-juntas.xlsx",
    "003-sin-ancla-ie.xlsx",
    "003-territorial-uno-de-cuatro.xlsx",
    "003-sin-nivel-no-empiricos.xlsx",
    "003-pendiente-sin-nivel.xlsx",
    "003-sin-estudios-en-mapa.xlsx",
    "003-enfoque-mixto.xlsx",
    "003-composicion.xlsx",
    "003-textos-por-celda.xlsx",
    "003-plantillas-a.xlsx",
    "003-plantillas-b.xlsx",
)


@functools.cache
def _leer(nombre: str) -> ResultadoLectura:
    resultado = procesar(c.CATALOGO_003[nombre](), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


def _n(conteo: Conteo) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]


def _doc(nombre: str, numero: int):  # noqa: ANN202
    return next(d for d in _leer(nombre).corpus.documentos if d.ref.numero == str(numero))


def test_el_catalogo_tiene_los_once_fixtures_y_lo_guardado_es_lo_generado() -> None:
    """SC-003-02 (soporte): 11 fixtures deterministas, guardados tal como se generan."""
    assert set(c.CATALOGO_003) == set(NOMBRES)
    carpeta = c.carpeta_de_fixtures()
    for nombre in NOMBRES:
        primera = c.CATALOGO_003[nombre]()
        assert primera == c.CATALOGO_003[nombre](), nombre
        assert (carpeta / nombre).read_bytes() == primera, nombre


def test_fx_003_01_siete_por_nueve() -> None:
    """US-003-1.3: 7 intervenciones x 9 dimensiones = 63 celdas; el estudio ocupa 1."""
    r = _leer("003-siete-por-nueve.xlsx")
    assert (len(r.esquema.intervenciones), len(r.esquema.dimensiones)) == (7, 9)
    m = mapa(r.esquema, r.corpus)
    assert len(m.celdas) == 63
    assert [k for k, v in m.celdas.items() if v.conteo.valor] == [("Intervención G", "Dimensión 9")]


def test_fx_003_02_celda_sin_ie() -> None:
    """US-003-2.2: una celda con 3 estudios, 2 de caso y 1 de informe, 0 de impacto."""
    r = _leer("003-celda-sin-ie.xlsx")
    celda = mapa(r.esquema, r.corpus).celdas[("Intervención A", "Dimensión 1")]
    assert _n(celda.conteo) == [1, 2, 3]
    por_nivel = {nivel: _n(cn) for nivel, cn in celda.por_nivel}
    assert por_nivel["Evaluación de impacto"] == []
    assert por_nivel["Estudio de caso"] == [1, 2]
    assert por_nivel["Informe de proyecto"] == [3]


def test_fx_003_03_dimensiones_nunca_juntas() -> None:
    """US-003-2.9: la dimensión 1 y la 2 están en estudios distintos."""
    assert _doc("003-dimensiones-nunca-juntas.xlsx", 1).dimensiones == ("Dimensión 1",)
    assert _doc("003-dimensiones-nunca-juntas.xlsx", 2).dimensiones == ("Dimensión 2",)


def test_fx_003_04_sin_ancla_ie() -> None:
    """US-003-2.10: no hay valor ancla de evaluación de impacto."""
    r = _leer("003-sin-ancla-ie.xlsx")
    assert r.esquema.anclas.evaluacion_impacto is None
    assert _n(conjuntos(r.corpus).m) == [1, 2]


def test_fx_003_06_territorial_uno_de_cuatro() -> None:
    """US-003-3.1: 4 estudios del mapa; solo el N.º 4 es Territorial."""
    r = _leer("003-territorial-uno-de-cuatro.xlsx")
    assert _n(conjuntos(r.corpus).m) == [1, 2, 3, 4]
    assert [d.tipo_fuente for d in r.corpus.documentos] == [
        "Académica",
        "Académica",
        "Académica",
        "Territorial",
    ]


def test_fx_003_07_y_08_sin_nivel_y_pendiente() -> None:
    """US-003-3.5 y NC-INT-2: dos estudios, dos no empíricos «Sin nivel» y un pendiente."""
    r = _leer("003-sin-nivel-no-empiricos.xlsx")
    k = conjuntos(r.corpus)
    assert (_n(k.r), _n(k.e), _n(k.m), _n(k.p)) == ([1, 2, 3, 4], [1, 2], [1, 2], [])
    assert [d.nivel for d in r.corpus.documentos] == ["Estudio de caso", SIN_NIVEL] + [
        SIN_NIVEL
    ] * 2
    r8 = _leer("003-pendiente-sin-nivel.xlsx")
    k8 = conjuntos(r8.corpus)
    assert (_n(k8.r), _n(k8.e), _n(k8.m), _n(k8.p)) == ([1, 2, 3, 4, 5], [1, 2, 5], [1, 2], [5])
    assert _doc("003-pendiente-sin-nivel.xlsx", 5).nivel == SIN_NIVEL


def test_fx_003_09_sin_estudios_en_el_mapa() -> None:
    """FR-003-11: empíricos 1 y 2, ninguno en el mapa, 48 celdas en 0."""
    r = _leer("003-sin-estudios-en-mapa.xlsx")
    k = conjuntos(r.corpus)
    assert (_n(k.e), _n(k.m), _n(k.p)) == ([1, 2], [], [1, 2])
    m = mapa(r.esquema, r.corpus)
    assert len(m.celdas) == 48
    assert all(v.conteo.valor == 0 for v in m.celdas.values())


def test_fx_003_10_enfoque_mixto() -> None:
    """FR-003-07, contrato §6: cada estudio en una sola categoría de enfoque."""
    esperado = {
        1: Enfoque.SI,
        2: Enfoque.NO,
        3: Enfoque.PARCIAL,
        4: Enfoque.SIN_CLASIFICAR,
        5: Enfoque.SIN_CLASIFICAR,
        6: Enfoque.SIN_DILIGENCIAR,
        7: Enfoque.SI,
    }
    for numero, enfoque in esperado.items():
        assert _doc("003-enfoque-mixto.xlsx", numero).enfoque is enfoque, numero
    r = _leer("003-enfoque-mixto.xlsx")
    assert _n(conjuntos(r.corpus).m) == [1, 2, 3, 4, 5, 6, 7]


def test_fx_003_11_composicion() -> None:
    """FR-003-09: campos vacíos, año no entero y tipo de documento fuera de lista."""
    nombre = "003-composicion.xlsx"
    assert [_doc(nombre, n).tipo_documento for n in (2, 3, 7)] == [
        "Documento teórico",
        "Documento teórico",
        None,
    ]
    assert _doc(nombre, 2).tipo_fuente is None
    assert _doc(nombre, 3).metodologia is None
    assert _doc(nombre, 4).anio is None
    assert _doc(nombre, 5).anio == AnioNoReconocido("s. f.")
    assert _doc(nombre, 1).anio == 2010
    assert _n(conjuntos(_leer(nombre).corpus).m) == [1]


@pytest.mark.parametrize(
    ("numero", "indicadores", "vacio", "limitaciones"),
    [
        (
            1,
            "Indicador sintético uno; indicador sintético dos.",
            "Vacío sintético del estudio uno.",
            "Limitación sintética del estudio uno.",
        ),
        (2, "Indicador sintético del estudio dos.", None, "Limitación sintética del estudio dos."),
    ],
)
def test_fx_003_13_textos_por_celda(
    numero: int, indicadores: str, vacio: str | None, limitaciones: str
) -> None:
    """FR-003-10: textos tal cual de los dos estudios de la celda; uno con un campo vacío."""
    textos = _doc("003-textos-por-celda.xlsx", numero).textos
    assert textos[Rol.DELIMITADOR_FINAL] == indicadores
    assert textos[Rol.VACIO] == vacio
    assert textos[Rol.LIMITACIONES] == limitaciones
