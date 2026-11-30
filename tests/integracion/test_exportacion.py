"""Plan 002, Fase 7, historia 5 (T-002-38): las descargas por las rutas.

Pruebas P-002-56 (con selecciones sin aplicar, las descargas llevan lo último aplicado) y P-002-58
(las exportaciones no escriben en disco ni tocan la matriz cargada), más la sección «Descargar» de
la página real (US-002-5.1 y 5.2, `flujos.md` F-002-5) y la actividad de la sesión (NFR-000-17).

Contrato de las rutas (lo fija M14 y lo usa el guion de M19): `GET /exportar/mapa.svg` y
`GET /exportar/conteos.xlsx`, con la ficha de sesión en su cabecera como toda petición de la
herramienta; devuelven el archivo como descarga (`Content-Disposition: attachment`), sin caché,
generado en memoria desde el filtro aplicado en la sesión. Sin sesión vigente devuelven la vista de
carga, como las demás rutas del mapa (E8 o E9).

Los esperados están escritos a mano a partir de FX-06 (`tests/constructor.py`): N.º 1 Académica en
(Intervención A, Dimensión 1); N.º 2 y 3 Territorial en (B, Dimensión 2) y (C, Dimensión 3).
"""

import io
import tempfile
from pathlib import Path
from typing import Any

import openpyxl

from tests import ayudas_web as web

FX06 = "002_fuentes.xlsx"
RUTA_ACTUALIZAR = "/filtros/actualizar"
RUTA_RESTABLECER = "/filtros/restablecer"
RUTA_SVG = "/exportar/mapa.svg"
RUTA_XLSX = "/exportar/conteos.xlsx"
MIME_SVG = "image/svg+xml"
SOLO_TERRITORIAL = "Mostrando solo tipo de fuente «Territorial»: 2 de 3 estudios del mapa."
SIN_FILTROS = "Ningún filtro activo: el mapa muestra todos los estudios."
A, B, C = "Intervención A", "Intervención B", "Intervención C"
D1, D2, D3 = "Dimensión 1", "Dimensión 2", "Dimensión 3"


def _abrir(fixture: str = FX06, reloj: web.Reloj | None = None) -> tuple[Any, Any, str]:
    app = web.crear_app(reloj=reloj)
    cliente = web.cliente_de(app)
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(fixture), fixture))
    assert ficha
    return app, cliente, ficha


def _pedir(cliente: Any, ficha: str | None, ruta: str) -> Any:
    cabeceras = {web.CAB_SESION: ficha} if ficha else {}
    return cliente.get(ruta, headers=cabeceras)


def _solo_territorial(cliente: Any, ficha: str) -> None:
    """«Actualizar vista» con solo Territorial (posición 2 de 0 a 2) y todo lo demás marcado."""
    formulario = {"fuente": ["2"], "metodologia": ["0", "1", "2"], "nivel": ["0", "1", "2"]}
    formulario.update({"desde": ["2020"], "hasta": ["2020"]})
    respuesta = cliente.post(RUTA_ACTUALIZAR, data=formulario, headers={web.CAB_SESION: ficha})
    assert respuesta.status_code == 200


def _textos_del_svg(contenido: bytes) -> list[str]:
    from xml.etree import ElementTree

    raiz = ElementTree.fromstring(contenido)
    return ["".join(t.itertext()).strip() for t in raiz.iter("{http://www.w3.org/2000/svg}text")]


def _tabla(contenido: bytes) -> dict[tuple[Any, Any], int]:
    hoja = openpyxl.load_workbook(io.BytesIO(contenido)).active
    assert hoja is not None
    filas = [list(f) for f in hoja.iter_rows(values_only=True)]
    donde = next(k for k, f in enumerate(filas) if f[0] == "Intervención")
    return {(f[0], f[1]): f[2] for f in filas[donde + 1 :] if f[0] is not None}


# ---- P-002-56: lo último aplicado ---------------------------------------------------------------


def test_p_002_56_la_descarga_lleva_el_filtro_aplicado_de_la_sesion() -> None:
    """P-002-56 · FR-002-16, E6: tras «Actualizar vista» con Territorial,
    ambos archivos lo llevan."""
    _, cliente, ficha = _abrir()
    _solo_territorial(cliente, ficha)

    svg = _pedir(cliente, ficha, RUTA_SVG)
    xlsx = _pedir(cliente, ficha, RUTA_XLSX)

    assert svg.status_code == xlsx.status_code == 200
    assert f"Filtros: {SOLO_TERRITORIAL}" in _textos_del_svg(svg.content)
    tabla = _tabla(xlsx.content)
    assert (tabla[(A, D1)], tabla[(B, D2)], tabla[(C, D3)]) == (0, 1, 1)  # el N.º 1 ya no cuenta
    assert sum(tabla.values()) == 2


