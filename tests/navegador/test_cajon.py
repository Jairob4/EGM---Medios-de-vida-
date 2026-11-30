"""Plan 002, Fase 5, historia 2 (T-002-28): el cajón y la ficha en el navegador.

Pruebas P-002-46 (SC-002-02: de la celda a la referencia en dos acciones como máximo) y P-002-48
(US-001-5.6, NC-P002-1, NFR-000-17: abrir el detalle de un estudio cuenta como actividad), con la
marca `navegador`.

ESTADO: se escribieron antes que la plantilla del margen con las fichas y la de la ficha completa
(T-002-31) y el paso del foco al título del margen (T-002-32), del `disenador-front`, y SON ROJAS
hasta que lleguen: la página del mapa de hoy no coloca nada en el margen. Las rutas y el modelo de
vista que alimentan esas plantillas (T-002-29 y T-002-30) sí están hechos y se prueban en
`tests/integracion/test_cajon.py`. Corren aparte de las demás (plan 001, R-8), con el navegador de
Playwright que fijó T-002-04.

Lo que estas pruebas suponen de la plantilla (es el contrato que M17 entrega en `VistaCajon` y
`VistaEstudio`, ver `app/presentacion.py`); si la plantilla lo cumple, no hace falta tocarlas:

- elegir un cajón (clic o Intro) dispara el evento `egm:cajon` del guion de la cajonera, y el margen
  pide `GET /cajon/<fila>/<columna>` con htmx y coloca el fragmento en el margen;
- el margen muestra el título del cajón, el resumen («3 estudios: N.º 1, 2 y 3.») y, por cada
  estudio, su referencia tal cual, un enlace «Abrir la fuente» (con `href` y `target="_blank"`) si
  la referencia tiene DOI o URL, y el enlace «Abrir la ficha completa del N.º …»;
- la ficha completa es una página (o la vista que reemplaza a `#contenido`) con el título «N.º …» y
  «Volver al mapa: <fila> por <columna>».

Esperados escritos a mano a partir de `flujos.md` (F-002-2) y del docstring de FX-14
(`tests/constructor.py`).
"""

import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import pytest
from playwright.sync_api import Locator, Page, expect

from tests.ayudas_web import MIME_XLSX, Reloj, crear_app, fixture, servidor_real

pytestmark = pytest.mark.navegador

ETIQUETA_ARCHIVO = "Archivo de la matriz"
INICIO_SIMULADO = datetime(2026, 11, 25, 9, 30)
FX14 = "002_referencias.xlsx"

REF_1 = (
    "Autor Uno (2018). Título sintético uno. Revista Ficticia, 3(2), 10-20. "
    "DOI: 10.9999/ficticio.001"
)
REF_2 = (
    "Autor Dos (2020). Título sintético dos. Disponible en https://ejemplo.invalid/documento/dos"
)


@dataclass
class Servidor:
    url: str
    reloj: Reloj
    almacen: Any

    def purgar(self) -> int:
        return int(self.almacen.purgar_vencidas(self.reloj()))


@pytest.fixture
def servidor() -> Iterator[Servidor]:
    """Un servidor Uvicorn real en `127.0.0.1`, en un puerto libre, con el reloj inyectado."""
    reloj = Reloj()
    app = crear_app(reloj=reloj)
    with servidor_real(app) as url:
        yield Servidor(url, reloj, app.state.servicios.almacen)


@dataclass
class Pestana:
    pagina: Page
    url: str
    peticiones: list[tuple[str, str]] = field(default_factory=list)

    def de(self, prefijo: str) -> list[str]:
        """Las rutas pedidas que empiezan por `prefijo` (con su método)."""
        return [f"{m} {r}" for m, r in self.peticiones if r.startswith(prefijo)]


@pytest.fixture
def abrir_pestana(browser: Any, servidor: Servidor) -> Iterator[Callable[..., Pestana]]:
    contextos: list[Any] = []

    def abrir(simulado: bool = False, ancho: int = 1280) -> Pestana:
        contexto = browser.new_context(
            viewport={"width": ancho, "height": 900}, color_scheme="light", locale="es-CO"
        )
        contextos.append(contexto)
        pagina = contexto.new_page()
        if simulado:
            pagina.clock.install(time=INICIO_SIMULADO)
        pestana = Pestana(pagina, servidor.url)
        pagina.on(
            "request",
            lambda p: pestana.peticiones.append((p.method, p.url.removeprefix(servidor.url))),
        )
        return pestana

    yield abrir
    for contexto in contextos:
        contexto.close()


def _cargar_y_ver_el_mapa(pestana: Pestana, nombre: str) -> None:
    pagina = pestana.pagina
    pagina.goto(pestana.url)
    expect(pagina.get_by_role("heading", name="Cargue la matriz bibliográfica")).to_be_visible()
    pagina.get_by_label(ETIQUETA_ARCHIVO).set_input_files(
        files=[{"name": nombre, "mimeType": MIME_XLSX, "buffer": fixture(nombre)}]
    )
    pagina.get_by_role("button", name="Cargar la matriz").click()
    expect(pagina.get_by_role("grid")).to_be_visible()


def _cajon(pagina: Page, fila: int, columna: int) -> Locator:
    return pagina.locator(f'[data-egm-cajon][data-egm-fila="{fila}"][data-egm-columna="{columna}"]')


