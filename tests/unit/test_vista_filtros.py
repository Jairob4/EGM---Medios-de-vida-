"""Plan 002, Fase 4, historia 4 (T-002-22): el modelo de vista de filtros y leyenda (M17).

Respalda P-002-20, P-002-21, P-002-30 y P-002-34 en la capa del modelo de vista
(`app.presentacion.vista_mapa(...).filtros`): los controles marcados con lo aplicado, la leyenda
como control de nivel con su muestra y su cuenta en el mapa, la entrada «Sin nivel» y su nota, el
resumen y «n de N» solo con filtros activos, el texto fijo de E6, los nombres de los botones, de las
rutas y de los campos del formulario, y los valores enviados por POSICIÓN, nunca por su texto.

Los esperados están escritos a mano a partir de los docstrings de FX-02, FX-06, FX-08, FX-09,
FX-12 y FX-13 (`tests/constructor.py`), de `flujos.md` (F-002-4, E6) y del contrato de datos §5;
ninguno sale de ejecutar el código bajo prueba. Los nombres de rutas y campos
(`/filtros/actualizar`, `/filtros/restablecer`, `fuente`, `metodologia`, `nivel`, `desde`,
`hasta`) son el contrato que M17 le entrega a `disenador-front` y a M14.
"""

import re
from datetime import datetime

from app import presentacion
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import SIN_NIVEL, ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web
from tests.constructor import MatrizSintetica

FECHA = datetime(2026, 11, 25, 9, 30)
IE = "Evaluación de impacto"
CASO = "Estudio de caso"
INFORME = "Informe de proyecto"
TERRITORIAL = "Territorial"


def _vista(nombre: str, filtro: Filtro = SIN_FILTRO) -> presentacion.VistaMapa:
    resultado = procesar(web.fixture(nombre), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return presentacion.vista_mapa(
        Sesion(resultado, FECHA, filtro), cargar_configuracion(None).colofon
    )


def _numeros(conteo: object) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]  # type: ignore[attr-defined]


# ---- Sin filtros (FX-06) ------------------------------------------------------------------------


def test_sin_filtros_el_bloque_dice_ningun_filtro_activo_y_no_trae_n_de_n() -> None:
    """F-002-4, US-002-4.13: FX-06 sin filtros: título, resumen y todos los controles marcados."""
    f = _vista("002_fuentes.xlsx").filtros

    assert f.titulo == "Filtros y leyenda (ningún filtro activo)"
    assert f.numero_de_activos == 0
    assert f.resumen == "Ningún filtro activo: el mapa muestra todos los estudios."
    assert re.search(r"\d+ de \d+", f.resumen) is None
    assert all(o.marcada for o in f.tipo_fuente.opciones)
    assert all(o.marcada for o in f.metodologia.opciones)
    assert all(n.marcado for n in f.niveles)


def test_los_controles_de_lista_traen_las_opciones_del_archivo_por_posicion() -> None:
    """FR-002-09, regla de M14: FX-06, tipo de fuente y metodología con su lista, enviados por
    posición (de 0, como texto) y con identificador propio para su rótulo."""
    f = _vista("002_fuentes.xlsx").filtros

    assert (f.tipo_fuente.campo, f.tipo_fuente.titulo) == ("fuente", "Tipo de fuente")
    assert [(o.valor, o.rotulo) for o in f.tipo_fuente.opciones] == [
        ("0", "Académica"),
        ("1", "Institucional"),
        ("2", "Territorial"),
    ]
    assert [o.identificador for o in f.tipo_fuente.opciones] == [
        "filtro-fuente-0",
        "filtro-fuente-1",
        "filtro-fuente-2",
    ]
    assert (f.metodologia.campo, f.metodologia.titulo) == ("metodologia", "Metodología")
    assert [(o.valor, o.rotulo) for o in f.metodologia.opciones] == [
        ("0", "Metodología A"),
        ("1", "Metodología B"),
        ("2", "Metodología C"),
    ]
    assert [o.identificador for o in f.metodologia.opciones][0] == "filtro-metodologia-0"


