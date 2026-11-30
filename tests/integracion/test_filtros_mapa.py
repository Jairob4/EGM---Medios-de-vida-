"""Plan 002, Fase 4, historia 4 (T-002-18): filtrar el mapa de punta a punta, por las rutas.

Pruebas P-002-20, P-002-21, P-002-22, P-002-26, P-002-27, P-002-34, P-002-36 y P-002-73, más las del
contrato de las rutas «Actualizar vista» y «Restablecer» (T-002-23). Cada una se escribió en dos
capas, como las del mapa (`test_mapa.py`, `test_ruta_mapa.py`):

- la de la RUTA y el MODELO DE VISTA: `POST /filtros/actualizar` y `POST /filtros/restablecer` con
  el formulario que dibujará la plantilla de filtros, y lo que la ruta entrega a la plantilla
  (`vista`, con su `VistaFiltros`) y guarda en la sesión. Se leen con una plantilla de prueba que se
  antepone a la real (`ChoiceLoader`) y vuelca el modelo; así no dependen de `disenador-front`;
- la de la PÁGINA REAL (`mapa.html`): lo que ya dibuja hoy (las cifras y los rótulos de los cajones)
  corre en verde, igual que lo que exige el bloque «Filtros y leyenda» (resumen visible, botones,
  texto de E6, mensaje de mapa vacío), que llegó con T-002-24 (`app/plantillas/_filtros.html`).

Contrato del formulario (lo fija M17 y lo usa la plantilla): casillas `fuente`, `metodologia` y
`nivel` con la POSICIÓN de cada opción en su control (texto de un número entero, de 0 en adelante;
nunca el texto de la matriz) y campos `desde` y `hasta` con el año. Una casilla sin marcar no viaja:
lo que no llega es lo que no está marcado. Los esperados están escritos a mano a partir de los
docstrings de FX-06, FX-07 y FX-12 (`tests/constructor.py`), de CB-10 (plan 001), de `flujos.md`
(F-002-4, E6) y del contrato de datos §5 y §9; ninguno sale de ejecutar el código bajo prueba.
"""

import json
from typing import Any

from jinja2 import ChoiceLoader, DictLoader

from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import SIN_NIVEL
from tests import ayudas_web as web

RUTA_ACTUALIZAR = "/filtros/actualizar"
RUTA_RESTABLECER = "/filtros/restablecer"
RUTA_DEL_MAPA = "/vista/resultado"

FX06 = "002_fuentes.xlsx"
FX07 = "002_fuentes_metodologias.xlsx"
FX12 = "002_no_empiricos.xlsx"
CB10 = "cb10_fuera_de_lista.xlsx"

A, B, C, D = "Intervención A", "Intervención B", "Intervención C", "Intervención D"
D1, D2, D3, D4, D5 = (f"Dimensión {n}" for n in range(1, 6))
IE = "Evaluación de impacto"
CASO = "Estudio de caso"
INFORME = "Informe de proyecto"


# ---- Ayudas ------------------------------------------------------------------------------------


def _volcar(vista: Any) -> str:
    """El modelo de vista del mapa, en JSON, para que la plantilla de prueba lo entregue."""
    return json.dumps(
        {
            "estudios": vista.estudios.valor,
            "total": vista.total.valor,
            "con_filtros": vista.con_filtros,
            "titulo": vista.filtros.titulo,
            "activos": vista.filtros.numero_de_activos,
            "resumen": vista.filtros.resumen,
            "vacio": vista.aviso_filtros_sin_estudios,
            "niveles": [[n.nombre, n.numero, n.marcado] for n in vista.niveles],
            "fuentes": [[o.rotulo, o.marcada] for o in vista.filtros.tipo_fuente.opciones],
            "metodologias": [[o.rotulo, o.marcada] for o in vista.filtros.metodologia.opciones],
            "celdas": {
                f"{c.intervencion}|{c.dimension}": [int(r.numero or 0) for r in c.estudios.filas]
                for f in vista.filas
                for c in f.celdas
                if c.numero
            },
            "rotulos_vacios": sorted({c.rotulo for f in vista.filas for c in f.celdas if c.vacia}),
        },
        ensure_ascii=False,
    )


def _app_con_volcado() -> Any:
    app = web.crear_app()
    entorno = app.state.servicios.plantillas
    entorno.globals["volcar"] = _volcar
    entorno.loader = ChoiceLoader(
        [DictLoader({"mapa.html": "{{ volcar(vista) | safe }}"}), entorno.loader]
    )
    return app


def _abrir(fixture: str, app: Any | None = None) -> tuple[Any, Any, str]:
    """Una app y un cliente con `fixture` cargado: (app, cliente, ficha)."""
    app = app if app is not None else _app_con_volcado()
    cliente = web.cliente_de(app)
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(fixture), fixture))
    assert ficha
    return app, cliente, ficha


