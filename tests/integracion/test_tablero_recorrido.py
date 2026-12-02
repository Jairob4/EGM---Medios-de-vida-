"""Plan 003, historia 5 (T-003-60): recorrer el mapa y el tablero con un solo estado de filtros.

P-003-60 a P-003-67 (US-003-5.1 a 5.5, US-002-4.6 y US-001-4.10 en el tablero, US-001-4.6,
FR-002-18, FR-002-19, FR-003-03, FR-003-13, FR-001-29, NFR-000-01, SC-000-01). Los
esperados están escritos a mano a partir de los docstrings de FX-003-06
(`003-territorial-uno-de-cuatro.xlsx`: 4 estudios del mapa, 1 de fuente Territorial) y de FX-A
(`instancia_ejemplo.xlsx`) en `tests/constructor.py`, y del spec 003 (historia 5). Para marcar un
control se usa la posición de la opción dentro de lo que ofrece el archivo
(`egm.filtros.opciones`): es un dato de preparación del formulario.

Contrato de la navegación (T-003-61): la cabecera corrida trae `<nav aria-label="Vistas">` con dos
enlaces, «Mapa» (`GET /vista/resultado`) y «Tablero» (`GET /tablero`), y marca la vista en curso con
`aria-current="page"`. Los destinos son rutas fijas, sin texto de la matriz.
"""

import hashlib
import re
from datetime import datetime
from typing import Any

from egm.filtros import opciones
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web

FX06 = "003-territorial-uno-de-cuatro.xlsx"
FXA = "instancia_ejemplo.xlsx"

RUTA_MAPA = "/vista/resultado"
RUTA_TABLERO = "/tablero"
ACTUALIZAR_MAPA = "/filtros/actualizar"
RESTABLECER_MAPA = "/filtros/restablecer"
ACTUALIZAR_TABLERO = "/tablero/filtros/actualizar"
RESTABLECER_TABLERO = "/tablero/filtros/restablecer"

BOTON = re.compile(
    r'<button type="button"[^>]*hx-get="(?P<destino>[^"]*)"[^>]*>'
    r'<span class="numero">(?P<numero>[^<]*)</span><span class="rotulo">(?P<rotulo>[^<]*)</span>'
)
NAVEGACION = re.compile(r'<nav aria-label="Vistas">(?P<cuerpo>.*?)</nav>', re.DOTALL)
ENLACE = re.compile(r'<a href="/" hx-get="(?P<destino>[^"]*)"[^>]*>(?P<rotulo>[^<]*)</a>')
CAJONERA = re.compile(r"<table\b[^>]*data-egm-cajonera.*?</table>", re.DOTALL)
CONTROLES_MARCADOS = re.compile(r'<input type="checkbox"[^>]*name="(?P<campo>[^"]+)"[^>]* checked')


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


def _cifras(html: str) -> dict[str, str]:
    return {m["rotulo"]: m["numero"] for m in BOTON.finditer(html)}


def _solo_territorial() -> dict[str, list[str]]:
    o = _opciones(FX06)
    marcadas = [str(k) for k, v in enumerate(o.tipos_fuente) if v == "Territorial"]
    assert marcadas
    return {
        "fuente": marcadas,
        "metodologia": [str(k) for k in range(len(o.metodologias))],
        "nivel": [str(k) for k in range(len(o.niveles))],
    }


def _solo_institucional() -> dict[str, list[str]]:
    o = _opciones(FX06)
    marcadas = [str(k) for k, v in enumerate(o.tipos_fuente) if v == "Institucional"]
    assert marcadas
    campos = _solo_territorial()
    campos["fuente"] = marcadas
    return campos


def _marcados(html: str) -> list[str]:
    """Los campos de los controles marcados, en el orden de la página."""
    return [m["campo"] for m in CONTROLES_MARCADOS.finditer(html)]


def _estado(html: str) -> tuple[str, list[str]]:
    """El resumen del filtro y los controles marcados: lo que ve la persona del estado aplicado."""
    texto = web.texto_visible(html)
    inicio = texto.index("Filtros y leyenda")
    return texto[inicio : texto.index(")", inicio) + 1], _marcados(html)