def test_ningun_valor_ni_identificador_lleva_texto_de_la_matriz() -> None:
    """Regla de M14 (URL por posición), NFR-000-17: lo que viaja y lo que identifica son números."""
    for nombre in ("002_fuentes.xlsx", "002_niveles_sin_nivel.xlsx", "cb10_fuera_de_lista.xlsx"):
        f = _vista(nombre).filtros
        opciones = [*f.tipo_fuente.opciones, *f.metodologia.opciones]
        for o in opciones:
            assert re.fullmatch(r"\d+", o.valor), o
            assert re.fullmatch(r"filtro-[a-z]+-\d+", o.identificador), o
        for n in f.niveles:
            assert re.fullmatch(r"\d+", n.valor), n
            assert re.fullmatch(r"filtro-nivel-\d+", n.identificador), n


def test_los_botones_las_rutas_y_el_texto_de_e6() -> None:
    """FR-002-19, F-002-4, E6: un solo par de botones, sus rutas y el texto fijo, ya escritos."""
    f = _vista("002_fuentes.xlsx").filtros

    assert f.boton_actualizar == "Actualizar vista"
    assert f.boton_restablecer == "Restablecer"
    assert (f.ruta_actualizar, f.ruta_restablecer) == (
        "/filtros/actualizar",
        "/filtros/restablecer",
    )
    assert f.texto_e6 == (
        "Los cambios en los filtros se aplican al pulsar «Actualizar vista». «Restablecer» quita "
        "todos los filtros de inmediato, en el mapa y en el tablero."
    )
    assert f.ruta_actualizar == presentacion.RUTA_ACTUALIZAR
    assert f.ruta_restablecer == presentacion.RUTA_RESTABLECER


def test_el_control_de_anios_trae_los_limites_de_la_matriz_y_lo_aplicado() -> None:
    """FR-002-10, F-002-4: FX-08, «Desde» y «Hasta» con los límites (2010 y 2020); sin filtro, los
    valores son los límites."""
    a = _vista("002_anios.xlsx").filtros.anios

    assert a is not None
    assert (a.titulo, a.rotulo_desde, a.rotulo_hasta) == ("Año", "Desde", "Hasta")
    assert (a.campo_desde, a.campo_hasta) == ("desde", "hasta")
    assert (a.minimo, a.maximo, a.desde, a.hasta) == (2010, 2020, 2010, 2020)


def test_con_un_rango_aplicado_el_control_de_anios_lo_refleja() -> None:
    """FR-002-19, E6: tras aplicar de 2012 a 2020, los controles se dibujan con lo aplicado."""
    vista = _vista("002_anios.xlsx", Filtro(anios=(2012, 2020)))
    a = vista.filtros.anios

    assert a is not None
    assert (a.minimo, a.maximo, a.desde, a.hasta) == (2010, 2020, 2012, 2020)
    assert vista.filtros.titulo == "Filtros y leyenda (1 filtro activo)"
    assert vista.filtros.resumen == "Mostrando solo años de 2012 a 2020: 2 de 4 estudios del mapa."


