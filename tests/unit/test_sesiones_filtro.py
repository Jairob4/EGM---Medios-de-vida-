"""Plan 002, Fase 2 (T-002-05, T-002-08): el filtro aplicado en la sesión (M15).

P-002-03 (FR-002-15, FR-002-19): una sesión nueva tiene el filtro aplicado `SIN_FILTRO`;
`aplicar_filtro` lo guarda y otra sesión no lo ve. También `reemplazar` (FR-001-29): una carga
nueva válida deja la sesión sin filtros (la prueba de punta a punta, con el mapa, es P-002-36,
historia 4).

Esperados escritos a mano a partir de la arquitectura §6.2, M15 («Ninguna sesión ve otra»; por
sesión, el `ResultadoLectura`, el `Filtro` aplicado y la hora de la última actividad) y del contrato
§5. El reloj es el inyectable de `tests.ayudas_web`.
"""

import functools
from datetime import datetime, timedelta

from app.sesiones import INACTIVIDAD, AlmacenSesiones
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests.ayudas_web import Reloj, fixture

TERRITORIAL = Filtro(tipos_fuente=frozenset({"Territorial"}))
ANIOS = Filtro(anios=(2012, 2020), metodologias=frozenset({"Metodología A"}))


@functools.cache
def _resultado(nombre: str = "002_fuentes.xlsx") -> ResultadoLectura:
    resultado = procesar(fixture(nombre), nombre, datetime(2026, 11, 25, 9, 30))
    assert isinstance(resultado, ResultadoLectura)
    return resultado


def _almacen() -> tuple[AlmacenSesiones, Reloj]:
    reloj = Reloj()
    return AlmacenSesiones(reloj), reloj


def _filtro_de(almacen: AlmacenSesiones, ficha: str) -> Filtro:
    sesion = almacen.obtener(ficha)
    assert sesion is not None
    return sesion.filtro


def test_p_002_03_una_sesion_nueva_tiene_el_filtro_aplicado_sin_filtro() -> None:
    """P-002-03 · FR-002-19: al crear la sesión no hay ningún filtro activo."""
    almacen, _ = _almacen()
    ficha = almacen.crear(_resultado())
    assert _filtro_de(almacen, ficha) == SIN_FILTRO


def test_p_002_03_aplicar_filtro_lo_guarda_y_otra_sesion_no_lo_ve() -> None:
    """P-002-03 · FR-002-15: el filtro es de su sesión; ninguna sesión ve otra."""
    almacen, _ = _almacen()
    primera = almacen.crear(_resultado())
    segunda = almacen.crear(_resultado("002_fuentes_metodologias.xlsx"))
    almacen.aplicar_filtro(primera, TERRITORIAL)
    assert _filtro_de(almacen, primera) == TERRITORIAL
    assert _filtro_de(almacen, segunda) == SIN_FILTRO
    almacen.aplicar_filtro(segunda, ANIOS)
    assert _filtro_de(almacen, primera) == TERRITORIAL
    assert _filtro_de(almacen, segunda) == ANIOS


def test_p_002_03_aplicar_otro_filtro_reemplaza_al_anterior_y_sin_filtro_lo_quita() -> None:
    """P-002-03 · FR-002-18, FR-002-19: «Restablecer» guarda `SIN_FILTRO` de inmediato."""
    almacen, _ = _almacen()
    ficha = almacen.crear(_resultado())
    almacen.aplicar_filtro(ficha, TERRITORIAL)
    almacen.aplicar_filtro(ficha, ANIOS)
    assert _filtro_de(almacen, ficha) == ANIOS
    almacen.aplicar_filtro(ficha, SIN_FILTRO)
    assert _filtro_de(almacen, ficha) == SIN_FILTRO


def test_aplicar_filtro_no_cambia_el_resultado_ni_cuenta_como_actividad() -> None:
    """FR-002-15 · M15: solo guarda el filtro; el resultado y la hora de actividad no cambian."""
    almacen, reloj = _almacen()
    resultado = _resultado()
    ficha = almacen.crear(resultado)
    reloj.avanzar(minutes=10)
    antes = almacen.obtener(ficha)
    assert antes is not None
    almacen.aplicar_filtro(ficha, TERRITORIAL)
    despues = almacen.obtener(ficha)
    assert despues is not None
    assert despues.resultado is resultado
    assert despues.ultima_actividad == antes.ultima_actividad


def test_aplicar_filtro_a_una_ficha_que_no_abre_nada_no_hace_nada() -> None:
    """FR-002-15 · M15: una ficha desconocida no crea una sesión ni falla."""
    almacen, _ = _almacen()
    almacen.aplicar_filtro("ficha-que-no-existe", TERRITORIAL)
    assert almacen.cantidad() == 0
    assert almacen.obtener("ficha-que-no-existe") is None


def test_aplicar_filtro_a_una_sesion_vencida_no_la_revive() -> None:
    """NFR-000-17 · M15: con 45 minutos sin actividad la sesión ya terminó; no se guarda nada."""
    almacen, reloj = _almacen()
    ficha = almacen.crear(_resultado())
    reloj.avanzar(seconds=INACTIVIDAD / timedelta(seconds=1))
    almacen.aplicar_filtro(ficha, TERRITORIAL)
    assert almacen.obtener(ficha) is None
    assert almacen.cantidad() == 0


def test_reemplazar_el_resultado_deja_la_sesion_sin_filtro() -> None:
    """FR-001-29 (US-001-4.10, NC-P002-1): una carga nueva válida borra el filtro aplicado."""
    almacen, _ = _almacen()
    ficha = almacen.crear(_resultado())
    almacen.aplicar_filtro(ficha, TERRITORIAL)
    nuevo = _resultado("002_fuentes_metodologias.xlsx")
    almacen.reemplazar(ficha, nuevo)
    sesion = almacen.obtener(ficha)
    assert sesion is not None
    assert sesion.resultado is nuevo
    assert sesion.filtro == SIN_FILTRO


def test_el_filtro_aplicado_es_el_mismo_objeto_inmutable_que_se_guardo() -> None:
    """FR-002-15 · M15: el filtro es un valor inmutable; leerlo no deja alterarlo."""
    almacen, _ = _almacen()
    ficha = almacen.crear(_resultado())
    almacen.aplicar_filtro(ficha, TERRITORIAL)
    leido = _filtro_de(almacen, ficha)
    assert leido == TERRITORIAL
    assert isinstance(leido.tipos_fuente, frozenset)
