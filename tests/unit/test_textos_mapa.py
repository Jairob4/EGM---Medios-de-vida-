"""Plan 002, Fase 3 (T-002-12): los rótulos del mapa en M10 `egm.textos`.

Pruebas P-002-11 y P-002-15 en lo que toca al catálogo: rótulo del cajón vacío con y sin filtros, su
nota de brecha provisional, «Sin nivel», el aviso de mapa sin estudios (E5), la etiqueta accesible
de cada cajón, la nota del tamaño máximo de la burbuja y el texto de los estudios empíricos que aún
no entran al mapa. Los esperados están escritos a mano a partir de `docs/interfaz/flujos.md`
(F-001-2,
F-002-1, F-002-2, F-002-4 y estado E5) y de la regla de estilo de NFR-000-03; ninguno sale de
ejecutar el código bajo prueba. Donde `flujos.md` no fija la forma (singular, filas sin N.º, varios
niveles en una etiqueta) la redacción es una propuesta que revisa Jairo.
"""

import re

import pytest

from egm import textos
from egm.modelo import SIN_NIVEL, RefFila

# La revisión de estilo del catálogo (tests/unit/test_textos.py): sin tuteo, fórmulas ni preguntas.
TUTEO = re.compile(
    r"\b(t[uú]|tus?|ti|contigo|tienes|puedes|eres|quieres|elige|sube|carga|selecciona|"
    r"intenta|revisa|verifica|vuelve|abre|haz|usa)\b",
    re.IGNORECASE,
)
FORMULAS = re.compile(r"[=$\\^_{}<>∑≤≥±×÷]|\b\d+\s*/\s*\d+\b")


def _estilo(texto: str) -> None:
    assert texto.strip()
    assert "?" not in texto
    assert "¿" not in texto
    assert TUTEO.search(texto) is None, texto
    assert FORMULAS.search(texto) is None, texto
    assert "no investigado" not in texto.lower()
    assert "%" not in texto


# ---- Cajón vacío (FR-002-04, FR-002-14, NFR-000-08) ----------------------------------------------


def test_el_rotulo_del_cajon_vacio_sin_filtros_es_ningun_estudio_registrado() -> None:
    """FR-002-04 · P-002-15: «ningún estudio registrado», nunca «no investigado»."""
    assert textos.rotulo_cajon_vacio(False) == "ningún estudio registrado"


def test_el_rotulo_del_cajon_vacio_con_filtros_lo_dice() -> None:
    """FR-002-14 · P-002-15: «ningún estudio registrado con los filtros activos»."""
    assert textos.rotulo_cajon_vacio(True) == "ningún estudio registrado con los filtros activos"
    assert "brecha" not in textos.rotulo_cajon_vacio(True).lower()


def test_la_nota_del_cajon_vacio_dice_que_la_brecha_es_provisional() -> None:
    """FR-002-04, NFR-000-08 · P-002-15: la nota sin filtros (flujos.md F-002-2)."""
    assert textos.nota_cajon_vacio(False) == (
        "Ningún estudio registrado. Nadie ha estudiado ese cruce o no se ha encontrado. Es una "
        "brecha provisional."
    )


def test_la_nota_del_cajon_vacio_con_filtros_nunca_dice_brecha() -> None:
    """FR-002-14 · P-002-15: con filtros activos la nota no dice «brecha» (flujos.md F-002-2)."""
    nota = textos.nota_cajon_vacio(True)
    assert nota == "Ningún estudio registrado con los filtros activos."
    assert "brecha" not in nota.lower()


def test_la_muestra_de_la_leyenda_para_el_cajon_vacio() -> None:
    """FR-002-04, FR-002-14 · flujos.md F-002-4: la muestra debajo de los controles."""
    assert textos.muestra_cajon_vacio(False) == (
        "Ningún estudio registrado: nadie ha estudiado ese cruce o no se ha encontrado. Es una "
        "brecha provisional."
    )
    assert textos.muestra_cajon_vacio(True) == "Ningún estudio registrado con los filtros activos."


def test_el_rotulo_sin_nivel_es_el_valor_del_dominio() -> None:
    """FR-002-12 · P-002-15: «Sin nivel» (el mismo valor que usa el núcleo)."""
    assert textos.rotulo_sin_nivel() == "Sin nivel"
    assert textos.rotulo_sin_nivel() == SIN_NIVEL


