"""Plan 002, Fase 8 (T-002-43): accesibilidad y diseño del mapa en el navegador.

Pruebas P-002-61 (SC-000-04, NFR-000-04: axe-core sin hallazgos de nivel A ni AA en el mapa, el
cajón abierto, la ficha, la definición, el mapa vacío y el mapa con filtros, en claro y oscuro),
P-002-62 (SC-000-05, NFR-000-05: a 360 px la página no se desplaza en horizontal y la cajonera se
recorre dentro de su recuadro con la columna de intervenciones fija), P-002-63 (SC-000-10,
NFR-000-10: en escala de grises se leen el número y el nivel), P-002-64 (NFR-000-04: con
`prefers-reduced-motion` el cajón se abre sin desplazamiento), P-002-67 (NFR-000-04: todo elemento
con foco lo muestra y no queda tapado) y P-002-68 (SC-002-04: todo el mapa solo con teclado).
P-002-65 y P-002-66 son manuales: su guion está en `docs/interfaz/revision-manual-mapa.md`. Con la
marca `navegador`; corren aparte de las demás (plan 001, R-8), con el navegador de Playwright que
fijó T-002-04.

axe-core viene dentro de `axe-playwright-python`: la revisión no usa la red.

Lo que suponen de las plantillas (M18) y del guion (M19), que ya existen:

- cajonera `table[role=grid]` con cajones `button[data-egm-cajon]`, nombres de fila y columna
  `button[data-egm-encabezado]` fuera del orden de Tab (se llega con Ctrl+flecha), margen
  `aside#margen`, sección «Descargar» con tres botones;
- filtros: casillas con el rótulo exacto de la opción, «Actualizar vista» y «Restablecer»; la
frase de resumen `p[data-egm-resumen]` recibe el foco tras cada actualización; el resumen con
filtros activos lleva la clase `resumen-filtros--activo`.

Esperados escritos a mano a partir de `flujos.md` (F-002-1 a F-002-5, §8) y de los docstrings de
FX-02, FX-03, FX-05, FX-06 a FX-09, FX-14 y FX-17 (`tests/constructor.py`).
"""

import base64
import os
import re
import tempfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Locator, Page, expect

from app import presentacion
from tests.ayudas_web import MIME_XLSX, crear_app, fixture, servidor_real
from tests.constructor import matriz_con_niveles_nuevos

pytestmark = pytest.mark.navegador

ETIQUETA_ARCHIVO = "Archivo de la matriz"
ETIQUETAS_WCAG = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
ANCHO_MINIMO = 360
ANCHO_ESCRITORIO = 1440
FX02 = "002_niveles_celda.xlsx"
FX03 = "002_7x9.xlsx"
FX05 = "002_sin_estudios.xlsx"
FX06 = "002_fuentes.xlsx"
FX07 = "002_fuentes_metodologias.xlsx"
FX08 = "002_anios.xlsx"
FX09 = "002_niveles_sin_nivel.xlsx"
FX14 = "002_referencias.xlsx"
FX16 = "002_nivel_nuevo.xlsx"
FX17 = "002_definiciones.txt"
MAXIMO_DE_TABULACIONES = 160


# ---- Páginas -----------------------------------------------------------------------------------


@dataclass
class Vista:
    pagina: Page


@pytest.fixture
def abrir(browser: Any) -> Iterator[Callable[..., Vista]]:
    """Abre la matriz `nombre` en un servidor propio, con el ancho, el tema y las preferencias.

    Con `definiciones=True` el servidor lee FX-17 como archivo de definiciones (ADR-004, punto 4).
    Con `contenido` se carga ese archivo (llamado `nombre`) en lugar del fixture del mismo nombre.
    """
    contextos: list[Any] = []
    pilas: list[Any] = []

    def abrir_matriz(
        nombre: str,
        ancho: int = ANCHO_ESCRITORIO,
        esquema: str = "light",
        definiciones: bool = False,
        movimiento: str = "no-preference",
        descargas: bool = False,
        contenido: bytes | None = None,
    ) -> Vista:
        config = None
        if definiciones:
            from app.configuracion import cargar_configuracion

            carpeta = Path(tempfile.mkdtemp(prefix="egm-def-"))
            (carpeta / "definiciones.txt").write_bytes(fixture(FX17))
            (carpeta / "egm.toml").write_text('definiciones = "definiciones.txt"\n', "utf-8")
            config = cargar_configuracion(carpeta / "egm.toml")
        pila = servidor_real(crear_app(config))
        url = pila.__enter__()
        pilas.append(pila)
        contexto = browser.new_context(
            viewport={"width": ancho, "height": 900},
            color_scheme=esquema,
            reduced_motion=movimiento,
            locale="es-CO",
            accept_downloads=descargas,
        )
        contextos.append(contexto)
        pagina = contexto.new_page()
        pagina.goto(url)
        expect(pagina.get_by_role("heading", name="Cargue la matriz bibliográfica")).to_be_visible()
        pagina.get_by_label(ETIQUETA_ARCHIVO).set_input_files(
            files=[{"name": nombre, "mimeType": MIME_XLSX, "buffer": contenido or fixture(nombre)}]
        )
        pagina.get_by_role("button", name="Cargar la matriz").click()
        expect(pagina.get_by_role("grid")).to_be_visible()
        return Vista(pagina)

    yield abrir_matriz
    for contexto in contextos:
        contexto.close()
    for pila in pilas:
        pila.__exit__(None, None, None)


