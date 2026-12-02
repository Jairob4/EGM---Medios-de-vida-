"""Plan 002, Fase 2 (T-002-05, T-002-07): el mapa con filtro y el desglose por nivel (M06 y M07).

P-002-01 (FR-002-03, SC-002-01) y las comprobaciones de `egm.conteo` con el parámetro `filtro`
(FR-002-11, FR-002-13): cada celda trae su conteo y su desglose por nivel, en el orden de la lista
de niveles con «Sin nivel» al final, y cada número es la longitud de su lista de N.º. `estudios` es
$n = |\\{r \\in M : \\varphi(r)\\}|$ y `total` es $N = |M|$ sin filtro (contrato §5).

Los esperados están escritos a mano a partir de los docstrings de los fixtures FX-02, FX-06 a FX-12
y FX-16 de `tests/constructor.py` y del contrato; ninguno sale de ejecutar el código bajo prueba.
Un `Filtro` se arma aquí con valores escritos a mano; que una selección active o no el filtro es de
`egm.filtros.normalizar` (T-002-20, historia 4) y no se prueba en este archivo.
"""

import functools
from datetime import datetime

from egm.conteo import conjuntos, evaluacion_impacto, mapa
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import SIN_NIVEL, Conteo, ResultadoLectura
from egm.procesamiento import procesar
from tests.ayudas_web import fixture

FECHA = datetime(2026, 11, 25, 9, 30)
A, B, C = "Intervención A", "Intervención B", "Intervención C"
D1, D2, D3 = "Dimensión 1", "Dimensión 2", "Dimensión 3"
IE = "Evaluación de impacto"
CASO = "Estudio de caso"
INFORME = "Informe de proyecto"


@functools.cache
def _leer(nombre: str) -> ResultadoLectura:
    resultado = procesar(fixture(nombre), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


def _numeros(conteo: Conteo) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]


def _celda(nombre: str, i: str, j: str, filtro: Filtro = SIN_FILTRO) -> list[int]:
    r = _leer(nombre)
    return _numeros(mapa(r.esquema, r.corpus, filtro).celdas[(i, j)].conteo)


def _desglose(
    nombre: str, i: str, j: str, filtro: Filtro = SIN_FILTRO
) -> list[tuple[str, list[int]]]:
    r = _leer(nombre)
    celda = mapa(r.esquema, r.corpus, filtro).celdas[(i, j)]
    return [(nivel, _numeros(conteo)) for nivel, conteo in celda.por_nivel]


# ---- P-002-01 ---------------------------------------------------------------------------------


def test_p_002_01_la_celda_trae_su_conteo_y_el_desglose_por_nivel_en_el_orden_de_la_lista() -> None:
    """P-002-01 · FR-002-03, SC-002-01 · FX-02: conteo 3; impacto con 2 N.º y caso con 1 N.º."""
    nombre = "002_niveles_celda.xlsx"
    r = _leer(nombre)
    celda = mapa(r.esquema, r.corpus).celdas[(A, D1)]
    assert _numeros(celda.conteo) == [1, 2, 3]
    assert celda.conteo.valor == 3
    # Orden de la lista de niveles de la matriz (impacto, caso, informe) y «Sin nivel» al final.
    assert [nivel for nivel, _ in celda.por_nivel] == [IE, CASO, INFORME, SIN_NIVEL]
    assert _desglose(nombre, A, D1) == [
        (IE, [1, 2]),
        (CASO, [3]),
        (INFORME, []),
        (SIN_NIVEL, []),
    ]
    # Cada valor es la longitud de su lista de N.º y los niveles reparten la celda sin sobrar.
    assert [conteo.valor for _, conteo in celda.por_nivel] == [2, 1, 0, 0]
    assert sum(conteo.valor for _, conteo in celda.por_nivel) == celda.conteo.valor


def test_p_002_01_una_celda_en_cero_trae_el_desglose_completo_con_todo_en_cero() -> None:
    """P-002-01 · FR-002-03, NFR-000-08 · FX-02: una celda sin estudios no es «no investigado»."""
    nombre = "002_niveles_celda.xlsx"
    r = _leer(nombre)
    celda = mapa(r.esquema, r.corpus).celdas[(B, D2)]
    assert celda.conteo.valor == 0
    assert [(nivel, c.valor) for nivel, c in celda.por_nivel] == [
        (IE, 0),
        (CASO, 0),
        (INFORME, 0),
        (SIN_NIVEL, 0),
    ]