def test_el_aviso_de_mapa_sin_estudios_es_el_de_e5() -> None:
    """P-002-11, NFR-000-08 · estado E5 de flujos.md §2."""
    assert textos.aviso_mapa_sin_estudios() == (
        "Todavía no hay estudios codificados en el mapa. Las filas y columnas son las de la "
        "matriz; cuando haya estudios empíricos con intervención y dimensiones marcadas, "
        "aparecerán aquí."
    )


# ---- Etiqueta accesible del cajón (FR-002-04, NFR-000-10; flujos.md F-002-1) ---------------------


def test_etiqueta_de_un_cajon_con_un_estudio() -> None:
    """NFR-000-10 · P-002-65 (forma del catálogo): «… por …: 1 estudio, de evaluación de
    impacto»."""
    etiqueta = textos.etiqueta_cajon(
        "Acompañamiento técnico", "Humano", (("Evaluación de impacto", 1),)
    )
    assert etiqueta == "Acompañamiento técnico por Humano: 1 estudio, de evaluación de impacto"


def test_etiqueta_de_un_cajon_vacio() -> None:
    """FR-002-04 · flujos.md F-002-1: «Transferencia de activos por Social: ningún estudio …»."""
    etiqueta = textos.etiqueta_cajon("Transferencia de activos", "Social", ())
    assert etiqueta == "Transferencia de activos por Social: ningún estudio registrado"


def test_etiqueta_de_un_cajon_vacio_con_filtros() -> None:
    """FR-002-14: con filtros activos, la etiqueta usa el rótulo propio."""
    etiqueta = textos.etiqueta_cajon("Transferencia de activos", "Social", (), con_filtros=True)
    assert etiqueta == (
        "Transferencia de activos por Social: ningún estudio registrado con los filtros activos"
    )


def test_etiqueta_con_varios_estudios_de_un_solo_nivel() -> None:
    """NFR-000-10: el plural y la misma forma «N estudios, de <nivel>»."""
    etiqueta = textos.etiqueta_cajon("Intervención B", "Dimensión 2", (("Estudio de caso", 5),))
    assert etiqueta == "Intervención B por Dimensión 2: 5 estudios, de estudio de caso"


def test_etiqueta_con_dos_niveles_da_el_conteo_de_cada_uno() -> None:
    """US-002-1.3, NFR-000-10: la etiqueta dice los conteos de los dos niveles."""
    etiqueta = textos.etiqueta_cajon(
        "Intervención A",
        "Dimensión 1",
        (("Evaluación de impacto", 2), ("Estudio de caso", 1)),
    )
    assert etiqueta == (
        "Intervención A por Dimensión 1: 3 estudios, 2 de evaluación de impacto y 1 de estudio "
        "de caso"
    )


def test_etiqueta_con_tres_niveles_y_sin_nivel() -> None:
    """NFR-000-10: tres niveles con coma y «y»; «Sin nivel» se lee «sin nivel», no «de sin
    nivel»."""
    etiqueta = textos.etiqueta_cajon(
        "A",
        "D",
        (("Evaluación de impacto", 1), ("Informe de proyecto", 2), (SIN_NIVEL, 1)),
    )
    assert etiqueta == (
        "A por D: 4 estudios, 1 de evaluación de impacto, 2 de informe de proyecto y 1 sin nivel"
    )


def test_etiqueta_con_solo_sin_nivel() -> None:
    """NFR-000-10: un único estudio sin nivel."""
    assert textos.etiqueta_cajon("A", "D", ((SIN_NIVEL, 1),)) == "A por D: 1 estudio, sin nivel"


def test_etiqueta_deja_una_sigla_del_nivel_como_esta() -> None:
    """NFR-000-06, NFR-000-10: un nivel nuevo que empieza por sigla no se pasa a minúscula."""
    etiqueta = textos.etiqueta_cajon("A", "D", (("DNP evaluación", 1),))
    assert etiqueta == "A por D: 1 estudio, de DNP evaluación"


# ---- Nota del tamaño máximo (FR-002-02) ----------------------------------------------------------


def test_la_nota_de_tamano_maximo_es_la_de_f_002_1() -> None:
    """FR-002-02 · P-002-70: el texto de la leyenda cuando alguna burbuja llega al tope."""
    assert textos.nota_tamano_maximo() == (
        "Desde cierto número de estudios, las burbujas ya no crecen. El número escrito al lado de "
        "cada burbuja siempre indica cuántos estudios hay."
    )


