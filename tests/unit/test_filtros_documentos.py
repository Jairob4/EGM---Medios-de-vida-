"""Plan 003, historia 3 (T-003-50): el filtro sobre los documentos de las cifras (M06, M07, M09).

P-003-50 (US-003-3.5, FR-003-14) y P-003-51 (FR-003-14, NC-INT-2). Los esperados están escritos a
mano a partir de los docstrings de FX-003-07 y FX-003-08 en `tests/constructor.py` y del spec 003;
ninguno sale de ejecutar el código bajo prueba.
"""

import dataclasses
import functools
from datetime import datetime

from egm.conclusiones import cifras_clave
from egm.conteo import conjuntos
from egm.filtros import SIN_FILTRO, Filtro, cumple_documento
from egm.modelo import SIN_NIVEL, Conteo, Documento, EstadoDocumento, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 30, 9, 0)
FX07 = "003-sin-nivel-no-empiricos.xlsx"
FX08 = "003-pendiente-sin-nivel.xlsx"
IMPACTO = c.VALOR_IMPACTO
CASO = "Estudio de caso"
INFORME = "Informe de proyecto"


@functools.cache
def _leer(nombre: str) -> ResultadoLectura:
    contenido = (c.carpeta_de_fixtures() / nombre).read_bytes()
    resultado = procesar(contenido, nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


def _numeros(conteo: Conteo) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]


def _documento(r: ResultadoLectura, numero: int) -> Documento:
    return next(d for d in r.corpus.documentos if d.ref.numero == str(numero))


# --- P-003-50 · US-003-3.5, FR-003-14 -----------------------------------------------------------


def test_p_003_50_con_estudio_de_caso_oculto_los_documentos_son_3_de_4() -> None:
    """P-003-50 · US-003-3.5: ocultar «Estudio de caso» deja los N.º 2, 3 y 4: «3 de 4»."""
    r = _leer(FX07)
    filtro = Filtro(niveles=frozenset({IMPACTO, INFORME, SIN_NIVEL}))
    cifras = cifras_clave(r.esquema, r.corpus, filtro)
    assert _numeros(cifras.documentos.n) == [2, 3, 4]
    assert _numeros(cifras.documentos.total) == [1, 2, 3, 4]


def test_p_003_50_con_sin_nivel_oculto_los_documentos_son_1_de_4() -> None:
    """P-003-50 · US-003-3.5: «Estudio de caso» visible y «Sin nivel» oculto: solo el N.º 1."""
    r = _leer(FX07)
    filtro = Filtro(niveles=frozenset({IMPACTO, CASO, INFORME}))
    cifras = cifras_clave(r.esquema, r.corpus, filtro)
    assert _numeros(cifras.documentos.n) == [1]
    assert _numeros(cifras.documentos.total) == [1, 2, 3, 4]


def test_p_003_50_cumple_documento_trata_al_no_empirico_como_sin_nivel() -> None:
    """P-003-50 · FR-003-14: un no empírico cumple el filtro de nivel solo si «Sin nivel» está."""
    r = _leer(FX07)
    teorico = _documento(r, 3)
    con_sin_nivel = Filtro(niveles=frozenset({SIN_NIVEL}))
    sin_sin_nivel = Filtro(niveles=frozenset({CASO}))
    assert cumple_documento(teorico, con_sin_nivel)
    assert not cumple_documento(teorico, sin_sin_nivel)
    assert cumple_documento(teorico, SIN_FILTRO)


def test_p_003_50_los_otros_controles_se_aplican_como_a_un_estudio() -> None:
    """P-003-50 · FR-003-14: año y tipo de fuente se miran como en un estudio."""
    r = _leer(FX07)
    estudio = _documento(r, 1)
    assert estudio.anio is not None
    assert cumple_documento(estudio, Filtro(anios=(0, 9999)))
    assert not cumple_documento(estudio, Filtro(tipos_fuente=frozenset({"Fuente que no existe"})))


def test_p_003_50_conjuntos_filtra_tambien_r() -> None:
    """P-003-50 · COR-021: `conjuntos(corpus, filtro).r` son los documentos que cumplen."""
    r = _leer(FX07)
    filtro = Filtro(niveles=frozenset({IMPACTO, CASO, INFORME}))
    assert _numeros(conjuntos(r.corpus, filtro).r) == [1]
    assert _numeros(conjuntos(r.corpus).r) == [1, 2, 3, 4]
    assert conjuntos(r.corpus, SIN_FILTRO) == conjuntos(r.corpus)


# --- P-003-51 · FR-003-14 (NC-INT-2) ------------------------------------------------------------


def test_p_003_51_sin_filtro_el_pendiente_sin_nivel_cuenta_en_los_documentos() -> None:
    """P-003-51 · NC-INT-2: sin filtro, los cinco documentos cuentan: «5 de 5»."""
    r = _leer(FX08)
    cifras = cifras_clave(r.esquema, r.corpus)
    assert _numeros(cifras.documentos.n) == [1, 2, 3, 4, 5]
    assert _numeros(cifras.documentos.total) == [1, 2, 3, 4, 5]


def test_p_003_51_con_filtro_de_nivel_el_pendiente_queda_fuera_aunque_sin_nivel_este_visible() -> (
    None
):
    """P-003-51 · NC-INT-2: ocultando solo el impacto, el N.º 5 (pendiente sin nivel) sale."""
    r = _leer(FX08)
    filtro = Filtro(niveles=frozenset({CASO, INFORME, SIN_NIVEL}))
    cifras = cifras_clave(r.esquema, r.corpus, filtro)
    assert _numeros(cifras.documentos.n) == [1, 2, 3, 4]
    assert _numeros(cifras.documentos.total) == [1, 2, 3, 4, 5]
    assert not cumple_documento(_documento(r, 5), filtro)


# --- P-003-51 · COR-033, contrato §5: documento «Sin tipo de documento válido» -----------------


def _sin_tipo_valido(nivel: str) -> Documento:
    """Un documento de FX-003-07 (N.º 1) con estado «sin tipo válido» y el nivel dado."""
    base = _documento(_leer(FX07), 1)
    return dataclasses.replace(base, estado=EstadoDocumento.SIN_TIPO_VALIDO, nivel=nivel)


def test_p_003_51_sin_tipo_valido_y_sin_nivel_no_cumple_filtro_de_nivel_activo() -> None:
    """P-003-51 · COR-033: nivel vacío o «No aplica…» (SIN_NIVEL) no cumple, ni con «Sin nivel»."""
    doc = _sin_tipo_valido(SIN_NIVEL)
    assert not cumple_documento(doc, Filtro(niveles=frozenset({IMPACTO, CASO, SIN_NIVEL})))
    assert not cumple_documento(doc, Filtro(niveles=frozenset({SIN_NIVEL})))
    assert cumple_documento(doc, SIN_FILTRO)


def test_p_003_51_sin_tipo_valido_con_nivel_de_la_lista_cumple_solo_si_esta_elegido() -> None:
    """P-003-51 · COR-033: con nivel de la lista, cumple si ese nivel está entre los elegidos."""
    doc = _sin_tipo_valido(IMPACTO)
    assert cumple_documento(doc, Filtro(niveles=frozenset({IMPACTO})))
    assert not cumple_documento(doc, Filtro(niveles=frozenset({CASO, SIN_NIVEL})))