def test_p_002_01_n_y_total_son_conteos_de_los_estudios_del_mapa() -> None:
    """P-002-01 · FR-002-13, SC-002-01 · FX-01: n = N = 6 aunque haya 2 celdas con estudios."""
    r = _leer("002_burbujas.xlsx")
    m = mapa(r.esquema, r.corpus)
    assert isinstance(m.estudios, Conteo)
    assert isinstance(m.total, Conteo)
    assert _numeros(m.estudios) == [1, 2, 3, 4, 5, 6]
    assert _numeros(m.total) == [1, 2, 3, 4, 5, 6]


def test_p_002_01_un_estudio_sin_nivel_o_con_nivel_no_aplica_se_cuenta_en_sin_nivel() -> None:
    """P-002-01 · FR-002-12, SC-002-01 · FX-09 y FX-10: el estudio sin nivel va al final."""
    assert _desglose("002_niveles_sin_nivel.xlsx", A, D1) == [
        (IE, [1]),
        (CASO, [2]),
        (INFORME, []),
        (SIN_NIVEL, [3]),
    ]
    assert _desglose("002_no_aplica.xlsx", A, D1) == [
        (IE, []),
        (CASO, []),
        (INFORME, []),
        (SIN_NIVEL, [1]),
    ]


def test_p_002_01_solo_estudios_del_mapa_con_nivel_hace_que_sin_nivel_cuente_cero() -> None:
    """P-002-01 · FR-002-12 · FX-12: sin estudios del mapa sin nivel, «Sin nivel» vale 0."""
    desglose = _desglose("002_no_empiricos.xlsx", A, D1)
    assert desglose == [(IE, []), (CASO, [1, 2]), (INFORME, []), (SIN_NIVEL, [])]


def test_p_002_01_un_nivel_nuevo_de_la_lista_aparece_en_el_orden_de_la_lista() -> None:
    """P-002-01 · NFR-000-06 · FX-16: el quinto nivel entra al desglose sin cambios de código."""
    nombre = "002_nivel_nuevo.xlsx"
    assert _desglose(nombre, A, D1) == [
        (IE, [1]),
        (CASO, []),
        (INFORME, []),
        ("Informe descriptivo/opinión", []),
        ("Evaluación cualitativa sintética", [2]),
        (SIN_NIVEL, []),
    ]


# ---- El parámetro `filtro` --------------------------------------------------------------------


def test_sin_filtro_es_el_valor_por_defecto_de_conjuntos_mapa_y_evaluacion_de_impacto() -> None:
    """FR-002-13, SC-002-01 · FX-06: llamar sin filtro y con `SIN_FILTRO` da lo mismo."""
    r = _leer("002_fuentes.xlsx")
    assert conjuntos(r.corpus) == conjuntos(r.corpus, SIN_FILTRO)
    assert mapa(r.esquema, r.corpus) == mapa(r.esquema, r.corpus, SIN_FILTRO)
    assert evaluacion_impacto(r.esquema, r.corpus) == evaluacion_impacto(
        r.esquema, r.corpus, SIN_FILTRO
    )
    assert Filtro(None, None, None, None) == SIN_FILTRO


def test_un_filtro_de_fuente_deja_n_en_2_de_3_y_vacia_la_celda_que_ya_no_cumple() -> None:
    """FR-002-13, SC-002-03 · FX-06: solo Territorial, n = {2, 3} y N = {1, 2, 3}."""
    nombre = "002_fuentes.xlsx"
    r = _leer(nombre)
    filtro = Filtro(tipos_fuente=frozenset({"Territorial"}))
    m = mapa(r.esquema, r.corpus, filtro)
    assert _numeros(m.estudios) == [2, 3]
    assert _numeros(m.total) == [1, 2, 3]
    assert _celda(nombre, A, D1, filtro) == []
    assert _celda(nombre, B, D2, filtro) == [2]
    assert _celda(nombre, C, D3, filtro) == [3]
    # Sin filtro, la celda de Académica sí tiene su estudio.
    assert _celda(nombre, A, D1) == [1]


