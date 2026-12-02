"""Plan 003, historia 3 (T-003-52): filtrar el tablero de punta a punta, con las plantillas reales.

P-003-56 (US-003-3.4), P-003-57 (US-003-3.1, FR-003-13) y P-003-58 (US-002-4.14 en el tablero,
FR-002-12, FR-003-14). Los esperados están escritos a mano a partir de los docstrings de FX-003-06
y FX-12 (`002_no_empiricos.xlsx`) en `tests/constructor.py` y del spec 003. Para marcar un control
se usa la posición de la opción dentro de lo que ofrece el archivo (`egm.filtros.opciones`): es un
dato de preparación del formulario, no un esperado.

Contrato de las rutas del tablero (T-003-56): «Actualizar vista» y «Restablecer» enviados desde el
tablero van a `POST /tablero/filtros/actualizar` y `POST /tablero/filtros/restablecer`, con el mismo
formulario del mapa, y devuelven el tablero. El estado aplicado es uno solo por sesión.
"""

import re
from datetime import datetime
from typing import Any

from egm.filtros import opciones
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web

RUTA_ACTUALIZAR = "/tablero/filtros/actualizar"
RUTA_RESTABLECER = "/tablero/filtros/restablecer"
RUTA_ACTUALIZAR_DEL_MAPA = "/filtros/actualizar"

FX06 = "003-territorial-uno-de-cuatro.xlsx"
FX12 = "002_no_empiricos.xlsx"
SIN_NIVEL = "Sin nivel"

BOTON = re.compile(
    r'<button type="button"[^>]*hx-get="(?P<destino>[^"]*)"[^>]*>'
    r'<span class="numero">(?P<numero>[^<]*)</span><span class="rotulo">(?P<rotulo>[^<]*)</span>'
)


def _abrir(nombre: str) -> tuple[Any, str]:
    cliente = web.cliente_de(web.crear_app())
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(nombre), nombre))
    assert ficha
    return cliente, ficha


def _opciones(nombre: str) -> Any:
    r = procesar(web.fixture(nombre), nombre, datetime(2026, 11, 30, 9, 0))
    assert isinstance(r, ResultadoLectura)
    return opciones(r.esquema, r.corpus)


def _get(cliente: Any, ficha: str, ruta: str) -> Any:
    return cliente.get(ruta, headers={web.CAB_SESION: ficha})


def _post(cliente: Any, ficha: str, ruta: str, campos: dict[str, list[str]]) -> Any:
    return cliente.post(ruta, data=campos, headers={web.CAB_SESION: ficha})


def _cifras(html: str) -> list[tuple[str, str]]:
    return [(m["numero"], m["rotulo"]) for m in BOTON.finditer(html)]


def _solo_territorial(nombre: str) -> dict[str, list[str]]:
    o = _opciones(nombre)
    marcadas = [str(k) for k, v in enumerate(o.tipos_fuente) if v == "Territorial"]
    assert marcadas
    campos: dict[str, list[str]] = {"fuente": marcadas}
    campos["metodologia"] = [str(k) for k in range(len(o.metodologias))]
    campos["nivel"] = [str(k) for k in range(len(o.niveles))]
    return campos


# --- P-003-57 · US-003-3.1, FR-003-13 -----------------------------------------------------------


def test_p_003_57_actualizar_vista_desde_el_tablero_devuelve_el_tablero_con_1_de_4() -> None:
    """P-003-57 · US-003-3.1: el resumen queda visible y las cifras muestran «1 de 4»."""
    cliente, ficha = _abrir(FX06)
    respuesta = _post(cliente, ficha, RUTA_ACTUALIZAR, _solo_territorial(FX06))
    assert respuesta.status_code == 200
    texto = web.texto_visible(respuesta.text)
    assert "Tablero de conclusiones" in texto
    assert "Mostrando solo tipo de fuente «Territorial»" in texto
    assert "1 de 4 estudios del mapa" in texto
    assert "Filtros y leyenda (1 filtro activo)" in texto
    cifras = {r: n for n, r in _cifras(respuesta.text)}
    assert cifras["estudios en el mapa"] == "1 de 4"
    assert cifras["documentos"] == "1 de 4"


def test_p_003_57_las_conclusiones_del_tablero_se_recalculan() -> None:
    """P-003-57 · US-003-3.1: con el filtro, la conclusión 1 rotula con los filtros activos."""
    cliente, ficha = _abrir(FX06)
    respuesta = _post(cliente, ficha, RUTA_ACTUALIZAR, _solo_territorial(FX06))
    texto = web.texto_visible(respuesta.text)
    assert "47 de 48 cruces no tienen ningún estudio registrado con los filtros activos" in texto
    assert "brecha" not in texto.lower()
    assert "celdas sin ningún estudio registrado con los filtros activos, de 48" in texto