def _cajon(pagina: Page, fila: int, columna: int) -> Locator:
    return pagina.locator(f'[data-egm-cajon][data-egm-fila="{fila}"][data-egm-columna="{columna}"]')


def _boton(pagina: Page, nombre: str) -> Locator:
    return pagina.get_by_role("button", name=nombre, exact=True)


# ---- Vistas que revisa P-002-61 ----------------------------------------------------------------


def _vista_mapa(abrir: Callable[..., Vista], esquema: str) -> Page:
    return abrir(FX02, esquema=esquema).pagina


def _vista_cajon_abierto(abrir: Callable[..., Vista], esquema: str) -> Page:
    pagina = abrir(FX02, esquema=esquema).pagina
    _cajon(pagina, 0, 0).click()
    expect(pagina.get_by_text("3 estudios: N.º 1, 2 y 3.")).to_be_visible()
    return pagina


def _vista_ficha(abrir: Callable[..., Vista], esquema: str) -> Page:
    pagina = abrir(FX14, esquema=esquema).pagina
    _cajon(pagina, 0, 0).click()
    pagina.get_by_role("link", name="Abrir la ficha completa del N.º 2").click()
    expect(pagina.get_by_role("heading", name="N.º 2")).to_be_visible()
    return pagina


def _vista_definicion(abrir: Callable[..., Vista], esquema: str) -> Page:
    pagina = abrir(FX14, esquema=esquema, definiciones=True).pagina
    pagina.locator('[data-egm-encabezado][data-egm-eje="columna"]').first.click()
    expect(pagina.get_by_text("Definición sintética de la dimensión 1")).to_be_visible()
    return pagina


def _vista_vacia(abrir: Callable[..., Vista], esquema: str) -> Page:
    pagina = abrir(FX05, esquema=esquema).pagina
    expect(pagina.get_by_text("Ningún estudio registrado").first).to_be_visible()
    return pagina


def _vista_con_filtros(abrir: Callable[..., Vista], esquema: str) -> Page:
    pagina = abrir(FX06, esquema=esquema).pagina
    pagina.get_by_role("checkbox", name="Académica", exact=True).uncheck()
    _boton(pagina, "Actualizar vista").click()
    expect(pagina.locator(".resumen-filtros--activo")).to_be_visible()
    return pagina


VISTAS: dict[str, Callable[[Callable[..., Vista], str], Page]] = {
    "mapa": _vista_mapa,
    "cajon_abierto": _vista_cajon_abierto,
    "ficha": _vista_ficha,
    "definicion": _vista_definicion,
    "mapa_vacio": _vista_vacia,
    "mapa_con_filtros": _vista_con_filtros,
}


# ---- P-002-61: revisión automática (axe-core) --------------------------------------------------


@pytest.mark.parametrize("esquema", ["light", "dark"])
@pytest.mark.parametrize("vista", list(VISTAS))
def test_p_002_61_axe_no_halla_problemas_de_nivel_a_ni_aa_en_el_mapa(
    abrir: Callable[..., Vista], vista: str, esquema: str
) -> None:
    """P-002-61 · SC-000-04, NFR-000-04: axe-core sin hallazgos A ni AA (WCAG 2.2) en el mapa, el
    cajón abierto, la ficha, la definición, el mapa vacío y el mapa con filtros, en claro y
    oscuro."""
    from axe_playwright_python.sync_playwright import Axe

    pagina = VISTAS[vista](abrir, esquema)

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


# ---- P-002-62: 360 px --------------------------------------------------------------------------


@pytest.mark.parametrize("esquema", ["light", "dark"])
def test_p_002_62_a_360_px_la_pagina_no_se_desplaza_en_horizontal(
    abrir: Callable[..., Vista], esquema: str
) -> None:
    """P-002-62 · SC-000-05, NFR-000-05: FX-03 (7 × 9, nombres largos), a 360 px la página no se
    desplaza en horizontal, con el cajón abierto y sin él."""
    pagina = abrir(FX03, ancho=ANCHO_MINIMO, esquema=esquema).pagina
    medir = "[document.documentElement.scrollWidth, document.documentElement.clientWidth]"

    ancho_contenido, ancho_visible = pagina.evaluate(medir)
    assert ancho_visible <= ANCHO_MINIMO
    assert ancho_contenido <= ancho_visible

    _cajon(pagina, 0, 0).click()
    expect(pagina.locator("#margen-titulo")).to_be_visible()
    ancho_contenido, ancho_visible = pagina.evaluate(medir)
    assert ancho_contenido <= ancho_visible