def _formulario(
    *,
    fuente: list[int] | None = None,
    metodologia: list[int] | None = None,
    nivel: list[int] | None = None,
    anios: tuple[int, int] | None = None,
) -> dict[str, list[str]]:
    """El formulario de «Actualizar vista»: posiciones marcadas y, si hay, el rango de años."""
    campos: dict[str, list[str]] = {
        "fuente": [str(p) for p in fuente or []],
        "metodologia": [str(p) for p in metodologia or []],
        "nivel": [str(p) for p in nivel or []],
    }
    if anios is not None:
        campos["desde"] = [str(anios[0])]
        campos["hasta"] = [str(anios[1])]
    return {k: v for k, v in campos.items() if v}


def _actualizar(cliente: Any, ficha: str, formulario: dict[str, list[str]]) -> Any:
    return cliente.post(RUTA_ACTUALIZAR, data=formulario, headers={web.CAB_SESION: ficha})


def _restablecer(cliente: Any, ficha: str) -> Any:
    return cliente.post(RUTA_RESTABLECER, headers={web.CAB_SESION: ficha})


def _modelo(respuesta: Any) -> dict[str, Any]:
    assert respuesta.status_code == 200, respuesta.text
    return dict(json.loads(respuesta.text))


def _filtro_de_la_sesion(app: Any, ficha: str) -> Filtro:
    sesion = app.state.servicios.almacen.obtener(ficha)
    assert sesion is not None
    filtro = sesion.filtro
    assert isinstance(filtro, Filtro)
    return filtro


def _pagina_real_tras(cliente: Any, ficha: str, formulario: dict[str, list[str]]) -> str:
    """El HTML de la respuesta de «Actualizar vista» con la plantilla real del mapa."""
    respuesta = _actualizar(cliente, ficha, formulario)
    assert respuesta.status_code == 200
    return str(respuesta.text)


# FX-06 (`002_fuentes.xlsx`): tipo de fuente = Académica (0), Institucional (1), Territorial (2);
# metodologías = A, B, C (0, 1, 2); niveles = impacto, caso, informe (0, 1, 2); años: solo 2020.
FX06_TODO = {"metodologia": [0, 1, 2], "nivel": [0, 1, 2], "anios": (2020, 2020)}


# ---- P-002-20: solo Territorial y «Actualizar vista» (FX-06) -------------------------------------


def test_p_002_20_solo_territorial_recuenta_2_estudios_de_3_y_el_filtro_queda_visible() -> None:
    """P-002-20 · US-002-4.1, FR-002-09, FR-002-13: FX-06, el N.º 2 y el 3 son Territorial."""
    app, cliente, ficha = _abrir(FX06)

    respuesta = _actualizar(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))

    modelo = _modelo(respuesta)
    assert (modelo["estudios"], modelo["total"]) == (2, 3)
    assert modelo["con_filtros"] is True
    assert modelo["activos"] == 1
    assert modelo["titulo"] == "Filtros y leyenda (1 filtro activo)"
    assert (
        modelo["resumen"]
        == "Mostrando solo tipo de fuente «Territorial»: 2 de 3 estudios del mapa."
    )
    assert modelo["fuentes"] == [
        ["Académica", False],
        ["Institucional", False],
        ["Territorial", True],
    ]
    assert modelo["celdas"] == {f"{B}|{D2}": [2], f"{C}|{D3}": [3]}  # el N.º 1 ya no cuenta
    assert _filtro_de_la_sesion(app, ficha) == Filtro(tipos_fuente=frozenset({"Territorial"}))


def test_p_002_20_la_respuesta_es_el_mapa_para_colocar_en_el_contenido() -> None:
    """P-002-20 · ADR-003 punto 2: una sola respuesta con el mapa, sin caché, para `#contenido`."""
    _, cliente, ficha = _abrir(FX06)

    respuesta = _actualizar(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))

    assert respuesta.status_code == 200
    assert respuesta.headers["X-EGM-Destino"] == "contenido"
    assert respuesta.headers["Cache-Control"] == "no-store"
    assert respuesta.headers["content-type"].startswith("text/html")


def test_p_002_20_la_pagina_real_cuenta_2_estudios_en_los_cajones() -> None:
    """P-002-20 · SC-002-01: con la plantilla real, el N.º 2 y el N.º 3 siguen en sus cajones."""
    _, cliente, ficha = _abrir(FX06, web.crear_app())

    html = _pagina_real_tras(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))

    assert f"{B} por {D2}: 1 estudio, de estudio de caso" in html
    assert f"{C} por {D3}: 1 estudio, de estudio de caso" in html
    assert f"{A} por {D1}: ningún estudio registrado con los filtros activos" in html


