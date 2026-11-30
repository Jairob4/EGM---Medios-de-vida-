"""Plan 002, Fase 4, historia 4 (T-002-17): la semántica de los filtros de M06 (`egm.filtros`).

Pruebas P-002-23, P-002-24, P-002-28, P-002-30, P-002-31, P-002-32, P-002-33 y P-002-35: las
opciones de cada control (`opciones`), la regla de «activo» (`normalizar`, `activos`) y el efecto de
un filtro sobre el mapa (`egm.conteo.mapa`). Los esperados están escritos a mano a partir de los
docstrings de FX-06 a FX-13 (`tests/constructor.py`), de `docs/specs/contrato-datos.md` §5 y §9 y de
`docs/specs/002-mapa-interactivo/spec.md` (US-002-4.x, FR-002-09 a FR-002-13 y FR-002-19); ninguno
sale de ejecutar el código bajo prueba.

Contrato que fijan estas pruebas para M06 (la arquitectura da los nombres de las funciones y deja
a la implementación los tipos):

- `opciones(esquema, corpus) -> OpcionesFiltro`, con `tipos_fuente`, `metodologias` y `niveles`
  (tuplas, en el orden del archivo; sin lista, los valores presentes en su orden de aparición) y
  `anios` (`(mínimo, máximo)` de los años reconocidos de todos los documentos, o `None`). `niveles`
  lleva `SIN_NIVEL` al final solo si hay estudios del mapa sin nivel (vacío, «No aplica…» o fuera de
  la lista) o documentos no empíricos; un estudio empírico pendiente sin nivel no cuenta (NC-INT-2).
- `normalizar(seleccion, opciones) -> Filtro`: un control sin tocar (`None`), con todas sus opciones
  o con el rango completo de años queda en `None`; si deja fuera alguna opción (o estrecha el
  rango), queda el conjunto marcado (o el rango). Un conjunto vacío es un control activo que no deja
  pasar a nadie.
- `activos(filtro) -> tuple[str, ...]`: los nombres de los controles activos, en el orden
  `tipos_fuente`, `metodologias`, `niveles`, `anios`.
"""

from datetime import datetime

from egm.conteo import Mapa, conjuntos, mapa
from egm.filtros import (
    SIN_FILTRO,
    Filtro,
    OpcionesFiltro,
    Seleccion,
    activos,
    normalizar,
    opciones,
)
from egm.modelo import SIN_NIVEL, ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web
from tests.constructor import MatrizSintetica

FECHA = datetime(2026, 11, 25, 9, 30)
A, B = "Intervención A", "Intervención B"
D1, D2, D3 = "Dimensión 1", "Dimensión 2", "Dimensión 3"
IE = "Evaluación de impacto"
CASO = "Estudio de caso"
INFORME = "Informe de proyecto"
ACADEMICA, INSTITUCIONAL, TERRITORIAL = "Académica", "Institucional", "Territorial"
MET_A, MET_B, MET_C = "Metodología A", "Metodología B", "Metodología C"


# ---- Ayudas ------------------------------------------------------------------------------------


