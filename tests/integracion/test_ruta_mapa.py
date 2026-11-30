"""Plan 002, Fase 3, historia 1 (T-002-16): `GET /vista/resultado` es la ruta del mapa.

Pruebas del contrato de la RUTA (M14), con una plantilla `mapa.html` de prueba que se antepone a la
real (`ChoiceLoader`): así no dependen de la plantilla de `disenador-front` (T-002-14) y comprueban
solo lo que la ruta entrega (`vista` con el filtro de la sesión, `cabecera` y `colofon`), a dónde
llevan la carga aceptada, la recarga (E9) y «Volver al mapa», y que no queda otra ruta ni otra vista
de resultado. Las pruebas de la PÁGINA real están en `test_mapa.py`.

Cubre P-002-04, P-002-09 a P-002-11, P-002-18 (la ruta que las alimenta), FR-002-01, FR-002-15,
NFR-000-16; y no cambia P-001-72, P-001-87 ni P-001-90 (rutas y cabeceras del plan 001). Los
esperados están escritos a mano a partir del docstring de FX-06 (`002_fuentes.xlsx`: 3 estudios,
N.º 1 académico y N.º 2 y 3 territoriales) y de `flujos.md`.
"""

from typing import Any

from jinja2 import ChoiceLoader, DictLoader

from app import presentacion
from app.configuracion import cargar_configuracion
from egm.filtros import Filtro
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web

FX = "002_fuentes.xlsx"
RUTA_DEL_MAPA = "/vista/resultado"

# La plantilla de prueba solo vuelca lo que la ruta le entrega.
PLANTILLA_DE_PRUEBA = (
    "MAPA|{{ vista.titulo }}|{{ vista.estudios.valor }}/{{ vista.total.valor }}|"
    "{{ vista.con_filtros }}|{{ cabecera.corte }}|{{ colofon.bloques | length }}|"
    "{{ vista.cabecera.corte }}"
)


def _app_con_plantilla_de_prueba() -> Any:
    app = web.crear_app()
    entorno = app.state.servicios.plantillas
    entorno.loader = ChoiceLoader([DictLoader({"mapa.html": PLANTILLA_DE_PRUEBA}), entorno.loader])
    return app


def _cargar(cliente: Any) -> tuple[Any, str]:
    respuesta = web.cargar(cliente, web.fixture(FX), FX)
    return respuesta, web.ficha_de(respuesta)


# ---- La ruta entrega el mapa de la sesión ---------------------------------------------------


def test_la_ruta_resultado_dibuja_el_mapa_con_vista_cabecera_y_colofon() -> None:
    """P-002-18, FR-002-01, NFR-000-16 · FX-06: `vista`, `cabecera` y `colofon` de la sesión."""
    cliente = web.cliente_de(_app_con_plantilla_de_prueba())
    _, ficha = _cargar(cliente)

    respuesta = web.resultado(cliente, ficha)

    assert respuesta.status_code == 200
    corte = web.cabecera_esperada(FX, 3)
    assert respuesta.text == f"MAPA|Mapa de evidencias|3/3|False|{corte}|2|{corte}"
    assert respuesta.headers["Cache-Control"] == "no-store"


def test_la_ruta_toma_de_la_sesion_el_filtro_aplicado() -> None:
    """FR-002-15 · FX-06: con «Territorial» aplicado en la sesión, n = 2 de N = 3 (N.º 2 y 3)."""
    app = _app_con_plantilla_de_prueba()
    cliente = web.cliente_de(app)
    _, ficha = _cargar(cliente)
    territorial = Filtro(tipos_fuente=frozenset({"Territorial"}))
    app.state.servicios.almacen.aplicar_filtro(ficha, territorial)

    respuesta = web.resultado(cliente, ficha)

    assert respuesta.status_code == 200
    assert respuesta.text.startswith("MAPA|Mapa de evidencias|2/3|True|")


def test_la_carga_aceptada_lleva_al_mapa_y_entrega_la_ficha_nueva() -> None:
    """FR-002-01, FR-001-20 · FX-06: la respuesta de `POST /carga` es el mapa, para `#contenido`."""
    cliente = web.cliente_de(_app_con_plantilla_de_prueba())

    respuesta, ficha = _cargar(cliente)

    assert respuesta.status_code == 200
    assert respuesta.headers["X-EGM-Destino"] == "contenido"
    assert len(ficha) >= 32
    assert respuesta.text.startswith("MAPA|Mapa de evidencias|3/3|False|")