def _mapa(cliente: Any, ficha: str) -> str:
    respuesta = _get(cliente, ficha, RUTA_MAPA)
    assert respuesta.status_code == 200
    assert "Tablero de conclusiones" not in web.texto_visible(respuesta.text)
    return str(respuesta.text)


def _tablero(cliente: Any, ficha: str) -> str:
    respuesta = _get(cliente, ficha, RUTA_TABLERO)
    assert respuesta.status_code == 200
    assert "Tablero de conclusiones" in web.texto_visible(respuesta.text)
    return str(respuesta.text)


# --- P-003-60 · US-003-5.1 -----------------------------------------------------------------------


def test_p_003_60_el_filtro_aplicado_en_el_mapa_esta_activo_en_el_tablero() -> None:
    """P-003-60 · US-003-5.1: «Territorial» aplicado en el mapa se ve activo en el tablero."""
    cliente, ficha = _abrir(FX06)
    aplicado = _post(cliente, ficha, ACTUALIZAR_MAPA, _solo_territorial())
    assert "Filtros y leyenda (1 filtro activo)" in web.texto_visible(aplicado.text)

    html = _tablero(cliente, ficha)
    texto = web.texto_visible(html)
    assert "Filtros y leyenda (1 filtro activo)" in texto
    assert "Mostrando solo tipo de fuente «Territorial»" in texto
    assert _cifras(html)["estudios en el mapa"] == "1 de 4"
    # los controles del tablero muestran lo aplicado: una sola fuente marcada
    assert _marcados(html).count("fuente") == 1


def test_p_003_60_la_navegacion_lleva_del_mapa_al_tablero_con_rutas_fijas() -> None:
    """P-003-60 · FR-003-13: «Mapa | Tablero», con la vista actual marcada y sin texto de datos."""
    cliente, ficha = _abrir(FX06)
    html = _mapa(cliente, ficha)
    cuerpo = NAVEGACION.search(html)
    assert cuerpo is not None
    enlaces = [(m["rotulo"], m["destino"]) for m in ENLACE.finditer(cuerpo["cuerpo"])]
    assert enlaces == [("Mapa", RUTA_MAPA), ("Tablero", RUTA_TABLERO)]
    # solo el enlace de la vista en curso lleva aria-current
    assert cuerpo["cuerpo"].count('aria-current="page"') == 1
    assert re.search(r'aria-current="page"[^>]*>Mapa<', cuerpo["cuerpo"])


def test_p_003_60_en_el_tablero_la_vista_actual_marcada_es_el_tablero() -> None:
    """P-003-60 · FR-003-13: en el tablero la marca de «vista actual» pasa a «Tablero»."""
    cliente, ficha = _abrir(FX06)
    cuerpo = NAVEGACION.search(_tablero(cliente, ficha))
    assert cuerpo is not None
    assert cuerpo["cuerpo"].count('aria-current="page"') == 1
    assert re.search(r'aria-current="page"[^>]*>Tablero<', cuerpo["cuerpo"])


# --- P-003-61 · US-003-5.2 -----------------------------------------------------------------------


def test_p_003_61_el_filtro_aplicado_en_el_tablero_esta_activo_en_el_mapa() -> None:
    """P-003-61 · US-003-5.2: «Territorial» aplicado en el tablero se ve activo en el mapa."""
    cliente, ficha = _abrir(FX06)
    aplicado = _post(cliente, ficha, ACTUALIZAR_TABLERO, _solo_territorial())
    assert "Tablero de conclusiones" in web.texto_visible(aplicado.text)

    html = _mapa(cliente, ficha)
    texto = web.texto_visible(html)
    assert "Filtros y leyenda (1 filtro activo)" in texto
    assert "Mostrando solo tipo de fuente «Territorial»" in texto
    assert "1 de 4 estudios del mapa" in texto
    assert _marcados(html).count("fuente") == 1


# --- P-003-62 · US-003-5.3, FR-003-03 ------------------------------------------------------------


