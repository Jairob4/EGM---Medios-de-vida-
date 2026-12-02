"""Plan 002, Fase 3, historia 1 (T-002-10): el modelo de vista del mapa
(`app.presentacion.vista_mapa`).

Pruebas P-002-05, P-002-06, P-002-08, P-002-12, P-002-13, P-002-15, P-002-16, P-002-69 y P-002-70
(más la parte de modelo de P-002-07, P-002-09, P-002-10, P-002-11, P-002-18 y P-002-72, que la
integración repite en la página cuando exista la plantilla). Los esperados están escritos a mano a
partir de los docstrings de los fixtures FX-01 a FX-18 (`tests/constructor.py`), de `flujos.md`
(F-001-2, F-002-1) y del contrato de datos §5; ninguno sale de ejecutar el código bajo prueba.

El radio es $r = \\min(r_{base}\\sqrt{n},\\ r_{max})$ con $r_{base} = 10$ px y $r_{max}$ el 35 % del
menor de `--cajon-ancho` y `--cajon-alto` de la hoja de estilo (P-002-69), que aquí se LEE del
archivo `app/estaticos/tokens.css` y no se escribe a mano.

P-002-70 estuvo marcada `xfail` estricto hasta que llegó la exportación (T-002-39); ya pasa y se
quitó la marca.
"""

import math
import re
from datetime import datetime
from pathlib import Path

import pytest

from app import presentacion
from app.colofon import ConfiguracionColofon
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm import textos
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import SIN_NIVEL, ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web
from tests.constructor import matriz_con_niveles_nuevos

FECHA = datetime(2026, 11, 25, 9, 30)
RAIZ = Path(__file__).resolve().parents[2]
TOKENS = RAIZ / "app" / "estaticos" / "tokens.css"
HOJA = RAIZ / "app" / "estaticos" / "egm.css"

A, B, C = "Intervención A", "Intervención B", "Intervención C"
D1, D2, D3 = "Dimensión 1", "Dimensión 2", "Dimensión 3"
IE = "Evaluación de impacto"
CASO = "Estudio de caso"


# ---- Ayudas ------------------------------------------------------------------------------------


def _config() -> ConfiguracionColofon:
    return cargar_configuracion(None).colofon


def _leer(nombre: str) -> ResultadoLectura:
    resultado = procesar(web.fixture(nombre), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


def _vista(nombre: str, filtro: Filtro = SIN_FILTRO) -> presentacion.VistaMapa:
    return presentacion.vista_mapa(Sesion(_leer(nombre), FECHA, filtro), _config())


def _celda(
    vista: presentacion.VistaMapa, intervencion: str, dimension: str
) -> presentacion.VistaCelda:
    (fila,) = [f for f in vista.filas if f.nombre == intervencion]
    (celda,) = [c for c in fila.celdas if c.dimension == dimension]
    return celda


def _numeros(conteo: object) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]  # type: ignore[attr-defined]


def _declarados(patron: str) -> list[int]:
    """Los valores en px que declara `tokens.css` para una variable (todas sus apariciones)."""
    texto = TOKENS.read_text(encoding="utf-8")
    return [int(v) for v in re.findall(rf"{re.escape(patron)}:\s*(\d+)px", texto)]


def _pagina(nombre: str) -> str:
    """El HTML de `GET /vista/resultado` tras cargar `nombre` (la página del mapa, tramo 2)."""
    cliente = web.cliente_de(web.crear_app())
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(nombre), nombre))
    respuesta = web.resultado(cliente, ficha)
    assert respuesta.status_code == 200
    return str(respuesta.text)


# ---- P-002-69: la función del radio --------------------------------------------------------------


def test_p_002_69_el_radio_para_cada_n() -> None:
    """P-002-69 · FR-002-02, NFR-000-10: r = 10, 10√5, 10√7, 28, 28, 28 y 28 px."""
    esperados = {
        1: 10.0,
        5: 10 * math.sqrt(5),
        7: 10 * math.sqrt(7),
        8: 28.0,
        10: 28.0,
        1_000: 28.0,
        100_000: 28.0,
    }
    for n, radio in esperados.items():
        assert presentacion.radio_de_burbuja(n) == pytest.approx(radio), n