# ---- Estudios empíricos que aún no entran al mapa (FR-002-17; F-001-2) ---------------------------


def test_pendientes_de_la_v4_es_el_texto_de_f_001_2() -> None:
    """FR-002-17 · P-002-72: «6 estudios empíricos aún no entran al mapa: N.º 10, …»."""
    refs = [RefFila(str(n), n + 1) for n in (10, 11, 13, 15, 16, 24)]
    assert textos.pendientes_del_mapa(refs) == (
        "6 estudios empíricos aún no entran al mapa: N.º 10, 11, 13, 15, 16 y 24. Según la regla "
        "de la hoja Instrucciones, un estudio empírico entra al mapa cuando tiene la intervención "
        "y al menos una dimensión marcada."
    )


def test_pendientes_con_un_solo_estudio_va_en_singular() -> None:
    """FR-002-17: «1 estudio empírico aún no entra al mapa: N.º 10.» (propuesta de redacción)."""
    texto = textos.pendientes_del_mapa([RefFila("10", 11)])
    assert texto.startswith("1 estudio empírico aún no entra al mapa: N.º 10. Según la regla")


def test_pendientes_con_dos_estudios_usa_y() -> None:
    """FR-002-17: «N.º 10 y 11»."""
    texto = textos.pendientes_del_mapa([RefFila("10", 11), RefFila("11", 12)])
    assert texto.startswith("2 estudios empíricos aún no entran al mapa: N.º 10 y 11. Según")


def test_pendientes_sin_numero_se_nombran_por_su_fila() -> None:
    """FR-002-17, FR-001-12: un documento sin N.º se señala por su fila (propuesta de redacción)."""
    texto = textos.pendientes_del_mapa([RefFila("10", 11), RefFila(None, 15)])
    assert texto.startswith("2 estudios empíricos aún no entran al mapa: N.º 10 y fila 15. Según")


def test_pendientes_vacios_no_tienen_texto() -> None:
    """FR-002-17 · P-002-72: sin estudios empíricos pendientes no hay texto."""
    with pytest.raises(ValueError, match="pendientes"):
        textos.pendientes_del_mapa([])


# ---- Ayuda de teclado y título -------------------------------------------------------------------


def test_el_titulo_de_la_vista_es_mapa_de_evidencias() -> None:
    """NC-INT-3 · P-002-18: título de vista «Mapa de evidencias», sin «brechas»."""
    assert textos.fijo("mapa.titulo") == "Mapa de evidencias"


def test_la_ayuda_de_teclado_es_la_del_boceto() -> None:
    """SC-002-04 · flujos.md F-002-1 (boceto `mapa.html`, #m-ayuda)."""
    assert textos.fijo("mapa.ayuda") == (
        "Con el teclado: entre al mapa con Tab, muévase con las flechas y pulse Intro para abrir "
        "un cajón o la definición de una fila o columna. En pantallas angostas, el mapa se "
        "desplaza hacia los lados dentro de su recuadro."
    )


# ---- Estilo de todos los textos nuevos (NFR-000-03) ----------------------------------------------


def test_todos_los_textos_del_mapa_cumplen_la_regla_de_estilo() -> None:
    """NFR-000-03, NFR-000-08: de usted, sin fórmulas, sin preguntas, sin «no investigado»."""
    refs = [RefFila("10", 11), RefFila("11", 12)]
    generados = [
        textos.rotulo_cajon_vacio(False),
        textos.rotulo_cajon_vacio(True),
        textos.nota_cajon_vacio(False),
        textos.nota_cajon_vacio(True),
        textos.muestra_cajon_vacio(False),
        textos.muestra_cajon_vacio(True),
        textos.rotulo_sin_nivel(),
        textos.aviso_mapa_sin_estudios(),
        textos.nota_tamano_maximo(),
        textos.pendientes_del_mapa(refs),
        textos.etiqueta_cajon("A", "D", (("Evaluación de impacto", 2), (SIN_NIVEL, 1))),
        textos.fijo("mapa.titulo"),
        textos.fijo("mapa.ayuda"),
    ]
    for texto in generados:
        _estilo(texto)
