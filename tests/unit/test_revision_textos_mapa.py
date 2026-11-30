"""Revisión de los textos que muestra el mapa (T-002-49): NFR-000-03 (apoyo), NFR-000-08, FR-002-14.

Recorre el catálogo (claves del mapa, los filtros, el cajón, la ficha, las definiciones y las
descargas) y el texto fijo de las plantillas de esas vistas. Cada regla tiene su prueba negativa
con un fragmento escrito a mano. Los patrones de tuteo, fórmulas y jerga son los de
`tests/unit/test_textos.py`.
"""

import re
from pathlib import Path

import pytest

from egm import textos
from tests.unit.test_textos import FORMULAS, PROHIBIDAS, TUTEO

PREFIJOS_DEL_MAPA = ("mapa.", "filtros.", "cajon.", "ficha.", "definicion.", "exportacion.")
CLAVE_CON_NOTA_DE_BRECHA = "mapa.vacio.nota"
PLANTILLAS = Path(__file__).resolve().parents[2] / "app" / "plantillas"
PLANTILLAS_DEL_MAPA = (
    "mapa.html",
    "_cajonera.html",
    "_filtros.html",
    "_descargas.html",
    "estudio.html",
    "margen_cajon.html",
    "margen_definicion.html",
)

MARCA_DE_DATO = re.compile(r"%\([a-z]+\)s")
PORCENTAJE = re.compile(r"%|\bpor\s*ciento\b|\bporcentaje", re.IGNORECASE)
TABLA_NUMERADA = re.compile(r"\btabla\s+\d", re.IGNORECASE)


def _infracciones(texto: str, *, permite_brecha: bool = False) -> list[str]:
    """Reglas de T-002-49 sobre un texto; lista vacía si las cumple."""
    problemas: list[str] = []
    minusculas = texto.lower()
    if "¿" in texto or "?" in texto:
        problemas.append("pregunta")
    if TUTEO.search(texto):
        problemas.append("tuteo")
    if FORMULAS.search(texto):
        problemas.append("fórmula")
    if "no investigad" in minusculas:
        problemas.append("«no investigado»")
    if "brecha" in minusculas and not permite_brecha:
        problemas.append("«brecha»")
    if PORCENTAJE.search(MARCA_DE_DATO.sub("", texto)):
        problemas.append("porcentaje")
    if TABLA_NUMERADA.search(texto):
        problemas.append("tabla nombrada")
    problemas.extend(f"jerga: {p}" for p in PROHIBIDAS if p in minusculas)
    return problemas


def _del_catalogo() -> list[tuple[str, str]]:
    return [(k, v) for k, v in textos.CATALOGO.items() if k.startswith(PREFIJOS_DEL_MAPA)]


def _texto_fijo(plantilla: str) -> list[str]:
    """Texto visible escrito a mano en una plantilla, sin comentarios, etiquetas ni marcas Jinja."""
    codigo = (PLANTILLAS / plantilla).read_text(encoding="utf-8")
    for patron in (r"\{#.*?#\}", r"\{%.*?%\}", r"\{\{.*?\}\}", r"<!--.*?-->"):
        codigo = re.sub(patron, "", codigo, flags=re.S)
    codigo = re.sub(r"<(script|style)\b.*?</\1>", "", codigo, flags=re.S)
    return [t.strip() for t in re.findall(r">([^<>]+)<", codigo) if re.search(r"\w{3}", t)]


def test_la_revision_ve_los_textos_del_mapa() -> None:
    """NFR-000-03: la revisión no pasa por vacía."""
    claves = {k for k, _ in _del_catalogo()}
    assert {"mapa.titulo", "filtros.e6", "cajon.titulo", "ficha.volver"} <= claves
    assert len(claves) > 50


def test_los_textos_del_catalogo_que_muestra_el_mapa_cumplen_la_revision() -> None:
    """NFR-000-03, NFR-000-08, FR-002-14: de usted, sin fórmulas ni preguntas, sin «no investigado»,
    sin porcentajes y sin tablas nombradas; «brecha» solo en la nota del cajón vacío sin filtros."""
    problemas = {
        clave: _infracciones(texto, permite_brecha=clave == CLAVE_CON_NOTA_DE_BRECHA)
        for clave, texto in _del_catalogo()
    }
    assert {k: v for k, v in problemas.items() if v} == {}


def test_la_nota_de_brecha_es_provisional_y_solo_sale_sin_filtros() -> None:
    """NFR-000-08, FR-002-14: la única mención de «brecha» la califica de provisional."""
    con_brecha = [k for k, v in _del_catalogo() if "brecha" in v.lower()]
    assert con_brecha == [CLAVE_CON_NOTA_DE_BRECHA]
    assert "provisional" in textos.CATALOGO[CLAVE_CON_NOTA_DE_BRECHA]


@pytest.mark.parametrize("plantilla", PLANTILLAS_DEL_MAPA)
def test_el_texto_fijo_de_las_plantillas_del_mapa_cumple_la_revision(plantilla: str) -> None:
    """NFR-000-03, NFR-000-08, FR-002-14: el texto escrito en las plantillas del mapa."""
    for fragmento in _texto_fijo(plantilla):
        assert _infracciones(fragmento) == [], (plantilla, fragmento)


def test_el_texto_fijo_de_las_plantillas_se_encuentra() -> None:
    """NFR-000-03: el recorrido de plantillas ve el texto real (no pasa por no mirar nada)."""
    assert "Descargar" in _texto_fijo("_descargas.html")


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("Estudios no investigados", "«no investigado»"),
        ("Hay una brecha en este cruce", "«brecha»"),
        ("El 40 % de los estudios", "porcentaje"),
        ("Muestra el porcentaje de estudios", "porcentaje"),
        ("¿Desea quitar el filtro?", "pregunta"),
        ("Elige un filtro", "tuteo"),
        ("Compare con la tabla 3", "tabla nombrada"),
        ("n = 5", "fórmula"),
    ],
)
def test_la_revision_rechaza_lo_que_debe(texto: str, esperado: str) -> None:
    """NFR-000-03, NFR-000-08: cada regla atrapa su fragmento de ejemplo."""
    assert esperado in _infracciones(texto)


def test_la_revision_acepta_un_texto_correcto_con_marcas_de_dato() -> None:
    """NFR-000-03: las marcas de dato `%(n)s` no cuentan como porcentaje."""
    assert _infracciones("%(n)s estudios en el mapa") == []
    assert _infracciones("Es una brecha provisional.", permite_brecha=True) == []