def test_p_003_62_el_tablero_contiene_cifras_cajonera_y_conclusiones() -> None:
    """P-003-62 · US-003-5.3: las seis cifras, la cajonera y las seis conclusiones, juntas."""
    cliente, ficha = _abrir(FXA)
    html = _tablero(cliente, ficha)
    assert list(_cifras(html).values()) == ["27", "7", "1", "6", "42", "6"]
    assert len(CAJONERA.findall(html)) == 1
    assert re.findall(r'<h3 id="(c\d)"', html) == [f"c{k}" for k in range(1, 7)]
    # el orden de la página: cifras, mapa y conclusiones (US-003-5.3)
    assert html.index('class="cifras-clave"') < html.index("data-egm-cajonera")
    assert html.index("data-egm-cajonera") < html.index('id="c1"')


def test_p_003_62_la_cajonera_del_tablero_es_la_del_mapa() -> None:
    """P-003-62 · FR-003-03: la cajonera del tablero es igual a la del mapa."""
    cliente, ficha = _abrir(FXA)
    del_mapa = CAJONERA.findall(_mapa(cliente, ficha))
    del_tablero = CAJONERA.findall(_tablero(cliente, ficha))
    assert len(del_mapa) == 1
    assert del_tablero == del_mapa


def test_p_003_62_la_cajonera_del_tablero_sigue_al_filtro() -> None:
    """P-003-62 · FR-003-13: con el filtro aplicado, la cajonera del tablero es la filtrada."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, ACTUALIZAR_TABLERO, _solo_territorial())
    assert CAJONERA.findall(_tablero(cliente, ficha)) == CAJONERA.findall(_mapa(cliente, ficha))


# --- P-003-63 · US-003-5.4 -----------------------------------------------------------------------


def test_p_003_63_una_seleccion_sin_aplicar_no_cambia_ni_el_mapa_ni_el_tablero() -> None:
    """P-003-63 · US-003-5.4: lo último aplicado es «Territorial»; pasar de vista no lo cambia."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, ACTUALIZAR_MAPA, _solo_territorial())
    antes = _estado(_mapa(cliente, ficha))
    # la persona cambia la selección («Institucional») pero no pulsa «Actualizar vista»:
    # el servidor no recibe nada. Pasa al tablero y vuelve al mapa.
    del_tablero = _tablero(cliente, ficha)
    assert _estado(del_tablero) == antes
    assert _cifras(del_tablero)["estudios en el mapa"] == "1 de 4"
    assert _estado(_mapa(cliente, ficha)) == antes


def test_p_003_63_solo_lo_aplicado_cambia_el_estado_de_las_dos_vistas() -> None:
    """P-003-63 · US-003-5.4: al aplicar otra selección, las dos vistas pasan juntas a ella."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, ACTUALIZAR_MAPA, _solo_territorial())
    _post(cliente, ficha, ACTUALIZAR_TABLERO, _solo_institucional())
    del_mapa = _estado(_mapa(cliente, ficha))
    del_tablero = _estado(_tablero(cliente, ficha))
    assert del_mapa == del_tablero
    assert "Mostrando solo tipo de fuente «Institucional»" in web.texto_visible(
        _mapa(cliente, ficha)
    )


# --- P-003-64 · US-003-5.5, FR-002-19 ------------------------------------------------------------


def test_p_003_64_actualizar_desde_el_tablero_deja_mapa_y_tablero_iguales() -> None:
    """P-003-64 · US-003-5.5: «Actualizar vista» del tablero: mismo resumen y mismos controles."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, ACTUALIZAR_TABLERO, _solo_territorial())
    assert _estado(_mapa(cliente, ficha)) == _estado(_tablero(cliente, ficha))