def _esperar(condicion: Callable[[], bool], segundos: float = 5.0) -> bool:
    plazo = time.monotonic() + segundos
    while time.monotonic() < plazo:
        if condicion():
            return True
        time.sleep(0.02)
    return condicion()


def _ficha_de_sesion(pagina: Page) -> str:
    return str(pagina.evaluate("window.sessionStorage.getItem('egm-sesion')") or "")


# ---- P-002-46: de la celda a la referencia en dos acciones (FX-14) ------------------------------


def test_p_002_46_seleccionar_un_cajon_muestra_la_referencia_y_abrir_la_fuente_es_la_segunda_accion(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-46 · SC-002-02, US-002-2.1 y 2.2: FX-14, un solo clic en (A, Dimensión 1) deja a la
    vista las tres referencias; la segunda acción sería abrir la fuente (enlace con el destino de
    NC-P002-4 y nueva pestaña)."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX14)
    pagina = pestana.pagina

    _cajon(pagina, 0, 0).click()  # primera acción

    expect(pagina.get_by_text(REF_1)).to_be_visible()
    expect(pagina.get_by_text(REF_2)).to_be_visible()
    expect(pagina.get_by_text("3 estudios: N.º 1, 2 y 3.")).to_be_visible()
    assert pestana.de("/cajon/") == ["GET /cajon/0/0"]
    fuentes = pagina.get_by_role("link", name="Abrir la fuente")
    expect(fuentes).to_have_count(2)  # la tercera referencia no tiene DOI ni URL
    expect(fuentes.nth(0)).to_have_attribute("href", "https://doi.org/10.9999/ficticio.001")
    expect(fuentes.nth(1)).to_have_attribute("href", "https://ejemplo.invalid/documento/dos")
    expect(fuentes.nth(0)).to_have_attribute("target", "_blank")


def test_p_002_46_el_cajon_se_abre_tambien_con_el_teclado(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-46 · SC-002-04: Intro sobre el cajón con foco abre el mismo margen."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX14)
    pagina = pestana.pagina

    _cajon(pagina, 0, 0).focus()
    pagina.keyboard.press("Enter")

    expect(pagina.get_by_text("3 estudios: N.º 1, 2 y 3.")).to_be_visible()


def test_p_002_46_un_cajon_vacio_dice_ningun_estudio_registrado_en_el_margen(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-46 · US-002-2.3, FR-002-04: (B, Dimensión 2) de FX-14 está en 0."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX14)
    pagina = pestana.pagina

    _cajon(pagina, 1, 1).click()

    expect(
        pagina.get_by_text(
            "Ningún estudio registrado. Nadie ha estudiado ese cruce o no se ha encontrado. "
            "Es una brecha provisional."
        )
    ).to_be_visible()


def test_p_002_46_abrir_la_ficha_completa_y_volver_al_mapa_conserva_el_cajon(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-46 · F-002-2 pasos 4 y 5, US-002-4.7: de la ficha se vuelve al mapa con el cajón
    seleccionado."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX14)
    pagina = pestana.pagina
    _cajon(pagina, 0, 0).click()

    pagina.get_by_role("link", name="Abrir la ficha completa del N.º 2").click()

    expect(pagina.get_by_role("heading", name="N.º 2")).to_be_visible()
    pagina.get_by_role("link", name="Volver al mapa: Intervención A por Dimensión 1").click()
    expect(pagina.get_by_role("grid")).to_be_visible()
    expect(_cajon(pagina, 0, 0).locator("xpath=..")).to_have_attribute("aria-selected", "true")


# ---- P-002-48: abrir el detalle de un estudio cuenta como actividad (FX-14) ---------------------


def test_p_002_48_abrir_el_detalle_de_un_estudio_reinicia_la_cuenta_de_los_45_minutos(
    abrir_pestana: Callable[..., Pestana], servidor: Servidor
) -> None:
    """P-002-48 · US-001-5.6 (NC-P002-1), NFR-000-17: FX-14. A 44 minutos sin interacción, abrir el
    cajón reinicia la cuenta; otros 44 después, abrir la ficha de un estudio la reinicia otra vez, y
    la sesión no termina a los 45."""
    pestana = abrir_pestana(simulado=True)
    _cargar_y_ver_el_mapa(pestana, FX14)
    pagina = pestana.pagina
    ficha = _ficha_de_sesion(pagina)
    assert ficha

    servidor.reloj.avanzar(minutes=44)
    _cajon(pagina, 0, 0).click()
    assert _esperar(lambda: bool(pestana.de("/cajon/")))
    assert _esperar(
        lambda: (
            (sesion := servidor.almacen.obtener(ficha)) is not None
            and sesion.ultima_actividad == servidor.reloj()
        )
    )

    servidor.reloj.avanzar(minutes=44)  # 88 desde la carga, 44 desde el cajón
    pagina.get_by_role("link", name="Abrir la ficha completa del N.º 2").click()
    assert _esperar(lambda: bool(pestana.de("/estudio/")))
    assert _esperar(
        lambda: (
            (sesion := servidor.almacen.obtener(ficha)) is not None
            and sesion.ultima_actividad == servidor.reloj()
        )
    )

    servidor.reloj.avanzar(minutes=44)  # 132 desde la carga, 44 desde la ficha
    assert servidor.purgar() == 0
    assert servidor.almacen.obtener(ficha) is not None