def test_p_002_69_el_radio_nunca_supera_28_y_nunca_baja_al_crecer_n() -> None:
    """P-002-69 · FR-002-02: tope de 28 px y monotonía, recorrido de 1 a 2 000."""
    radios = [presentacion.radio_de_burbuja(n) for n in range(1, 2_001)]
    assert max(radios) <= 28.0
    assert all(a <= b for a, b in zip(radios, radios[1:], strict=False))
    assert radios[0] == pytest.approx(10.0)


def test_p_002_69_solo_desde_8_queda_saturada() -> None:
    """P-002-69 · FR-002-02: la marca de saturación empieza en n = 8 (10√8 ≈ 28,28 > 28)."""
    assert [n for n in range(1, 30) if presentacion.burbuja_saturada(n)] == list(range(8, 30))
    assert not presentacion.burbuja_saturada(7)
    assert presentacion.burbuja_saturada(8)


def test_p_002_69_el_tope_es_el_35_por_ciento_del_lado_menor_del_cajon_de_la_hoja() -> None:
    """P-002-69 · COR-017: r_max sale de `--cajon-ancho` y `--cajon-alto` de `tokens.css`."""
    anchos = _declarados("--cajon-ancho")
    altos = _declarados("--cajon-alto")
    assert anchos
    assert altos
    lado_menor = min(*anchos, *altos)
    esperado = 35 * lado_menor / 100
    assert esperado == pytest.approx(28.0)
    assert pytest.approx(esperado) == presentacion.RADIO_MAXIMO
    assert presentacion.radio_de_burbuja(10**6) == pytest.approx(esperado)


def test_p_002_69_el_radio_base_y_el_tope_coinciden_con_los_tokens() -> None:
    """P-002-69 · COR-017: `--burbuja-base` y `--burbuja-max` de la hoja llevan los mismos
    valores."""
    assert _declarados("--burbuja-base") == [int(presentacion.RADIO_BASE)]
    assert _declarados("--burbuja-max") == [int(presentacion.RADIO_MAXIMO)]


def test_p_002_69_los_niveles_con_estilo_propio_son_los_de_los_tokens() -> None:
    """NFR-000-06 · NFR-000-10: los niveles con estilo en `tokens.css` son los de la clase por
    posición."""
    niveles = set(re.findall(r"--nivel-(\d+)-relleno:", TOKENS.read_text(encoding="utf-8")))
    assert niveles == {str(n) for n in range(1, presentacion.NIVELES_CON_ESTILO + 1)}


def test_p_002_69_una_burbuja_sin_estudios_no_existe() -> None:
    """P-002-69 · FR-002-02: el radio y la saturación se piden para n de 1 en adelante."""
    with pytest.raises(ValueError, match="al menos un estudio"):
        presentacion.radio_de_burbuja(0)
    with pytest.raises(ValueError, match="al menos un estudio"):
        presentacion.burbuja_saturada(0)


# ---- P-002-05 (FX-01): el radio crece con la raíz de n -------------------------------------------


def test_p_002_05_la_burbuja_de_5_es_mayor_que_la_de_1_en_razon_raiz_de_5() -> None:
    """P-002-05 · US-002-1.2, FR-002-02: FX-01, razón √5 y los números «5» y «1»."""
    vista = _vista("002_burbujas.xlsx")
    una = _celda(vista, A, D1)
    cinco = _celda(vista, B, D2)
    (b1,) = una.burbujas
    (b5,) = cinco.burbujas

    assert (b1.numero, b5.numero) == (1, 5)
    assert b5.radio > b1.radio
    assert b5.radio / b1.radio == pytest.approx(math.sqrt(5), rel=1e-3)
    assert b1.radio == pytest.approx(10.0)
    assert b5.radio == pytest.approx(10 * math.sqrt(5), rel=1e-3)
    assert _numeros(b1.estudios) == [1]
    assert _numeros(b5.estudios) == [2, 3, 4, 5, 6]
    assert (una.numero, cinco.numero) == (1, 5)