def test_sin_anios_reconocidos_no_hay_control_de_anios() -> None:
    """FR-002-09: una matriz sin documentos no ofrece ningún año."""
    matriz = MatrizSintetica.base_valida().quitar_filas()
    resultado = procesar(matriz.a_bytes(), "vacia.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)

    vista = presentacion.vista_mapa(
        Sesion(resultado, FECHA, SIN_FILTRO), cargar_configuracion(None).colofon
    )

    assert vista.filtros.anios is None
    assert [n.nombre for n in vista.niveles] == [IE, CASO, INFORME]


# ---- Con un filtro aplicado (FX-06, Territorial) ------------------------------------------------


def test_con_el_filtro_aplicado_los_controles_se_marcan_con_lo_aplicado() -> None:
    """P-002-20 · FR-002-13, FR-002-19: FX-06, solo Territorial marcada, resumen «2 de 3»."""
    vista = _vista("002_fuentes.xlsx", Filtro(tipos_fuente=frozenset({TERRITORIAL})))
    f = vista.filtros

    assert [(o.rotulo, o.marcada) for o in f.tipo_fuente.opciones] == [
        ("Académica", False),
        ("Institucional", False),
        ("Territorial", True),
    ]
    assert all(o.marcada for o in f.metodologia.opciones)
    assert f.titulo == "Filtros y leyenda (1 filtro activo)"
    assert f.numero_de_activos == 1
    assert f.resumen == "Mostrando solo tipo de fuente «Territorial»: 2 de 3 estudios del mapa."
    assert vista.con_filtros is True
    assert (vista.estudios.valor, vista.total.valor) == (2, 3)


def test_con_dos_filtros_activos_el_titulo_dice_dos() -> None:
    """FR-002-13, US-002-4.1 · F-002-4: FX-07, fuente y metodología → «2 filtros activos» y las
    dos piezas del resumen."""
    filtro = Filtro(
        tipos_fuente=frozenset({"Académica", TERRITORIAL}),
        metodologias=frozenset({"Metodología A", "Metodología B"}),
    )
    f = _vista("002_fuentes_metodologias.xlsx", filtro).filtros

    assert f.titulo == "Filtros y leyenda (2 filtros activos)"
    assert f.numero_de_activos == 2
    assert f.resumen == (
        "Mostrando solo tipo de fuente «Académica» y «Territorial»; metodología «Metodología A» y "
        "«Metodología B»: 3 de 6 estudios del mapa."
    )


def test_la_leyenda_muestra_siempre_lo_ultimo_aplicado() -> None:
    """FR-002-12, FR-002-19: FX-06, con Territorial aplicada, la leyenda cuenta lo que queda: el
    N.º 1 (impacto) ya no está y el N.º 2 y 3 (caso) sí."""
    f = _vista("002_fuentes.xlsx", Filtro(tipos_fuente=frozenset({TERRITORIAL}))).filtros

    assert [(n.nombre, n.numero) for n in f.niveles] == [(IE, 0), (CASO, 2), (INFORME, 0)]
    assert [n.cuenta for n in f.niveles] == [
        "0 estudios en el mapa",
        "2 estudios en el mapa",
        "0 estudios en el mapa",
    ]
    assert _numeros(f.niveles[1].estudios) == [2, 3]


# ---- La leyenda es el control de nivel (FX-06, FX-09, FX-12, FX-02) -----------------------------


def test_la_leyenda_es_el_control_de_nivel_con_muestra_y_cuenta() -> None:
    """P-002-30 · FR-002-12, F-002-4: FX-06, una entrada por nivel con su clase de muestra, su
    cuenta en el mapa y su posición; el campo del control es `nivel`."""
    vista = _vista("002_fuentes.xlsx")
    f = vista.filtros

    assert f.campo_nivel == "nivel"
    assert f.titulo_niveles == "Nivel de evidencia"
    assert [
        (n.nombre, n.clase, n.posicion, n.valor, n.numero, n.cuenta, n.marcado) for n in f.niveles
    ] == [
        (IE, "nivel-1", 0, "0", 1, "1 estudio en el mapa", True),
        (CASO, "nivel-2", 1, "1", 2, "2 estudios en el mapa", True),
        (INFORME, "nivel-3", 2, "2", 0, "0 estudios en el mapa", True),
    ]
    assert vista.niveles == f.niveles  # la leyenda del mapa es el control, no una copia aparte
    assert f.nota_sin_nivel is None  # sin entrada «Sin nivel» no hay nota


def test_p_002_30_la_entrada_sin_nivel_va_al_final_con_su_clase_y_su_nota() -> None:
    """P-002-30 · US-002-4.11, FR-002-12: FX-09, «Sin nivel» con 1 estudio y la nota sobre el
    tablero."""
    f = _vista("002_niveles_sin_nivel.xlsx").filtros

    ultimo = f.niveles[-1]
    assert [n.nombre for n in f.niveles] == [IE, CASO, INFORME, SIN_NIVEL]
    assert (ultimo.clase, ultimo.valor, ultimo.numero, ultimo.cuenta) == (
        "sin-nivel",
        "3",
        1,
        "1 estudio en el mapa",
    )
    assert f.nota_sin_nivel == (
        "En el tablero, «Sin nivel» incluye también los documentos que no son estudios empíricos."
    )


def test_p_002_30_ocultar_un_nivel_deja_contado_al_estudio_sin_nivel() -> None:
    """P-002-30 · US-002-4.11: FX-09 con «Estudio de caso» oculto: «Sin nivel» sigue con su estudio
    y la entrada de caso queda sin marcar y en 0."""
    f = _vista(
        "002_niveles_sin_nivel.xlsx", Filtro(niveles=frozenset({IE, INFORME, SIN_NIVEL}))
    ).filtros

    assert [(n.nombre, n.marcado, n.numero) for n in f.niveles] == [
        (IE, True, 1),
        (CASO, False, 0),
        (INFORME, True, 0),
        (SIN_NIVEL, True, 1),
    ]
    assert f.resumen == (
        "Mostrando solo nivel de evidencia «Evaluación de impacto», «Informe de proyecto» y "
        "«Sin nivel»: 2 de 3 estudios del mapa."
    )


def test_p_002_30_solo_sale_al_ocultar_sin_nivel() -> None:
    """P-002-30 · US-002-4.11: ocultando solo «Sin nivel», el estudio sin nivel sale (2 de 3)."""
    vista = _vista("002_niveles_sin_nivel.xlsx", Filtro(niveles=frozenset({IE, CASO, INFORME})))

    assert [(n.nombre, n.marcado, n.numero) for n in vista.filtros.niveles][-1] == (
        SIN_NIVEL,
        False,
        0,
    )
    assert (vista.estudios.valor, vista.total.valor) == (2, 3)


def test_p_002_34_solo_con_documentos_no_empiricos_la_entrada_cuenta_cero() -> None:
    """P-002-34 · US-002-4.14, FR-002-12: FX-12, «Sin nivel» en la leyenda con 0 estudios en el
    mapa, con su nota; tras ocultarla el mapa sigue con los 2 estudios."""
    antes = _vista("002_no_empiricos.xlsx").filtros
    assert antes.niveles[-1].nombre == SIN_NIVEL
    assert (antes.niveles[-1].numero, antes.niveles[-1].cuenta) == (0, "0 estudios en el mapa")
    assert antes.nota_sin_nivel is not None

    despues = _vista("002_no_empiricos.xlsx", Filtro(niveles=frozenset({IE, CASO, INFORME})))

    assert (despues.estudios.valor, despues.total.valor) == (2, 2)
    assert despues.filtros.niveles[-1].marcado is False
    assert despues.con_filtros is True


def test_sin_estudios_sin_nivel_ni_no_empiricos_no_hay_entrada_ni_nota() -> None:
    """FR-002-12: FX-02, la leyenda trae solo los niveles de la lista."""
    f = _vista("002_niveles_celda.xlsx").filtros

    assert [n.nombre for n in f.niveles] == [IE, CASO, INFORME]
    assert f.nota_sin_nivel is None


def test_p_002_31_un_nivel_no_aplica_ofrece_la_entrada_y_cuenta_su_estudio() -> None:
    """P-002-31 · US-002-4.12: FX-10, la leyenda muestra «Sin nivel» con el estudio del N.º 1."""
    f = _vista("002_no_aplica.xlsx").filtros

    assert f.niveles[-1].nombre == SIN_NIVEL
    assert _numeros(f.niveles[-1].estudios) == [1]


def test_p_002_73_el_nivel_fuera_de_la_lista_esta_en_la_entrada_sin_nivel() -> None:
    """P-002-73 · contrato §9, COR-022: CB-10, el N.º 6 se cuenta en «Sin nivel» de la leyenda."""
    f = _vista("cb10_fuera_de_lista.xlsx").filtros

    assert [(n.nombre, _numeros(n.estudios)) for n in f.niveles] == [
        (IE, [2]),
        (CASO, [3]),
        (INFORME, [4]),
        (SIN_NIVEL, [6]),
    ]


def test_un_nivel_nuevo_del_archivo_es_una_entrada_mas_con_su_clase_derivada() -> None:
    """NFR-000-06 · P-002-13: FX-16, el quinto nivel es una entrada del control sin tocar código."""
    f = _vista("002_nivel_nuevo.xlsx").filtros

    assert [(n.nombre, n.clase) for n in f.niveles][-1] == (
        "Evaluación cualitativa sintética",
        "nivel-derivado-1",
    )
    assert [n.valor for n in f.niveles] == ["0", "1", "2", "3", "4"]


# ---- Sin opciones de lista: los valores presentes (FX-13) ---------------------------------------


def test_sin_lista_el_control_ofrece_los_valores_presentes_en_su_orden() -> None:
    """P-002-28 · US-002-4.9: FX-13, el control de tipo de fuente ofrece los presentes."""
    f = _vista("002_fuente_sin_lista.xlsx").filtros

    assert [(o.valor, o.rotulo) for o in f.tipo_fuente.opciones] == [
        ("0", "Territorial"),
        ("1", "Académica"),
        ("2", "Comunitaria"),
    ]


# ---- Mapa vacío por filtros (P-002-22) ----------------------------------------------------------


def test_p_002_22_con_cero_de_n_el_modelo_trae_el_mensaje_que_orienta_a_quitar_el_filtro() -> None:
    """P-002-22 · FR-002-14: FX-06, solo Institucional → «0 de 3», rótulo con filtros y mensaje."""
    vista = _vista("002_fuentes.xlsx", Filtro(tipos_fuente=frozenset({"Institucional"})))

    assert (vista.estudios.valor, vista.total.valor) == (0, 3)
    assert vista.filtros.resumen == (
        "Mostrando solo tipo de fuente «Institucional»: 0 de 3 estudios del mapa."
    )
    assert vista.aviso_filtros_sin_estudios == (
        "Ningún estudio del mapa cumple los filtros activos. Para volver a ver los estudios, "
        "pulse «Restablecer» o cambie la selección y pulse «Actualizar vista»."
    )
    assert (
        vista.aviso_sin_estudios is None
    )  # el mapa tiene estudios: es el filtro quien los deja fuera
    rotulos = {c.rotulo for fila in vista.filas for c in fila.celdas}
    assert rotulos == {"ningún estudio registrado con los filtros activos"}


def test_el_mensaje_de_mapa_vacio_por_filtros_solo_sale_con_filtros_y_estudios_en_el_mapa() -> None:
    """P-002-22 · E5: sin filtros, o sin ningún estudio en el mapa, el mensaje no aparece."""
    assert _vista("002_fuentes.xlsx").aviso_filtros_sin_estudios is None
    assert (
        _vista(
            "002_fuentes.xlsx", Filtro(tipos_fuente=frozenset({TERRITORIAL}))
        ).aviso_filtros_sin_estudios
        is None
    )
    sin_estudios = _vista("002_sin_estudios.xlsx", Filtro(tipos_fuente=frozenset({TERRITORIAL})))
    assert sin_estudios.aviso_filtros_sin_estudios is None
    assert sin_estudios.aviso_sin_estudios is not None  # E5


def test_con_filtros_activos_ningun_texto_del_modelo_dice_brecha() -> None:
    """P-002-21 · FR-002-14: FX-06 con Territorial: ningún texto del modelo dice «brecha»."""
    vista = _vista("002_fuentes.xlsx", Filtro(tipos_fuente=frozenset({TERRITORIAL})))
    f = vista.filtros
    textos = [
        vista.muestra_vacio,
        vista.rotulo_vacio,
        f.titulo,
        f.resumen,
        f.texto_e6,
        f.boton_actualizar,
        f.boton_restablecer,
        *(c.rotulo or "" for fila in vista.filas for c in fila.celdas),
        *(c.etiqueta for fila in vista.filas for c in fila.celdas),
        *(n.cuenta for n in f.niveles),
    ]

    assert all("brecha" not in t.lower() for t in textos)
    assert vista.rotulo_vacio == "ningún estudio registrado con los filtros activos"