def test_p_003_64_restablecer_desde_el_tablero_deja_mapa_y_tablero_iguales() -> None:
    """P-003-64 · US-003-5.5: «Restablecer» del tablero: ninguno de los dos queda con filtro."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, ACTUALIZAR_MAPA, _solo_territorial())
    _post(cliente, ficha, RESTABLECER_TABLERO, {})
    del_mapa = _estado(_mapa(cliente, ficha))
    assert del_mapa == _estado(_tablero(cliente, ficha))
    assert del_mapa[0] == "Filtros y leyenda (ningún filtro activo)"


# --- P-003-65 · US-002-4.6 (tablero), FR-002-18, FR-002-19 ---------------------------------------


def test_p_003_65_restablecer_desde_el_tablero_devuelve_de_inmediato_el_tablero_sin_filtrar() -> (
    None
):
    """P-003-65 · FR-002-18: el «Restablecer» del tablero responde con 4 estudios y sin «n de N»."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, ACTUALIZAR_TABLERO, _solo_territorial())
    respuesta = _post(cliente, ficha, RESTABLECER_TABLERO, {})  # sin «Actualizar vista» después
    assert respuesta.status_code == 200
    texto = web.texto_visible(respuesta.text)
    assert "Tablero de conclusiones" in texto
    assert "Ningún filtro activo" in texto
    assert _cifras(respuesta.text)["estudios en el mapa"] == "4"
    assert " de " not in " ".join(
        n for r, n in _cifras(respuesta.text).items() if r in {"documentos", "estudios en el mapa"}
    )
    # ningún control queda marcado salvo los que ofrece el archivo sin filtrar, y el mapa es igual
    assert _estado(_mapa(cliente, ficha)) == _estado(respuesta.text)
    assert "Filtros y leyenda (ningún filtro activo)" in web.texto_visible(_mapa(cliente, ficha))


# --- P-003-66 · US-001-4.10 (tablero), FR-001-29 -------------------------------------------------


def test_p_003_66_una_carga_nueva_deja_el_tablero_nuevo_sin_filtros() -> None:
    """P-003-66 · FR-001-29: tras cargar FX-A con un filtro aplicado, el tablero va sin filtros."""
    cliente, ficha = _abrir(FX06)
    _post(cliente, ficha, ACTUALIZAR_TABLERO, _solo_territorial())
    assert _cifras(_tablero(cliente, ficha))["estudios en el mapa"] == "1 de 4"

    carga = web.cargar(cliente, web.fixture(FXA), FXA, ficha)
    assert carga.status_code == 200
    nueva = web.ficha_de(carga) or ficha

    html = _tablero(cliente, nueva)
    texto = web.texto_visible(html)
    assert "Ningún filtro activo" in texto
    assert list(_cifras(html).values()) == ["27", "7", "1", "6", "42", "6"]
    assert not any(" de " in n for r, n in _cifras(html).items() if "celda" not in r)
    assert "1 filtro activo" not in texto
    mapa = web.texto_visible(_mapa(cliente, nueva))
    assert "Ningún filtro activo" in mapa


# --- P-003-67 · US-001-4.6, NFR-000-01, SC-000-01 ------------------------------------------------


def _huella(nombre: str) -> str:
    ruta = web.raiz_del_repositorio() / "data" / "fixtures" / nombre
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def test_p_003_67_todas_las_vistas_dejan_intacto_el_archivo() -> None:
    """P-003-67 · SC-000-01: tras pedir mapa, cajón, ficha, descargas, tablero y listas."""
    antes = _huella(FXA)
    cliente, ficha = _abrir(FXA)
    rutas = [
        RUTA_MAPA,
        "/cajon/0/0",
        "/estudio/0",
        "/definicion/columna/0",
        "/exportar/mapa.svg",
        "/exportar/conteos.xlsx",
        RUTA_TABLERO,
        *(f"/lista/cifra/{k}" for k in range(6)),
        *(f"/lista/conclusion/{k}" for k in range(6)),
    ]
    codigos = {ruta: _get(cliente, ficha, ruta).status_code for ruta in rutas}
    assert codigos[RUTA_MAPA] == 200
    assert codigos[RUTA_TABLERO] == 200
    assert codigos["/exportar/mapa.svg"] == 200
    assert codigos["/exportar/conteos.xlsx"] == 200
    for ruta in (*(f"/lista/cifra/{k}" for k in range(6)), "/definicion/columna/0"):
        assert codigos[ruta] == 200
    # también con filtros enviados desde las dos vistas
    _post(cliente, ficha, ACTUALIZAR_MAPA, {})
    _post(cliente, ficha, ACTUALIZAR_TABLERO, {})
    _post(cliente, ficha, RESTABLECER_TABLERO, {})
    assert _huella(FXA) == antes