def _leer(nombre: str) -> ResultadoLectura:
    resultado = procesar(web.fixture(nombre), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


def _leer_matriz(matriz: MatrizSintetica) -> ResultadoLectura:
    resultado = procesar(matriz.a_bytes(), "en_memoria.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    return resultado


def _opciones(nombre: str) -> OpcionesFiltro:
    r = _leer(nombre)
    return opciones(r.esquema, r.corpus)


def _numeros(conteo: object) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]  # type: ignore[attr-defined]


def _celdas(m: Mapa) -> dict[tuple[str, str], list[int]]:
    """Las celdas con estudios del mapa: (intervención, dimensión) → N.º."""
    return {clave: _numeros(c.conteo) for clave, c in m.celdas.items() if c.conteo.valor > 0}


def _filtrar(nombre: str, seleccion: Seleccion) -> tuple[Filtro, Mapa]:
    """Normaliza la selección con las opciones del fixture y cuenta el mapa con el resultado."""
    r = _leer(nombre)
    filtro = normalizar(seleccion, opciones(r.esquema, r.corpus))
    return filtro, mapa(r.esquema, r.corpus, filtro)


def _estudio_pendiente(numero: int, nivel: str | None = None) -> dict[str, object]:
    """Empírico con intervención y sin ninguna dimensión en 1: está en P, no en el mapa."""
    documento: dict[str, object] = {
        "N°": numero,
        "Referencia APA": f"Autor {numero}. Documento sintético {numero}.",
        "Año": 2020,
        "Tipo de documento": "Estudio empírico (evaluación/caso)",
        "Tipo de fuente": ACADEMICA,
        "Tipo de intervención (EGM)": A,
        "Nivel de evidencia": nivel,
    }
    return {k: v for k, v in documento.items() if v is not None}


# ---- P-002-23: un valor en cada filtro cuenta solo los estudios que cumplen ambos (FX-07) ------


def test_p_002_23_un_valor_en_cada_filtro_cuenta_solo_los_que_cumplen_ambos() -> None:
    """P-002-23 · US-002-4.3, FR-002-11: FX-07, Territorial y Metodología B → solo el N.º 5."""
    filtro, m = _filtrar(
        "002_fuentes_metodologias.xlsx",
        Seleccion(tipos_fuente=frozenset({TERRITORIAL}), metodologias=frozenset({MET_B})),
    )

    assert activos(filtro) == ("tipos_fuente", "metodologias")
    assert _numeros(m.estudios) == [5]
    assert _numeros(m.total) == [1, 2, 3, 4, 5, 6]  # N = 6, sin filtro
    assert _celdas(m) == {(A, D3): [5]}


def test_p_002_23_cada_filtro_por_separado_cuenta_lo_suyo() -> None:
    """P-002-23 · FR-002-11: Territorial solo → N.º 5 y 6; Metodología B sola → N.º 2 y 5."""
    _, por_fuente = _filtrar(
        "002_fuentes_metodologias.xlsx", Seleccion(tipos_fuente=frozenset({TERRITORIAL}))
    )
    _, por_metodologia = _filtrar(
        "002_fuentes_metodologias.xlsx", Seleccion(metodologias=frozenset({MET_B}))
    )

    assert _numeros(por_fuente.estudios) == [5, 6]
    assert _celdas(por_fuente) == {(A, D3): [5], (A, D1): [6]}
    assert _numeros(por_metodologia.estudios) == [2, 5]
    assert _celdas(por_metodologia) == {(A, D2): [2], (A, D3): [5]}


# ---- P-002-24: el rango de años, con los extremos incluidos (FX-08) -----------------------------


def test_p_002_24_desde_2012_hasta_2020_cuenta_2015_y_2020_y_no_el_anio_no_reconocido() -> None:
    """P-002-24 · US-002-4.4, FR-002-10: FX-08, el N.º 4 («s. f.») no cumple el filtro de año."""
    filtro, m = _filtrar("002_anios.xlsx", Seleccion(anios=(2012, 2020)))

    assert filtro == Filtro(anios=(2012, 2020))
    assert _numeros(m.estudios) == [2, 3]
    assert _numeros(m.total) == [1, 2, 3, 4]
    assert _celdas(m) == {(A, D1): [2, 3]}


def test_p_002_24_sin_el_filtro_de_anio_el_anio_no_reconocido_se_cuenta() -> None:
    """P-002-24 · contrato §4 regla 12: sin filtro de año, los 4 estudios, también el N.º 4."""
    r = _leer("002_anios.xlsx")
    sin = mapa(r.esquema, r.corpus)

    assert _numeros(sin.estudios) == [1, 2, 3, 4]
    assert _celdas(sin) == {(A, D1): [1, 2, 3, 4]}


def test_p_002_24_los_extremos_del_rango_estan_incluidos() -> None:
    """P-002-24 · FR-002-10: de 2015 a 2015 deja el N.º 2; de 2010 a 2015, el 1 y el 2."""
    _, solo_2015 = _filtrar("002_anios.xlsx", Seleccion(anios=(2015, 2015)))
    _, hasta_2015 = _filtrar("002_anios.xlsx", Seleccion(anios=(2010, 2015)))

    assert _numeros(solo_2015.estudios) == [2]
    assert _numeros(hasta_2015.estudios) == [1, 2]


# ---- P-002-28: sin lista, las opciones son los valores presentes (FX-13) ------------------------


def test_p_002_28_sin_lista_las_opciones_de_tipo_de_fuente_son_los_valores_presentes() -> None:
    """P-002-28 · US-002-4.9, FR-002-09, NC-P002-5: FX-13, en el orden de su primera aparición.

    Los N.º 1 a 5 traen Territorial, Académica, Territorial, Comunitaria y vacío: las opciones son
    esas tres, sin la celda vacía y sin repetir.
    """
    o = _opciones("002_fuente_sin_lista.xlsx")

    assert o.tipos_fuente == (TERRITORIAL, ACADEMICA, "Comunitaria")


def test_p_002_28_con_lista_las_opciones_son_las_del_archivo_aunque_no_haya_estudios() -> None:
    """P-002-28 · FR-002-09: FX-06 trae lista de tres tipos; las opciones son esas tres, en su
    orden, y las metodologías, las tres de la lista."""
    o = _opciones("002_fuentes.xlsx")

    assert o.tipos_fuente == (ACADEMICA, INSTITUCIONAL, TERRITORIAL)
    assert o.metodologias == (MET_A, MET_B, MET_C)


def test_p_002_28_las_opciones_de_nivel_son_la_lista_sin_no_aplica() -> None:
    """P-002-28 · FR-002-09, contrato §4.1: FX-06 (sin documentos no empíricos): los tres niveles de
    la lista, sin «No aplica…» y sin «Sin nivel»."""
    assert _opciones("002_fuentes.xlsx").niveles == (IE, CASO, INFORME)


def test_p_002_28_las_opciones_de_anio_son_los_limites_de_los_anios_reconocidos() -> None:
    """P-002-28 · FR-002-09: FX-08 tiene 2010, 2015, 2020 y «s. f.»: el control ofrece 2010-2020."""
    assert _opciones("002_anios.xlsx").anios == (2010, 2020)


def test_p_002_28_sin_ningun_documento_no_hay_rango_de_anios() -> None:
    """P-002-28 · FR-002-09: una matriz sin documentos no ofrece ningún año (`None`)."""
    r = _leer_matriz(MatrizSintetica.base_valida().quitar_filas())
    o = opciones(r.esquema, r.corpus)

    assert o.anios is None
    assert o.niveles == (IE, CASO, INFORME)  # sin documentos no hay «Sin nivel»


# ---- P-002-30, P-002-31: la entrada «Sin nivel» (FX-09, FX-10, FX-12, CB-10) --------------------


def test_p_002_30_la_entrada_sin_nivel_aparece_cuando_hay_un_estudio_sin_nivel() -> None:
    """P-002-30 · US-002-4.11, FR-002-12: FX-09, los niveles de la lista y «Sin nivel» al final."""
    assert _opciones("002_niveles_sin_nivel.xlsx").niveles == (IE, CASO, INFORME, SIN_NIVEL)


def test_p_002_30_ocultar_un_nivel_deja_contado_al_estudio_sin_nivel() -> None:
    """P-002-30 · US-002-4.11: FX-09 (N.º 1 impacto, 2 caso, 3 sin nivel), se oculta el estudio de
    caso: quedan el N.º 1 y el N.º 3 (2 de 3)."""
    filtro, m = _filtrar(
        "002_niveles_sin_nivel.xlsx", Seleccion(niveles=frozenset({IE, INFORME, SIN_NIVEL}))
    )

    assert activos(filtro) == ("niveles",)
    assert _numeros(m.estudios) == [1, 3]
    assert _numeros(m.total) == [1, 2, 3]
    assert _celdas(m) == {(A, D1): [1, 3]}


def test_p_002_30_el_estudio_sin_nivel_solo_sale_al_ocultar_sin_nivel() -> None:
    """P-002-30 · US-002-4.11: ocultando solo «Sin nivel» quedan los N.º 1 y 2 (2 de 3)."""
    filtro, m = _filtrar(
        "002_niveles_sin_nivel.xlsx", Seleccion(niveles=frozenset({IE, CASO, INFORME}))
    )

    assert activos(filtro) == ("niveles",)
    assert _numeros(m.estudios) == [1, 2]


def test_p_002_30_con_todas_las_entradas_marcadas_el_filtro_de_nivel_no_esta_activo() -> None:
    """P-002-30 · FR-002-19: marcar todos los niveles y «Sin nivel» no activa el filtro: 3 de 3."""
    filtro, m = _filtrar(
        "002_niveles_sin_nivel.xlsx",
        Seleccion(niveles=frozenset({IE, CASO, INFORME, SIN_NIVEL})),
    )

    assert filtro == SIN_FILTRO
    assert _numeros(m.estudios) == [1, 2, 3]


def test_p_002_31_un_nivel_no_aplica_se_cuenta_en_sin_nivel_y_la_entrada_aparece() -> None:
    """P-002-31 · US-002-4.12, FR-002-12: FX-10, el N.º 1 con nivel «No aplica…» está en «Sin nivel»
    y el control ofrece esa entrada."""
    r = _leer("002_no_aplica.xlsx")
    o = opciones(r.esquema, r.corpus)
    filtro = normalizar(Seleccion(niveles=frozenset({SIN_NIVEL})), o)
    m = mapa(r.esquema, r.corpus, filtro)

    assert SIN_NIVEL in o.niveles
    assert o.niveles == (IE, CASO, INFORME, SIN_NIVEL)
    assert activos(filtro) == ("niveles",)
    assert _numeros(m.estudios) == [1]
    desglose = dict(m.celdas[(A, D1)].por_nivel)
    assert [(nivel, _numeros(c)) for nivel, c in desglose.items() if c.valor] == [(SIN_NIVEL, [1])]


def test_p_002_31_solo_con_documentos_no_empiricos_la_entrada_aparece_y_cuenta_cero() -> None:
    """P-002-31 · US-002-4.14, FR-002-12: FX-12 (dos estudios de caso y un documento teórico):
    «Sin nivel» está en las opciones aunque ningún estudio del mapa esté sin nivel."""
    r = _leer("002_no_empiricos.xlsx")
    o = opciones(r.esquema, r.corpus)
    m = mapa(r.esquema, r.corpus)

    assert o.niveles == (IE, CASO, INFORME, SIN_NIVEL)
    assert dict(m.celdas[(A, D1)].por_nivel)[SIN_NIVEL].valor == 0


def test_p_002_31_sin_estudios_sin_nivel_ni_no_empiricos_no_hay_entrada() -> None:
    """P-002-31 · FR-002-12: FX-02 (tres estudios con nivel, ningún documento no empírico): la
    entrada «Sin nivel» no se ofrece."""
    assert SIN_NIVEL not in _opciones("002_niveles_celda.xlsx").niveles


def test_p_002_31_un_nivel_fuera_de_la_lista_ofrece_la_entrada_sin_nivel() -> None:
    """P-002-31 · contrato §9, COR-022: CB-10, el N.º 6 («Nivel fuera de lista») es «Sin nivel»."""
    r = _leer("cb10_fuera_de_lista.xlsx")
    o = opciones(r.esquema, r.corpus)

    assert o.niveles == (IE, CASO, INFORME, SIN_NIVEL)
    assert "Nivel fuera de lista" not in o.niveles


def test_p_002_31_un_empirico_pendiente_sin_nivel_no_ofrece_la_entrada() -> None:
    """P-002-31 · NC-INT-2: un empírico pendiente sin nivel no hace que se ofrezca «Sin nivel»."""
    matriz = MatrizSintetica.base_valida().quitar_filas().agregar_fila(_estudio_pendiente(1))
    r = _leer_matriz(matriz)

    assert [d.estado.name for d in r.corpus.documentos] == ["EMPIRICO_PENDIENTE"]
    assert SIN_NIVEL not in opciones(r.esquema, r.corpus).niveles


def test_p_002_31_un_pendiente_sin_nivel_no_cumple_un_filtro_de_nivel_con_sin_nivel() -> None:
    """P-002-31 · NC-INT-2: aunque «Sin nivel» esté marcado, el pendiente sin nivel no pasa."""
    matriz = (
        MatrizSintetica.base_valida()
        .quitar_filas()
        .agregar_fila(_estudio_pendiente(1))
        .agregar_fila({"N°": 2, "Tipo de documento": "Documento teórico"})
    )
    r = _leer_matriz(matriz)
    o = opciones(r.esquema, r.corpus)
    filtro = normalizar(Seleccion(niveles=frozenset({SIN_NIVEL})), o)

    assert o.niveles[-1] == SIN_NIVEL  # el documento teórico (no empírico) sí lo ofrece
    assert conjuntos(r.corpus, filtro).p.valor == 0


# ---- P-002-32, P-002-33: tipo de fuente con celda vacía (FX-11) --------------------------------


def test_p_002_32_con_todos_los_valores_seleccionados_el_filtro_no_queda_activo() -> None:
    """P-002-32 · US-002-4.13, FR-002-19: FX-11, los tres tipos de la lista marcados: 3 estudios."""
    filtro, m = _filtrar(
        "002_fuente_vacia.xlsx",
        Seleccion(tipos_fuente=frozenset({ACADEMICA, INSTITUCIONAL, TERRITORIAL})),
    )

    assert filtro == SIN_FILTRO
    assert activos(filtro) == ()
    assert _numeros(m.estudios) == [1, 2, 3]
    assert m.estudios == m.total  # no hay «n de N»: n es N


def test_p_002_33_con_un_solo_tipo_el_estudio_con_la_celda_vacia_no_cumple() -> None:
    """P-002-33 · caso borde de campo vacío, FR-002-11: FX-11, solo Académica: N.º 1 (1 de 3)."""
    filtro, m = _filtrar("002_fuente_vacia.xlsx", Seleccion(tipos_fuente=frozenset({ACADEMICA})))

    assert activos(filtro) == ("tipos_fuente",)
    assert _numeros(m.estudios) == [1]
    assert _numeros(m.total) == [1, 2, 3]


def test_p_002_33_dejando_fuera_un_tipo_sin_estudios_el_vacio_sigue_sin_cumplir() -> None:
    """P-002-33 · contrato §5: marcar Académica y Territorial (no Institucional) activa el filtro;
    el N.º 3, de celda vacía, queda fuera aunque el valor que se dejó fuera no tenga estudios."""
    filtro, m = _filtrar(
        "002_fuente_vacia.xlsx", Seleccion(tipos_fuente=frozenset({ACADEMICA, TERRITORIAL}))
    )

    assert activos(filtro) == ("tipos_fuente",)
    assert _numeros(m.estudios) == [1, 2]


# ---- P-002-35: la regla de «activo» (FX-08, FX-11) ----------------------------------------------


def test_p_002_35_un_control_sin_tocar_o_con_todo_marcado_queda_none() -> None:
    """P-002-35 · FR-002-19, contrato §5: FX-11, `None` y todos los valores no activan nada."""
    r = _leer("002_fuente_vacia.xlsx")
    o = opciones(r.esquema, r.corpus)

    assert normalizar(Seleccion(), o) == SIN_FILTRO
    todos = Seleccion(
        tipos_fuente=frozenset(o.tipos_fuente),
        metodologias=frozenset(o.metodologias),
        niveles=frozenset(o.niveles),
        anios=o.anios,
    )
    assert normalizar(todos, o) == SIN_FILTRO


def test_p_002_35_un_control_que_deja_fuera_algo_queda_con_lo_marcado() -> None:
    """P-002-35 · FR-002-19: FX-11, sin Institucional el control queda activo con lo marcado."""
    r = _leer("002_fuente_vacia.xlsx")
    o = opciones(r.esquema, r.corpus)
    filtro = normalizar(Seleccion(tipos_fuente=frozenset({ACADEMICA, TERRITORIAL})), o)

    assert filtro == Filtro(tipos_fuente=frozenset({ACADEMICA, TERRITORIAL}))
    assert filtro.metodologias is None
    assert filtro.niveles is None
    assert filtro.anios is None


def test_p_002_35_un_control_sin_nada_marcado_esta_activo_y_no_deja_pasar_a_nadie() -> None:
    """P-002-35 · FR-002-19: el conjunto vacío deja fuera todo valor; los estudios con celda vacía
    tampoco pasan, así que el mapa queda con 0 de 3."""
    filtro, m = _filtrar("002_fuente_vacia.xlsx", Seleccion(tipos_fuente=frozenset()))

    assert filtro == Filtro(tipos_fuente=frozenset())
    assert activos(filtro) == ("tipos_fuente",)
    assert m.estudios.valor == 0
    assert m.total.valor == 3


def test_p_002_35_lo_marcado_que_no_es_una_opcion_se_descarta() -> None:
    """P-002-35: solo cuentan los valores que el control ofrece; el resto no entra al filtro."""
    r = _leer("002_fuente_vacia.xlsx")
    o = opciones(r.esquema, r.corpus)
    filtro = normalizar(Seleccion(tipos_fuente=frozenset({ACADEMICA, "Valor ajeno"})), o)

    assert filtro == Filtro(tipos_fuente=frozenset({ACADEMICA}))


def test_p_002_35_el_rango_completo_de_anios_no_activa_el_control() -> None:
    """P-002-35 · FR-002-19, contrato §5: FX-08, de 2010 a 2020 es el rango completo → `None`."""
    r = _leer("002_anios.xlsx")
    o = opciones(r.esquema, r.corpus)

    assert o.anios == (2010, 2020)
    assert normalizar(Seleccion(anios=(2010, 2020)), o).anios is None
    assert normalizar(Seleccion(anios=(2000, 2030)), o).anios is None  # un rango que lo cubre
    assert normalizar(Seleccion(anios=None), o).anios is None


def test_p_002_35_un_rango_que_estrecha_el_de_la_matriz_queda_activo() -> None:
    """P-002-35 · FR-002-19: FX-08, estrechar cualquiera de los dos extremos activa el control."""
    r = _leer("002_anios.xlsx")
    o = opciones(r.esquema, r.corpus)

    assert normalizar(Seleccion(anios=(2012, 2020)), o) == Filtro(anios=(2012, 2020))
    assert normalizar(Seleccion(anios=(2010, 2019)), o) == Filtro(anios=(2010, 2019))
    assert normalizar(Seleccion(anios=(2015, 2015)), o) == Filtro(anios=(2015, 2015))
    # Un extremo fuera del rango de la matriz se recorta a los límites que ofrece el control.
    assert normalizar(Seleccion(anios=(1900, 2015)), o) == Filtro(anios=(2010, 2015))


def test_p_002_35_sin_anios_reconocidos_el_control_de_anio_no_se_activa() -> None:
    """P-002-35: si la matriz no ofrece años, no hay rango que estrechar."""
    r = _leer_matriz(MatrizSintetica.base_valida().quitar_filas())
    o = opciones(r.esquema, r.corpus)

    assert normalizar(Seleccion(anios=(2000, 2010)), o) == SIN_FILTRO


def test_p_002_35_activos_nombra_solo_los_controles_activos_en_su_orden() -> None:
    """P-002-35 · FR-002-13: `activos` da los nombres de los controles no `None`, en este orden."""
    assert activos(SIN_FILTRO) == ()
    assert activos(Filtro(anios=(2012, 2020))) == ("anios",)
    assert activos(Filtro(niveles=frozenset({IE}), tipos_fuente=frozenset({TERRITORIAL}))) == (
        "tipos_fuente",
        "niveles",
    )
    todos = Filtro(
        tipos_fuente=frozenset({TERRITORIAL}),
        metodologias=frozenset({MET_A}),
        niveles=frozenset({IE}),
        anios=(2015, 2020),
    )
    assert activos(todos) == ("tipos_fuente", "metodologias", "niveles", "anios")
    assert activos(Filtro(tipos_fuente=frozenset())) == ("tipos_fuente",)  # vacío = activo


def test_p_002_35_la_opcion_de_nivel_no_activa_si_la_entrada_sin_nivel_no_se_ofrece() -> None:
    """P-002-35 · FR-002-12: FX-02 no ofrece «Sin nivel»; marcar solo los tres niveles no activa
    el control (no hay nada que dejar fuera)."""
    r = _leer("002_niveles_celda.xlsx")
    o = opciones(r.esquema, r.corpus)

    assert normalizar(Seleccion(niveles=frozenset({IE, CASO, INFORME})), o) == SIN_FILTRO
    # Quitar uno sí lo activa, y «Sin nivel» marcado sin ofrecerse se descarta.
    assert normalizar(Seleccion(niveles=frozenset({IE, SIN_NIVEL})), o) == Filtro(
        niveles=frozenset({IE})
    )