def test_p_002_20_la_pagina_real_muestra_el_resumen_con_2_de_3() -> None:
    """P-002-20 · FR-002-13: el filtro visible en el resumen y «2 de 3» (plantilla de filtros)."""
    _, cliente, ficha = _abrir(FX06, web.crear_app())

    html = _pagina_real_tras(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))

    texto = web.texto_visible(html)
    assert "Mostrando solo tipo de fuente «Territorial»: 2 de 3 estudios del mapa." in texto
    assert "Filtros y leyenda (1 filtro activo)" in texto


# ---- P-002-21: celda en 0 por el filtro, nunca «brecha» (FX-06) ----------------------------------


def test_p_002_21_una_celda_que_el_filtro_deja_en_cero_usa_el_rotulo_con_filtros() -> None:
    """P-002-21 · US-002-4.2, FR-002-14: FX-06, (A, Dimensión 1) tenía el N.º 1 y queda en 0."""
    _, cliente, ficha = _abrir(FX06)
    antes = _modelo(web.resultado(cliente, ficha))
    assert antes["celdas"][f"{A}|{D1}"] == [1]
    assert antes["rotulos_vacios"] == ["ningún estudio registrado"]

    despues = _modelo(_actualizar(cliente, ficha, _formulario(fuente=[2], **FX06_TODO)))

    assert f"{A}|{D1}" not in despues["celdas"]
    assert despues["rotulos_vacios"] == ["ningún estudio registrado con los filtros activos"]


def test_p_002_21_la_pagina_con_el_filtro_activo_no_dice_brecha() -> None:
    """P-002-21 · FR-002-14: con el filtro activo ninguna parte de la página dice «brecha»; sin él,
    la muestra del cajón vacío sí habla de una brecha provisional (la prueba distingue ambos)."""
    _, cliente, ficha = _abrir(FX06, web.crear_app())
    sin_filtro = str(web.resultado(cliente, ficha).text)
    assert "brecha provisional" in web.texto_visible(sin_filtro)

    con_filtro = _pagina_real_tras(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))

    assert "brecha" not in con_filtro.lower()
    assert "brecha" not in web.texto_visible(con_filtro).lower()


# ---- P-002-22: «0 de N» (FX-06) ------------------------------------------------------------------


def test_p_002_22_solo_institucional_da_0_de_3_y_el_rotulo_con_filtros_en_todas_las_celdas() -> (
    None
):
    """P-002-22 · caso borde «0 de N»: FX-06, ningún estudio es Institucional; 48 celdas en 0."""
    app, cliente, ficha = _abrir(FX06)

    modelo = _modelo(_actualizar(cliente, ficha, _formulario(fuente=[1], **FX06_TODO)))

    assert (modelo["estudios"], modelo["total"]) == (0, 3)
    assert modelo["resumen"] == (
        "Mostrando solo tipo de fuente «Institucional»: 0 de 3 estudios del mapa."
    )
    assert modelo["celdas"] == {}
    assert modelo["rotulos_vacios"] == ["ningún estudio registrado con los filtros activos"]
    assert modelo["vacio"] == (
        "Ningún estudio del mapa cumple los filtros activos. Para volver a ver los estudios, "
        "pulse «Restablecer» o cambie la selección y pulse «Actualizar vista»."
    )
    assert _filtro_de_la_sesion(app, ficha) == Filtro(tipos_fuente=frozenset({"Institucional"}))


def test_p_002_22_la_pagina_real_rotula_las_48_celdas_con_los_filtros_activos() -> None:
    """P-002-22 · FR-002-14: 6 intervenciones × 8 dimensiones, todas «con los filtros activos»."""
    _, cliente, ficha = _abrir(FX06, web.crear_app())

    html = _pagina_real_tras(cliente, ficha, _formulario(fuente=[1], **FX06_TODO))

    assert html.count("ningún estudio registrado con los filtros activos") >= 48
    assert "brecha" not in html.lower()


def test_p_002_22_la_pagina_real_muestra_0_de_3_y_el_mensaje_que_orienta() -> None:
    """P-002-22 · FR-002-13: la página dice «0 de 3» y orienta a quitar el filtro."""
    _, cliente, ficha = _abrir(FX06, web.crear_app())

    texto = web.texto_visible(
        _pagina_real_tras(cliente, ficha, _formulario(fuente=[1], **FX06_TODO))
    )

    assert "0 de 3 estudios del mapa" in texto
    assert "pulse «Restablecer» o cambie la selección y pulse «Actualizar vista»" in texto


