"""Plan 002, Fase 4, historia 4 (T-002-19): los filtros en el navegador.

Pruebas P-002-25 (US-002-4.5, FR-002-12: ocultar un nivel en la leyenda espera a «Actualizar
vista»), P-002-29 (US-002-4.10, FR-002-19: mover un control no filtra y no sale ninguna petición de
filtrado) y P-002-38 (US-001-5.5, NC-P002-1, NFR-000-17: pulsar un filtro cuenta como
actividad), con la marca `navegador`.

ESTADO: se escribieron antes que la plantilla del bloque «Filtros y leyenda» (T-002-24) y el paso
del foco a la frase de resumen (T-002-25), del `disenador-front`, y SON ROJAS hasta que lleguen: la
página del mapa de hoy no tiene los controles. Corren aparte de las demás (plan 001, R-8), con el
navegador de Playwright que fijó T-002-04.

Lo que estas pruebas suponen de la plantilla (es el contrato que M17 entrega en `VistaFiltros`, ver
`app/presentacion.py`); si la plantilla lo cumple, no hace falta tocarlas:

- cada opción de tipo de fuente y de metodología es una casilla (`input type="checkbox"`) cuyo
  nombre accesible es su rótulo exacto («Territorial»);
- cada entrada de la leyenda es una casilla de nivel cuyo nombre accesible EMPIEZA con el nombre del
  nivel («Estudio de caso (1 estudio en el mapa)»);
- un solo botón «Actualizar vista» y un solo botón «Restablecer»;
- la frase de resumen es texto visible de la página, y el texto fijo de E6 está junto a los botones;
- el cajón conserva su `aria-label` con la cuenta por nivel, que es lo que se compara.

Esperados escritos a mano a partir de `flujos.md` (§2 estado E6, F-002-4) y de los docstrings de
FX-06 y FX-09 (`tests/constructor.py`).
"""

import re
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
FX06 = "002_fuentes.xlsx"
FX09 = "002_niveles_sin_nivel.xlsx"

# FX-09: (Intervención A, Dimensión 1) = N.º 1 (impacto), 2 (caso) y 3 (sin nivel).
CAJON_FX09 = "Intervención A por Dimensión 1: "
ANTES_FX09 = (
    CAJON_FX09 + "3 estudios, 1 de evaluación de impacto, 1 de estudio de caso y 1 sin nivel"
)
SIN_EL_CASO_FX09 = CAJON_FX09 + "2 estudios, 1 de evaluación de impacto y 1 sin nivel"
RESUMEN_SIN_EL_CASO = (
    "Mostrando solo nivel de evidencia «Evaluación de impacto», «Informe de proyecto» y "
    "«Sin nivel»: 2 de 3 estudios del mapa."
)
# FX-06: (A, D1) = N.º 1 (Académica); (B, D2) = N.º 2 y (C, D3) = N.º 3 (Territorial).
CAJON_FX06_A_D1 = "Intervención A por Dimensión 1: 1 estudio, de evaluación de impacto"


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

    def de_filtrado(self) -> list[tuple[str, str]]:
        """Las peticiones de las rutas de «Actualizar vista» y «Restablecer»."""
        return [(m, r) for m, r in self.peticiones if r.startswith("/filtros/")]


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


def _cajon(pagina: Page, fila: int, columna: int) -> Locator:
    return pagina.locator(f'[data-egm-cajon][data-egm-fila="{fila}"][data-egm-columna="{columna}"]')


def _casilla_de_nivel(pagina: Page, nombre: str) -> Locator:
    """La entrada de la leyenda de ese nivel: una casilla cuyo nombre empieza con el del nivel."""
    return pagina.get_by_role("checkbox", name=re.compile(rf"^{re.escape(nombre)}"))


def _boton(pagina: Page, nombre: str) -> Locator:
    return pagina.get_by_role("button", name=nombre, exact=True)


def _esperar(condicion: Callable[[], bool], segundos: float = 5.0) -> bool:
    plazo = time.monotonic() + segundos
    while time.monotonic() < plazo:
        if condicion():
            return True
        time.sleep(0.02)
    return condicion()


# ---- P-002-25: ocultar un nivel en la leyenda espera a «Actualizar vista» (FX-09) ----------------