def test_un_filtro_que_deja_fuera_a_todos_da_n_cero_y_total_tres() -> None:
    """FR-002-13 · FX-06, caso borde «0 de N»: solo Institucional, n = 0 y N = 3."""
    nombre = "002_fuentes.xlsx"
    r = _leer(nombre)
    m = mapa(r.esquema, r.corpus, Filtro(tipos_fuente=frozenset({"Institucional"})))
    assert m.estudios.valor == 0
    assert m.total.valor == 3
    assert all(celda.conteo.valor == 0 for celda in m.celdas.values())
    assert all(c.valor == 0 for celda in m.celdas.values() for _, c in celda.por_nivel)


def test_el_desglose_por_nivel_respeta_el_filtro() -> None:
    """FR-002-03, FR-002-11 · FX-09: sin impacto y sin «Sin nivel», solo queda el caso."""
    nombre = "002_niveles_sin_nivel.xlsx"
    filtro = Filtro(niveles=frozenset({CASO, INFORME}))
    assert _celda(nombre, A, D1, filtro) == [2]
    assert _desglose(nombre, A, D1, filtro) == [
        (IE, []),
        (CASO, [2]),
        (INFORME, []),
        (SIN_NIVEL, []),
    ]
    con_sin_nivel = Filtro(niveles=frozenset({CASO, SIN_NIVEL}))
    assert _celda(nombre, A, D1, con_sin_nivel) == [2, 3]


def test_el_filtro_de_anio_incluye_los_extremos_y_deja_fuera_el_anio_no_reconocido() -> None:
    """FR-002-10, FR-002-11 · FX-08: 2012 a 2020 deja los N.º 2 y 3; el «s. f.» no cumple."""
    nombre = "002_anios.xlsx"
    assert _celda(nombre, A, D1, Filtro(anios=(2012, 2020))) == [2, 3]
    assert _celda(nombre, A, D1, Filtro(anios=(2010, 2020))) == [1, 2, 3]
    assert _celda(nombre, A, D1, Filtro(anios=(2015, 2015))) == [2]
    assert _celda(nombre, A, D1) == [1, 2, 3, 4]


def test_un_estudio_con_el_campo_vacio_no_cumple_un_filtro_activo() -> None:
    """FR-002-11 · FX-11: con solo Académica queda el N.º 1; el N.º 3 (sin fuente) no cumple."""
    nombre = "002_fuente_vacia.xlsx"
    r = _leer(nombre)
    filtro = Filtro(tipos_fuente=frozenset({"Académica"}))
    m = mapa(r.esquema, r.corpus, filtro)
    assert _numeros(m.estudios) == [1]
    assert _numeros(m.total) == [1, 2, 3]


def test_los_filtros_se_combinan_por_conjuncion_y_un_control_admite_varios_valores() -> None:
    """FR-002-11 · FX-07: Académica o Territorial y, además, Metodología A o B → N.º 1, 2 y 5."""
    nombre = "002_fuentes_metodologias.xlsx"
    r = _leer(nombre)
    solo_fuente = Filtro(tipos_fuente=frozenset({"Académica", "Territorial"}))
    assert _numeros(mapa(r.esquema, r.corpus, solo_fuente).estudios) == [1, 2, 5, 6]
    ambos = Filtro(
        tipos_fuente=frozenset({"Académica", "Territorial"}),
        metodologias=frozenset({"Metodología A", "Metodología B"}),
    )
    m = mapa(r.esquema, r.corpus, ambos)
    assert _numeros(m.estudios) == [1, 2, 5]
    assert _numeros(m.total) == [1, 2, 3, 4, 5, 6]
    assert _celda(nombre, A, D1, ambos) == [1]
    assert _celda(nombre, A, D2, ambos) == [2]
    assert _celda(nombre, A, D3, ambos) == [5]
    uno_en_cada = Filtro(
        tipos_fuente=frozenset({"Territorial"}), metodologias=frozenset({"Metodología B"})
    )
    assert _numeros(mapa(r.esquema, r.corpus, uno_en_cada).estudios) == [5]