def test_p_002_05_el_tamano_del_svg_sale_del_mismo_radio() -> None:
    """P-002-05, ADR-003 punto 6: `tamano` = 2·(⌈r⌉ + 2); el centro, la mitad; la caja, «0 0 t
    t»."""
    vista = _vista("002_burbujas.xlsx")
    (b1,) = _celda(vista, A, D1).burbujas
    (b5,) = _celda(vista, B, D2).burbujas
    # r = 10: el SVG de 24 × 24 del boceto `mapa.html` (circle cx = cy = 12, r = 10).
    assert (b1.tamano, b1.centro, b1.caja) == (24, 12, "0 0 24 24")
    # r = 10√5 ≈ 22,36: ⌈r⌉ = 23, tamaño 2·(23 + 2) = 50.
    assert (b5.tamano, b5.centro, b5.caja) == (50, 25, "0 0 50 50")
    for burbuja in (b1, b5):
        assert burbuja.tamano >= 2 * burbuja.radio  # la burbuja cabe entera en su SVG


def test_p_002_05_ninguna_burbuja_de_fx_01_esta_saturada_ni_hay_nota() -> None:
    """P-002-70 · FR-002-02: con FX-01 ninguna burbuja llega al tope y la nota no aparece."""
    vista = _vista("002_burbujas.xlsx")
    assert not vista.hay_burbuja_saturada
    assert vista.nota_tamano is None
    assert not any(b.saturada for f in vista.filas for c in f.celdas for b in c.burbujas)


# ---- P-002-06 (FX-02): una burbuja por nivel -----------------------------------------------------


def test_p_002_06_dos_burbujas_con_clases_de_nivel_distintas_y_sus_numeros() -> None:
    """P-002-06 · US-002-1.3, FR-002-03, NFR-000-10: FX-02, «2» de impacto y «1» de caso."""
    celda = _celda(_vista("002_niveles_celda.xlsx"), A, D1)

    assert [b.nivel for b in celda.burbujas] == [IE, CASO]  # en el orden de la lista de niveles
    assert [b.numero for b in celda.burbujas] == [2, 1]
    assert [b.clase_nivel for b in celda.burbujas] == ["nivel-1", "nivel-2"]
    assert len({b.clase_nivel for b in celda.burbujas}) == 2
    assert _numeros(celda.burbujas[0].estudios) == [1, 2]
    assert _numeros(celda.burbujas[1].estudios) == [3]
    assert celda.numero == 3
    assert _numeros(celda.estudios) == [1, 2, 3]


def test_p_002_06_la_etiqueta_accesible_dice_ambos_conteos() -> None:
    """P-002-06 · NFR-000-10: la etiqueta del cajón nombra los 2 y el 1 con su nivel."""
    celda = _celda(_vista("002_niveles_celda.xlsx"), A, D1)
    assert celda.etiqueta == (
        "Intervención A por Dimensión 1: 3 estudios, 2 de evaluación de impacto y 1 de estudio "
        "de caso"
    )
    assert celda.rotulo is None
    assert not celda.vacia


def test_p_002_06_la_leyenda_trae_una_entrada_por_nivel_en_el_orden_de_la_lista() -> None:
    """P-002-06, FR-002-12: la leyenda en el orden de la lista. FX-02 no tiene estudios sin nivel
    ni documentos no empíricos, así que la entrada «Sin nivel» no se ofrece (T-002-20; la leyenda
    es el control de nivel y sus entradas son las opciones de M06)."""
    vista = _vista("002_niveles_celda.xlsx")
    assert [(n.nombre, n.clase, n.numero) for n in vista.niveles] == [
        (IE, "nivel-1", 2),
        (CASO, "nivel-2", 1),
        ("Informe de proyecto", "nivel-3", 0),
    ]
    assert _numeros(vista.niveles[0].estudios) == [1, 2]
    assert _numeros(vista.niveles[1].estudios) == [3]


# ---- P-002-08 (FX-04): el orden del archivo ------------------------------------------------------


def test_p_002_08_filas_en_el_orden_de_la_lista_y_columnas_en_el_de_la_matriz() -> None:
    """P-002-08 · US-002-1.7, FR-002-01: FX-04, ni las filas ni las columnas van en orden
    alfabético."""
    vista = _vista("002_orden.xlsx")
    filas = ["Tercera", "Primera", "Cuarta", "Segunda"]
    columnas = ["tercera", "primera", "cuarta", "segunda"]
    assert [f.nombre for f in vista.filas] == [f"{o} intervención de prueba" for o in filas]
    assert [c.nombre for c in vista.columnas] == [f"Dimensión de prueba {o}" for o in columnas]
    assert [f.nombre for f in vista.filas] != sorted(f.nombre for f in vista.filas)
    assert [c.nombre for c in vista.columnas] != sorted(c.nombre for c in vista.columnas)
    # Las posiciones siguen ese orden y cada celda sabe la suya (la URL va por posición).
    assert [f.posicion for f in vista.filas] == [0, 1, 2, 3]
    assert [c.posicion for c in vista.columnas] == [0, 1, 2, 3]
    for f in vista.filas:
        assert [(c.fila, c.columna) for c in f.celdas] == [(f.posicion, j) for j in range(4)]
        assert [c.dimension for c in f.celdas] == [d.nombre for d in vista.columnas]