def test_p_002_56_selecciones_sin_aplicar_no_cambian_la_descarga() -> None:
    """P-002-56 · FR-002-19, E6: mover casillas sin pulsar «Actualizar vista» no manda nada al
    servidor; la descarga sigue siendo la de lo último aplicado."""
    _, cliente, ficha = _abrir()
    _solo_territorial(cliente, ficha)
    # La persona desmarca y marca casillas en el formulario, pero no pulsa «Actualizar vista»:
    # el servidor no recibe ninguna petición de filtrado.

    xlsx = _pedir(cliente, ficha, RUTA_XLSX)

    assert sum(_tabla(xlsx.content).values()) == 2


def test_p_002_56_sin_filtros_aplicados_la_descarga_trae_los_3_estudios() -> None:
    """P-002-56 · FR-002-16: FX-06 sin filtros, 3 estudios; tras «Restablecer» vuelve a 3."""
    _, cliente, ficha = _abrir()

    sin_filtros = _pedir(cliente, ficha, RUTA_XLSX)
    assert sum(_tabla(sin_filtros.content).values()) == 3
    assert f"Filtros: {SIN_FILTROS}" in _textos_del_svg(_pedir(cliente, ficha, RUTA_SVG).content)

    _solo_territorial(cliente, ficha)
    assert sum(_tabla(_pedir(cliente, ficha, RUTA_XLSX).content).values()) == 2
    assert cliente.post(RUTA_RESTABLECER, headers={web.CAB_SESION: ficha}).status_code == 200

    restablecido = _pedir(cliente, ficha, RUTA_XLSX)
    assert sum(_tabla(restablecido.content).values()) == 3
    assert f"Filtros: {SIN_FILTROS}" in _textos_del_svg(_pedir(cliente, ficha, RUTA_SVG).content)


def test_p_002_56_la_tabla_y_la_imagen_son_del_mapa_visible() -> None:
    """P-002-56 · SC-002-05: el SVG trae el mismo número en cada cajón que la tabla."""
    _, cliente, ficha = _abrir()
    _solo_territorial(cliente, ficha)

    from xml.etree import ElementTree

    raiz = ElementTree.fromstring(_pedir(cliente, ficha, RUTA_SVG).content)
    svg = "{http://www.w3.org/2000/svg}"
    cajones = [g for g in raiz.iter(f"{svg}g") if g.attrib.get("class") == "cajon"]
    con_estudios, vacios = [], []
    for g in cajones:
        cifras = [t.text for t in g.iter(f"{svg}text") if t.attrib["class"] == "cifra"]
        rotulo = " ".join(
            t.text or "" for t in g.iter(f"{svg}text") if t.attrib["class"] == "rotulo-vacio"
        )
        (vacios if rotulo else con_estudios).append((cifras, rotulo))

    assert len(cajones) == 48  # 6 intervenciones por 8 dimensiones
    assert con_estudios == [(["1"], ""), (["1"], "")]  # (B, D2) y (C, D3): un estudio cada uno
    assert len(vacios) == 46
    assert {r for _, r in vacios} == {"ningún estudio registrado con los filtros activos"}


def test_p_002_56_las_cabeceras_de_la_descarga() -> None:
    """P-002-56 · FR-002-16: tipo de archivo, descarga como adjunto y sin caché."""
    _, cliente, ficha = _abrir()

    svg = _pedir(cliente, ficha, RUTA_SVG)
    xlsx = _pedir(cliente, ficha, RUTA_XLSX)

    assert svg.headers["content-type"].startswith(MIME_SVG)
    assert xlsx.headers["content-type"] == web.MIME_XLSX
    assert svg.headers["content-disposition"].startswith("attachment;")
    assert xlsx.headers["content-disposition"].startswith("attachment;")
    assert svg.headers["content-disposition"].endswith('.svg"')
    assert xlsx.headers["content-disposition"].endswith('.xlsx"')
    assert svg.headers["cache-control"] == xlsx.headers["cache-control"] == "no-store"