# ---- P-002-26: «Restablecer» (FX-06) -------------------------------------------------------------


def test_p_002_26_restablecer_deja_la_sesion_sin_filtro_y_el_mapa_sin_filtrar() -> None:
    """P-002-26 · US-002-4.6, FR-002-18, FR-002-19: FX-06, sin pasar por «Actualizar vista»."""
    app, cliente, ficha = _abrir(FX06)
    _actualizar(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))
    assert _filtro_de_la_sesion(app, ficha) != SIN_FILTRO

    respuesta = _restablecer(cliente, ficha)

    modelo = _modelo(respuesta)
    assert _filtro_de_la_sesion(app, ficha) == SIN_FILTRO
    assert (modelo["estudios"], modelo["total"]) == (3, 3)
    assert modelo["con_filtros"] is False
    assert modelo["activos"] == 0
    assert modelo["titulo"] == "Filtros y leyenda (ningún filtro activo)"
    assert modelo["resumen"] == "Ningún filtro activo: el mapa muestra todos los estudios."
    assert "de 3" not in modelo["resumen"]  # sin «n de N»
    assert modelo["fuentes"] == [
        ["Académica", True],
        ["Institucional", True],
        ["Territorial", True],
    ]
    assert [m for _, m in modelo["metodologias"]] == [True, True, True]
    assert [m for _, _, m in modelo["niveles"]] == [True, True, True]
    assert modelo["celdas"] == {f"{A}|{D1}": [1], f"{B}|{D2}": [2], f"{C}|{D3}": [3]}
    assert modelo["rotulos_vacios"] == ["ningún estudio registrado"]
    assert respuesta.headers["X-EGM-Destino"] == "contenido"


def test_p_002_26_restablecer_no_necesita_formulario_ni_controles_marcados() -> None:
    """P-002-26 · FR-002-19: «Restablecer» es inmediato; sirve aunque el cuerpo venga vacío o con
    selecciones sin aplicar."""
    app, cliente, ficha = _abrir(FX06)
    _actualizar(cliente, ficha, _formulario(fuente=[1], **FX06_TODO))

    sin_cuerpo = _restablecer(cliente, ficha)
    assert _modelo(sin_cuerpo)["estudios"] == 3

    _actualizar(cliente, ficha, _formulario(fuente=[1], **FX06_TODO))
    con_selecciones = cliente.post(
        RUTA_RESTABLECER, data={"fuente": ["0"]}, headers={web.CAB_SESION: ficha}
    )
    assert _modelo(con_selecciones)["estudios"] == 3
    assert _filtro_de_la_sesion(app, ficha) == SIN_FILTRO


def test_p_002_26_restablecer_sin_filtros_activos_tambien_responde_con_el_mapa() -> None:
    """P-002-26: pulsarlo sin filtros no falla ni cambia nada."""
    app, cliente, ficha = _abrir(FX06)

    modelo = _modelo(_restablecer(cliente, ficha))

    assert (modelo["estudios"], modelo["total"]) == (3, 3)
    assert _filtro_de_la_sesion(app, ficha) == SIN_FILTRO


# ---- P-002-27: varios valores en un filtro (FX-07) -----------------------------------------------


def test_p_002_27_academica_y_territorial_cuenta_con_cualquiera_de_las_dos() -> None:
    """P-002-27 · US-002-4.8, FR-002-11: FX-07, N.º 1, 2, 5 y 6 (4 de 6); el 3 y el 4 son
    Institucional."""
    _, cliente, ficha = _abrir(FX07)

    modelo = _modelo(
        _actualizar(
            cliente,
            ficha,
            _formulario(fuente=[0, 2], metodologia=[0, 1, 2], nivel=[0, 1, 2], anios=(2020, 2020)),
        )
    )

    assert (modelo["estudios"], modelo["total"]) == (4, 6)
    assert modelo["celdas"] == {f"{A}|{D1}": [1, 6], f"{A}|{D2}": [2], f"{A}|{D3}": [5]}
    assert modelo["resumen"] == (
        "Mostrando solo tipo de fuente «Académica» y «Territorial»: 4 de 6 estudios del mapa."
    )


