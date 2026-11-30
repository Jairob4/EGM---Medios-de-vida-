"""Plan 002, Fase 3, historia 1 (T-002-09): el mapa de punta a punta.

Pruebas P-002-04, P-002-07, P-002-09, P-002-10, P-002-11, P-002-18 y P-002-72. Cada una se escribió
en dos capas:

- la del MODELO DE VISTA (`app.presentacion.vista_mapa`, T-002-13), que pasa desde este tramo, con
  la matriz entregada como bytes a `procesar` y la huella comprobada donde se abre `data/raw/`;
- la de la PÁGINA (`GET /vista/resultado`, la ruta del mapa de T-002-16, con la plantilla del mapa
  de T-002-14).

Los esperados están escritos a mano a partir del apéndice A del contrato de datos, de `flujos.md`
(F-001-2, F-001-3, F-002-1, estado E5) y de los docstrings de los fixtures; ninguno sale de ejecutar
el código bajo prueba.
"""

import hashlib
import re
from datetime import datetime
from pathlib import Path

import pytest

from app import presentacion
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm.filtros import SIN_FILTRO
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web

FECHA = datetime(2026, 11, 25, 9, 30)
RUTA_V4 = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "raw"
    / "matriz_bibliografica_estado_del_arte_v4.xlsx"
)
NOMBRE_V4 = "matriz_bibliografica_estado_del_arte_v4.xlsx"
SHA256_V4 = "7E1714DE871883818532BF6307C0E4093FB3B62F9B54662C3AC17A7C1952C3A1".lower()

omitir_sin_v4 = pytest.mark.skipif(
    not RUTA_V4.is_file(),
    reason="no está la matriz v4 en data/raw/: la prueba contra la matriz real no se puede correr",
)

# Apéndice A del contrato y referencia-v4: filas y columnas de la matriz vigente, en su orden.
FILAS_V4 = (
    "Transferencia de activos",
    "Diagnóstico territorial",
    "Acompañamiento técnico",
    "Apoyo psicosocial",
    "Acceso a mercados y finanzas",
    "Asociatividad",
)
COLUMNAS_V4 = (
    "Vulnerabilidad",
    "Humano",
    "Social",
    "Natural",
    "Físico",
    "Financiero",
    "Estructuras y procesos",
    "Sostenibilidad",
)
CELDAS_CON_ESTUDIO_V4 = {
    (i, j)
    for i in ("Transferencia de activos", "Acompañamiento técnico")
    for j in ("Vulnerabilidad", "Humano", "Financiero")
}
PENDIENTES_V4 = (
    "6 estudios empíricos aún no entran al mapa: N.º 10, 11, 13, 15, 16 y 24. Según la regla de "
    "la hoja Instrucciones, un estudio empírico entra al mapa cuando tiene la intervención y al "
    "menos una dimensión marcada."
)
NO_VERIFICABLE = (
    "No se pudieron contrastar los conteos con la hoja EGM del archivo, porque el archivo no trae "
    "guardados los resultados de esa hoja. Los conteos de esta herramienta se calculan "
    "directamente de la hoja «Matriz bibliográfica»."
)


# ---- Ayudas ------------------------------------------------------------------------------------


def _sha256(contenido: bytes) -> str:
    return hashlib.sha256(contenido).hexdigest().lower()


def _vista_de(contenido: bytes, nombre: str) -> presentacion.VistaMapa:
    resultado = procesar(contenido, nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura)
    return presentacion.vista_mapa(
        Sesion(resultado, FECHA, SIN_FILTRO), cargar_configuracion(None).colofon
    )


def _vista(nombre: str) -> presentacion.VistaMapa:
    return _vista_de(web.fixture(nombre), nombre)


def _pagina(nombre: str) -> str:
    """El HTML de `GET /vista/resultado` tras cargar un fixture (la página del mapa)."""
    cliente = web.cliente_de(web.crear_app())
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(nombre), nombre))
    respuesta = web.resultado(cliente, ficha)
    assert respuesta.status_code == 200
    return str(respuesta.text)


