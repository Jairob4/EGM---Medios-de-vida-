"""Plan 002, Fase 4, historia 4 (T-002-21): los textos de los filtros en M10 (`egm.textos`).

El resumen legible de los filtros aplicados («Mostrando solo …: n de N estudios del mapa»), el
mensaje de mapa vacío por filtros, el texto fijo de E6 junto a los botones, los rótulos de los
controles y de los botones, la nota de «Sin nivel» y la cuenta de cada entrada de la leyenda.
Respaldan P-002-20, P-002-21 y P-002-22 (FR-002-13, FR-002-14, FR-002-19). Los esperados están
escritos a mano a partir de `docs/interfaz/flujos.md` (§2, estado E6, y F-002-4); los que
`flujos.md` no fija (la frase de resumen sin filtros, el mensaje de mapa vacío y los rótulos de los
controles) son la redacción propuesta por M10 y está escrita aquí tal cual.

También comprueba que la clave `resultado.titulo` del plan 001 ya no existe (nadie la usa desde que
el mapa reemplazó la vista provisional del resultado, T-002-16).
"""

import re

from egm import textos

TUTEO = re.compile(
    r"\b(t[uú]|tus?|ti|contigo|tienes|puedes|eres|quieres|elige|sube|carga|selecciona|"
    r"intenta|revisa|verifica|vuelve|abre|haz|usa)\b",
    re.IGNORECASE,
)
FORMULAS = re.compile(r"[=$\\^_{}<>∑≤≥±×÷]|\b\d+\s*/\s*\d+\b")


# ---- Resumen legible de los filtros aplicados (FR-002-13) ----------------------------------------


def test_el_resumen_con_un_filtro_de_fuente_dice_n_de_n() -> None:
    """P-002-20 · US-002-4.1, FR-002-13: FX-06, solo Territorial → «2 de 3»."""
    assert textos.resumen_de_filtros(
        tipos_fuente=("Territorial",), metodologias=None, niveles=None, anios=None, n=2, total=3
    ) == ("Mostrando solo tipo de fuente «Territorial»: 2 de 3 estudios del mapa.")


def test_el_resumen_de_cero_de_n_se_dice_igual() -> None:
    """P-002-22 · caso borde «0 de N»: FX-06, solo Institucional → «0 de 3»."""
    assert textos.resumen_de_filtros(
        tipos_fuente=("Institucional",), metodologias=None, niveles=None, anios=None, n=0, total=3
    ) == ("Mostrando solo tipo de fuente «Institucional»: 0 de 3 estudios del mapa.")


def test_el_resumen_nombra_cada_control_activo_y_une_los_valores() -> None:
    """FR-002-13: dos valores con «y», tres con comas y «y»; los controles, separados por «;»."""
    texto = textos.resumen_de_filtros(
        tipos_fuente=("Académica", "Territorial"),
        metodologias=("Metodología A", "Metodología B", "Metodología C"),
        niveles=("Estudio de caso", "Sin nivel"),
        anios=(2012, 2020),
        n=3,
        total=6,
    )

    assert texto == (
        "Mostrando solo tipo de fuente «Académica» y «Territorial»; metodología «Metodología A», "
        "«Metodología B» y «Metodología C»; nivel de evidencia «Estudio de caso» y «Sin nivel»; "
        "años de 2012 a 2020: 3 de 6 estudios del mapa."
    )


def test_el_resumen_de_un_solo_anio_lo_dice_en_singular() -> None:
    """FR-002-10: un rango de un solo año se lee «año 2015»."""
    assert textos.resumen_de_filtros(
        tipos_fuente=None, metodologias=None, niveles=None, anios=(2015, 2015), n=1, total=4
    ) == ("Mostrando solo año 2015: 1 de 4 estudios del mapa.")


def test_el_resumen_de_un_control_sin_nada_marcado_lo_dice() -> None:
    """FR-002-19: un control activo sin ningún valor marcado deja a todos fuera y se explica."""
    assert textos.resumen_de_filtros(
        tipos_fuente=(), metodologias=None, niveles=None, anios=None, n=0, total=3
    ) == ("Mostrando solo tipo de fuente sin ningún valor marcado: 0 de 3 estudios del mapa.")


def test_el_resumen_sin_filtros_no_trae_n_de_n() -> None:
    """US-002-4.13, FR-002-13: sin filtros activos la frase no muestra «n de N»."""
    texto = textos.resumen_de_filtros(
        tipos_fuente=None, metodologias=None, niveles=None, anios=None, n=3, total=3
    )

    assert texto == "Ningún filtro activo: el mapa muestra todos los estudios."
    assert re.search(r"\d+ de \d+", texto) is None


# ---- Título del bloque «Filtros y leyenda» (F-002-4) ---------------------------------------------


def test_el_titulo_del_bloque_dice_cuantos_filtros_estan_activos() -> None:
    """FR-002-13, US-002-4.1 · F-002-4: «Filtros y leyenda (ningún filtro activo | n filtros
    activos)»."""
    assert textos.titulo_de_filtros(0) == "Filtros y leyenda (ningún filtro activo)"
    assert textos.titulo_de_filtros(1) == "Filtros y leyenda (1 filtro activo)"
    assert textos.titulo_de_filtros(2) == "Filtros y leyenda (2 filtros activos)"
    assert textos.titulo_de_filtros(4) == "Filtros y leyenda (4 filtros activos)"