def test_p_002_27_luego_dos_metodologias_cuenta_solo_los_que_ademas_tienen_una_de_ellas() -> None:
    """P-002-27 · US-002-4.8: se agregan Metodología A y B: quedan el N.º 1, 2 y 5 (3 de 6)."""
    app, cliente, ficha = _abrir(FX07)
    base = {"nivel": [0, 1, 2], "anios": (2020, 2020)}
    _actualizar(cliente, ficha, _formulario(fuente=[0, 2], metodologia=[0, 1, 2], **base))

    modelo = _modelo(
        _actualizar(cliente, ficha, _formulario(fuente=[0, 2], metodologia=[0, 1], **base))
    )

    assert (modelo["estudios"], modelo["total"]) == (3, 6)
    assert modelo["celdas"] == {f"{A}|{D1}": [1], f"{A}|{D2}": [2], f"{A}|{D3}": [5]}
    assert modelo["activos"] == 2
    assert modelo["titulo"] == "Filtros y leyenda (2 filtros activos)"
    assert modelo["resumen"] == (
        "Mostrando solo tipo de fuente «Académica» y «Territorial»; metodología «Metodología A» y "
        "«Metodología B»: 3 de 6 estudios del mapa."
    )
    assert _filtro_de_la_sesion(app, ficha) == Filtro(
        tipos_fuente=frozenset({"Académica", "Territorial"}),
        metodologias=frozenset({"Metodología A", "Metodología B"}),
    )


def test_p_002_27_cada_aplicacion_reemplaza_a_la_anterior() -> None:
    """P-002-27 · FR-002-19: lo aplicado es el último formulario, no la suma de los anteriores."""
    app, cliente, ficha = _abrir(FX07)
    base = {"metodologia": [0, 1, 2], "nivel": [0, 1, 2], "anios": (2020, 2020)}
    _actualizar(cliente, ficha, _formulario(fuente=[0], **base))

    modelo = _modelo(_actualizar(cliente, ficha, _formulario(fuente=[1], **base)))

    assert modelo["celdas"] == {f"{A}|{D1}": [3], f"{A}|{D2}": [4]}  # solo Institucional: N.º 3 y 4
    assert modelo["estudios"] == 2


# ---- P-002-34: «Sin nivel» solo por documentos no empíricos (FX-12) ------------------------------


def test_p_002_34_la_leyenda_muestra_sin_nivel_con_0_y_ocultarla_no_saca_estudios() -> None:
    """P-002-34 · US-002-4.14, FR-002-12 (parte del mapa): FX-12, dos estudios de caso y un
    documento teórico. «Sin nivel» está en la leyenda con 0 estudios; al ocultarla el mapa sigue
    con los 2 estudios. La cifra «2 de 3» de documentos del tablero es de P-003-58."""
    _, cliente, ficha = _abrir(FX12)

    antes = _modelo(web.resultado(cliente, ficha))
    assert antes["niveles"] == [
        [IE, 0, True],
        [CASO, 2, True],
        [INFORME, 0, True],
        [SIN_NIVEL, 0, True],
    ]
    assert (antes["estudios"], antes["total"]) == (2, 2)

    # Se oculta «Sin nivel» (posición 3) y se aplica; los demás controles, completos.
    despues = _modelo(
        _actualizar(
            cliente,
            ficha,
            _formulario(
                fuente=[0, 1, 2], metodologia=[0, 1, 2], nivel=[0, 1, 2], anios=(2018, 2020)
            ),
        )
    )

    assert despues["niveles"] == [
        [IE, 0, True],
        [CASO, 2, True],
        [INFORME, 0, True],
        [SIN_NIVEL, 0, False],
    ]
    assert (despues["estudios"], despues["total"]) == (2, 2)
    assert despues["celdas"] == {f"{A}|{D1}": [1, 2]}
    assert despues["con_filtros"] is True  # el control de nivel deja fuera una opción


# ---- P-002-36: una carga nueva deja el mapa sin filtros (FX-06 y FX-07) --------------------------


def test_p_002_36_una_carga_nueva_valida_deja_el_mapa_del_archivo_nuevo_sin_filtros() -> None:
    """P-002-36 · US-001-4.10 (parte del mapa), FR-001-29, NC-P002-1: con un filtro aplicado sobre
    FX-06, cargar FX-07 deja el mapa de FX-07 (6 estudios) sin ningún filtro activo."""
    app, cliente, ficha = _abrir(FX06)
    _actualizar(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))
    assert _filtro_de_la_sesion(app, ficha) != SIN_FILTRO

    carga = web.cargar(cliente, web.fixture(FX07), FX07, ficha)

    modelo = _modelo(carga)
    assert (modelo["estudios"], modelo["total"]) == (6, 6)
    assert modelo["con_filtros"] is False
    assert modelo["activos"] == 0
    assert modelo["celdas"] == {
        f"{A}|{D1}": [1, 3, 6],
        f"{A}|{D2}": [2, 4],
        f"{A}|{D3}": [5],
    }
    assert _filtro_de_la_sesion(app, ficha) == SIN_FILTRO
    de_nuevo = _modelo(web.resultado(cliente, ficha))
    assert (de_nuevo["estudios"], de_nuevo["total"], de_nuevo["con_filtros"]) == (6, 6, False)