def _antes_de_la_cajonera(html: str) -> str:
    """El HTML anterior a la cajonera (la tabla con `role="grid"`)."""
    corte = re.search(r"<table[^>]*role=\"grid\"", html)
    assert corte is not None, "la página no trae la cajonera"
    return html[: corte.start()]


# ---- P-002-04: la matriz vigente ---------------------------------------------------------------


@pytest.mark.raw
@omitir_sin_v4
def test_p_002_04_la_matriz_vigente_da_6_filas_8_columnas_6_celdas_y_42_vacias() -> None:
    """P-002-04 · US-002-1.1, FR-002-01, FR-002-04: modelo de vista de la v4, huella sin cambios."""
    with open(RUTA_V4, "rb") as archivo:
        contenido = archivo.read()
    assert _sha256(contenido) == SHA256_V4

    vista = _vista_de(contenido, NOMBRE_V4)

    assert [f.nombre for f in vista.filas] == list(FILAS_V4)
    assert [c.nombre for c in vista.columnas] == list(COLUMNAS_V4)
    celdas = {(c.intervencion, c.dimension): c for f in vista.filas for c in f.celdas}
    assert len(celdas) == 48
    con_estudio = {clave for clave, c in celdas.items() if not c.vacia}
    assert con_estudio == CELDAS_CON_ESTUDIO_V4
    for clave in CELDAS_CON_ESTUDIO_V4:
        celda = celdas[clave]
        assert celda.numero == 1
        assert [ref.numero for ref in celda.estudios.filas] == ["7"]
        (burbuja,) = celda.burbujas
        assert (burbuja.nivel, burbuja.clase_nivel, burbuja.numero) == (
            "Evaluación de impacto",
            "nivel-1",
            1,
        )
    vacias = [c for c in celdas.values() if c.vacia]
    assert len(vacias) == 42
    assert {c.rotulo for c in vacias} == {"ningún estudio registrado"}
    # La etiqueta accesible de la celda del escenario US-002-2.1 (flujos.md F-002-1).
    assert celdas[("Acompañamiento técnico", "Humano")].etiqueta == (
        "Acompañamiento técnico por Humano: 1 estudio, de evaluación de impacto"
    )
    assert (vista.estudios.valor, vista.total.valor) == (1, 1)
    # Los seis estudios empíricos pendientes de la v4, en el aviso (F-001-2).
    assert vista.avisos.pendientes == PENDIENTES_V4

    with open(RUTA_V4, "rb") as archivo:
        assert _sha256(archivo.read()) == SHA256_V4


@pytest.mark.raw
@omitir_sin_v4
def test_p_002_04_la_pagina_de_la_matriz_vigente_trae_las_48_celdas() -> None:
    """P-002-04 · US-002-1.1: la página tiene 6 filas, 8 columnas, 6 cajones con estudio y 42
    vacíos."""
    with open(RUTA_V4, "rb") as archivo:
        contenido = archivo.read()
    cliente = web.cliente_de(web.crear_app())
    ficha = web.ficha_de(web.cargar(cliente, contenido, NOMBRE_V4))
    html = str(web.resultado(cliente, ficha).text)
    assert len(re.findall(r'role="rowheader"', html)) == 6
    assert len(re.findall(r'<th[^>]*scope="col"', html)) == 8
    assert len(re.findall(r'class="cajon"', html)) == 6
    assert len(re.findall(r"cajon--vacio", html)) == 42
    with open(RUTA_V4, "rb") as archivo:
        assert _sha256(archivo.read()) == SHA256_V4


# ---- P-002-07: 7 × 9 --------------------------------------------------------------------------


def test_p_002_07_el_modelo_de_vista_entrega_9_dimensiones_para_fx_03() -> None:
    """P-002-07 · US-002-1.4, NFR-000-06: FX-03, 7 filas y 9 columnas."""
    vista = _vista("002_7x9.xlsx")
    assert (len(vista.filas), len(vista.columnas)) == (7, 9)
    assert vista.numero_de_dimensiones == 9


