"""Plan 002, Fase 5, historia 2 (T-002-29): los textos del cajón y de la ficha (M10).

Respaldan P-002-40 y P-002-43 en la capa de `egm.textos`: el resumen del margen, el título de la
ficha y los rótulos de sus enlaces, también para un documento sin N.º (se nombra por su fila, como
los avisos de lectura). Esperados escritos a mano a partir de `flujos.md` (F-002-2).
"""

from egm import textos
from egm.modelo import RefFila


def test_el_resumen_de_un_cajon_nombra_los_n_en_el_orden_recibido() -> None:
    """US-002-2.1, FR-002-05 · F-002-2, paso 3: «1 estudio: N.º 7.» y «3 estudios: N.º 1, 2 y
    3.»."""
    assert textos.resumen_de_cajon([RefFila("7", 8)], False) == "1 estudio: N.º 7."
    refs = [RefFila("1", 2), RefFila("2", 3), RefFila("3", 4)]
    assert textos.resumen_de_cajon(refs, False) == "3 estudios: N.º 1, 2 y 3."


def test_un_documento_sin_n_se_nombra_por_su_fila() -> None:
    """FR-002-05; contrato §3, regla 4: un N.º vacío no se inventa: el documento se nombra por su
    fila del archivo."""
    assert textos.resumen_de_cajon([RefFila(None, 12)], False) == "1 estudio: fila 12."
    refs = [RefFila("4", 5), RefFila(None, 12), RefFila(None, 13)]
    assert textos.resumen_de_cajon(refs, False) == "3 estudios: N.º 4 y filas 12 y 13."
    assert textos.titulo_de_ficha(RefFila(None, 12)) == "Fila 12"
    assert textos.rotulo_abrir_ficha(RefFila(None, 12)) == "Abrir la ficha completa de la fila 12"


def test_los_rotulos_de_la_ficha_con_n() -> None:
    """US-002-2.4, SC-002-02 · F-002-2, pasos 4 y 5: título, enlace a la ficha completa y
    «Volver al mapa»."""
    ref = RefFila("7", 8)

    assert textos.titulo_de_ficha(ref) == "N.º 7"
    assert textos.rotulo_abrir_ficha(ref) == "Abrir la ficha completa del N.º 7"
    assert textos.rotulo_volver_al_mapa() == "Volver al mapa"
    assert (
        textos.rotulo_volver_al_mapa("Acompañamiento técnico", "Humano")
        == "Volver al mapa: Acompañamiento técnico por Humano"
    )
    assert textos.titulo_de_cajon("Acompañamiento técnico", "Humano") == (
        "Acompañamiento técnico por Humano"
    )
    assert textos.anuncio_de_cajon("Acompañamiento técnico", "Humano") == (
        "Fichas de Acompañamiento técnico por Humano abiertas en el margen"
    )


def test_el_cajon_sin_estudios_usa_la_nota_de_brecha_provisional_o_la_de_filtros() -> None:
    """FR-002-04 y FR-002-14: sin filtros, la nota; con filtros, nunca «brecha»."""
    assert textos.resumen_de_cajon([], False).endswith("Es una brecha provisional.")
    con_filtros = textos.resumen_de_cajon([], True)
    assert con_filtros == "Ningún estudio registrado con los filtros activos."
    assert "brecha" not in con_filtros.lower()