def test_p_002_36_una_carga_rechazada_conserva_el_filtro_aplicado() -> None:
    """P-002-36 · FR-001-29: un archivo que no se puede abrir no toca la matriz ni su filtro."""
    app, cliente, ficha = _abrir(FX06)
    _actualizar(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))

    rechazo = web.cargar(cliente, b"no es un libro de Excel", "cb16_otro_tipo.txt", ficha)

    assert rechazo.status_code == 422
    assert _filtro_de_la_sesion(app, ficha) == Filtro(tipos_fuente=frozenset({"Territorial"}))


# ---- P-002-73: un nivel fuera de la lista es «Sin nivel» en todo el sistema (CB-10) --------------

# CB-10 = `base_valida` (N.º 1 teórico, 2 a 4 empíricos del mapa, 5 normativo) más el N.º 6, un
# empírico de la intervención D, dimensión 5, con nivel «Nivel fuera de lista». Por documento del
# mapa (escrito a mano): N.º → (intervenciones, dimensiones, nivel que se lee).
CB10_MAPA = {
    2: ({A, B}, {D1, D2}, IE),
    3: ({C}, {D3, D4}, CASO),
    4: ({A}, {D1}, INFORME),
    6: ({D}, {D5}, SIN_NIVEL),  # «Nivel fuera de lista» se lee como «Sin nivel» (contrato §9)
}
CB10_ANIOS = (2010, 2022)  # años de los documentos: 2015, 2019, 2021, 2022, 2010 y 2020
CB10_NIVELES = [IE, CASO, INFORME, SIN_NIVEL]


def _esperado_cb10(marcados: set[str]) -> tuple[set[int], dict[str, list[int]]]:
    """$n$ y $S_\\varphi(i,j)$ del contrato §5 y §9 sobre CB10_MAPA con esos niveles marcados."""
    pasan = {n for n, (_, _, nivel) in CB10_MAPA.items() if nivel in marcados}
    celdas: dict[str, list[int]] = {}
    for n in sorted(pasan):
        intervenciones, dimensiones, _ = CB10_MAPA[n]
        for i in sorted(intervenciones):
            for j in sorted(dimensiones):
                celdas.setdefault(f"{i}|{j}", []).append(n)
    return pasan, celdas


def _con_niveles(cliente: Any, ficha: str, posiciones: list[int]) -> dict[str, Any]:
    formulario = _formulario(
        fuente=[0, 1, 2], metodologia=[0, 1, 2], nivel=posiciones, anios=CB10_ANIOS
    )
    return _modelo(_actualizar(cliente, ficha, formulario))


def test_p_002_73_el_nivel_fuera_de_lista_esta_en_sin_nivel_en_el_mapa_y_en_la_leyenda() -> None:
    """P-002-73 · US-002-4.11, FR-002-12, contrato §9 (COR-022): CB-10, el N.º 6 cuenta en «Sin
    nivel» y la entrada está en la leyenda y en las opciones del control."""
    app, cliente, ficha = _abrir(CB10)

    modelo = _modelo(web.resultado(cliente, ficha))

    assert [n for n, _, _ in modelo["niveles"]] == CB10_NIVELES
    assert [(nombre, numero) for nombre, numero, _ in modelo["niveles"]] == [
        (IE, 1),
        (CASO, 1),
        (INFORME, 1),
        (SIN_NIVEL, 1),
    ]
    assert (modelo["estudios"], modelo["total"]) == (4, 4)
    sesion = app.state.servicios.almacen.obtener(ficha)
    del_nivel = [a for a in sesion.resultado.advertencias if a.columna == "Nivel de evidencia"]
    assert [a.valor for a in del_nivel] == ["Nivel fuera de lista"]  # la advertencia lo conserva


def test_p_002_73_ocultar_solo_informe_de_proyecto_deja_el_n_6_en_el_mapa_y_en_n_de_n() -> None:
    """P-002-73 · SC-002-03: quedan los demás niveles y «Sin nivel»: 3 de 4, con el N.º 6."""
    app, cliente, ficha = _abrir(CB10)
    marcados = {IE, CASO, SIN_NIVEL}
    pasan, celdas = _esperado_cb10(marcados)
    assert pasan == {2, 3, 6}  # el N.º 4 es el de Informe de proyecto

    modelo = _con_niveles(cliente, ficha, [0, 1, 3])

    assert (modelo["estudios"], modelo["total"]) == (len(pasan), 4)
    assert modelo["celdas"] == celdas
    assert modelo["celdas"][f"{D}|{D5}"] == [6]
    assert modelo["niveles"] == [
        [IE, 1, True],
        [CASO, 1, True],
        [INFORME, 0, False],
        [SIN_NIVEL, 1, True],
    ]
    assert "3 de 4 estudios del mapa" in modelo["resumen"]
    assert _filtro_de_la_sesion(app, ficha) == Filtro(niveles=frozenset(marcados))