def test_un_estudio_con_dos_intervenciones_cuenta_una_vez_en_n_con_o_sin_filtro() -> None:
    """FR-002-13, SC-002-03 · FX-15: 4 celdas con el N.º 1, n = N = 1 (no 4)."""
    nombre = "002_dos_intervenciones.xlsx"
    r = _leer(nombre)
    for filtro in (SIN_FILTRO, Filtro(anios=(2020, 2020))):
        m = mapa(r.esquema, r.corpus, filtro)
        assert _numeros(m.estudios) == [1]
        assert [_numeros(c.conteo) for c in m.celdas.values() if c.conteo.valor] == [[1]] * 4
    vacio = mapa(r.esquema, r.corpus, Filtro(anios=(1990, 1999)))
    assert vacio.estudios.valor == 0
    assert vacio.total.valor == 1


def test_evaluacion_de_impacto_aplica_el_filtro_a_las_celdas_de_impacto() -> None:
    """FR-002-11 · FX-06: solo Territorial deja en 0 la celda de impacto (A, Dim. 1) del N.º 1."""
    r = _leer("002_fuentes.xlsx")
    sin = evaluacion_impacto(r.esquema, r.corpus)
    con = evaluacion_impacto(r.esquema, r.corpus, Filtro(tipos_fuente=frozenset({"Territorial"})))
    assert sin is not None
    assert con is not None
    assert _numeros(sin[(A, D1)]) == [1]
    assert _numeros(con[(A, D1)]) == []
    assert all(c.valor == 0 for c in con.values())


def test_conjuntos_aplica_el_filtro_a_los_estudios_y_tambien_a_los_documentos() -> None:
    """FR-002-13, FR-003-14 · FX-12: con filtro de fuente, e, m, p y r se acotan (COR-021)."""
    r = _leer("002_fuentes.xlsx")
    k = conjuntos(r.corpus, Filtro(tipos_fuente=frozenset({"Territorial"})))
    assert _numeros(k.r) == [2, 3]  # el N.º 1 es Académica
    assert _numeros(k.e) == [2, 3]
    assert _numeros(k.m) == [2, 3]
    assert _numeros(k.p) == []


def test_un_nivel_fuera_de_la_lista_se_reparte_en_sin_nivel_y_la_suma_sigue_cuadrando() -> None:
    """P-002-01 · SC-002-01 · CB-10: sin un nivel reconocido, el estudio va a «Sin nivel».

    El N.º 6 trae el nivel «Nivel fuera de lista» (advertencia de lectura, no se cuenta como
    nivel). Está en la celda (Intervención D, Dimensión 5) y el desglose reparte la celda entera.
    """
    nombre = "cb10_fuera_de_lista.xlsx"
    clave = ("Intervención D", "Dimensión 5")
    assert _celda(nombre, *clave) == [6]
    assert _desglose(nombre, *clave) == [
        (IE, []),
        (CASO, []),
        (INFORME, []),
        (SIN_NIVEL, [6]),
    ]


def test_un_pendiente_sin_nivel_no_cumple_un_filtro_de_nivel_que_incluye_sin_nivel() -> None:
    """FR-002-12, NC-INT-2 · FX-A: los 6 pendientes (N.º 10 a 24) no se tratan como «Sin nivel».

    En la instancia de ejemplo, E = N.º 7, 10, 11, 13, 15, 16 y 24 y solo el N.º 7 está en el
    mapa, con nivel de evaluación de impacto. Sin filtro, P son los seis pendientes; con un filtro
    de nivel activo que incluye «Sin nivel», ninguno pasa.
    """
    r = _leer("instancia_ejemplo.xlsx")
    sin = conjuntos(r.corpus)
    assert _numeros(sin.p) == [10, 11, 13, 15, 16, 24]
    con = conjuntos(r.corpus, Filtro(niveles=frozenset({IE, SIN_NIVEL})))
    assert _numeros(con.e) == [7]
    assert _numeros(con.m) == [7]
    assert _numeros(con.p) == []