def test_p_002_07_el_html_trae_7_encabezados_de_fila_y_9_de_columna() -> None:
    """P-002-07 · US-002-1.4, NFR-000-06: FX-03, en el HTML de la página del mapa."""
    html = _pagina("002_7x9.xlsx")
    assert len(re.findall(r'<th[^>]*scope="row"', html)) == 7
    assert len(re.findall(r'<th[^>]*scope="col"', html)) == 9


# ---- P-002-09 y P-002-10: avisos de verificación antes de la cajonera ----------------------------


def test_p_002_09_el_modelo_trae_el_aviso_no_verificable_en_lenguaje_llano() -> None:
    """P-002-09 · US-002-1.5, FR-002-17: cb30, el aviso va en `avisos`, que se dibuja antes."""
    vista = _vista("cb30_sin_valores_guardados.xlsx")
    assert vista.avisos.verificacion.resultado == "no verificable"
    assert vista.avisos.verificacion.mensaje == NO_VERIFICABLE


def test_p_002_09_la_pagina_muestra_el_aviso_no_verificable_antes_de_la_cajonera() -> None:
    """P-002-09 · US-002-1.5, FR-002-17: el aviso está en el HTML antes de la cajonera."""
    html = _pagina("cb30_sin_valores_guardados.xlsx")
    antes = web.texto_visible(_antes_de_la_cajonera(html))
    assert NO_VERIFICABLE in antes


def test_p_002_10_el_modelo_nombra_solo_la_tabla_que_difiere_con_su_explicacion() -> None:
    """P-002-10 · US-002-1.6, FR-002-17: esc_3_2, tabla 1 (verificadas: 1, 2 y 4) y su causa."""
    vista = _vista("esc_3_2_difiere_g_igual_h.xlsx")
    mensaje = vista.avisos.verificacion.mensaje
    assert "Los conteos difieren de la hoja EGM en la tabla 1" in mensaje
    assert "el N.º 6 tiene la misma intervención como principal y como secundaria" in mensaje
    nombradas = {int(n) for n in re.findall(r"\btabla\s+(\d+)", repr(vista.avisos).lower())}
    assert nombradas == {1}


def test_p_002_10_la_pagina_nombra_solo_la_tabla_que_difiere_y_ninguna_otra() -> None:
    """P-002-10 · US-002-1.6, FR-002-17: en la página, antes de la cajonera, solo la tabla 1."""
    html = _pagina("esc_3_2_difiere_g_igual_h.xlsx")
    antes = web.texto_visible(_antes_de_la_cajonera(html))
    assert "Los conteos difieren de la hoja EGM en la tabla 1" in antes
    assert {int(n) for n in re.findall(r"\btabla\s+(\d+)", web.texto_visible(html).lower())} == {1}
    assert "tabla 3" not in web.texto_visible(html).lower()


# ---- P-002-11: ningún estudio en el mapa (E5) ----------------------------------------------------


def test_p_002_11_el_modelo_del_mapa_sin_estudios_trae_todo_y_el_aviso_e5() -> None:
    """P-002-11 · caso borde «ningún estudio en el mapa», NFR-000-08: FX-05."""
    vista = _vista("002_sin_estudios.xlsx")
    celdas = [c for f in vista.filas for c in f.celdas]
    assert (len(vista.filas), len(vista.columnas), len(celdas)) == (6, 8, 48)
    assert {c.rotulo for c in celdas} == {"ningún estudio registrado"}
    assert vista.aviso_sin_estudios is not None
    assert vista.aviso_sin_estudios.startswith("Todavía no hay estudios codificados en el mapa.")


def test_p_002_11_la_pagina_del_mapa_sin_estudios_muestra_el_rotulo_y_el_aviso() -> None:
    """P-002-11 · NFR-000-08: FX-05, 48 cajones con «ningún estudio registrado» y el aviso de E5."""
    html = _pagina("002_sin_estudios.xlsx")
    texto = web.texto_visible(html)
    assert texto.count("ningún estudio registrado") >= 48
    assert "Todavía no hay estudios codificados en el mapa." in texto
    assert "no investigado" not in texto.lower()


# ---- P-002-18: cabecera, título y colofón --------------------------------------------------------