def test_p_002_56_sin_sesion_no_hay_archivo_y_se_vuelve_a_la_carga() -> None:
    """P-002-56 · E9, NFR-000-17: sin ficha o con una que no abre nada, la vista de carga y sin
    ninguna cifra de la matriz."""
    _, cliente, _ = _abrir()

    for ruta in (RUTA_SVG, RUTA_XLSX):
        for ficha in (None, "ficha-que-no-existe"):
            respuesta = _pedir(cliente, ficha, ruta)
            assert respuesta.headers["content-type"].startswith("text/html"), ruta
            assert respuesta.headers["x-egm-destino"] == "contenido", ruta
            assert "Intervención A" not in respuesta.text, ruta
            assert "attachment" not in respuesta.headers.get("content-disposition", ""), ruta


def test_p_002_56_pedir_una_descarga_cuenta_como_actividad_de_la_sesion() -> None:
    """P-002-56 · NFR-000-17: a los 44 min, una descarga reinicia la cuenta de los 45."""
    reloj = web.Reloj()
    app, cliente, ficha = _abrir(reloj=reloj)
    reloj.avanzar(minutes=44)

    assert _pedir(cliente, ficha, RUTA_SVG).status_code == 200
    reloj.avanzar(minutes=1)

    assert app.state.servicios.almacen.obtener(ficha) is not None


# ---- P-002-58: nada en disco, nada sobre la matriz -----------------------------------------------


def test_p_002_58_las_exportaciones_no_crean_archivos_ni_escriben_la_matriz() -> None:
    """P-002-58 · NFR-000-17, NFR-000-01: ni en la carpeta temporal ni en la de la aplicación; la
    matriz cargada sigue siendo la misma, sin cambios."""
    app, cliente, ficha = _abrir()
    antes = app.state.servicios.almacen.obtener(ficha).resultado
    rastros = web.RastrosEnDisco(("002_fuentes", "Intervención A", "Intervención B"))
    antes_temporal = web.entradas_de(Path(tempfile.gettempdir()))

    for _ in range(2):
        _solo_territorial(cliente, ficha)
        assert _pedir(cliente, ficha, RUTA_SVG).status_code == 200
        assert _pedir(cliente, ficha, RUTA_XLSX).status_code == 200

    assert rastros.hallazgos() == []
    assert web.entradas_de(Path(tempfile.gettempdir())) == antes_temporal
    despues = app.state.servicios.almacen.obtener(ficha).resultado
    assert despues is antes
    assert despues == antes


def test_p_002_58_el_libro_exportado_no_es_la_matriz_cargada() -> None:
    """P-002-58 · NFR-000-01: el `.xlsx` es un libro nuevo con una sola hoja, no una copia de la
    matriz (que tiene hojas «Matriz bibliográfica» y «EGM»)."""
    _, cliente, ficha = _abrir()

    libro = openpyxl.load_workbook(io.BytesIO(_pedir(cliente, ficha, RUTA_XLSX).content))

    assert libro.sheetnames == ["Conteos"]


# ---- La sección «Descargar» de la página real (T-002-42) -----------------------------------------


def test_us_002_5_la_pagina_del_mapa_trae_la_seccion_descargar_con_los_tres_botones() -> None:
    """US-002-5.1, US-002-5.2, F-002-5: sección «Descargar», su texto y los tres botones."""
    _, cliente, ficha = _abrir()

    html = _pedir(cliente, ficha, "/vista/resultado").text

    texto = web.texto_visible(html)
    assert (
        "Descargar Los archivos muestran el mapa tal como lo ve ahora e indican los filtros "
        "activos, el nombre del archivo y la fecha de lectura." in texto
    )
    assert "Descargar el mapa como imagen (PNG)" in texto
    assert "Descargar el mapa como imagen vectorial (SVG)" in texto
    assert "Descargar los conteos (Excel)" in texto
    assert 'data-egm-descargar="png"' in html
    assert 'data-egm-descargar="svg"' in html
    assert 'data-egm-descargar="xlsx"' in html
    assert f'data-egm-ruta="{RUTA_SVG}"' in html
    assert f'data-egm-ruta="{RUTA_XLSX}"' in html


def test_us_002_5_el_estado_preparando_la_descarga_es_una_region_de_estado() -> None:
    """F-002-5, NFR-000-04: «Preparando la descarga.» sale de la plantilla, en una región de
    estado que el guion llena al descargar (vacía mientras no hay descarga en curso)."""
    _, cliente, ficha = _abrir()

    html = _pedir(cliente, ficha, "/vista/resultado").text

    assert 'data-egm-texto-preparando="Preparando la descarga."' in html
    assert "style=" not in html