# ---- P-002-07 (parte del modelo): 7 × 9 sin cambios ----------------------------------------------


def test_p_002_07_el_modelo_entrega_7_filas_9_columnas_y_63_celdas() -> None:
    """P-002-07 · US-002-1.4, NFR-000-06: FX-03, el número de dimensiones sale de lo leído."""
    vista = _vista("002_7x9.xlsx")
    assert len(vista.filas) == 7
    assert len(vista.columnas) == 9
    assert vista.numero_de_dimensiones == 9
    assert vista.numero_de_intervenciones == 7
    assert sum(len(f.celdas) for f in vista.filas) == 63
    assert sum(1 for f in vista.filas for c in f.celdas if not c.vacia) == 5  # FX-03, a mano


def test_p_002_07_la_hoja_de_estilo_no_fija_un_numero_de_columnas() -> None:
    """P-002-07 · NFR-000-06: ni `repeat(<número>`, ni una clase por número de columnas."""
    for ruta in (TOKENS, HOJA):
        texto = ruta.read_text(encoding="utf-8")
        assert re.search(r"repeat\(\s*\d+\s*,", texto) is None, ruta.name
        assert re.search(r"columnas-\d+|col-\d+|cols-\d+", texto) is None, ruta.name


# ---- P-002-12 (FX-15): un estudio con dos intervenciones -----------------------------------------


def test_p_002_12_el_estudio_aparece_en_ambas_filas_y_n_es_1() -> None:
    """P-002-12 · caso borde «estudio con dos intervenciones»: FX-15, n = N = 1 y no 4."""
    vista = _vista("002_dos_intervenciones.xlsx")
    con_estudio = {
        (c.intervencion, c.dimension): _numeros(c.estudios)
        for f in vista.filas
        for c in f.celdas
        if not c.vacia
    }
    assert con_estudio == {(A, D1): [1], (A, D2): [1], (B, D1): [1], (B, D2): [1]}
    assert vista.estudios.valor == 1
    assert vista.total.valor == 1
    assert sum(c.numero for f in vista.filas for c in f.celdas) == 4  # la suma de celdas no es n


# ---- P-002-13 (FX-16): un nivel nuevo ------------------------------------------------------------


def test_p_002_13_el_quinto_nivel_sale_en_la_leyenda_con_la_clase_derivada() -> None:
    """P-002-13 · caso borde «nivel nuevo», NFR-000-06: FX-16, sin cambios de código."""
    vista = _vista("002_nivel_nuevo.xlsx")
    assert [(n.nombre, n.clase) for n in vista.niveles] == [
        (IE, "nivel-1"),
        (CASO, "nivel-2"),
        ("Informe de proyecto", "nivel-3"),
        ("Informe descriptivo/opinión", "nivel-4"),
        ("Evaluación cualitativa sintética", "nivel-derivado-1"),
    ]  # FX-16 no tiene estudios sin nivel ni documentos no empíricos: sin entrada «Sin nivel»
    assert [n.numero for n in vista.niveles] == [1, 1, 0, 0, 1]  # N.º 1, 3 y 2, a mano
    nuevo = _celda(vista, A, D1)
    assert [(b.nivel, b.clase_nivel) for b in nuevo.burbujas] == [
        (IE, "nivel-1"),
        ("Evaluación cualitativa sintética", "nivel-derivado-1"),
    ]