def test_p_002_18_la_pagina_trae_la_cabecera_el_titulo_y_el_colofon_por_defecto() -> None:
    """P-002-18 · NFR-000-12, NFR-000-16, SC-000-16, ADR-005, NC-INT-3: FX-06."""
    html = _pagina("002_fuentes.xlsx")
    texto = web.texto_visible(html)
    assert "Evidencias sobre medios de vida" in texto
    assert "Mapa de evidencias" in texto
    assert web.cabecera_esperada("002_fuentes.xlsx", 3) in texto
    colofon = web.colofon_html(html)
    assert colofon is not None
    texto_colofon = web.texto_visible(colofon)
    assert texto_colofon.startswith("Datos.")
    assert web.COLOFON_REFERENCIA in texto_colofon
    # Ningún dato ni marca de 3ie dentro de la cajonera.
    cajonera = html[html.index('role="grid"') :]
    cajonera = cajonera[: cajonera.index("</table>")]
    assert "3ie" not in cajonera.lower()


def test_p_002_18_el_colofon_por_defecto_solo_trae_datos_y_la_referencia_a_3ie() -> None:
    """P-002-18 · NFR-000-12, NFR-000-16, ADR-005: con la configuración por defecto, ningún otro
    bloque de M21, ni logo, ni texto de proyecto, grupo, código, semillero, equipo, herramienta o
    contacto."""
    config = cargar_configuracion(None).colofon
    html = _pagina("002_fuentes.xlsx")
    colofon = web.colofon_html(html)
    assert colofon is not None
    texto = web.texto_visible(colofon)

    assert [b.clave for b in _vista("002_fuentes.xlsx").colofon.bloques] == [
        "datos",
        "referencia_diseno",
    ]
    assert config.bloques  # hay bloques configurables y todos vienen apagados
    for bloque in config.bloques:
        assert not bloque.activo, bloque.clave
        if bloque.texto:
            assert bloque.texto not in texto, bloque.clave
        assert bloque.clave not in colofon, bloque.clave
        if bloque.logo is not None:
            assert bloque.logo.ruta.name not in colofon, bloque.clave
            assert bloque.logo.alt not in colofon, bloque.clave
    assert "<img" not in colofon.lower()


# ---- P-002-72: estudios empíricos que aún no entran al mapa --------------------------------------


def test_p_002_72_el_modelo_con_fx_a_trae_el_texto_de_pendientes() -> None:
    """P-002-72 · FR-002-17, F-001-2: instancia_ejemplo, el texto va en `avisos` (antes de la
    cajonera)."""
    assert _vista("instancia_ejemplo.xlsx").avisos.pendientes == PENDIENTES_V4


def test_p_002_72_el_modelo_con_fx_06_no_trae_texto_de_pendientes() -> None:
    """P-002-72 · FR-002-17: 002_fuentes.xlsx no tiene empíricos pendientes."""
    assert _vista("002_fuentes.xlsx").avisos.pendientes is None


def test_p_002_72_la_pagina_con_fx_a_muestra_los_pendientes_antes_de_la_cajonera() -> None:
    """P-002-72 · FR-002-17: «6 estudios empíricos aún no entran al mapa: N.º 10, …» y la regla."""
    html = _pagina("instancia_ejemplo.xlsx")
    antes = web.texto_visible(_antes_de_la_cajonera(html))
    assert PENDIENTES_V4 in antes
    # En el orden de V2: primero el resultado de la verificación y, al final, los pendientes.
    verificacion = _vista("instancia_ejemplo.xlsx").avisos.verificacion.mensaje
    assert antes.index(verificacion) < antes.index(PENDIENTES_V4)


def test_p_002_72_la_pagina_sin_pendientes_no_muestra_ese_texto() -> None:
    """P-002-72 · FR-002-17: con FX-06 (sin empíricos pendientes) el texto no aparece."""
    html = _pagina("002_fuentes.xlsx")
    assert 'role="grid"' in html  # es la página del mapa
    texto = web.texto_visible(html)
    assert "aún no entran al mapa" not in texto
    assert "aún no entra al mapa" not in texto
