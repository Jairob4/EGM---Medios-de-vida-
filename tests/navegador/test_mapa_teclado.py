"""Plan 002, Fase 3, historia 1 (T-002-11): el teclado de la cajonera y la actividad sobre el mapa.

Pruebas P-002-17 (SC-002-04, NFR-000-04: patrón `grid` de WAI-ARIA) y P-002-19 (US-001-5.4,
NC-P002-1,
NFR-000-17: pasar el cursor sobre una burbuja cuenta como actividad), con la marca `navegador`.

ESTADO: se escribieron antes que la plantilla del mapa (T-002-14), el teclado (T-002-15, del
`disenador-front`) y la ruta del mapa (T-002-16, tramo 2 del `implementador`), y SON ROJAS hasta que
esas piezas lleguen: no hay página del mapa que recorrer. Corren aparte de las demás (plan 001,
R-8),
con el navegador de Playwright que fijó T-002-04.

Esperados escritos a mano a partir de `docs/interfaz/flujos.md` F-002-1 («Teclado») y del patrón
`grid`: un solo Tab entra a la cajonera (foco itinerante); las flechas mueven el foco de cajón en
cajón; Inicio y Fin van al primero y al último de la fila; Ctrl+Inicio y Ctrl+Fin, al primero y al
último de la tabla; Intro o Espacio abren el cajón (`aria-selected="true"` en su celda).

`[NEEDS CLARIFICATION: flujos.md no dice si Ctrl+Inicio y Ctrl+Fin llegan al primer y último CAJÓN o
a los encabezados de la tabla. Estas pruebas suponen el primer y el último cajón (fila 1, columna 1
y
última fila, última columna). El foco inicial al entrar con Tab tampoco está fijado: se acepta
cualquier cajón o encabezado dentro de la cajonera.]`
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
MINUTO_MS = 60_000
INICIO_SIMULADO = datetime(2026, 11, 25, 9, 30)
FX03 = "002_7x9.xlsx"
FX06 = "002_fuentes.xlsx"
ORDINALES = ("uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve")
# Los nombres de FX-03 (docstring de `_fx03` en tests/constructor.py), escritos a mano.
FILAS = [
    f"Programa sintético de acompañamiento integral a hogares rurales del territorio {o}"
    for o in ORDINALES[:7]
]
COLUMNAS = [
    f"Capital sintético {o} de los medios de vida del hogar y de la comunidad" for o in ORDINALES
]


# ---- Servidor y páginas ------------------------------------------------------------------------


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

    def latidos(self) -> int:
        return sum(1 for m, r in self.peticiones if m == "POST" and r == "/sesion/latido")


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
    """Carga un fixture desde la página de inicio y espera la cajonera del mapa."""
    pagina = pestana.pagina
    pagina.goto(pestana.url)
    expect(pagina.get_by_role("heading", name="Cargue la matriz bibliográfica")).to_be_visible()
    pagina.get_by_label(ETIQUETA_ARCHIVO).set_input_files(
        files=[{"name": nombre, "mimeType": MIME_XLSX, "buffer": fixture(nombre)}]
    )
    pagina.get_by_role("button", name="Cargar la matriz").click()
    expect(pagina.get_by_role("grid")).to_be_visible()


def _esperar(condicion: Callable[[], bool], segundos: float = 5.0) -> bool:
    plazo = time.monotonic() + segundos
    while time.monotonic() < plazo:
        if condicion():
            return True
        time.sleep(0.02)
    return condicion()


# ---- P-002-17: el teclado de la cajonera ---------------------------------------------------------


def _enfocado(pagina: Page) -> Locator:
    return pagina.locator(":focus")


def _etiqueta_enfocada(pagina: Page) -> str:
    """El nombre accesible del elemento con foco («<fila> por <columna>: …» en un cajón)."""
    return str(pagina.evaluate("document.activeElement.getAttribute('aria-label') || ''"))


def _esta_en_la_cajonera(pagina: Page) -> bool:
    return bool(pagina.evaluate("!!document.activeElement.closest('[role=grid]')"))


def _cajon(fila: int, columna: int) -> str:
    """El comienzo de la etiqueta accesible del cajón (fila, columna), de 0 a 6 y de 0 a 8."""
    return f"{FILAS[fila]} por {COLUMNAS[columna]}:"


def _en_el_cajon(pagina: Page, fila: int, columna: int) -> bool:
    return _etiqueta_enfocada(pagina).startswith(_cajon(fila, columna))


def _entrar_a_la_cajonera_y_ir_al_primer_cajon(pagina: Page) -> None:
    pagina.keyboard.press("Tab")
    for _ in range(80):  # hasta llegar a la cajonera: el foco itinerante la deja en un solo Tab
        if _esta_en_la_cajonera(pagina):
            break
        pagina.keyboard.press("Tab")
    assert _esta_en_la_cajonera(pagina)
    pagina.keyboard.press("Control+Home")


def test_p_002_17_un_solo_tab_entra_a_la_cajonera(abrir_pestana: Callable[..., Pestana]) -> None:
    """P-002-17 · SC-002-04, NFR-000-04: foco itinerante, un solo elemento de la cajonera con
    Tab."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX03)
    pagina = pestana.pagina
    cajonera = pagina.get_by_role("grid")

    en_tab = pagina.evaluate(
        """() => [...document.querySelector('[role=grid]').querySelectorAll(
            'button, a[href], input, select, textarea, [tabindex]'
        )].filter(e => e.tabIndex >= 0).length"""
    )
    assert en_tab == 1, "la cajonera debe tener un solo punto de entrada con Tab"

    pagina.keyboard.press("Tab")
    entradas = 0
    for _ in range(80):
        if _esta_en_la_cajonera(pagina):
            entradas += 1
            pagina.keyboard.press("Tab")  # el siguiente Tab sale de la cajonera
            break
        pagina.keyboard.press("Tab")
    assert entradas == 1
    assert not _esta_en_la_cajonera(pagina)
    expect(cajonera).to_be_visible()


