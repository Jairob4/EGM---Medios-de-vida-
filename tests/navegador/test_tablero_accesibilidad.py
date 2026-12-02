"""Plan 003, T-003-90: accesibilidad y diseño del tablero en el navegador.

P-003-90 (NFR-000-04, NFR-000-05, SC-000-04, SC-000-05): con FX-A (`instancia_ejemplo.xlsx`) y
FX-003-06 (`003-territorial-uno-de-cuatro.xlsx`, con filtro aplicado) axe-core no deja hallazgos de
nivel A ni AA a 360 px y a 1440 px, en claro y oscuro; a 360 px la página no se desplaza en
horizontal; las cifras y las conclusiones se recorren solo con el teclado. Sigue el patrón de
`test_accesibilidad_mapa.py` (plan 002). Con la marca `navegador`; axe-core viene dentro de
`axe-playwright-python`: la revisión no usa la red.

Esperados escritos a mano a partir del boceto del tablero y de `tablero.html` (cifras como botones
con `aria-controls="margen"`, conclusiones como `article.conclusion` con su `h3`).
"""

from collections.abc import Callable, Iterator
from typing import Any

import pytest
from playwright.sync_api import Page, expect

from tests.ayudas_web import MIME_XLSX, crear_app, fixture, servidor_real

pytestmark = pytest.mark.navegador

ETIQUETA_ARCHIVO = "Archivo de la matriz"
ETIQUETAS_WCAG = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
ANCHO_MINIMO = 360
ANCHO_ESCRITORIO = 1440
FXA = "instancia_ejemplo.xlsx"
FX06 = "003-territorial-uno-de-cuatro.xlsx"
CIFRAS_DEL_TABLERO = 6
CONCLUSIONES_DEL_TABLERO = 6
MAXIMO_DE_TABULACIONES = 200


@pytest.fixture
def abrir_tablero(browser: Any) -> Iterator[Callable[..., Page]]:
    """Carga la matriz `nombre` en un servidor propio y abre el tablero con el ancho y el tema."""
    contextos: list[Any] = []
    pilas: list[Any] = []

    def abrir(nombre: str, ancho: int, esquema: str) -> Page:
        pila = servidor_real(crear_app())
        url = pila.__enter__()
        pilas.append(pila)
        contexto = browser.new_context(
            viewport={"width": ancho, "height": 900}, color_scheme=esquema, locale="es-CO"
        )
        contextos.append(contexto)
        pagina = contexto.new_page()
        pagina.goto(url)
        pagina.get_by_label(ETIQUETA_ARCHIVO).set_input_files(
            files=[{"name": nombre, "mimeType": MIME_XLSX, "buffer": fixture(nombre)}]
        )
        pagina.get_by_role("button", name="Cargar la matriz").click()
        expect(pagina.get_by_role("grid")).to_be_visible()
        pagina.get_by_role("link", name="Tablero", exact=True).click()
        expect(
            pagina.get_by_role("heading", level=1, name="Tablero de conclusiones")
        ).to_be_visible()
        pagina.wait_for_load_state("networkidle")  # el diseño termina de asentarse antes de medir
        return pagina

    yield abrir
    for contexto in contextos:
        contexto.close()
    for pila in pilas:
        pila.__exit__(None, None, None)


def _con_filtro(pagina: Page) -> None:
    """Deja marcada solo la fuente «Territorial» y actualiza la vista, desde el tablero."""
    pagina.get_by_role("checkbox", name="Institucional", exact=True).uncheck()
    pagina.get_by_role("button", name="Actualizar vista", exact=True).click()
    expect(pagina.locator(".resumen-filtros--activo")).to_be_visible()


def _tablero(pagina: Page, matriz: str) -> None:
    if matriz == FX06:
        _con_filtro(pagina)