def _clases_de_niveles_nuevos(cantidad: int) -> list[str]:
    """Las clases de la leyenda de la matriz con `cantidad` niveles nuevos (de la posición 5 en
    adelante)."""
    nombre = f"niveles_nuevos_{cantidad}.xlsx"
    resultado = procesar(matriz_con_niveles_nuevos(cantidad), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura)
    vista = presentacion.vista_mapa(Sesion(resultado, FECHA, SIN_FILTRO), _config())
    assert [n.nombre for n in vista.niveles[:4]] == [
        IE,
        CASO,
        "Informe de proyecto",
        "Informe descriptivo/opinión",
    ]
    assert [n.clase for n in vista.niveles[:4]] == ["nivel-1", "nivel-2", "nivel-3", "nivel-4"]
    return [n.clase for n in vista.niveles[4:]]


def test_p_002_13_los_derivados_son_cuatro_variantes_y_se_repiten_en_orden() -> None:
    """P-002-13 · NFR-000-06, NFR-000-10, COR-025: K = 4 muestras derivadas; la de la posición $p
    \\ge 5$ es $((p - 5) \\bmod 4) + 1$."""
    assert presentacion.VARIANTES_DERIVADAS == 4
    assert [presentacion.clase_derivada(p) for p in range(5, 13)] == [
        f"nivel-derivado-{k}" for k in (1, 2, 3, 4, 1, 2, 3, 4)
    ]
    with pytest.raises(ValueError, match="posición"):
        presentacion.clase_derivada(4)


def test_p_002_13_dos_niveles_nuevos_llevan_clases_derivadas_distintas() -> None:
    """P-002-13 · NFR-000-06, NFR-000-10, COR-025: con dos niveles nuevos (matriz sintética de
    M23), el quinto y el sexto no comparten clase."""
    clases = _clases_de_niveles_nuevos(2)
    assert clases == ["nivel-derivado-1", "nivel-derivado-2"]
    assert clases[0] != clases[1]


def test_p_002_13_con_mas_de_cuatro_niveles_nuevos_las_clases_se_repiten_en_orden() -> None:
    """P-002-13 · COR-025: seis niveles nuevos (posiciones 5 a 10) usan 1, 2, 3, 4, 1, 2."""
    assert _clases_de_niveles_nuevos(6) == [
        "nivel-derivado-1",
        "nivel-derivado-2",
        "nivel-derivado-3",
        "nivel-derivado-4",
        "nivel-derivado-1",
        "nivel-derivado-2",
    ]


