"""Plan 002, Fase 7, historia 5 (T-002-38): las descargas en el navegador.

Prueba P-002-57 (US-002-5.1, FR-002-16, NC-INT-4): «Descargar el mapa como imagen (PNG)» produce un
PNG dibujado en el navegador desde el SVG que entrega M20, con la única petición de obtener ese SVG
y sin otra petición de datos. Con la marca `navegador`; corre aparte de las demás (plan 001, R-8),
con el navegador de Playwright que fijó T-002-04.

Lo que suponen de la plantilla (contrato de M18 con M19, `app/plantillas/_descargas.html`): tres
botones (`button`) con los nombres de `flujos.md` F-002-5; cada uno con `data-egm-descargar`
(`png`, `svg` o `xlsx`), `data-egm-ruta` (la ruta que pide) y `data-egm-nombre` (el nombre del
archivo que se descarga). El PNG se dibuja a doble tamaño que el SVG (el contrato de M19).

Esperados escritos a mano a partir de `flujos.md` (F-002-5) y de FX-02 (`tests/constructor.py`).
"""

import struct
import urllib.request
import zlib
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from xml.etree import ElementTree

import pytest
from playwright.sync_api import Page, Route, expect

from tests.ayudas_web import MIME_XLSX, Reloj, crear_app, fixture, servidor_real

pytestmark = pytest.mark.navegador

ETIQUETA_ARCHIVO = "Archivo de la matriz"
FX02 = "002_niveles_celda.xlsx"
BOTON_PNG = "Descargar el mapa como imagen (PNG)"
BOTON_SVG = "Descargar el mapa como imagen vectorial (SVG)"
BOTON_XLSX = "Descargar los conteos (Excel)"
RUTA_SVG = "/exportar/mapa.svg"
RUTA_XLSX = "/exportar/conteos.xlsx"
FIRMA_PNG = b"\x89PNG\r\n\x1a\n"
ESCALA = 2
TEXTO_DE_FALLO = "No se pudo preparar la descarga. Pulse de nuevo el botón para intentarlo."
SVG_SIN_TAMANO = '<svg xmlns="http://www.w3.org/2000/svg"><rect x="0" y="0"/></svg>'


@dataclass
class Pestana:
    pagina: Page
    url: str
    peticiones: list[tuple[str, str]] = field(default_factory=list)

    def de_datos(self) -> list[tuple[str, str]]:
        """Las peticiones que piden o envían datos, sin los latidos de la sesión (NFR-000-17)."""
        return [(m, r) for m, r in self.peticiones if r != "/sesion/latido"]

    def ficha(self) -> str:
        return str(self.pagina.evaluate("window.sessionStorage.getItem('egm-sesion')"))


@pytest.fixture
def abrir_pestana(browser: Any) -> Iterator[Callable[[], Pestana]]:
    """Un servidor Uvicorn real y una pestaña con el mapa de FX-02 cargado y visible."""
    app = crear_app(reloj=Reloj(datetime(2026, 11, 25, 9, 30)))
    with servidor_real(app) as url:
        contexto = browser.new_context(
            viewport={"width": 1280, "height": 900},
            color_scheme="light",
            locale="es-CO",
            accept_downloads=True,
        )

        def abrir() -> Pestana:
            pagina = contexto.new_page()
            pestana = Pestana(pagina, url)
            pagina.on(
                "request",
                lambda p: pestana.peticiones.append((p.method, p.url.removeprefix(url))),
            )
            pagina.goto(url)
            expect(
                pagina.get_by_role("heading", name="Cargue la matriz bibliográfica")
            ).to_be_visible()
            pagina.get_by_label(ETIQUETA_ARCHIVO).set_input_files(
                files=[{"name": FX02, "mimeType": MIME_XLSX, "buffer": fixture(FX02)}]
            )
            pagina.get_by_role("button", name="Cargar la matriz").click()
            expect(pagina.get_by_role("grid")).to_be_visible()
            return pestana

        yield abrir
        contexto.close()


def _propiedades_del_png(contenido: bytes) -> tuple[int, int, bytes]:
    """Ancho, alto y los bytes de los píxeles ya descomprimidos de un PNG (sin filtros ni firma)."""
    assert contenido.startswith(FIRMA_PNG)
    posicion = len(FIRMA_PNG)
    ancho = alto = 0
    datos = b""
    while posicion < len(contenido):
        (largo,) = struct.unpack(">I", contenido[posicion : posicion + 4])
        tipo = contenido[posicion + 4 : posicion + 8]
        cuerpo = contenido[posicion + 8 : posicion + 8 + largo]
        if tipo == b"IHDR":
            ancho, alto = struct.unpack(">II", cuerpo[:8])
        elif tipo == b"IDAT":
            datos += cuerpo
        posicion += 12 + largo
    return ancho, alto, zlib.decompress(datos)


def _pedir_el_svg(pestana: Pestana) -> bytes:
    """El mismo SVG, pedido aparte con la ficha de la pestaña (no pasa por el navegador)."""
    peticion = urllib.request.Request(  # noqa: S310 - solo 127.0.0.1
        pestana.url + RUTA_SVG, headers={"X-EGM-Sesion": pestana.ficha()}
    )
    with urllib.request.urlopen(peticion) as respuesta:  # noqa: S310
        return bytes(respuesta.read())


