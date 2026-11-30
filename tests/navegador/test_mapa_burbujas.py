"""Plan 002, Fase 3, historia 1 (T-002-11): las burbujas dentro de su cajón (P-002-71).

Prueba P-002-71 (FR-002-02, FR-002-03, NFR-000-05), con la marca `navegador`: con FX-18 (una celda
con 1 000 estudios de evaluación de impacto y 12 de estudio de caso, otra con 1 y otra con 5), a 360
px
y a 1440 px ninguna burbuja ni ningún número se sale de su cajón y las burbujas de un mismo cajón no
se solapan.

ESTADO: se escribió antes que la plantilla del mapa (T-002-14, del `disenador-front`) y la ruta del
mapa (T-002-16, tramo 2), y ES ROJA hasta que lleguen: no hay página del mapa que medir.

Esperados a partir de P-002-71 del plan y de `flujos.md` F-002-1 (burbuja en SVG con el radio como
atributo; el número va al lado de la burbuja o debajo si no cabe). Las burbujas se miden por su
círculo (`circle`) y los números por su caja (`.cifra`); «no se sale» es estar dentro de la caja del
botón del cajón, con media unidad de tolerancia por el redondeo.

`[NEEDS CLARIFICATION (para T-002-14)]: dos burbujas saturadas de un mismo cajón miden cada una 56
px
de diámetro (el tope es 28 px de radio); juntas no caben en un cajón de 92 × 80 px ni al lado ni una
sobre otra. Para cumplir P-002-71 con FX-18 el cajón debe poder crecer según su contenido.`
"""

import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Any

import pytest
from playwright.sync_api import Page, expect

from tests.ayudas_web import MIME_XLSX, crear_app, fixture, servidor_real

pytestmark = pytest.mark.navegador

ETIQUETA_ARCHIVO = "Archivo de la matriz"
FX18 = "002_burbujas_grandes.xlsx"
TOLERANCIA = 0.5

MEDIR = """() => {
  const caja = e => { const r = e.getBoundingClientRect();
    return {x: r.left, y: r.top, w: r.width, h: r.height}; };
  return [...document.querySelectorAll('[role=grid] .cajon')].map(c => ({
    etiqueta: c.getAttribute('aria-label') || '',
    cajon: caja(c),
    circulos: [...c.querySelectorAll('svg.burbuja circle')].map(caja),
    cifras: [...c.querySelectorAll('.cifra')].map(caja),
  }));
}"""


@pytest.fixture
def url() -> Iterator[str]:
    with servidor_real(crear_app()) as base:
        yield base


@dataclass
class Vista:
    pagina: Page


@pytest.fixture
def abrir(browser: Any, url: str) -> Iterator[Callable[[int], Vista]]:
    contextos: list[Any] = []

    def abrir_a(ancho: int) -> Vista:
        contexto = browser.new_context(
            viewport={"width": ancho, "height": 900}, color_scheme="light", locale="es-CO"
        )
        contextos.append(contexto)
        pagina = contexto.new_page()
        pagina.goto(url)
        expect(pagina.get_by_role("heading", name="Cargue la matriz bibliográfica")).to_be_visible()
        pagina.get_by_label(ETIQUETA_ARCHIVO).set_input_files(
            files=[{"name": FX18, "mimeType": MIME_XLSX, "buffer": fixture(FX18)}]
        )
        pagina.get_by_role("button", name="Cargar la matriz").click()
        expect(pagina.get_by_role("grid")).to_be_visible()
        time.sleep(0.2)  # deja que termine el reflujo de la hoja de estilo
        return Vista(pagina)

    yield abrir_a
    for contexto in contextos:
        contexto.close()


def _dentro(interior: dict[str, float], exterior: dict[str, float]) -> bool:
    return (
        interior["x"] >= exterior["x"] - TOLERANCIA
        and interior["y"] >= exterior["y"] - TOLERANCIA
        and interior["x"] + interior["w"] <= exterior["x"] + exterior["w"] + TOLERANCIA
        and interior["y"] + interior["h"] <= exterior["y"] + exterior["h"] + TOLERANCIA
    )


def _centro_y_radio(c: dict[str, float]) -> tuple[float, float, float]:
    return c["x"] + c["w"] / 2, c["y"] + c["h"] / 2, c["w"] / 2


@pytest.mark.parametrize("ancho", [360, 1440])
def test_p_002_71_ninguna_burbuja_ni_numero_se_sale_de_su_cajon_y_no_se_solapan(
    abrir: Callable[[int], Vista], ancho: int
) -> None:
    """P-002-71 · FR-002-02, FR-002-03, NFR-000-05: FX-18 a 360 px y a 1440 px."""
    pagina = abrir(ancho).pagina
    cajones: list[dict[str, Any]] = pagina.evaluate(MEDIR)

    con_burbujas = [c for c in cajones if c["circulos"]]
    # FX-18, a mano: (A, Dimensión 1) con 2 burbujas, (B, Dimensión 2) con 1 y (C, Dimensión 3) con
    # 1.
    assert [len(c["circulos"]) for c in con_burbujas] == [2, 1, 1]
    assert [len(c["cifras"]) for c in con_burbujas] == [2, 1, 1]

    for cajon in con_burbujas:
        for circulo in cajon["circulos"]:
            assert _dentro(circulo, cajon["cajon"]), (ancho, cajon["etiqueta"], "burbuja")
        for cifra in cajon["cifras"]:
            assert _dentro(cifra, cajon["cajon"]), (ancho, cajon["etiqueta"], "número")
        circulos = [_centro_y_radio(c) for c in cajon["circulos"]]
        for i, (xi, yi, ri) in enumerate(circulos):
            for xj, yj, rj in circulos[i + 1 :]:
                distancia = ((xi - xj) ** 2 + (yi - yj) ** 2) ** 0.5
                assert distancia >= ri + rj - TOLERANCIA, (ancho, cajon["etiqueta"], "solape")


@pytest.mark.parametrize("ancho", [360, 1440])
def test_p_002_71_las_burbujas_saturadas_miden_lo_mismo_y_la_de_5_es_menor(
    abrir: Callable[[int], Vista], ancho: int
) -> None:
    """P-002-71 · FR-002-02: en pantalla, las dos saturadas (28 px de radio) iguales; la de 5,
    menor."""
    pagina = abrir(ancho).pagina
    cajones: list[dict[str, Any]] = pagina.evaluate(MEDIR)
    con_burbujas = [c for c in cajones if c["circulos"]]

    grandes = [c["w"] / 2 for c in con_burbujas[0]["circulos"]]
    una = con_burbujas[1]["circulos"][0]["w"] / 2
    cinco = con_burbujas[2]["circulos"][0]["w"] / 2
    assert grandes == pytest.approx([28.0, 28.0], abs=1.0)
    assert una == pytest.approx(10.0, abs=1.0)
    assert una < cinco < grandes[0]
    assert cinco == pytest.approx(10 * 5**0.5, abs=1.0)