def test_p_002_62_la_cajonera_se_recorre_en_su_recuadro_con_las_intervenciones_fijas(
    abrir: Callable[..., Vista],
) -> None:
    """P-002-62 · NFR-000-05: FX-03 a 360 px; el recuadro se desplaza, la columna de intervenciones
    se queda donde está y llegar a la última dimensión con el teclado deja el cajón a la vista, no
    tapado por esa columna."""
    pagina = abrir(FX03, ancho=ANCHO_MINIMO).pagina
    marco = pagina.locator(".cajonera-marco")
    medidas = marco.evaluate("e => [e.scrollWidth, e.clientWidth]")
    assert medidas[0] > medidas[1], "la cajonera debería ser más ancha que su recuadro a 360 px"
    rotulo = pagina.locator('th[scope="row"]').first
    antes = rotulo.bounding_box()
    assert antes is not None

    marco.evaluate("e => { e.scrollLeft = e.scrollWidth; }")

    despues = rotulo.bounding_box()
    assert despues is not None
    assert marco.evaluate("e => e.scrollLeft") > 0
    desplazamiento = marco.evaluate("e => e.scrollLeft")
    assert desplazamiento > 100
    # Solo cede los 4 px de separación entre celdas: no acompañó al desplazamiento (cientos de px).
    assert abs(despues["x"] - antes["x"]) <= 6  # la columna de intervenciones no se movió
    # Con el teclado, el último cajón de la primera fila queda fuera de la columna fija.
    marco.evaluate("e => { e.scrollLeft = 0; }")
    _cajon(pagina, 0, 0).focus()
    for _ in range(8):
        pagina.keyboard.press("ArrowRight")
    ultimo = _cajon(pagina, 0, 8)
    expect(ultimo).to_be_focused()
    caja = ultimo.bounding_box()
    fijo = rotulo.bounding_box()
    assert caja is not None
    assert fijo is not None
    assert caja["x"] >= fijo["x"] + fijo["width"] - 1


# ---- P-002-63: escala de grises ----------------------------------------------------------------

LEER_CAJONES = """() => [...document.querySelectorAll('[role=grid] button.cajon')].map(c => ({
  etiqueta: c.getAttribute('aria-label') || '',
  vacio: c.classList.contains('cajon--vacio'),
  fondo: getComputedStyle(c).backgroundColor,
  burbujas: [...c.querySelectorAll('.burbuja-grupo')].map(g => {
    const forma = g.querySelector('svg.burbuja circle');
    const e = getComputedStyle(forma);
    const cifra = g.querySelector('.cifra');
    return {
      numero: cifra.getAttribute('data-egm-numero'),
      escrito: getComputedStyle(cifra, '::before').content,
      color: getComputedStyle(cifra).color,
      relleno: e.fill, trazo: e.stroke, grosor: e.strokeWidth, guiones: e.strokeDasharray,
      doble: !!g.querySelector('.sin-nivel-medio'),
    };
  }),
}))"""


def _componentes(color: str) -> tuple[float, float, float]:
    numeros = [float(n) for n in re.findall(r"[\d.]+", color)[:3]]
    return (numeros[0], numeros[1], numeros[2])