def test_p_002_57_el_png_se_dibuja_desde_el_svg_con_una_sola_peticion(
    abrir_pestana: Callable[[], Pestana],
) -> None:
    """P-002-57 · US-002-5.1, FR-002-16, NC-INT-4: el PNG sale del SVG de M20, con la única
    petición de obtener ese SVG y sin otra petición de datos; mide el doble del SVG y no es un
    lienzo en blanco."""
    pestana = abrir_pestana()
    pagina = pestana.pagina
    boton = pagina.get_by_role("button", name=BOTON_PNG, exact=True)
    expect(boton).to_be_visible()
    antes = len(pestana.de_datos())

    with pagina.expect_download() as descarga:
        boton.click()

    archivo = descarga.value
    assert archivo.suggested_filename == "mapa-de-evidencias.png"
    peticiones = pestana.de_datos()[antes:]
    assert peticiones == [("GET", RUTA_SVG)]
    ruta = archivo.path()
    assert ruta is not None
    ancho, alto, pixeles = _propiedades_del_png(open(ruta, "rb").read())  # noqa: SIM115
    svg = ElementTree.fromstring(_pedir_el_svg(pestana))
    assert (ancho, alto) == (int(svg.attrib["width"]) * ESCALA, int(svg.attrib["height"]) * ESCALA)
    assert len(set(pixeles)) > 3  # hay fondo, tinta y burbujas: no es un lienzo en blanco


def test_p_002_57_el_svg_y_el_excel_se_descargan_con_una_sola_peticion_cada_uno(
    abrir_pestana: Callable[[], Pestana],
) -> None:
    """P-002-57 · US-002-5.1, US-002-5.2, FR-002-16: «SVG» y «Excel» piden su archivo al servidor,
    sin otra petición de datos, y el navegador los baja con el nombre acordado."""
    pestana = abrir_pestana()
    pagina = pestana.pagina
    for nombre, ruta, archivo in (
        (BOTON_SVG, RUTA_SVG, "mapa-de-evidencias.svg"),
        (BOTON_XLSX, RUTA_XLSX, "conteos-del-mapa.xlsx"),
    ):
        antes = len(pestana.de_datos())

        with pagina.expect_download() as descarga:
            pagina.get_by_role("button", name=nombre, exact=True).click()

        assert descarga.value.suggested_filename == archivo
        assert pestana.de_datos()[antes:] == [("GET", ruta)]
        ruta_local = descarga.value.path()
        assert ruta_local is not None
        contenido = open(ruta_local, "rb").read()  # noqa: SIM115
        if archivo.endswith(".svg"):
            assert contenido == _pedir_el_svg(pestana)
        else:
            assert contenido.startswith(b"PK")  # un libro .xlsx es un contenedor .zip


def test_p_002_57_el_boton_de_descarga_no_deja_nada_visible_de_la_matriz_sin_sesion(
    abrir_pestana: Callable[[], Pestana],
) -> None:
    """P-002-57 · NFR-000-17: tras descartar el archivo, la sección «Descargar» ya no está."""
    pestana = abrir_pestana()
    pagina = pestana.pagina
    expect(pagina.get_by_role("heading", name="Descargar")).to_be_visible()

    pagina.get_by_role("button", name="Descartar el archivo").click()

    expect(pagina.get_by_role("button", name=BOTON_PNG, exact=True)).to_have_count(0)
    expect(pagina.get_by_role("heading", name="Descargar")).to_have_count(0)


def _abortar(ruta: Route) -> None:
    ruta.abort()


def _responder_500(ruta: Route) -> None:
    ruta.fulfill(status=500, content_type="text/plain", body="error")


def _entregar_svg_sin_tamano(ruta: Route) -> None:
    ruta.fulfill(status=200, content_type="image/svg+xml", body=SVG_SIN_TAMANO)


@pytest.mark.parametrize(
    ("boton", "ruta", "falla", "archivo"),
    [
        (BOTON_XLSX, "**/exportar/conteos.xlsx", _abortar, "conteos-del-mapa.xlsx"),
        (BOTON_XLSX, "**/exportar/conteos.xlsx", _responder_500, "conteos-del-mapa.xlsx"),
        (BOTON_PNG, "**/exportar/mapa.svg", _entregar_svg_sin_tamano, "mapa-de-evidencias.png"),
    ],
    ids=["sin respuesta", "respuesta 500", "imagen que no se puede dibujar"],
)
def test_p_002_74_si_no_se_puede_preparar_la_descarga_lo_dice_y_se_puede_reintentar(
    abrir_pestana: Callable[[], Pestana],
    boton: str,
    ruta: str,
    falla: Callable[[Route], None],
    archivo: str,
) -> None:
    """P-002-74 · US-002-5.1, FR-002-16, NFR-000-04, F-002-5: sin respuesta, con una respuesta de
    error o con una imagen que no se puede dibujar, la región de estado dice el texto de fallo, no
    se descarga nada y los botones siguen activos; al pulsar de nuevo el texto se borra."""
    pestana = abrir_pestana()
    pagina = pestana.pagina
    descargas: list[object] = []
    pagina.on("download", lambda d: descargas.append(d))
    estado = pagina.locator("[data-egm-descarga-estado]")
    botones = pagina.locator("[data-egm-descargar]")
    pagina.route(ruta, falla)

    pagina.get_by_role("button", name=boton, exact=True).click()

    expect(estado).to_have_text(TEXTO_DE_FALLO)
    expect(estado).to_have_attribute("role", "status")
    pagina.wait_for_timeout(300)  # el `finally` del guion ya corrió: el texto sigue
    expect(estado).to_have_text(TEXTO_DE_FALLO)
    assert descargas == []
    assert botones.count() == 3
    for k in range(3):
        expect(botones.nth(k)).to_be_enabled()

    pagina.unroute(ruta)
    with pagina.expect_download() as descarga:
        pagina.get_by_role("button", name=boton, exact=True).click()

    assert descarga.value.suggested_filename == archivo
    expect(estado).to_have_text("")