def test_p_002_73_al_ocultar_sin_nivel_el_n_6_sale() -> None:
    """P-002-73 · US-002-4.11: ocultando «Sin nivel» (y no el resto) el N.º 6 sale: 3 de 4."""
    app, cliente, ficha = _abrir(CB10)
    marcados = {IE, CASO, INFORME}
    pasan, celdas = _esperado_cb10(marcados)
    assert pasan == {2, 3, 4}

    modelo = _con_niveles(cliente, ficha, [0, 1, 2])

    assert (modelo["estudios"], modelo["total"]) == (len(pasan), 4)
    assert modelo["celdas"] == celdas
    assert f"{D}|{D5}" not in modelo["celdas"]
    assert modelo["niveles"][3] == [SIN_NIVEL, 0, False]
    assert "3 de 4 estudios del mapa" in modelo["resumen"]
    assert _filtro_de_la_sesion(app, ficha) == Filtro(niveles=frozenset(marcados))


def test_p_002_73_con_todo_marcado_el_n_6_sigue_y_no_hay_filtro() -> None:
    """P-002-73 · FR-002-19: marcar los cuatro niveles no activa el control; el N.º 6 se cuenta."""
    app, cliente, ficha = _abrir(CB10)

    modelo = _con_niveles(cliente, ficha, [0, 1, 2, 3])

    assert modelo["con_filtros"] is False
    assert (modelo["estudios"], modelo["total"]) == (4, 4)
    assert _filtro_de_la_sesion(app, ficha) == SIN_FILTRO


# ---- Contrato de las rutas (T-002-23) ------------------------------------------------------------


def test_los_valores_se_envian_por_posicion_y_el_texto_de_la_matriz_no_selecciona_nada() -> None:
    """T-002-23, NFR-000-17, FR-002-09 (regla de M14, como P-002-47): la URL y el formulario llevan
    posiciones; un texto de la matriz en lugar de una posición no se lee como selección (el
    control queda sin nada marcado)."""
    app, cliente, ficha = _abrir(FX06)
    formulario = {
        "fuente": ["Territorial"],
        "metodologia": ["0", "1", "2"],
        "nivel": ["0", "1", "2"],
    }

    modelo = _modelo(_actualizar(cliente, ficha, formulario))

    assert modelo["estudios"] == 0
    assert modelo["fuentes"] == [
        ["Académica", False],
        ["Institucional", False],
        ["Territorial", False],
    ]
    assert _filtro_de_la_sesion(app, ficha) == Filtro(tipos_fuente=frozenset())


def test_una_posicion_fuera_de_rango_o_repetida_no_rompe_nada() -> None:
    """T-002-23, FR-002-09, FR-002-11 (sin escenario P propio): posiciones inexistentes, negativas,
    repetidas o ilegibles se ignoran."""
    app, cliente, ficha = _abrir(FX06)
    formulario = {
        "fuente": ["2", "2", "9", "-1", "x", ""],
        "metodologia": ["0", "1", "2"],
        "nivel": ["0", "1", "2"],
        "desde": ["no es un año"],
        "hasta": ["2020"],
    }

    modelo = _modelo(_actualizar(cliente, ficha, formulario))

    assert (modelo["estudios"], modelo["total"]) == (2, 3)
    assert _filtro_de_la_sesion(app, ficha) == Filtro(tipos_fuente=frozenset({"Territorial"}))


def test_los_anios_se_aplican_y_un_rango_que_cubre_la_matriz_no_activa_el_control() -> None:
    """T-002-23, FR-002-10: `desde` y `hasta` con el año; el rango completo no activa el control."""
    app, cliente, ficha = _abrir("002_anios.xlsx")
    todo = {"fuente": ["0", "1", "2"], "metodologia": ["0", "1", "2"], "nivel": ["0", "1", "2"]}

    con_rango = _modelo(_actualizar(cliente, ficha, todo | {"desde": ["2012"], "hasta": ["2020"]}))
    assert (con_rango["estudios"], con_rango["total"]) == (2, 4)
    assert _filtro_de_la_sesion(app, ficha) == Filtro(anios=(2012, 2020))

    completo = _modelo(_actualizar(cliente, ficha, todo | {"desde": ["2010"], "hasta": ["2020"]}))
    assert (completo["estudios"], completo["total"], completo["con_filtros"]) == (4, 4, False)
    assert _filtro_de_la_sesion(app, ficha) == SIN_FILTRO