def test_p_002_25_ocultar_un_nivel_no_cambia_nada_hasta_actualizar_la_vista(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-25 · US-002-4.5, FR-002-12, FR-002-19: FX-09, se oculta «Estudio de caso» en la
    leyenda. Antes de «Actualizar vista», cifras y etiquetas siguen igual y no sale ninguna
    petición de filtrado; después, el control refleja el cambio y las cifras se recalculan sin ese
    nivel (2 de 3)."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX09)
    pagina = pestana.pagina
    cajon = _cajon(pagina, 0, 0)
    expect(cajon).to_have_attribute("aria-label", ANTES_FX09)
    caso = _casilla_de_nivel(pagina, "Estudio de caso")
    expect(caso).to_be_checked()

    caso.uncheck()

    expect(caso).not_to_be_checked()
    expect(cajon).to_have_attribute("aria-label", ANTES_FX09)  # nada cambia al mover el control
    assert pestana.de_filtrado() == []
    assert pagina.get_by_text(RESUMEN_SIN_EL_CASO).count() == 0

    _boton(pagina, "Actualizar vista").click()

    expect(_cajon(pagina, 0, 0)).to_have_attribute("aria-label", SIN_EL_CASO_FX09)
    expect(_casilla_de_nivel(pagina, "Estudio de caso")).not_to_be_checked()
    expect(_casilla_de_nivel(pagina, "Evaluación de impacto")).to_be_checked()
    expect(_casilla_de_nivel(pagina, "Sin nivel")).to_be_checked()
    expect(pagina.get_by_text(RESUMEN_SIN_EL_CASO)).to_be_visible()
    assert [m for m, _ in pestana.de_filtrado()] == ["POST"]


def test_p_002_25_restablecer_deja_la_vista_y_los_controles_sin_filtros(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-25 · FR-002-18, FR-002-19: tras aplicar el filtro, «Restablecer» vuelve de inmediato a
    los 3 estudios y deja marcados los controles, sin pulsar «Actualizar vista»."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX09)
    pagina = pestana.pagina
    _casilla_de_nivel(pagina, "Estudio de caso").uncheck()
    _boton(pagina, "Actualizar vista").click()
    expect(_cajon(pagina, 0, 0)).to_have_attribute("aria-label", SIN_EL_CASO_FX09)

    _boton(pagina, "Restablecer").click()

    expect(_cajon(pagina, 0, 0)).to_have_attribute("aria-label", ANTES_FX09)
    expect(_casilla_de_nivel(pagina, "Estudio de caso")).to_be_checked()
    expect(pagina.get_by_text("Filtros y leyenda (ningún filtro activo)")).to_be_visible()
    assert [m for m, _ in pestana.de_filtrado()] == ["POST", "POST"]


# ---- P-002-29: mover un control no filtra (FX-06) ------------------------------------------------


def test_p_002_29_dejar_una_sola_fuente_sin_actualizar_conserva_los_conteos(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-29 · US-002-4.10, FR-002-19: FX-06, se dejan solo Territorial marcada y no se pulsa
    «Actualizar vista»: el mapa conserva sus conteos sin filtrar y no sale ninguna petición de
    filtrado."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX06)
    pagina = pestana.pagina
    expect(_cajon(pagina, 0, 0)).to_have_attribute("aria-label", CAJON_FX06_A_D1)

    pagina.get_by_role("checkbox", name="Académica", exact=True).uncheck()
    pagina.get_by_role("checkbox", name="Institucional", exact=True).uncheck()

    expect(pagina.get_by_role("checkbox", name="Territorial", exact=True)).to_be_checked()
    expect(_cajon(pagina, 0, 0)).to_have_attribute("aria-label", CAJON_FX06_A_D1)
    expect(pagina.get_by_text("Filtros y leyenda (ningún filtro activo)")).to_be_visible()
    assert pagina.get_by_text(re.compile(r"\d+ de \d+ estudios del mapa")).count() == 0
    # Un pequeño margen para que una petición equivocada tuviera tiempo de salir.
    time.sleep(0.4)
    assert pestana.de_filtrado() == []


def test_p_002_29_el_texto_de_e6_esta_junto_a_los_botones(
    abrir_pestana: Callable[..., Pestana],
) -> None:
    """P-002-29 · flujos.md §2, estado E6: el texto fijo que explica cuándo se aplican."""
    pestana = abrir_pestana()
    _cargar_y_ver_el_mapa(pestana, FX06)
    pagina = pestana.pagina

    expect(
        pagina.get_by_text(
            "Los cambios en los filtros se aplican al pulsar «Actualizar vista». «Restablecer» "
            "quita todos los filtros de inmediato, en el mapa y en el tablero."
        )
    ).to_be_visible()
    expect(_boton(pagina, "Actualizar vista")).to_have_count(1)
    expect(_boton(pagina, "Restablecer")).to_have_count(1)


# ---- P-002-38: pulsar un filtro cuenta como actividad (FX-06) ------------------------------------


def test_p_002_38_pulsar_un_filtro_reinicia_la_cuenta_de_los_45_minutos(
    abrir_pestana: Callable[..., Pestana], servidor: Servidor
) -> None:
    """P-002-38 · US-001-5.5 (NC-P002-1), NFR-000-17: FX-06, a 44 min sin interacción, pulsar una
    casilla de filtro registra actividad (un latido) y la sesión no termina a los 45."""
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
    pagina.get_by_role("checkbox", name="Territorial", exact=True).uncheck()
    assert _esperar(lambda: pestana.latidos() == 1), "pulsar el filtro no envió latido"
    assert _esperar(
        lambda: (
            (sesion := servidor.almacen.obtener(ficha)) is not None
            and sesion.ultima_actividad == servidor.reloj()
        )
    )

    servidor.reloj.avanzar(minutes=44)  # pasan 88 minutos desde la carga, 44 desde el filtro
    assert servidor.purgar() == 0
    assert servidor.almacen.obtener(ficha) is not None
    assert pestana.de_filtrado() == []  # moverlo no filtra: solo registró actividad


def test_p_002_38_actualizar_la_vista_a_los_44_minutos_reinicia_la_cuenta(
    abrir_pestana: Callable[..., Pestana], servidor: Servidor
) -> None:
    """P-002-38 · US-001-5.5, NFR-000-17: la petición de «Actualizar vista» también es actividad."""
    pestana = abrir_pestana(simulado=True)
    _cargar_y_ver_el_mapa(pestana, FX06)
    pagina = pestana.pagina
    ficha = str(pagina.evaluate("window.sessionStorage.getItem('egm-sesion')") or "")

    servidor.reloj.avanzar(minutes=44)
    pagina.get_by_role("checkbox", name="Territorial", exact=True).uncheck()
    _boton(pagina, "Actualizar vista").click()
    assert _esperar(lambda: [m for m, _ in pestana.de_filtrado()] == ["POST"])
    assert _esperar(
        lambda: (
            (sesion := servidor.almacen.obtener(ficha)) is not None
            and sesion.ultima_actividad == servidor.reloj()
        )
    )

    servidor.reloj.avanzar(minutes=44)
    assert servidor.purgar() == 0
    assert servidor.almacen.obtener(ficha) is not None