def test_p_003_57_restablecer_desde_el_tablero_devuelve_el_tablero_sin_filtros() -> None:
    """P-003-57 · FR-002-18: «Restablecer» desde el tablero quita todo y devuelve el tablero."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, RUTA_ACTUALIZAR, _solo_territorial(FX06))
    respuesta = _post(cliente, ficha, RUTA_RESTABLECER, {})
    assert respuesta.status_code == 200
    texto = web.texto_visible(respuesta.text)
    assert "Tablero de conclusiones" in texto
    assert "Ningún filtro activo" in texto
    assert "de 4" not in " ".join(numero for numero, _ in _cifras(respuesta.text))


def test_p_003_57_sin_sesion_las_rutas_del_tablero_devuelven_la_vista_de_carga() -> None:
    """P-003-57 · NFR-000-17: sin ficha vigente no hay tablero que filtrar."""
    cliente = web.cliente_de(web.crear_app())
    respuesta = cliente.post(RUTA_ACTUALIZAR, data={})
    assert respuesta.status_code == 200
    assert "Tablero de conclusiones" not in web.texto_visible(respuesta.text)


# --- P-003-56 · US-003-3.4 ----------------------------------------------------------------------


def test_p_003_56_el_filtro_sigue_activo_al_abrir_una_lista_y_volver() -> None:
    """P-003-56 · US-003-3.4: abrir la lista de la conclusión 1 y volver conserva el filtro."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, RUTA_ACTUALIZAR, _solo_territorial(FX06))

    lista = _get(cliente, ficha, "/lista/conclusion/0")
    assert lista.status_code == 200
    assert re.findall(r"<li>N\.º (\d+)\.", lista.text) == ["4"]  # el revisado con el filtro

    vuelta = _get(cliente, ficha, "/tablero")
    texto = web.texto_visible(vuelta.text)
    assert "Filtros y leyenda (1 filtro activo)" in texto
    cifras = {r: n for n, r in _cifras(vuelta.text)}
    assert cifras["estudios en el mapa"] == "1 de 4"


def test_p_003_56_el_estado_aplicado_es_uno_solo_para_el_mapa_y_el_tablero() -> None:
    """P-003-56 · FR-002-15: lo aplicado en el tablero lo ve el mapa."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, RUTA_ACTUALIZAR, _solo_territorial(FX06))
    mapa = _get(cliente, ficha, "/vista/resultado")
    assert "Filtros y leyenda (1 filtro activo)" in web.texto_visible(mapa.text)


def test_p_003_56_las_rutas_del_mapa_siguen_devolviendo_el_mapa() -> None:
    """P-003-56 · FR-002-18: el «Actualizar vista» del mapa no cambia de vista."""
    cliente, ficha = _abrir(FX06)
    respuesta = _post(cliente, ficha, RUTA_ACTUALIZAR_DEL_MAPA, _solo_territorial(FX06))
    assert "Tablero de conclusiones" not in web.texto_visible(respuesta.text)


def test_p_003_56_el_bloque_de_filtros_del_tablero_envia_a_las_rutas_del_tablero() -> None:
    """P-003-56 · FR-003-13: el formulario del tablero apunta a las rutas del tablero."""
    cliente, ficha = _abrir(FX06)
    html = _get(cliente, ficha, "/tablero").text
    assert f'hx-post="{RUTA_ACTUALIZAR}"' in html
    assert f'hx-post="{RUTA_RESTABLECER}"' in html


# --- P-003-58 · US-002-4.14 (parte del tablero), FR-002-12, FR-003-14 ---------------------------


def test_p_003_58_sin_nivel_se_oculta_desde_el_tablero_y_los_documentos_son_2_de_3() -> None:
    """P-003-58 · FR-002-12: la leyenda muestra «Sin nivel» con 0; ocultarla da «2 de 3»."""
    cliente, ficha = _abrir(FX12)
    antes = _get(cliente, ficha, "/tablero")
    texto_antes = web.texto_visible(antes.text)
    assert SIN_NIVEL in texto_antes
    assert "0 estudios en el mapa" in texto_antes
    assert {r: n for n, r in _cifras(antes.text)}["documentos"] == "3"

    o = _opciones(FX12)
    assert o.niveles[-1] == SIN_NIVEL
    campos = {
        "fuente": [str(k) for k in range(len(o.tipos_fuente))],
        "metodologia": [str(k) for k in range(len(o.metodologias))],
        "nivel": [str(k) for k in range(len(o.niveles) - 1)],
    }
    despues = _post(cliente, ficha, RUTA_ACTUALIZAR, campos)
    assert despues.status_code == 200
    texto = web.texto_visible(despues.text)
    assert "Tablero de conclusiones" in texto
    assert "2 estudios en el mapa" in texto  # la leyenda sigue contando los 2 estudios
    cifras = {r: n for n, r in _cifras(despues.text)}
    assert cifras["documentos"] == "2 de 3"
    assert cifras["estudios en el mapa"] == "2 de 2"