def test_p_002_17_las_flechas_mueven_el_foco_de_cajon_en_cajon(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-17 · SC-002-04: derecha, izquierda, abajo y arriba entre los cajones."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX03)
    pagina = pestana.pagina
    _entrar_a_la_cajonera_y_ir_al_primer_cajon(pagina)
    assert _en_el_cajon(pagina, 0, 0)

    pagina.keyboard.press("ArrowRight")
    assert _en_el_cajon(pagina, 0, 1)
    pagina.keyboard.press("ArrowDown")
    assert _en_el_cajon(pagina, 1, 1)
    pagina.keyboard.press("ArrowLeft")
    assert _en_el_cajon(pagina, 1, 0)
    pagina.keyboard.press("ArrowUp")
    assert _en_el_cajon(pagina, 0, 0)
    # En el borde de la tabla el foco no se sale.
    pagina.keyboard.press("ArrowLeft")
    assert _en_el_cajon(pagina, 0, 0)
    pagina.keyboard.press("ArrowUp")
    assert _en_el_cajon(pagina, 0, 0)
    # Con las flechas, el cajón que tiene el foco es el único con Tab (foco itinerante).
    assert (
        pagina.evaluate(
            "[...document.querySelectorAll('[role=grid] button')]"
            ".filter(e => e.tabIndex >= 0).length"
        )
        == 1
    )


def test_p_002_17_inicio_y_fin_van_al_extremo_de_la_fila(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-17 · SC-002-04: Inicio y Fin, en la fila del foco."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX03)
    pagina = pestana.pagina
    _entrar_a_la_cajonera_y_ir_al_primer_cajon(pagina)
    pagina.keyboard.press("ArrowDown")
    pagina.keyboard.press("ArrowDown")
    pagina.keyboard.press("ArrowRight")
    pagina.keyboard.press("ArrowRight")
    assert _en_el_cajon(pagina, 2, 2)

    pagina.keyboard.press("End")
    assert _en_el_cajon(pagina, 2, 8)
    pagina.keyboard.press("Home")
    assert _en_el_cajon(pagina, 2, 0)


def test_p_002_17_ctrl_inicio_y_ctrl_fin_van_al_extremo_de_la_tabla(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-17 · SC-002-04: Ctrl+Inicio al primer cajón y Ctrl+Fin al último (7 × 9)."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX03)
    pagina = pestana.pagina
    _entrar_a_la_cajonera_y_ir_al_primer_cajon(pagina)

    pagina.keyboard.press("Control+End")
    assert _en_el_cajon(pagina, 6, 8)
    pagina.keyboard.press("Control+Home")
    assert _en_el_cajon(pagina, 0, 0)


@pytest.mark.parametrize("tecla", ["Enter", "Space"])
def test_p_002_17_intro_y_espacio_abren_el_cajon(
    abrir_pestana: Callable[..., Pestana], tecla: str
) -> None:
    """P-002-17 · SC-002-04: Intro o Espacio seleccionan el cajón con estudios (FX-03: fila 1,
    col. 1)."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX03)
    pagina = pestana.pagina
    _entrar_a_la_cajonera_y_ir_al_primer_cajon(pagina)  # (fila 1, columna 1) tiene el N.º 1
    celda = pagina.locator("[role=gridcell][aria-selected]").first
    assert celda.get_attribute("aria-selected") == "false"

    pagina.keyboard.press(tecla)

    expect(pagina.locator("[role=gridcell][aria-selected='true']")).to_have_count(1)
    assert _en_el_cajon(pagina, 0, 0) or _esta_en_la_cajonera(pagina)


# ---- P-002-19: pasar el cursor sobre una burbuja cuenta como actividad ---------------------------


def test_p_002_19_pasar_el_cursor_sobre_una_burbuja_reinicia_la_cuenta_de_los_45_minutos(
    abrir_pestana: Callable[..., Pestana], servidor: Servidor
) -> None:
    """P-002-19 · US-001-5.4 (NC-P002-1), NFR-000-17: FX-06, a 44 min el puntero reinicia la
    cuenta."""
    pestana = abrir_pestana(simulado=True)
    _cargar_y_ver_el_mapa(pestana, FX06)
    pagina = pestana.pagina
    ficha = str(pagina.evaluate("window.sessionStorage.getItem('egm-sesion')") or "")
    assert ficha

    # Más de un minuto simulado sin interacción para que el siguiente latido salga de inmediato.
    pagina.clock.run_for(61 * 1000)
    time.sleep(0.4)
    pagina.clock.run_for(61 * 1000)
    time.sleep(0.4)
    pestana.peticiones.clear()

    servidor.reloj.avanzar(minutes=44)
    pagina.locator("svg.burbuja").first.hover()
    assert _esperar(lambda: pestana.latidos() == 1), "pasar sobre la burbuja no envió latido"
    assert _esperar(
        lambda: (
            (sesion := servidor.almacen.obtener(ficha)) is not None
            and sesion.ultima_actividad == servidor.reloj()
        )
    )

    servidor.reloj.avanzar(minutes=44)  # pasan 88 minutos desde la carga, 44 desde el cursor
    assert servidor.purgar() == 0
    assert servidor.almacen.obtener(ficha) is not None