@pytest.mark.parametrize("esquema", ["light", "dark"])
@pytest.mark.parametrize("ancho", [ANCHO_MINIMO, ANCHO_ESCRITORIO])
@pytest.mark.parametrize("matriz", [FXA, FX06])
def test_p_003_90_axe_no_halla_problemas_de_nivel_a_ni_aa_en_el_tablero(
    abrir_tablero: Callable[..., Page], matriz: str, ancho: int, esquema: str
) -> None:
    """P-003-90 · SC-000-04, NFR-000-04: axe-core sin hallazgos A ni AA (WCAG 2.2) en el tablero
    con FX-A y con FX-003-06 filtrado, a 360 y 1440 px, en claro y oscuro."""
    from axe_playwright_python.sync_playwright import Axe

    pagina = abrir_tablero(matriz, ancho, esquema)
    _tablero(pagina, matriz)

    resultados = Axe().run(
        pagina,
        options={
            "runOnly": {"type": "tag", "values": ETIQUETAS_WCAG},
            "resultTypes": ["violations"],
        },
    )

    hallazgos = [
        f"{v['id']} ({v['impact']}): {[n['target'] for n in v['nodes']][:3]}"
        for v in resultados.response["violations"]
    ]
    assert hallazgos == []


@pytest.mark.parametrize("esquema", ["light", "dark"])
@pytest.mark.parametrize("matriz", [FXA, FX06])
def test_p_003_90_a_360_px_la_pagina_no_se_desplaza_en_horizontal(
    abrir_tablero: Callable[..., Page], matriz: str, esquema: str
) -> None:
    """P-003-90 · SC-000-05, NFR-000-05: a 360 px el tablero no se desplaza en horizontal, antes y
    después de abrir la lista de una cifra en el margen."""
    pagina = abrir_tablero(matriz, ANCHO_MINIMO, esquema)
    _tablero(pagina, matriz)
    medir = "[document.documentElement.scrollWidth, document.documentElement.clientWidth]"

    ancho_contenido, ancho_visible = pagina.evaluate(medir)
    assert ancho_visible <= ANCHO_MINIMO
    assert ancho_contenido <= ancho_visible

    pagina.locator(".cifras-clave button").first.click()
    expect(pagina.locator("#margen-titulo")).to_be_visible()
    ancho_contenido, ancho_visible = pagina.evaluate(medir)
    assert ancho_contenido <= ancho_visible


def _llegar(pagina: Page, destino: Any) -> None:
    """Lleva el foco a `destino` solo con Tab o Mayús+Tab (nunca con el ratón)."""
    for _ in range(MAXIMO_DE_TABULACIONES):
        if destino.evaluate("e => e === document.activeElement"):
            return
        despues = destino.evaluate(
            "e => !document.activeElement || document.activeElement === document.body || "
            "!!(document.activeElement.compareDocumentPosition(e) & "
            "Node.DOCUMENT_POSITION_FOLLOWING)"
        )
        pagina.keyboard.press("Tab" if despues else "Shift+Tab")
    raise AssertionError(f"el teclado no llegó a {destino}")


@pytest.mark.parametrize("ancho", [ANCHO_MINIMO, ANCHO_ESCRITORIO])
def test_p_003_90_las_cifras_y_las_conclusiones_se_recorren_solo_con_teclado(
    abrir_tablero: Callable[..., Page], ancho: int
) -> None:
    """P-003-90 · NFR-000-04, SC-000-04: con FX-A, Tab llega a cada una de las seis cifras e Intro
    abre su lista en el margen (el foco pasa al título del margen); Tab llega a cada conclusión
    con botón de lista, y a cada desplegable de cruces o de celdas, que Intro abre."""
    pagina = abrir_tablero(FXA, ancho, "light")
    cifras = pagina.locator(".cifras-clave button")
    assert cifras.count() == CIFRAS_DEL_TABLERO

    for k in range(CIFRAS_DEL_TABLERO):
        _llegar(pagina, cifras.nth(k))
        pagina.keyboard.press("Enter")
        expect(pagina.locator("#margen-titulo")).to_be_focused()

    articulos = pagina.locator("article.conclusion")
    assert articulos.count() == CONCLUSIONES_DEL_TABLERO
    for k in range(CONCLUSIONES_DEL_TABLERO):
        titulo = articulos.nth(k).locator("h3")
        expect(titulo).to_be_visible()
        botones = articulos.nth(k).get_by_role("button")
        for j in range(botones.count()):
            _llegar(pagina, botones.nth(j))
            pagina.keyboard.press("Enter")
            expect(pagina.locator("#margen-titulo")).to_be_focused()
        resumenes = articulos.nth(k).locator("summary")
        for j in range(resumenes.count()):
            resumen = resumenes.nth(j)
            _llegar(pagina, resumen)
            pagina.keyboard.press("Enter")
            expect(resumen.locator("xpath=..")).to_have_attribute("open", "")