def _luminancia(color: str) -> float:
    """Luminancia relativa de WCAG 2.2 de un `rgb(...)` o `rgba(...)`."""

    def canal(c: float) -> float:
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (canal(c) for c in _componentes(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _razon(a: str, b: str) -> float:
    claro, oscuro = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (claro + 0.05) / (oscuro + 0.05)


def _gris(color: str) -> int:
    """El tono de gris (0 a 255) que una pantalla en escala de grises muestra para ese color."""
    if color in ("none", "transparent") or color.startswith("rgba(0, 0, 0, 0)"):
        return -1
    if color.startswith("url("):
        return -2  # la trama del nivel nuevo: se distingue por su dibujo, no por un tono
    return round(255 * _luminancia(color) ** (1 / 2.2))


@pytest.mark.parametrize("esquema", ["light", "dark"])
@pytest.mark.parametrize("matriz", [FX02, FX09, FX16])
def test_p_002_63_en_escala_de_grises_se_leen_el_numero_y_el_nivel(
    abrir: Callable[..., Vista], matriz: str, esquema: str
) -> None:
    """P-002-63 · SC-000-10, NFR-000-10: FX-02 (dos niveles), FX-09 (con «Sin nivel») y FX-16 (nivel
    nuevo). Cada burbuja lleva su número escrito con contraste suficiente sobre el cajón, y las
    burbujas de un mismo cajón se distinguen por su borde (grosor, guiones o borde doble) o por su
    tono de gris
    aunque se pierda el color."""
    pagina = abrir(matriz, esquema=esquema).pagina

    cajones = pagina.evaluate(LEER_CAJONES)

    con_burbujas = [c for c in cajones if c["burbujas"]]
    assert con_burbujas, "el mapa de prueba debía traer al menos un cajón con estudios"
    for cajon in con_burbujas:
        firmas = set()
        for b in cajon["burbujas"]:
            assert b["escrito"] == f'"{b["numero"]}"', cajon["etiqueta"]  # el número se ve escrito
            assert _razon(b["color"], cajon["fondo"]) >= 4.5, cajon["etiqueta"]
            firmas.add(
                (_gris(b["relleno"]), _gris(b["trazo"]), b["grosor"], b["guiones"], b["doble"])
            )
        assert len(firmas) == len(cajon["burbujas"]), f"niveles confundibles: {cajon['etiqueta']}"


@pytest.mark.parametrize("esquema", ["light", "dark"])
def test_p_002_63_el_cajon_vacio_se_lee_por_su_leyenda_y_no_por_el_color(
    abrir: Callable[..., Vista], esquema: str
) -> None:
    """P-002-63 · NFR-000-10, NFR-000-08: FX-02, el cajón vacío lleva su contorno discontinuo y el
    texto «ningún estudio registrado» visible y con contraste suficiente."""
    pagina = abrir(FX02, esquema=esquema).pagina

    vacios = pagina.locator("button.cajon--vacio")
    assert vacios.count() > 0
    primero = vacios.first
    estilo = primero.evaluate(
        "e => ({borde: getComputedStyle(e).borderTopStyle, "
        "fondo: getComputedStyle(e).backgroundColor})"
    )
    assert estilo["borde"] == "dashed"
    rotulo = primero.locator(".rotulo-vacio")
    expect(rotulo).to_have_text(re.compile(r"ningún estudio registrado", re.IGNORECASE))
    color = rotulo.evaluate("e => getComputedStyle(e).color")
    assert _razon(color, estilo["fondo"]) >= 4.5


# ---- P-002-63 (COR-025): las variantes derivadas se distinguen en escala de grises ---------------

RAIZ = Path(__file__).resolve().parents[2]
TOKENS = RAIZ / "app" / "estaticos" / "tokens.css"
PLANTILLA_CAJONERA = RAIZ / "app" / "plantillas" / "_cajonera.html"
NIVELES_NUEVOS = 5  # una más que K: la quinta posición nueva repite la primera variante
UMBRAL_DE_GRIS = 32  # diferencia mínima de tono (0 a 255) para contar un píxel como distinto
MINIMO_DE_PIXELES_DISTINTOS = (
    0.15  # fracción mínima del área; medido: 0,20 a 0,60 entre formas distintas
)

LEER_GRISES = """async (b64) => {
  const img = new Image();
  img.src = 'data:image/png;base64,' + b64;
  await img.decode();
  const c = document.createElement('canvas');
  c.width = img.width; c.height = img.height;
  const x = c.getContext('2d');
  x.drawImage(img, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height).data;
  const g = [];
  for (let i = 0; i < d.length; i += 4) {
    g.push(Math.round(0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]));
  }
  return g;
}"""


def _grises(pagina: Page, forma: Locator) -> list[int]:
    """Los tonos de gris (0 a 255) de cada píxel de `forma`, tal como los verá una pantalla sin
    color."""
    imagen = base64.b64encode(forma.screenshot()).decode("ascii")
    return list(pagina.evaluate(LEER_GRISES, imagen))


def _distintos(a: list[int], b: list[int]) -> float:
    """La fracción de píxeles cuyo tono de gris difiere en `UMBRAL_DE_GRIS` o más."""
    assert len(a) == len(b), "las dos formas deben medir lo mismo"
    return sum(abs(x - y) >= UMBRAL_DE_GRIS for x, y in zip(a, b, strict=True)) / len(a)


def _variantes_declaradas(texto: str) -> set[str]:
    return set(re.findall(r"--nivel-derivado-(\d+)-relleno:", texto))


def test_p_002_63_tokens_y_plantilla_llevan_tantas_variantes_derivadas_como_la_presentacion() -> (
    None
):
    """P-002-63 · FR-002-03, NFR-000-06 (COR-025): `tokens.css` declara relleno y borde de las
    variantes 1 a $K$, y la plantilla de la cajonera un patrón por variante, con $K$ =
    `presentacion.VARIANTES_DERIVADAS`; ya no queda la variable ni el patrón únicos de antes."""
    tokens = TOKENS.read_text(encoding="utf-8")
    plantilla = PLANTILLA_CAJONERA.read_text(encoding="utf-8")
    esperadas = {str(k) for k in range(1, presentacion.VARIANTES_DERIVADAS + 1)}

    assert _variantes_declaradas(tokens) == esperadas
    assert set(re.findall(r"--nivel-derivado-(\d+)-borde:", tokens)) == esperadas
    assert "--nivel-derivado-relleno" not in tokens
    assert set(re.findall(r'<pattern id="trama-derivada-(\d+)"', plantilla)) == esperadas
    assert 'id="trama-derivada"' not in plantilla


@pytest.mark.parametrize("esquema", ["light", "dark"])
@pytest.mark.parametrize("ancho", [ANCHO_MINIMO, ANCHO_ESCRITORIO])
def test_p_002_63_las_variantes_derivadas_se_distinguen_en_grises_entre_si_y_de_los_cuatro_propios(
    abrir: Callable[..., Vista], ancho: int, esquema: str
) -> None:
    """P-002-63 · FR-002-03, NFR-000-06, NFR-000-10, SC-000-10: una matriz con cinco niveles nuevos
    (un estudio por nivel, todos en el cajón A × Dimensión 1) da nueve burbujas del mismo tamaño.
    Vistas solo en tonos de gris, las cuatro variantes derivadas difieren entre sí y de los cuatro
    niveles propios en una parte apreciable de su área; la quinta repite la trama de la primera,
    y la de «Sin nivel» no aparece porque el archivo no la trae."""
    contenido = matriz_con_niveles_nuevos(NIVELES_NUEVOS)
    pagina = abrir("niveles_nuevos.xlsx", ancho=ancho, esquema=esquema, contenido=contenido).pagina
    k = presentacion.VARIANTES_DERIVADAS
    burbujas = _cajon(pagina, 0, 0).locator("svg.burbuja")
    assert burbujas.count() == 4 + NIVELES_NUEVOS

    clases = [burbujas.nth(i).locator("circle").first.get_attribute("class") for i in range(9)]
    esperadas = [f"nivel-{n}" for n in (1, 2, 3, 4)] + [
        f"nivel-derivado-{(i % k) + 1}" for i in range(NIVELES_NUEVOS)
    ]
    assert clases == esperadas
    rellenos = [
        burbujas.nth(i).locator("circle").first.evaluate("e => getComputedStyle(e).fill")
        for i in range(4, 4 + k)
    ]
    assert len(set(rellenos)) == k, rellenos  # cada variante apunta a su propia trama

    tonos = [_grises(pagina, burbujas.nth(i)) for i in range(9)]
    propios, derivados = tonos[:4], tonos[4 : 4 + k]
    for i in range(k):
        for j in range(i + 1, k):
            assert _distintos(derivados[i], derivados[j]) >= MINIMO_DE_PIXELES_DISTINTOS, (
                i + 1,
                j + 1,
            )
        for j, propio in enumerate(propios, start=1):
            assert _distintos(derivados[i], propio) >= MINIMO_DE_PIXELES_DISTINTOS, (i + 1, j)
    assert _distintos(tonos[4], tonos[4 + k]) < MINIMO_DE_PIXELES_DISTINTOS  # la 5.ª repite la 1.ª


@pytest.mark.parametrize("esquema", ["light", "dark"])
def test_p_002_63_las_muestras_de_la_leyenda_de_los_niveles_nuevos_son_propias(
    abrir: Callable[..., Vista], esquema: str
) -> None:
    """P-002-63 · FR-002-03, NFR-000-10 (COR-025): en los controles de nivel (filtros), cada nivel
    nuevo tiene su muestra: las cuatro primeras difieren entre sí en tonos de gris, y la de la
    posición $K + 1$ repite la primera."""
    contenido = matriz_con_niveles_nuevos(NIVELES_NUEVOS)
    pagina = abrir("niveles_nuevos.xlsx", esquema=esquema, contenido=contenido).pagina
    k = presentacion.VARIANTES_DERIVADAS
    muestras = pagina.locator("label.opcion .muestra[class*='nivel-derivado-']")
    assert muestras.count() == NIVELES_NUEVOS

    clases = [muestras.nth(i).get_attribute("class") or "" for i in range(NIVELES_NUEVOS)]
    assert [c.split()[-1] for c in clases] == [
        f"nivel-derivado-{(i % k) + 1}" for i in range(NIVELES_NUEVOS)
    ]
    tonos = [_grises(pagina, muestras.nth(i)) for i in range(NIVELES_NUEVOS)]
    for i in range(k):
        for j in range(i + 1, k):
            assert _distintos(tonos[i], tonos[j]) >= MINIMO_DE_PIXELES_DISTINTOS, (i + 1, j + 1)
    assert _distintos(tonos[0], tonos[k]) < MINIMO_DE_PIXELES_DISTINTOS


# ---- P-002-64: movimiento reducido -------------------------------------------------------------


@pytest.mark.parametrize("ancho", [ANCHO_MINIMO, ANCHO_ESCRITORIO])
def test_p_002_64_con_movimiento_reducido_el_cajon_se_abre_sin_desplazamiento(
    abrir: Callable[..., Vista], ancho: int
) -> None:
    """P-002-64 · NFR-000-04 (movimiento): FX-02, con `prefers-reduced-motion: reduce` la ficha que
    entra al margen no lleva animación ni desplazamiento; sin esa preferencia, sí la lleva."""
    reducido = abrir(FX02, ancho=ancho, movimiento="reduce").pagina
    _cajon(reducido, 0, 0).click()
    ficha = reducido.locator(".ficha--abierta").first
    expect(ficha).to_be_visible()

    estilo = ficha.evaluate(
        "e => ({nombre: getComputedStyle(e).animationName, "
        "transformacion: getComputedStyle(e).transform})"
    )
    assert estilo["nombre"] == "none"
    assert estilo["transformacion"] == "none"
    antes = ficha.bounding_box()
    reducido.wait_for_timeout(300)
    despues = ficha.bounding_box()
    assert antes == despues  # la ficha no se movió


def test_p_002_64_sin_la_preferencia_la_ficha_entra_con_su_unico_movimiento(
    abrir: Callable[..., Vista],
) -> None:
    """P-002-64 · NFR-000-04: control de la prueba anterior; sin la preferencia, la ficha tiene la
    animación de entrada que el sistema de diseño permite (la única)."""
    pagina = abrir(FX02).pagina
    _cajon(pagina, 0, 0).click()
    ficha = pagina.locator(".ficha--abierta").first
    expect(ficha).to_be_visible()

    nombre = ficha.evaluate("e => getComputedStyle(e).animationName")

    assert nombre in {"entra-ficha-lado", "entra-ficha-abajo"}


# ---- P-002-67: foco visible y no tapado --------------------------------------------------------

LEER_FOCO = """() => {
  const e = document.activeElement;
  if (!e || e === document.body) return null;
  const r = e.getBoundingClientRect();
  const estilo = getComputedStyle(e);
  const visible = r.width > 0 && r.height > 0;
  const x = Math.min(Math.max(r.left + r.width / 2, 0), innerWidth - 1);
  const y = Math.min(Math.max(r.top + r.height / 2, 0), innerHeight - 1);
  const arriba = document.elementFromPoint(x, y);
  const tapado = !arriba || !(e === arriba || e.contains(arriba) || arriba.contains(e) ||
    (e.labels && [...e.labels].some(l => l === arriba || l.contains(arriba))));
  const enfocado = e.matches(':focus-visible');
  return {
    descripcion: e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' ' +
      (e.getAttribute('aria-label') || e.textContent || '').trim().slice(0, 50),
    visible, tapado, enfocado,
    contorno: estilo.outlineStyle, grosor: parseFloat(estilo.outlineWidth),
    sombra: estilo.boxShadow, dentro: r.left >= -1 && r.right <= innerWidth + 1,
  };
}"""


def _comprobar_foco(pagina: Page, vistos: list[str]) -> None:
    foco = pagina.evaluate(LEER_FOCO)
    assert foco is not None, f"sin foco tras {vistos[-2:]}"
    vistos.append(foco["descripcion"])
    assert foco["visible"], foco["descripcion"]
    assert foco["enfocado"], f"{foco['descripcion']} no está en :focus-visible con el teclado"
    anillo = foco["contorno"] != "none" and foco["grosor"] >= 2
    # Los campos de texto y de número dibujan su propio anillo del sistema; basta con el contorno.
    assert anillo, f"sin anillo de foco visible: {foco['descripcion']}"
    assert not foco["tapado"], f"foco tapado: {foco['descripcion']}"


def _descripcion_del_foco(pagina: Page) -> str:
    return str(
        pagina.evaluate(
            "document.activeElement ? document.activeElement.tagName + '|' + "
            "(document.activeElement.id || "
            "document.activeElement.textContent.trim().slice(0, 40)) : ''"
        )
    )


def _recorrer_con_tab(pagina: Page, vistos: list[str], comprobar: bool = True) -> None:
    """Pulsa Tab hasta que el foco ya no avanza (el último elemento de la página) y comprueba cada
    elemento que lo recibe."""
    anterior = ""
    for _ in range(MAXIMO_DE_TABULACIONES):
        actual = _descripcion_del_foco(pagina)
        if actual == anterior or actual == "" or actual.startswith("BODY"):
            return
        if comprobar:
            _comprobar_foco(pagina, vistos)
        anterior = actual
        pagina.keyboard.press("Tab")
    raise AssertionError("el recorrido con Tab no termina")


def _ir_al_inicio_con_tab(pagina: Page) -> None:
    """Mayús+Tab hasta el primer elemento de la página."""
    anterior = ""
    for _ in range(MAXIMO_DE_TABULACIONES):
        actual = _descripcion_del_foco(pagina)
        if actual == anterior:
            return
        if actual == "" or actual.startswith("BODY"):
            pagina.keyboard.press("Tab")  # el foco salió por arriba: el primero es el que sigue
            return
        anterior = actual
        pagina.keyboard.press("Shift+Tab")
    raise AssertionError("Mayús+Tab no llega al inicio")


@pytest.mark.parametrize("ancho", [ANCHO_MINIMO, ANCHO_ESCRITORIO])
@pytest.mark.parametrize("esquema", ["light", "dark"])
def test_p_002_67_todo_lo_que_recibe_foco_con_tab_lo_muestra_y_no_queda_tapado(
    abrir: Callable[..., Vista], ancho: int, esquema: str
) -> None:
    """P-002-67 · NFR-000-04 (foco visible), WCAG 2.4.7 y 2.4.11: FX-06, se recorre la página entera
    con Tab, primero sin cajón abierto y luego con uno abierto con Intro; cada elemento que recibe
    el foco dibuja un contorno de al menos 2 px y ningún otro elemento lo tapa."""
    pagina = abrir(FX06, ancho=ancho, esquema=esquema).pagina
    pagina.keyboard.press("Shift")  # la última interacción es de teclado
    _ir_al_inicio_con_tab(pagina)

    vistos: list[str] = []
    _recorrer_con_tab(pagina, vistos)

    assert len(vistos) > 12  # cabecera, filtros, la cajonera y las descargas
    assert any("Actualizar vista" in v for v in vistos)
    assert any("Descargar los conteos" in v for v in vistos)

    _llegar(pagina, _cajon(pagina, 0, 0))
    pagina.keyboard.press("Enter")
    expect(pagina.locator("#margen-titulo")).to_be_focused()
    con_margen: list[str] = []
    _recorrer_con_tab(pagina, con_margen)
    assert any("Abrir la ficha completa" in v for v in con_margen)
    assert any("Descargar el mapa como imagen (PNG)" in v for v in con_margen)


@pytest.mark.parametrize("esquema", ["light", "dark"])
def test_p_002_67_el_foco_de_los_nombres_y_de_los_cajones_a_360_px_no_queda_tapado(
    abrir: Callable[..., Vista], esquema: str
) -> None:
    """P-002-67 · NFR-000-04: FX-03 a 360 px; con flechas y Ctrl+flecha arriba el foco llega al
    nombre de una columna y a cajones lejanos, con contorno visible y sin quedar bajo la columna
    fija de intervenciones. Los nombres de las filas no reciben foco (COR-034)."""
    pagina = abrir(FX03, ancho=ANCHO_MINIMO, esquema=esquema).pagina
    vistos: list[str] = []
    _cajon(pagina, 0, 0).focus()
    for _ in range(8):
        pagina.keyboard.press("ArrowRight")
        _comprobar_foco(pagina, vistos)
    for _ in range(6):
        pagina.keyboard.press("ArrowDown")
        _comprobar_foco(pagina, vistos)
    pagina.keyboard.press("Control+ArrowUp")
    _comprobar_foco(pagina, vistos)
    # Esperado a mano: 8 flechas a la derecha + 6 hacia abajo + 1 Ctrl+flecha arriba = 15 focos;
    # antes eran 16, con el paso al nombre de la fila (COR-034).
    assert len(vistos) == 15


# ---- P-002-68: todo el mapa solo con el teclado ------------------------------------------------


def _llegar(pagina: Page, destino: Locator) -> None:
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


def _pulsar(pagina: Page, destino: Locator, tecla: str = "Enter") -> None:
    _llegar(pagina, destino)
    pagina.keyboard.press(tecla)


def _resumen_activo(pagina: Page) -> Locator:
    return pagina.locator("p.resumen-filtros--activo[data-egm-resumen]")


def _quitar_con_teclado(pagina: Page) -> None:
    _pulsar(pagina, _boton(pagina, "Restablecer"))
    expect(pagina.locator("p.resumen-filtros:not(.resumen-filtros--activo)")).to_be_visible()


def test_p_002_68_aplicar_y_quitar_tipo_de_fuente_y_metodologia_con_el_teclado(
    abrir: Callable[..., Vista],
) -> None:
    """P-002-68 · SC-002-04, FR-002-19: FX-07, solo con Tab, Espacio e Intro se desmarcan una fuente
    y una metodología, se pulsa «Actualizar vista» (el foco pasa a la frase de resumen), y se
    vuelven a marcar y se actualiza de nuevo; la vista queda sin filtros."""
    pagina = abrir(FX07).pagina
    fuente = pagina.get_by_role("checkbox", name="Institucional", exact=True)
    metodologia = pagina.get_by_role("checkbox", name="Metodología C", exact=True)

    _llegar(pagina, fuente)
    pagina.keyboard.press("Space")
    _llegar(pagina, metodologia)
    pagina.keyboard.press("Space")
    _pulsar(pagina, _boton(pagina, "Actualizar vista"))

    expect(_resumen_activo(pagina)).to_be_focused()
    expect(_resumen_activo(pagina)).to_contain_text("tipo de fuente «Académica» y «Territorial»")
    expect(fuente).not_to_be_checked()
    expect(metodologia).not_to_be_checked()

    _llegar(pagina, fuente)
    pagina.keyboard.press("Space")
    _llegar(pagina, metodologia)
    pagina.keyboard.press("Space")
    _pulsar(pagina, _boton(pagina, "Actualizar vista"))

    expect(pagina.locator("p.resumen-filtros:not(.resumen-filtros--activo)")).to_be_focused()
    expect(fuente).to_be_checked()
    expect(metodologia).to_be_checked()


def test_p_002_68_aplicar_y_quitar_el_filtro_de_anio_con_el_teclado(
    abrir: Callable[..., Vista],
) -> None:
    """P-002-68 · SC-002-04: FX-08, escribir el año «Desde» con el teclado y «Actualizar vista»
    aplica el filtro (2 de 4 estudios); vaciarlo y actualizar lo quita."""
    pagina = abrir(FX08).pagina
    desde = pagina.get_by_label("Desde", exact=False)

    _llegar(pagina, desde)
    pagina.keyboard.type("2012")
    _pulsar(pagina, _boton(pagina, "Actualizar vista"))

    expect(_resumen_activo(pagina)).to_be_focused()
    expect(_resumen_activo(pagina)).to_contain_text("2012")

    _llegar(pagina, pagina.get_by_label("Desde", exact=False))
    pagina.keyboard.press("Control+A")
    pagina.keyboard.press("Delete")
    _pulsar(pagina, _boton(pagina, "Actualizar vista"))

    expect(pagina.locator("p.resumen-filtros:not(.resumen-filtros--activo)")).to_be_focused()


def test_p_002_68_ocultar_un_nivel_actualizar_y_restablecer_con_el_teclado(
    abrir: Callable[..., Vista],
) -> None:
    """P-002-68 · SC-002-04, FR-002-12: FX-09, el nivel «Estudio de caso» se oculta en la leyenda
    con Espacio, «Actualizar vista» recalcula (2 estudios) y «Restablecer» vuelve a los 3, todo
    con Tab e Intro."""
    pagina = abrir(FX09).pagina
    caso = pagina.get_by_role("checkbox", name=re.compile(r"^Estudio de caso"))

    _llegar(pagina, caso)
    pagina.keyboard.press("Space")
    expect(caso).not_to_be_checked()
    _pulsar(pagina, _boton(pagina, "Actualizar vista"))

    expect(_resumen_activo(pagina)).to_be_focused()
    expect(_cajon(pagina, 0, 0)).to_have_attribute("aria-label", re.compile(r"^.*: 2 estudios"))

    _quitar_con_teclado(pagina)

    expect(_cajon(pagina, 0, 0)).to_have_attribute("aria-label", re.compile(r"^.*: 3 estudios"))
    expect(pagina.get_by_role("checkbox", name=re.compile(r"^Estudio de caso"))).to_be_checked()


def test_p_002_68_abrir_un_cajon_abrir_y_cerrar_una_ficha_con_el_teclado(
    abrir: Callable[..., Vista],
) -> None:
    """P-002-68 · SC-002-04, SC-002-02: FX-14, Tab entra a la cajonera, Intro abre el cajón (el foco
    pasa al título del margen), Tab llega a «Abrir la ficha completa» e Intro la abre; «Volver al
    mapa» la cierra y el foco regresa al cajón."""
    pagina = abrir(FX14).pagina

    _llegar(pagina, _cajon(pagina, 0, 0))
    pagina.keyboard.press("Enter")

    expect(pagina.locator("#margen-titulo")).to_be_focused()
    expect(pagina.get_by_text("3 estudios: N.º 1, 2 y 3.")).to_be_visible()
    _pulsar(pagina, pagina.get_by_role("link", name="Abrir la ficha completa del N.º 2"))

    expect(pagina.get_by_role("heading", name="N.º 2")).to_be_visible()
    expect(pagina.get_by_role("heading", name="N.º 2")).to_be_focused()
    _pulsar(
        pagina, pagina.get_by_role("link", name="Volver al mapa: Intervención A por Dimensión 1")
    )

    expect(pagina.get_by_role("grid")).to_be_visible()
    expect(_cajon(pagina, 0, 0)).to_be_focused()


def test_p_002_68_abrir_una_definicion_con_el_teclado(abrir: Callable[..., Vista]) -> None:
    """P-002-68 · SC-002-04, FR-002-08: FX-14 con FX-17, desde un cajón, Ctrl+flecha arriba llega al
    nombre de su columna e Intro abre su definición en el margen, con el foco en el título. El
    nombre de la fila no es un control: ni se llega a él ni se muestra su texto (US-002-3.4)."""
    pagina = abrir(FX14, definiciones=True).pagina

    _llegar(pagina, _cajon(pagina, 0, 0))
    pagina.keyboard.press("Control+ArrowUp")
    expect(pagina.locator('[data-egm-encabezado][data-egm-eje="columna"]').first).to_be_focused()
    pagina.keyboard.press("Enter")

    expect(pagina.get_by_text("Definición sintética de la dimensión 1")).to_be_visible()
    assert pagina.get_by_text("Definición sintética de la intervención A").count() == 0
    assert pagina.locator('[data-egm-encabezado][data-egm-eje="fila"]').count() == 0
    expect(pagina.locator("#margen-titulo")).to_be_focused()
    pagina.keyboard.press("Tab")  # el foco sigue; la cajonera no queda atrapada
    assert pagina.evaluate("document.activeElement !== document.body")


@pytest.mark.parametrize(
    ("nombre", "archivo"),
    [
        ("Descargar el mapa como imagen (PNG)", "mapa-de-evidencias.png"),
        ("Descargar el mapa como imagen vectorial (SVG)", "mapa-de-evidencias.svg"),
        ("Descargar los conteos (Excel)", "conteos-del-mapa.xlsx"),
    ],
)
def test_p_002_68_las_tres_descargas_con_el_teclado(
    abrir: Callable[..., Vista], nombre: str, archivo: str
) -> None:
    """P-002-68 · SC-002-04, FR-002-16: FX-02, Tab llega a cada botón de «Descargar» e Intro baja el
    archivo con su nombre; al terminar, el foco vuelve al botón."""
    pagina = abrir(FX02, descargas=True).pagina
    boton = _boton(pagina, nombre)

    _llegar(pagina, boton)
    with pagina.expect_download() as descarga:
        pagina.keyboard.press("Enter")

    assert descarga.value.suggested_filename == archivo
    expect(boton).to_be_focused()


# ---- P-002-66: ayuda para las capturas del guion manual ----------------------------------------


@pytest.mark.skipif(
    not os.environ.get("EGM_CAPTURAS"),
    reason="Solo para la revisión manual: defina EGM_CAPTURAS con la carpeta de las capturas",
)
@pytest.mark.parametrize("esquema", ["light", "dark"])
@pytest.mark.parametrize("ancho", [ANCHO_MINIMO, ANCHO_ESCRITORIO])
@pytest.mark.parametrize("vista", list(VISTAS))
def test_p_002_66_capturas_de_cada_vista_del_mapa(
    abrir: Callable[..., Vista], vista: str, ancho: int, esquema: str
) -> None:
    """P-002-66 · SC-000-13, NFR-000-13: guarda la captura de cada vista a 360 y 1440 px, en claro y
    oscuro, para que Jairo las apruebe (`docs/interfaz/revision-manual-mapa.md`). No comprueba nada
    más que la existencia del archivo; la aprobación es de una persona."""
    carpeta = Path(os.environ["EGM_CAPTURAS"])
    carpeta.mkdir(parents=True, exist_ok=True)

    def abrir_a_ancho(*args: Any, **kwargs: Any) -> Vista:
        return abrir(*args, ancho=ancho, **kwargs)

    pagina = VISTAS[vista](abrir_a_ancho, esquema)
    pagina.wait_for_timeout(800)  # deja terminar la entrada de la ficha
    destino = carpeta / f"{vista}-{ancho}-{'claro' if esquema == 'light' else 'oscuro'}.png"
    pagina.screenshot(path=str(destino), full_page=True)

    assert destino.stat().st_size > 0