def test_la_carga_con_sesion_abierta_reemplaza_la_matriz_y_vuelve_al_mapa_sin_filtro() -> None:
    """FR-002-15, FR-001-20 · FX-06: otra carga acepta la matriz nueva y el filtro vuelve a cero."""
    app = _app_con_plantilla_de_prueba()
    cliente = web.cliente_de(app)
    _, ficha = _cargar(cliente)
    territorial = Filtro(tipos_fuente=frozenset({"Territorial"}))
    app.state.servicios.almacen.aplicar_filtro(ficha, territorial)

    respuesta = web.cargar(cliente, web.fixture(FX), FX, ficha)

    assert respuesta.status_code == 200
    assert web.ficha_de(respuesta) == ""  # la sesión sigue: no hay ficha nueva
    assert respuesta.text.startswith("MAPA|Mapa de evidencias|3/3|False|")


def test_la_recuperacion_de_la_sesion_al_recargar_lleva_al_mapa_y_sin_ficha_a_la_carga() -> None:
    """FR-002-01 · E9: con la ficha, `GET /vista/resultado` da el mapa; sin ella, la carga."""
    cliente = web.cliente_de(_app_con_plantilla_de_prueba())
    _, ficha = _cargar(cliente)

    con_ficha = web.resultado(cliente, ficha)
    sin_ficha = web.resultado(cliente, None)
    base = cliente.get("/")

    assert con_ficha.text.startswith("MAPA|")
    assert "MAPA|" not in sin_ficha.text
    assert "Cargue la matriz bibliográfica" in web.texto_visible(sin_ficha.text)
    assert not web.hay_resultados(web.texto_visible(sin_ficha.text))
    assert "MAPA|" not in base.text  # `GET /` es la página base: la recuperación la pide el guion


# ---- «Volver al mapa» -----------------------------------------------------------------------


def test_volver_al_mapa_apunta_a_la_ruta_del_mapa_sin_texto_de_la_matriz() -> None:
    """FR-002-01, NFR-000-12 · E2, E3, E10 con matriz previa: «Volver al mapa» y su ruta."""
    cliente = web.cliente_de(_app_con_plantilla_de_prueba())
    _, ficha = _cargar(cliente)

    rechazo = web.cargar(cliente, b"no es un libro de Excel", "cb16_otro_tipo.txt", ficha)
    inicio = cliente.get("/vista/inicio", headers={web.CAB_SESION: ficha})

    for respuesta in (rechazo, inicio):
        assert f'hx-get="{RUTA_DEL_MAPA}"' in respuesta.text
        assert "Volver al mapa" in web.texto_visible(respuesta.text)
    assert rechazo.status_code == 422


def test_el_enlace_de_volver_del_modelo_de_vista_es_la_ruta_del_mapa() -> None:
    """FR-002-01 · flujos.md E2, E3, E10: `VistaEnlace` «Volver al mapa» hacia la ruta del mapa."""
    resultado = procesar(web.fixture(FX), FX, web.FECHA_LECTURA)
    assert isinstance(resultado, ResultadoLectura)

    vista = presentacion.vista_inicio(cargar_configuracion(None).colofon, None, resultado)

    assert vista.volver == presentacion.VistaEnlace("Volver al mapa", RUTA_DEL_MAPA)
    assert presentacion.DESTINO_RESULTADO == RUTA_DEL_MAPA


# ---- No queda otra ruta ni otra vista de resultado ------------------------------------------


def test_no_hay_otra_ruta_de_resultado_ni_vista_provisional() -> None:
    """FR-002-01 (T-002-16, NC-P001-1): una sola ruta del mapa y sin el modelo provisional."""
    rutas = {getattr(ruta, "path", "") for ruta in web.crear_app().routes}

    assert RUTA_DEL_MAPA in rutas
    assert [r for r in rutas if "resultado" in r] == [RUTA_DEL_MAPA]
    assert not hasattr(presentacion, "vista_resultado")
    assert not hasattr(presentacion, "VistaResultado")
    assert "vista_resultado" not in presentacion.__all__
    assert "VistaResultado" not in presentacion.__all__