# ---- Mapa vacío por filtros (P-002-22) -----------------------------------------------------------


def test_el_mensaje_de_mapa_vacio_por_filtros_orienta_a_quitarlos() -> None:
    """P-002-22 · FR-002-14: «0 de N» orienta a quitar el filtro y nunca dice «brecha»."""
    assert textos.aviso_filtros_sin_estudios() == (
        "Ningún estudio del mapa cumple los filtros activos. Para volver a ver los estudios, "
        "pulse «Restablecer» o cambie la selección y pulse «Actualizar vista»."
    )
    assert "brecha" not in textos.aviso_filtros_sin_estudios().lower()


# ---- Texto fijo de E6, rótulos y nota de «Sin nivel» ---------------------------------------------


def test_el_texto_de_e6_es_el_de_flujos() -> None:
    """US-002-4.10, FR-002-19 · flujos.md §2, estado E6: texto fijo junto a los botones."""
    assert textos.fijo("filtros.e6") == (
        "Los cambios en los filtros se aplican al pulsar «Actualizar vista». «Restablecer» quita "
        "todos los filtros de inmediato, en el mapa y en el tablero."
    )


def test_los_botones_se_llaman_actualizar_vista_y_restablecer() -> None:
    """FR-002-19: un solo par de botones con esos nombres."""
    assert textos.fijo("filtros.boton.actualizar") == "Actualizar vista"
    assert textos.fijo("filtros.boton.restablecer") == "Restablecer"


def test_los_rotulos_de_los_controles() -> None:
    """FR-002-09: los cuatro filtros; el de año, con «Desde» y «Hasta» (F-002-4)."""
    assert textos.fijo("filtros.control.tipo_fuente") == "Tipo de fuente"
    assert textos.fijo("filtros.control.metodologia") == "Metodología"
    assert textos.fijo("filtros.control.nivel") == "Nivel de evidencia"
    assert textos.fijo("filtros.control.anio") == "Año"
    assert textos.fijo("filtros.anio.desde") == "Desde"
    assert textos.fijo("filtros.anio.hasta") == "Hasta"


def test_la_nota_de_sin_nivel_es_la_de_flujos() -> None:
    """FR-002-12 · F-002-4: la nota sobre el tablero junto a la entrada «Sin nivel»."""
    assert textos.fijo("filtros.nota_sin_nivel") == (
        "En el tablero, «Sin nivel» incluye también los documentos que no son estudios empíricos."
    )


def test_la_cuenta_de_cada_entrada_de_la_leyenda() -> None:
    """FR-002-12, US-002-4.11 · F-002-4: «Evaluación de impacto (1 estudio en el mapa)», «Sin
    nivel (0 estudios …)»."""
    assert textos.cuenta_en_el_mapa(0) == "0 estudios en el mapa"
    assert textos.cuenta_en_el_mapa(1) == "1 estudio en el mapa"
    assert textos.cuenta_en_el_mapa(2) == "2 estudios en el mapa"
    assert textos.cuenta_en_el_mapa(12) == "12 estudios en el mapa"


# ---- Estilo y retiro de `resultado.titulo` -------------------------------------------------------


def test_todos_los_textos_de_filtros_cumplen_la_regla_de_estilo() -> None:
    """NFR-000-03, FR-002-14: de usted, sin fórmulas, sin preguntas y con filtros nunca «brecha»."""
    generados = [
        textos.resumen_de_filtros(
            tipos_fuente=("Territorial",),
            metodologias=("Metodología B",),
            niveles=("Sin nivel",),
            anios=(2012, 2020),
            n=1,
            total=6,
        ),
        textos.resumen_de_filtros(
            tipos_fuente=None, metodologias=None, niveles=None, anios=None, n=6, total=6
        ),
        textos.titulo_de_filtros(0),
        textos.titulo_de_filtros(3),
        textos.aviso_filtros_sin_estudios(),
        textos.cuenta_en_el_mapa(1),
        textos.cuenta_en_el_mapa(7),
    ]
    del_catalogo = [t for clave, t in textos.CATALOGO.items() if clave.startswith("filtros.")]
    assert len(del_catalogo) >= 12
    for texto in (*generados, *del_catalogo):
        assert "?" not in texto
        assert "¿" not in texto
        assert TUTEO.search(texto) is None, texto
        assert FORMULAS.search(texto) is None, texto
        assert "brecha" not in texto.lower(), texto
    for texto in generados:
        assert "%" not in texto, texto  # ninguna marca de plantilla sin llenar


def test_la_clave_resultado_titulo_ya_no_esta_en_el_catalogo() -> None:
    """NC-P001-1 (T-002-16): el título de la vista provisional del resultado se retiró."""
    assert "resultado.titulo" not in textos.CATALOGO
    assert not [clave for clave in textos.CATALOGO if clave.startswith("resultado.")]