def test_las_rutas_son_solo_post_y_no_llevan_texto_de_la_matriz() -> None:
    """T-002-23, NFR-000-17: dos rutas fijas, por envío de formulario (POST), sin parámetros."""
    app = _app_con_volcado()
    rutas = {getattr(r, "path", ""): getattr(r, "methods", set()) for r in app.routes}

    assert rutas[RUTA_ACTUALIZAR] == {"POST"}
    assert rutas[RUTA_RESTABLECER] == {"POST"}
    cliente = web.cliente_de(app)
    assert cliente.get(RUTA_ACTUALIZAR).status_code == 405
    assert cliente.get(RUTA_RESTABLECER).status_code == 405


def test_sin_sesion_las_rutas_llevan_a_la_carga_y_no_muestran_cifras() -> None:
    """T-002-23, E8 de flujos.md (US-001-5.1, FR-001-28; sin escenario P propio): sin ficha o con
    una ficha que no abre nada, la vista de carga sin cifras."""
    cliente = web.cliente_de(_app_con_volcado())

    for respuesta in (
        cliente.post(RUTA_ACTUALIZAR, data=_formulario(fuente=[0])),
        cliente.post(RUTA_RESTABLECER),
        cliente.post(
            RUTA_ACTUALIZAR, data=_formulario(fuente=[0]), headers={web.CAB_SESION: "x" * 43}
        ),
        cliente.post(RUTA_RESTABLECER, headers={web.CAB_SESION: "x" * 43}),
    ):
        assert respuesta.status_code == 200
        assert "Cargue la matriz bibliográfica" in web.texto_visible(respuesta.text)
        assert not web.hay_resultados(web.texto_visible(respuesta.text))


def test_cada_sesion_guarda_su_propio_filtro() -> None:
    """T-002-23, FR-002-15: dos sesiones no comparten el filtro aplicado."""
    app = _app_con_volcado()
    cliente_a = web.cliente_de(app)
    cliente_b = web.cliente_de(app)
    ficha_a = web.ficha_de(web.cargar(cliente_a, web.fixture(FX06), FX06))
    ficha_b = web.ficha_de(web.cargar(cliente_b, web.fixture(FX06), FX06))

    _actualizar(cliente_a, ficha_a, _formulario(fuente=[2], **FX06_TODO))

    assert _filtro_de_la_sesion(app, ficha_a) == Filtro(tipos_fuente=frozenset({"Territorial"}))
    assert _filtro_de_la_sesion(app, ficha_b) == SIN_FILTRO
    assert _modelo(web.resultado(cliente_b, ficha_b))["estudios"] == 3


def test_el_filtro_aplicado_se_conserva_al_recargar_el_mapa() -> None:
    """T-002-23, FR-002-15: tras aplicar, `GET /vista/resultado` dibuja lo último aplicado."""
    _, cliente, ficha = _abrir(FX06)
    _actualizar(cliente, ficha, _formulario(fuente=[2], **FX06_TODO))

    modelo = _modelo(web.resultado(cliente, ficha))

    assert (modelo["estudios"], modelo["total"], modelo["con_filtros"]) == (2, 3, True)
    assert modelo["fuentes"] == [
        ["Académica", False],
        ["Institucional", False],
        ["Territorial", True],
    ]


def test_aplicar_y_restablecer_cuentan_como_actividad_de_la_sesion() -> None:
    """T-002-23, NFR-000-17 (US-001-5.5): a 44 minutos, pulsar un filtro reinicia la cuenta."""
    reloj = web.Reloj()
    app = web.crear_app(reloj=reloj)
    app.state.servicios.plantillas.globals["volcar"] = _volcar
    app.state.servicios.plantillas.loader = ChoiceLoader(
        [
            DictLoader({"mapa.html": "{{ volcar(vista) | safe }}"}),
            app.state.servicios.plantillas.loader,
        ]
    )
    cliente = web.cliente_de(app)
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(FX06), FX06))

    reloj.avanzar(minutes=44)
    assert _actualizar(cliente, ficha, _formulario(fuente=[2], **FX06_TODO)).status_code == 200
    reloj.avanzar(minutes=44)  # 88 desde la carga, 44 desde el filtro
    assert app.state.servicios.almacen.purgar_vencidas(reloj()) == 0
    assert _restablecer(cliente, ficha).status_code == 200
    reloj.avanzar(minutes=44)
    assert app.state.servicios.almacen.purgar_vencidas(reloj()) == 0
    reloj.avanzar(minutes=2)  # 46 minutos sin actividad: ahora sí termina
    assert _restablecer(cliente, ficha).status_code == 200  # sin sesión: la vista de carga
    assert app.state.servicios.almacen.obtener(ficha) is None