def test_p_002_13_las_burbujas_de_los_niveles_nuevos_usan_las_clases_de_la_leyenda() -> None:
    """P-002-13 · NFR-000-10: la burbuja de un nivel nuevo lleva la misma clase que su entrada."""
    resultado = procesar(matriz_con_niveles_nuevos(2), "niveles_nuevos_2.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    vista = presentacion.vista_mapa(Sesion(resultado, FECHA, SIN_FILTRO), _config())
    burbujas = _celda(vista, A, D1).burbujas
    assert [b.clase_nivel for b in burbujas[4:]] == ["nivel-derivado-1", "nivel-derivado-2"]
    assert [b.clase_nivel for b in burbujas] == [n.clase for n in vista.niveles]


def test_p_002_13_un_estudio_sin_nivel_lleva_la_clase_propia() -> None:
    """P-002-13 · FR-002-12: FX-09, el N.º 3 sin nivel va en «Sin nivel» con su clase."""
    celda = _celda(_vista("002_niveles_sin_nivel.xlsx"), A, D1)
    assert [(b.nivel, b.clase_nivel, b.numero) for b in celda.burbujas] == [
        (IE, "nivel-1", 1),
        (CASO, "nivel-2", 1),
        (SIN_NIVEL, "sin-nivel", 1),
    ]


def test_p_002_13_el_nivel_no_aplica_se_cuenta_en_sin_nivel() -> None:
    """P-002-13 · FR-002-12: FX-10, el estudio con nivel «No aplica…» va en «Sin nivel»."""
    vista = _vista("002_no_aplica.xlsx")
    (burbuja,) = _celda(vista, A, D1).burbujas
    assert (burbuja.nivel, burbuja.clase_nivel, burbuja.numero) == (SIN_NIVEL, "sin-nivel", 1)
    assert vista.niveles[-1].numero == 1


# ---- P-002-15: «ningún estudio registrado», nunca «no investigado» -------------------------------


@pytest.mark.parametrize("nombre", ["002_sin_estudios.xlsx", "002_fuentes.xlsx"])
def test_p_002_15_toda_celda_en_cero_usa_el_rotulo_del_catalogo(nombre: str) -> None:
    """P-002-15 · FR-002-04, NFR-000-08, SC-000-08: FX-05 y FX-06."""
    vista = _vista(nombre)
    vacias = [c for f in vista.filas for c in f.celdas if c.vacia]
    assert vacias
    for celda in vacias:
        assert celda.numero == 0
        assert celda.estudios.filas == ()
        assert celda.burbujas == ()
        assert celda.rotulo == "ningún estudio registrado"
        assert celda.etiqueta == (
            f"{celda.intervencion} por {celda.dimension}: ningún estudio registrado"
        )
    assert "no investigado" not in repr(vista).lower()
    assert "no investigad" not in repr(vista).lower()


def test_p_002_15_la_nota_de_cajon_vacio_dice_que_la_brecha_es_provisional() -> None:
    """P-002-15 · FR-002-04: la muestra de la leyenda sin filtros."""
    vista = _vista("002_fuentes.xlsx")
    assert not vista.con_filtros
    assert vista.rotulo_vacio == "ningún estudio registrado"
    assert vista.muestra_vacio == (
        "Ningún estudio registrado: nadie ha estudiado ese cruce o no se ha encontrado. Es una "
        "brecha provisional."
    )


def test_p_002_15_con_filtros_el_rotulo_es_propio_y_no_dice_brecha() -> None:
    """P-002-15 · FR-002-14: FX-06 con solo Territorial; (A, D1) queda en 0 con el rótulo de
    filtros."""
    filtro = Filtro(tipos_fuente=frozenset({"Territorial"}))
    vista = _vista("002_fuentes.xlsx", filtro)

    assert vista.con_filtros
    assert vista.estudios.valor == 2  # N.º 2 y 3 (a mano, docstring de FX-06)
    assert vista.total.valor == 3
    celda = _celda(vista, A, D1)  # el N.º 1 es Académica
    assert celda.vacia
    assert celda.rotulo == "ningún estudio registrado con los filtros activos"
    assert celda.etiqueta.endswith(": ningún estudio registrado con los filtros activos")
    assert vista.muestra_vacio == "Ningún estudio registrado con los filtros activos."
    assert "brecha" not in repr(vista.filas).lower()
    assert "brecha" not in vista.muestra_vacio.lower()


# ---- P-002-11 (parte del modelo): mapa sin estudios (E5) -----------------------------------------


def test_p_002_11_el_mapa_sin_estudios_trae_todas_las_filas_y_columnas_y_el_aviso() -> None:
    """P-002-11 · caso borde «ningún estudio en el mapa», NFR-000-08: FX-05, estado E5."""
    vista = _vista("002_sin_estudios.xlsx")
    assert (len(vista.filas), len(vista.columnas)) == (6, 8)
    assert all(c.vacia for f in vista.filas for c in f.celdas)
    assert vista.aviso_sin_estudios == textos.aviso_mapa_sin_estudios()
    assert vista.aviso_sin_estudios is not None
    assert vista.aviso_sin_estudios.startswith("Todavía no hay estudios registrados en el mapa.")


def test_p_002_11_con_estudios_no_hay_aviso_de_mapa_sin_estudios() -> None:
    """P-002-11 · estado E5: FX-06 trae estudios; el aviso no aparece."""
    assert _vista("002_fuentes.xlsx").aviso_sin_estudios is None


def test_p_002_11_con_filtros_que_dejan_0_el_aviso_de_e5_no_se_usa() -> None:
    """P-002-11 · E5 con filtros es otro estado (fase 4): hay N = 3 estudios, solo n = 0."""
    vista = _vista("002_fuentes.xlsx", Filtro(tipos_fuente=frozenset({"Institucional"})))
    assert vista.estudios.valor == 0
    assert vista.total.valor == 3
    assert vista.aviso_sin_estudios is None


# ---- P-002-14 en un caso a mano: el número es la longitud de su lista ----------------------------


def test_cada_numero_escrito_es_la_longitud_de_su_lista_de_numeros() -> None:
    """SC-002-01, NFR-000-02 · FX-18: cada burbuja y cada celda traen su lista y su número."""
    vista = _vista("002_burbujas_grandes.xlsx")
    for f in vista.filas:
        for c in f.celdas:
            assert c.numero == len(c.estudios.filas) == c.estudios.valor
            assert sum(b.numero for b in c.burbujas) == c.numero
            for b in c.burbujas:
                assert b.numero == len(b.estudios.filas) == b.estudios.valor
    assert _celda(vista, A, D1).numero == 1_012


# ---- P-002-70 (FX-18): saturación y nota ---------------------------------------------------------


def test_p_002_70_las_burbujas_de_1000_y_12_estan_saturadas_y_las_de_1_y_5_no() -> None:
    """P-002-70 · FR-002-02, NFR-000-10: FX-18; el radio de las saturadas es 28 y el SVG, 60."""
    vista = _vista("002_burbujas_grandes.xlsx")
    grande = _celda(vista, A, D1)
    assert [(b.nivel, b.numero, b.saturada) for b in grande.burbujas] == [
        (IE, 1_000, True),
        (CASO, 12, True),
    ]
    assert [b.radio for b in grande.burbujas] == [28.0, 28.0]
    assert [(b.tamano, b.centro) for b in grande.burbujas] == [(60, 30), (60, 30)]
    (uno,) = _celda(vista, B, D2).burbujas
    (cinco,) = _celda(vista, C, D3).burbujas
    assert (uno.numero, uno.saturada, cinco.numero, cinco.saturada) == (1, False, 5, False)


def test_p_002_70_la_leyenda_lleva_la_nota_de_tamano_maximo_del_catalogo() -> None:
    """P-002-70 · FR-002-02: con alguna burbuja saturada, la nota sale con el texto de M10."""
    vista = _vista("002_burbujas_grandes.xlsx")
    assert vista.hay_burbuja_saturada
    assert vista.nota_tamano == textos.nota_tamano_maximo()
    assert vista.nota_tamano == (
        "Desde cierto número de estudios, las burbujas ya no crecen. El número escrito al lado de "
        "cada burbuja siempre indica cuántos estudios hay."
    )


def test_p_002_70_el_tamano_no_depende_del_resto_de_la_vista_ni_de_los_filtros() -> None:
    """P-002-70, COR-017: el radio de una burbuja depende solo de su n, con o sin filtro."""
    sin = _vista("002_burbujas_grandes.xlsx")
    con = _vista("002_burbujas_grandes.xlsx", Filtro(niveles=frozenset({IE})))
    (b_sin,) = _celda(sin, C, D3).burbujas  # 5 de caso: n = 5 sin filtro
    assert b_sin.radio == pytest.approx(10 * math.sqrt(5), rel=1e-3)
    # Con el filtro de nivel solo queda el impacto de la celda grande: sigue saturada (n = 1 000).
    (b_con,) = _celda(con, A, D1).burbujas
    assert (b_con.numero, b_con.radio, b_con.saturada) == (1_000, 28.0, True)


def test_p_002_70_el_svg_exportado_usa_los_mismos_radios_y_la_misma_nota() -> None:
    """P-002-70 · FR-002-16: `imagen_mapa` repite los radios del modelo y la nota de tamaño."""
    from app import exportacion

    vista = _vista("002_burbujas_grandes.xlsx")
    svg = exportacion.imagen_mapa(vista).decode("utf-8")
    assert textos.nota_tamano_maximo() in svg
    for radio in {b.radio for f in vista.filas for c in f.celdas for b in c.burbujas}:
        assert f'r="{radio:g}"' in svg


# ---- P-002-09, P-002-10 (parte del modelo): avisos de lectura antes de la cajonera ---------------


def test_p_002_09_los_avisos_traen_la_verificacion_no_verificable_en_lenguaje_llano() -> None:
    """P-002-09 · US-002-1.5, FR-002-17: cb30_sin_valores_guardados, «no verificable»."""
    vista = _vista("cb30_sin_valores_guardados.xlsx")
    assert vista.avisos.verificacion.resultado == "no verificable"
    assert vista.avisos.verificacion.mensaje == (
        "No se pudieron contrastar los conteos con la hoja EGM del archivo, porque el archivo no "
        "trae guardados los resultados de esa hoja. Los conteos de esta herramienta se calculan "
        "directamente de la hoja «Matriz bibliográfica»."
    )


def test_p_002_10_los_avisos_nombran_solo_la_tabla_que_difiere_y_su_causa() -> None:
    """P-002-10 · US-002-1.6, FR-002-17: esc_3_2, tabla 1 y causa conocida; ninguna otra tabla."""
    vista = _vista("esc_3_2_difiere_g_igual_h.xlsx")
    mensaje = vista.avisos.verificacion.mensaje
    assert vista.avisos.verificacion.resultado == "difiere"
    assert "Los conteos difieren de la hoja EGM en la tabla 1" in mensaje
    assert (
        "Causa conocida: el N.º 6 tiene la misma intervención como principal y como secundaria; "
        "la hoja lo cuenta dos veces y esta herramienta, una."
    ) in mensaje
    assert {int(n) for n in re.findall(r"\btabla\s+(\d+)", mensaje.lower())} == {1}
    assert "tabla 3" not in repr(vista.avisos).lower()


# ---- P-002-72 (parte del modelo): estudios empíricos que aún no entran al mapa -------------------


def test_p_002_72_con_fx_a_el_aviso_nombra_los_6_pendientes() -> None:
    """P-002-72 · FR-002-17, COR-018: instancia_ejemplo, «6 estudios empíricos aún no entran…»."""
    vista = _vista("instancia_ejemplo.xlsx")
    assert vista.avisos.pendientes == (
        "6 estudios empíricos aún no entran al mapa: N.º 10, 11, 13, 15, 16 y 24. Según la regla "
        "de la hoja Instrucciones, un estudio empírico entra al mapa cuando tiene la intervención "
        "y al menos una dimensión marcada."
    )


def test_p_002_72_el_aviso_de_pendientes_no_desaparece_al_filtrar() -> None:
    """P-002-72 · COR-021: la lista P del aviso va con `SIN_FILTRO`, aunque el filtro deje todo
    fuera."""
    filtro = Filtro(anios=(1900, 1901))
    vista = _vista("instancia_ejemplo.xlsx", filtro)
    assert vista.con_filtros
    assert vista.avisos.pendientes is not None
    assert vista.avisos.pendientes.startswith("6 estudios empíricos aún no entran al mapa:")


def test_p_002_72_sin_empiricos_pendientes_no_hay_texto() -> None:
    """P-002-72 · FR-002-17: FX-06 no tiene pendientes y el aviso no aparece."""
    assert _vista("002_fuentes.xlsx").avisos.pendientes is None


def test_los_avisos_de_lectura_del_plan_001_no_cambian() -> None:
    """P-001-72 (no se rompe): `vista_avisos` por defecto sigue sin el texto de pendientes; solo
    el mapa lo pide con `con_pendientes` (la vista provisional ya no existe: T-002-16)."""
    resultado = _leer("instancia_ejemplo.xlsx")
    assert presentacion.vista_avisos(resultado).pendientes is None
    assert presentacion.vista_avisos(resultado, con_pendientes=True).pendientes is not None


# ---- P-002-18 (parte del modelo): cabecera, título y colofón -------------------------------------


def test_p_002_18_el_modelo_trae_titulo_cabecera_con_datos_y_colofon_por_defecto() -> None:
    """P-002-18 · NFR-000-12, NFR-000-16, NC-INT-3: FX-06; título, cabecera y colofón por
    defecto."""
    vista = _vista("002_fuentes.xlsx")
    assert vista.titulo == "Mapa de evidencias"
    assert vista.cabecera.corte == (
        "Matriz: 002_fuentes.xlsx, leída el 25 de noviembre de 2026, 3 documentos"
    )
    assert [b.rotulo for b in vista.colofon.bloques] == ["Datos", "Referencia de diseño"]
    assert vista.ayuda == textos.fijo("mapa.ayuda")


# ---- P-002-16: sin atributos `style`, radio como atributo `r` ------------------------------------


def test_p_002_16_el_html_del_mapa_no_tiene_style_y_cada_burbuja_lleva_su_radio() -> None:
    """P-002-16 · ADR-003 punto 6, NFR-000-06: FX-03, ningún `style` y un `r` por burbuja."""
    html = _pagina("002_7x9.xlsx")
    assert re.search(r"\sstyle\s*=", html, re.IGNORECASE) is None
    radios = re.findall(r"<circle\b[^>]*\sr=\"([0-9.]+)\"", html)
    vista = _vista("002_7x9.xlsx")
    esperados = [b.radio for f in vista.filas for c in f.celdas for b in c.burbujas]
    assert esperados  # FX-03 trae 5 celdas con una burbuja
    assert [float(r) for r in radios] == pytest.approx(esperados)
