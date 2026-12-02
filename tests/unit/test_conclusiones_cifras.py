"""Plan 003, historia 1 (T-003-10): las cifras clave del tablero como datos (M09).

Pruebas P-003-10 a P-003-13. Los esperados están escritos a mano a partir del apéndice A del
contrato de datos y de los docstrings de FX-A (`instancia_ejemplo.xlsx`) y FX-003-01 en
`tests/constructor.py`; ninguno sale de ejecutar `egm.conclusiones`. Ninguna cifra viene de la
lámina 7 de la presentación del equipo.
"""

import functools
from datetime import datetime

from egm.conclusiones import CifrasClave, cifras_clave
from egm.modelo import Conteo, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 30, 9, 0)
FXA = "instancia_ejemplo.xlsx"
FX003_01 = "003-siete-por-nueve.xlsx"


@functools.cache
def _cifras(nombre: str) -> CifrasClave:
    contenido = (c.carpeta_de_fixtures() / nombre).read_bytes()
    resultado = procesar(contenido, nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return cifras_clave(resultado.esquema, resultado.corpus)


def _numeros(conteo: Conteo) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]


def test_p_003_10_las_seis_cifras_de_la_instancia_de_ejemplo() -> None:
    """P-003-10 · US-003-1.1: 27 documentos, 7 empíricos, 1 en el mapa, 6 con, 42 sin, total 48."""
    cifras = _cifras(FXA)
    assert cifras.documentos.n.valor == 27
    assert cifras.empiricos.n.valor == 7
    assert cifras.mapa.n.valor == 1
    assert cifras.celdas_con_estudios.n == 6
    assert cifras.celdas_sin_estudios.n == 42
    assert cifras.total_celdas == 48


def test_p_003_10_sin_filtro_cada_cifra_es_n_de_n() -> None:
    """P-003-10 · FR-003-14 (contrato §5): sin filtro, $n = N$ en las cifras de documentos."""
    cifras = _cifras(FXA)
    for cifra in (cifras.documentos, cifras.empiricos, cifras.mapa, cifras.pendientes):
        assert cifra.n == cifra.total


def test_p_003_11_la_lista_de_empiricos_va_en_el_orden_del_archivo() -> None:
    """P-003-11 · US-003-1.2: los estudios empíricos son los N.º 7, 10, 11, 13, 15, 16 y 24."""
    assert _numeros(_cifras(FXA).empiricos.n) == [7, 10, 11, 13, 15, 16, 24]


def test_p_003_11_las_listas_de_las_demas_cifras_de_la_instancia() -> None:
    """P-003-11 · US-003-1.2: el mapa es el N.º 7; las celdas con estudios las ocupa el N.º 7."""
    cifras = _cifras(FXA)
    assert _numeros(cifras.mapa.n) == [7]
    assert _numeros(cifras.celdas_con_estudios.estudios) == [7]
    assert _numeros(cifras.celdas_sin_estudios.estudios) == [7]
    assert _numeros(cifras.documentos.n) == list(range(1, 28))


def test_p_003_11_las_seis_celdas_con_estudios_son_los_cruces_del_n_7() -> None:
    """P-003-11 · FR-003-18: 2 intervenciones del N.º 7 x sus 3 dimensiones marcadas."""
    cruces = {(x.intervencion, x.dimension) for x in _cifras(FXA).celdas_con_estudios.cruces}
    assert cruces == {
        (i, d)
        for i in ("Transferencia de activos", "Acompañamiento técnico")
        for d in ("Vulnerabilidad", "Humano", "Financiero")
    }


def test_p_003_12_el_total_de_celdas_sale_de_las_categorias_del_archivo() -> None:
    """P-003-12 · US-003-1.3, FR-003-02: 7 intervenciones x 9 dimensiones = 63 celdas."""
    cifras = _cifras(FX003_01)
    assert cifras.total_celdas == 63
    assert cifras.celdas_con_estudios.n == 1
    assert cifras.celdas_sin_estudios.n == 62


def test_p_003_13_empiricos_que_aun_no_entran_al_mapa() -> None:
    """P-003-13 · US-003-1.5, FR-003-21: 6 estudios, los N.º 10, 11, 13, 15, 16 y 24."""
    cifras = _cifras(FXA)
    assert cifras.pendientes.n.valor == 6
    assert _numeros(cifras.pendientes.n) == [10, 11, 13, 15, 16, 24]
