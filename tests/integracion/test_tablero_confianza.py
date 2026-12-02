"""Plan 003, historia 4 (T-003-31): confiar en lo que se lee, con las plantillas reales.

P-003-30, P-003-33, P-003-34 y P-003-36 (US-003-4.1, 4.2, 4.3, 4.4, 4.5; FR-003-17 a FR-003-20;
SC-000-07). Los esperados están escritos a mano a partir del spec 003 y de `flujos.md` F-001-3;
FX-A no trae valores guardados en la hoja EGM; FX-003-05 (`esc_3_2_difiere_g_igual_h.xlsx`)
difiere en la tabla 1 por el N.º 6 (principal igual a secundaria).
"""

import dataclasses
import re
from typing import Any

from app.configuracion import cargar_configuracion
from egm.porcentajes import PoliticaPorcentajes
from tests import ayudas_web as web

FXA = "instancia_ejemplo.xlsx"
FX_TERRITORIAL = "003-territorial-uno-de-cuatro.xlsx"
FX_DIFIERE = "esc_3_2_difiere_g_igual_h.xlsx"


def _abrir(nombre: str, config: Any | None = None) -> tuple[Any, str]:
    cliente = web.cliente_de(web.crear_app(config))
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(nombre), nombre))
    assert ficha
    return cliente, ficha


def _tablero(nombre: str, config: Any | None = None) -> str:
    cliente, ficha = _abrir(nombre, config)
    respuesta = cliente.get("/tablero", headers={web.CAB_SESION: ficha})
    assert respuesta.status_code == 200
    return str(respuesta.text)


def _sin_porcentajes(html: str) -> None:
    assert "%" not in html
    assert "por ciento" not in web.texto_visible(html).lower()


def test_p_003_30_el_tablero_por_defecto_no_tiene_porcentajes() -> None:
    """P-003-30 · US-003-4.1, FR-003-17: todas las cifras son conteos, con FX-A y FX-003-06."""
    for nombre in (FXA, FX_TERRITORIAL):
        cliente, ficha = _abrir(nombre)
        _sin_porcentajes(cliente.get("/tablero", headers={web.CAB_SESION: ficha}).text)
        for k in range(6):
            _sin_porcentajes(cliente.get(f"/lista/cifra/{k}", headers={web.CAB_SESION: ficha}).text)


def test_p_003_36_con_el_interruptor_encendido_el_tablero_sigue_sin_porcentajes() -> None:
    """P-003-36 · SC-000-07: interruptor encendido y $n_{min} = 1$."""
    config = dataclasses.replace(
        cargar_configuracion(None), porcentajes=PoliticaPorcentajes(activo=True, n_min=1)
    )
    cliente, ficha = _abrir(FXA, config)
    _sin_porcentajes(cliente.get("/tablero", headers={web.CAB_SESION: ficha}).text)
    for k in range(6):
        _sin_porcentajes(cliente.get(f"/lista/cifra/{k}", headers={web.CAB_SESION: ficha}).text)


def test_p_003_33_el_tablero_dice_que_no_se_pudo_contrastar_con_la_hoja_egm() -> None:
    """P-003-33 · US-003-4.4, FR-003-20: lenguaje llano y bajo «Antes de leer los resultados»."""
    html = _tablero(FXA)
    texto = web.texto_visible(html)
    assert "Antes de leer los resultados" in texto
    assert (
        "No se pudieron contrastar los conteos con la hoja EGM del archivo, porque el archivo "
        "no trae guardados los resultados de esa hoja."
    ) in texto
    assert 'data-resultado="no verificable"' in html
    assert texto.index("Antes de leer los resultados") < texto.index("Cifras clave")


def test_p_003_34_el_tablero_nombra_solo_la_tabla_que_difiere_con_su_explicacion() -> None:
    """P-003-34 · US-003-4.5, FR-003-20: tabla 1 con su causa; ninguna tabla no comparable."""
    texto = web.texto_visible(_tablero(FX_DIFIERE))
    assert "Los conteos difieren de la hoja EGM en la tabla 1" in texto
    assert "el N.º 6 tiene la misma intervención como principal y como secundaria" in texto
    assert {int(n) for n in re.findall(r"\btabla\s+(\d+)", texto.lower())} == {1}
    assert "tabla 3" not in texto.lower()


def test_p_003_31_el_tablero_aclara_estudios_distintos_y_lo_que_el_mapa_no_dice() -> None:
    """P-003-31, P-003-32 · US-003-4.2, 4.3: las dos aclaraciones, en ese orden, bajo las cifras."""
    texto = web.texto_visible(_tablero(FXA))
    primera = (
        "Las 6 celdas con estudios provienen de 1 estudio (N.º 7). "
        "Un mismo estudio puede ocupar varias celdas."
    )
    segunda = "El mapa indica dónde hay evidencia y dónde falta; no indica qué ayuda funciona."
    assert primera in texto
    assert segunda in texto
    assert texto.index(primera) < texto.index(segunda)
    assert texto.index("estudios empíricos que aún no entran al mapa") < texto.index(primera)
