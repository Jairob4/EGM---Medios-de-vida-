"""Plan 002, Fase 7, historia 5 (T-002-38): M20 `app.exportacion`, la imagen SVG y la tabla `.xlsx`.

Pruebas P-002-53 (el SVG trae lo mismo que el modelo de vista y la cabecera con filtros, archivo y
fecha), P-002-54 (el libro `.xlsx` nuevo con la cabecera y una fila por cajón), P-002-55 (dos
exportaciones de la misma vista son idénticas, con los metadatos de la fecha de lectura) y P-002-59
(ni la imagen ni el libro llevan porcentajes).

Los esperados están escritos a mano a partir de los docstrings de FX-02 y FX-06
(`tests/constructor.py`), de `flujos.md` (F-002-5) y del contrato de datos §5; ninguno sale de
ejecutar el código bajo prueba. De las vistas solo se toma lo que la exportación debe repetir (los
nombres, los números de cada cajón y los textos que escribe M10), nunca el resultado de M20.

Contrato supuesto (lo fija `arquitectura.md`, M20, y lo concreta esta prueba):
`app.exportacion.imagen_mapa(vista) -> bytes` y `tabla_conteos(vista) -> bytes`. En el SVG cada
cajón es un grupo `<g class="cajon" data-fila=… data-columna=…>` con una burbuja (`circle` con la
clase de su nivel) y su número escrito (`text class="cifra"`) por nivel con estudios, o el rótulo
de cajón vacío (`text class="rotulo-vacio"`); el resto del texto está en `<text>`.
"""

import dataclasses
import io
import time
import zipfile
from datetime import UTC, datetime, timedelta, timezone
from xml.etree import ElementTree

import openpyxl

from app import exportacion, presentacion
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web
from tests.constructor import matriz_con_niveles_nuevos

FECHA = datetime(2026, 11, 25, 9, 30)
FECHA_TEXTO = "25 de noviembre de 2026"
FX02 = "002_niveles_celda.xlsx"
FX06 = "002_fuentes.xlsx"
SVG = "{http://www.w3.org/2000/svg}"
SIN_FILTROS = "Ningún filtro activo: el mapa muestra todos los estudios."
SOLO_TERRITORIAL = "Mostrando solo tipo de fuente «Territorial»: 2 de 3 estudios del mapa."
TERRITORIAL = Filtro(tipos_fuente=frozenset({"Territorial"}))

A, B, C = "Intervención A", "Intervención B", "Intervención C"
D1, D2, D3 = "Dimensión 1", "Dimensión 2", "Dimensión 3"
IE = "Evaluación de impacto"
CASO = "Estudio de caso"


def _vista(nombre: str, filtro: Filtro = SIN_FILTRO) -> presentacion.VistaMapa:
    resultado = procesar(web.fixture(nombre), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return presentacion.vista_mapa(
        Sesion(resultado, FECHA, filtro), cargar_configuracion(None).colofon
    )


def _svg(vista: presentacion.VistaMapa) -> ElementTree.Element:
    return ElementTree.fromstring(exportacion.imagen_mapa(vista))


def _textos(raiz: ElementTree.Element) -> list[str]:
    return ["".join(t.itertext()).strip() for t in raiz.iter(f"{SVG}text")]


def _cajones(raiz: ElementTree.Element) -> dict[tuple[int, int], ElementTree.Element]:
    return {
        (int(g.attrib["data-fila"]), int(g.attrib["data-columna"])): g
        for g in raiz.iter(f"{SVG}g")
        if g.attrib.get("class") == "cajon"
    }


def _libro(contenido: bytes) -> openpyxl.Workbook:
    return openpyxl.load_workbook(io.BytesIO(contenido))


def _filas_de_la_tabla(
    contenido: bytes,
) -> tuple[list[object], dict[tuple[object, object], list[object]]]:
    """El encabezado de la tabla y sus filas por (intervención, dimensión)."""
    hoja = _libro(contenido).active
    assert hoja is not None
    filas = [list(f) for f in hoja.iter_rows(values_only=True)]
    donde = next(k for k, f in enumerate(filas) if f[0] == "Intervención")
    cuerpo = {(f[0], f[1]): f for f in filas[donde + 1 :] if f[0] is not None}
    return filas[donde], cuerpo


# ---- P-002-53: la imagen (FX-02) ----------------------------------------------------------------


def test_p_002_53_es_un_svg_en_utf8_con_su_declaracion() -> None:
    """P-002-53 · US-002-5.1, FR-002-16: bytes UTF-8 de un documento SVG bien formado."""
    contenido = exportacion.imagen_mapa(_vista(FX02))

    texto = contenido.decode("utf-8")
    assert texto.startswith('<?xml version="1.0" encoding="UTF-8"?>')
    raiz = ElementTree.fromstring(contenido)
    assert raiz.tag == f"{SVG}svg"
    assert int(raiz.attrib["width"]) > 0
    assert int(raiz.attrib["height"]) > 0
    assert raiz.attrib["viewBox"] == f"0 0 {raiz.attrib['width']} {raiz.attrib['height']}"


def test_p_002_53_las_burbujas_y_los_numeros_son_los_de_fx_02() -> None:
    """P-002-53 · FR-002-16: FX-02, (A, Dimensión 1) = 2 de impacto y 1 de caso; 47 cajones
    vacíos."""
    raiz = _svg(_vista(FX02))

    cajones = _cajones(raiz)
    assert len(cajones) == 48  # 6 intervenciones (A a F) por 8 dimensiones: la base del constructor
    lleno = cajones[(0, 0)]
    burbujas = list(lleno.iter(f"{SVG}circle"))
    assert [c.attrib["class"] for c in burbujas] == ["nivel-1", "nivel-2"]
    # radio = min(10 raíz de n, 28): n = 2 da 14,14 y n = 1 da 10 (esperados a mano).
    assert [float(c.attrib["r"]) for c in burbujas] == [14.14, 10.0]
    numeros = [
        "".join(t.itertext()) for t in lleno.iter(f"{SVG}text") if t.attrib["class"] == "cifra"
    ]
    assert numeros == ["2", "1"]
    sin_estudios = [g for clave, g in cajones.items() if clave != (0, 0)]
    assert len(sin_estudios) == 47
    for g in sin_estudios:
        assert list(g.iter(f"{SVG}circle")) == []
        rotulos = [
            "".join(t.itertext())
            for t in g.iter(f"{SVG}text")
            if t.attrib["class"] == "rotulo-vacio"
        ]
        assert " ".join(rotulos) == "ningún estudio registrado"


def test_p_002_53_las_filas_y_columnas_son_las_del_modelo_de_vista() -> None:
    """P-002-53 · FR-002-16: los nombres de intervenciones y dimensiones, en el orden de la
    vista."""
    vista = _vista(FX02)
    raiz = _svg(vista)

    escritos = " ".join(_textos(raiz))
    for fila in vista.filas:
        assert fila.nombre in escritos
    for columna in vista.columnas:
        assert columna.nombre in escritos
    assert [f.nombre for f in vista.filas][:2] == [A, B]
    assert escritos.index(A) < escritos.index(B) < escritos.index(C)
    assert escritos.index(D1) < escritos.index(D2) < escritos.index(D3)


def test_p_002_53_cada_cajon_lleva_su_nombre_accesible() -> None:
    """P-002-53 · NFR-000-10: el cajón con estudios dice su cuenta por nivel en su `title`."""
    raiz = _svg(_vista(FX02))

    titulo = _cajones(raiz)[(0, 0)].find(f"{SVG}title")
    assert titulo is not None
    assert (
        titulo.text
        == "Intervención A por Dimensión 1: 3 estudios, 2 de evaluación de impacto y 1 de "
        "estudio de caso"
    )


def test_p_002_53_la_cabecera_trae_filtros_archivo_y_fecha_sin_filtros() -> None:
    """P-002-53 · FR-002-16, F-002-5: sin filtros, la cabecera lo dice, con archivo y fecha."""
    textos = _textos(_svg(_vista(FX02)))

    assert "Mapa de evidencias" in textos
    assert f"Filtros: {SIN_FILTROS}" in textos
    assert f"Archivo: {FX02}" in textos
    assert f"Fecha de lectura: {FECHA_TEXTO}" in textos


def test_p_002_53_con_filtros_la_cabecera_y_los_rotulos_dicen_lo_aplicado() -> None:
    """P-002-53 · FR-002-14, FR-002-16: FX-06 solo Territorial; el cajón en 0 lo dice."""
    raiz = _svg(_vista(FX06, TERRITORIAL))

    textos = _textos(raiz)
    assert f"Filtros: {SOLO_TERRITORIAL}" in textos
    assert f"Archivo: {FX06}" in textos
    cajones = _cajones(raiz)
    # (A, Dimensión 1) era el N.º 1 (Académica): con el filtro queda en 0.
    vacio = " ".join(
        "".join(t.itertext())
        for t in cajones[(0, 0)].iter(f"{SVG}text")
        if t.attrib["class"] == "rotulo-vacio"
    )
    assert vacio == "ningún estudio registrado con los filtros activos"
    assert "brecha" not in " ".join(textos).lower()
    # (B, Dimensión 2) = N.º 2 y (C, Dimensión 3) = N.º 3 siguen con una burbuja de 1.
    for clave in ((1, 1), (2, 2)):
        assert [c.attrib["class"] for c in cajones[clave].iter(f"{SVG}circle")] == ["nivel-2"]


def test_p_002_53_la_leyenda_trae_cada_nivel_y_la_muestra_del_cajon_vacio() -> None:
    """P-002-53 · FR-002-16, NFR-000-10: el nivel nunca queda solo en el color; hay leyenda."""
    vista = _vista(FX02)
    textos = " ".join(_textos(_svg(vista)))

    for nivel in vista.niveles:
        assert nivel.nombre in textos
        assert nivel.cuenta in textos
    assert vista.muestra_vacio in textos


def test_p_002_53_el_estilo_interno_usa_los_colores_de_los_tokens() -> None:
    """P-002-53 · NFR-000-13: el SVG lleva su estilo con los tokens «Fichero» (modo claro)."""
    raiz = _svg(_vista(FX02))

    estilo = "".join(e.text or "" for e in raiz.iter(f"{SVG}style"))
    for token in ("#1E2A44", "#45628F", "#8AA3C4", "#F2F5F9", "#FCFCFA", "#6F8BB0"):
        assert token in estilo, token
    assert not [e for e in raiz.iter() if "style" in e.attrib]  # ningún atributo `style`


def test_p_002_53_los_niveles_nuevos_usan_en_el_svg_las_clases_y_tramas_de_la_vista() -> None:
    """P-002-53, P-002-13 · NFR-000-06, NFR-000-10, COR-025: con seis niveles nuevos, cada burbuja
    y muestra lleva la clase derivada de la vista; el estilo da a cada clase una trama propia
    (`trama-derivada-<k>`) y el `<defs>` trae un `<pattern>` por cada una, distintos entre sí."""
    nombre = "niveles_nuevos_6.xlsx"
    resultado = procesar(matriz_con_niveles_nuevos(6), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura)
    vista = presentacion.vista_mapa(
        Sesion(resultado, FECHA, SIN_FILTRO), cargar_configuracion(None).colofon
    )
    raiz = _svg(vista)

    usadas = [n.clase for n in vista.niveles]
    assert usadas[4:] == [f"nivel-derivado-{k}" for k in (1, 2, 3, 4, 1, 2)]
    clases_del_svg = [c.attrib["class"] for c in raiz.iter(f"{SVG}circle")]
    for clase in usadas:
        assert clase in clases_del_svg, clase
    estilo = "".join(e.text or "" for e in raiz.iter(f"{SVG}style"))
    patrones = {p.attrib["id"]: p for p in raiz.iter(f"{SVG}pattern")}
    assert sorted(patrones) == [f"trama-derivada-{k}" for k in range(1, 5)]
    for k in range(1, 5):
        assert f".nivel-derivado-{k}{{fill:url(#trama-derivada-{k})" in estilo
    assert ".nivel-derivado{" not in estilo  # la clase única de antes ya no existe
    giros = {p.attrib["patternTransform"] for p in patrones.values()}
    assert len(giros) == 4  # ninguna trama repite a otra


# ---- P-002-54: la tabla (FX-06 con un filtro) ---------------------------------------------------


def test_p_002_54_es_un_libro_nuevo_con_la_cabecera_encima_de_la_tabla() -> None:
    """P-002-54 · US-002-5.2, FR-002-16: filtros, archivo y fecha de lectura encima de la tabla."""
    contenido = exportacion.tabla_conteos(_vista(FX06, TERRITORIAL))

    hoja = _libro(contenido).active
    assert hoja is not None
    assert hoja.title == "Conteos"
    primeras = [hoja.cell(row=k, column=1).value for k in range(1, 5)]
    assert primeras == [
        "Mapa de evidencias",
        f"Filtros: {SOLO_TERRITORIAL}",
        f"Archivo: {FX06}",
        f"Fecha de lectura: {FECHA_TEXTO}",
    ]
    assert hoja.cell(row=6, column=1).value == "Intervención"  # la tabla empieza después


def test_p_002_54_el_encabezado_de_la_tabla_trae_los_niveles_de_la_leyenda() -> None:
    """P-002-54 · FR-002-16: columnas fijas, un nivel por columna (los de la leyenda)
    y trazabilidad."""
    vista = _vista(FX06, TERRITORIAL)
    encabezado, _ = _filas_de_la_tabla(exportacion.tabla_conteos(vista))

    assert encabezado[:3] == ["Intervención", "Dimensión", "Estudios"]
    assert encabezado[3:-2] == [n.nombre for n in vista.niveles]
    assert encabezado[3:6] == [
        IE,
        CASO,
        "Informe de proyecto",
    ]  # FX-06: niveles de la lista del archivo
    assert encabezado[-2:] == ["N.º de los estudios", "Nota"]


def test_p_002_54_una_fila_por_cajon_con_su_conteo_y_su_desglose() -> None:
    """P-002-54 · FR-002-16, SC-002-05: FX-06 solo Territorial; (B, D2) = N.º 2, (C, D3) = N.º 3."""
    encabezado, filas = _filas_de_la_tabla(exportacion.tabla_conteos(_vista(FX06, TERRITORIAL)))

    assert len(filas) == 48  # 6 intervenciones por 8 dimensiones
    columna = {nombre: k for k, nombre in enumerate(encabezado)}
    for clave, numero in (((B, D2), "2"), ((C, D3), "3")):
        fila = filas[clave]
        assert fila[columna["Estudios"]] == 1
        assert fila[columna[CASO]] == 1
        assert fila[columna[IE]] == 0
        assert fila[columna["Informe de proyecto"]] == 0
        assert fila[columna["N.º de los estudios"]] == numero
        assert fila[columna["Nota"]] is None


def test_p_002_54_un_cajon_en_cero_dice_ningun_estudio_registrado_con_los_filtros() -> None:
    """P-002-54 · regla 5, FR-002-14: (A, D1) pasa a 0 con el filtro, y no dice «brecha»."""
    encabezado, filas = _filas_de_la_tabla(exportacion.tabla_conteos(_vista(FX06, TERRITORIAL)))

    fila = filas[(A, D1)]
    columna = {nombre: k for k, nombre in enumerate(encabezado)}
    assert fila[columna["Estudios"]] == 0
    assert fila[columna["N.º de los estudios"]] is None
    assert fila[columna["Nota"]] == "Ningún estudio registrado con los filtros activos"
    notas = {f[columna["Nota"]] for f in filas.values() if f[columna["Nota"]]}
    assert not any("brecha" in str(n).lower() for n in notas)


def test_p_002_54_sin_filtros_el_cajon_vacio_dice_ningun_estudio_registrado() -> None:
    """P-002-54 · regla 5, FR-002-04: sin filtros, la nota es «Ningún estudio registrado»."""
    encabezado, filas = _filas_de_la_tabla(exportacion.tabla_conteos(_vista(FX06)))

    columna = {nombre: k for k, nombre in enumerate(encabezado)}
    assert filas[(A, D1)][columna["Estudios"]] == 1  # el N.º 1 (Académica) vuelve
    assert filas[(A, D2)][columna["Nota"]] == "Ningún estudio registrado"
    hoja = _libro(exportacion.tabla_conteos(_vista(FX06))).active
    assert hoja is not None
    assert hoja.cell(row=2, column=1).value == f"Filtros: {SIN_FILTROS}"


def test_p_002_54_el_cajon_con_dos_niveles_los_desglosa_y_lista_sus_numeros() -> None:
    """P-002-54 · FR-002-16, regla 4: FX-02, (A, D1) = N.º 1, 2 y 3: 2 de impacto y 1 de caso."""
    encabezado, filas = _filas_de_la_tabla(exportacion.tabla_conteos(_vista(FX02)))

    fila = filas[(A, D1)]
    columna = {nombre: k for k, nombre in enumerate(encabezado)}
    assert fila[columna["Estudios"]] == 3
    assert fila[columna[IE]] == 2
    assert fila[columna[CASO]] == 1
    assert fila[columna["N.º de los estudios"]] == "1, 2, 3"


def test_p_002_54_el_libro_no_guarda_las_cifras_como_texto() -> None:
    """P-002-54 · SC-002-05: los conteos son números del libro, no textos."""
    _, filas = _filas_de_la_tabla(exportacion.tabla_conteos(_vista(FX02)))

    for fila in filas.values():
        assert all(isinstance(v, int) for v in fila[2:-2])


# ---- P-002-55: determinismo (FX-06) -------------------------------------------------------------


def test_p_002_55_dos_exportaciones_de_la_misma_vista_dan_el_mismo_svg() -> None:
    """P-002-55 · NFR-000-09: el SVG es idéntico byte a byte, con y sin filtros."""
    for filtro in (SIN_FILTRO, TERRITORIAL):
        vista = _vista(FX06, filtro)
        assert exportacion.imagen_mapa(vista) == exportacion.imagen_mapa(vista)


def test_p_002_55_el_libro_toma_sus_metadatos_de_la_fecha_de_lectura_y_no_del_reloj() -> None:
    """P-002-55 · NFR-000-09: creado y modificado son la fecha de lectura; el libro es el mismo
    aunque pasen segundos entre las dos exportaciones (ni el reloj ni la hora de los archivos del
    contenedor entran al resultado)."""
    vista = _vista(FX06, TERRITORIAL)

    primero = exportacion.tabla_conteos(vista)
    time.sleep(2.2)  # la hora de un archivo en un .zip tiene resolución de 2 segundos
    segundo = exportacion.tabla_conteos(vista)

    assert primero == segundo
    propiedades = _libro(primero).properties
    esperado = FECHA.astimezone(UTC).replace(tzinfo=None)  # la fecha sin zona es local
    assert propiedades.created == esperado
    assert propiedades.modified == esperado


def test_p_002_55_otra_fecha_de_lectura_cambia_los_metadatos_y_la_cabecera() -> None:
    """P-002-55 · NFR-000-09: la fecha sale de la lectura de la matriz, no de otra fuente."""
    resultado = procesar(web.fixture(FX06), FX06, datetime(2026, 12, 1, 8, 0))
    assert isinstance(resultado, ResultadoLectura)
    vista = presentacion.vista_mapa(
        Sesion(resultado, FECHA, SIN_FILTRO), cargar_configuracion(None).colofon
    )

    libro = _libro(exportacion.tabla_conteos(vista))

    esperado = datetime(2026, 12, 1, 8, 0).astimezone(UTC).replace(tzinfo=None)
    assert libro.properties.created == esperado
    hoja = libro.active
    assert hoja is not None
    assert hoja.cell(row=4, column=1).value == "Fecha de lectura: 1 de diciembre de 2026"


# ---- P-002-59: sin porcentajes (FX-06) ----------------------------------------------------------


def test_p_002_59_ni_el_svg_ni_el_libro_llevan_porcentajes() -> None:
    """P-002-59 · NFR-000-07, regla 6: ni «%» ni la palabra «porcentaje», con y sin filtros."""
    for filtro in (SIN_FILTRO, TERRITORIAL):
        vista = _vista(FX06, filtro)
        svg = exportacion.imagen_mapa(vista).decode("utf-8")
        assert "%" not in svg
        assert "porcentaje" not in svg.lower()
        with zipfile.ZipFile(io.BytesIO(exportacion.tabla_conteos(vista))) as libro:
            for nombre in libro.namelist():
                contenido = libro.read(nombre).decode("utf-8")
                assert "%" not in contenido, nombre
                assert "porcentaje" not in contenido.lower(), nombre


def _core_xml(contenido: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(contenido)) as libro:
        return libro.read("docProps/core.xml").decode("utf-8")


def test_p_002_55_la_fecha_con_zona_se_escribe_en_utc_con_su_z() -> None:
    """P-002-55 · SC-000-09, NFR-000-09: 10:00 en -05:00 es 15:00 UTC, no 10:00 con «Z»."""
    fecha = datetime(2026, 11, 30, 10, 0, tzinfo=timezone(timedelta(hours=-5)))
    vista = dataclasses.replace(_vista(FX06, TERRITORIAL), fecha_lectura=fecha)

    nucleo = _core_xml(exportacion.tabla_conteos(vista))

    assert ">2026-11-30T15:00:00Z</dcterms:created>" in nucleo
    assert ">2026-11-30T15:00:00Z</dcterms:modified>" in nucleo


def test_p_002_55_la_fecha_sin_zona_se_toma_como_hora_local() -> None:
    """P-002-55 · SC-000-09, NFR-000-09: sin zona, la fecha es local y sale convertida a UTC."""
    fecha = datetime(2026, 11, 30, 10, 0)
    vista = dataclasses.replace(_vista(FX06, TERRITORIAL), fecha_lectura=fecha)
    esperado = fecha.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    nucleo = _core_xml(exportacion.tabla_conteos(vista))

    assert f">{esperado}</dcterms:created>" in nucleo
    assert f">{esperado}</dcterms:modified>" in nucleo


def test_p_002_54_un_nombre_que_empieza_por_igual_se_guarda_como_texto_y_no_como_formula() -> None:
    """P-002-54 · SC-002-05, FR-002-16: «=Intervención sintética» y «=Nivel sintético» salen tal
    cual, como texto; la hoja no lleva ninguna fórmula."""
    base = _vista(FX06, TERRITORIAL)
    filas = tuple(
        dataclasses.replace(
            fila,
            celdas=tuple(
                dataclasses.replace(c, intervencion="=Intervención sintética") for c in fila.celdas
            ),
        )
        for fila in base.filas
    )
    niveles = (dataclasses.replace(base.niveles[0], nombre="=Nivel sintético"), *base.niveles[1:])
    vista = dataclasses.replace(base, filas=filas, niveles=niveles)

    contenido = exportacion.tabla_conteos(vista)

    with zipfile.ZipFile(io.BytesIO(contenido)) as libro:
        hoja_xml = libro.read("xl/worksheets/sheet1.xml").decode("utf-8")
    assert "<f>" not in hoja_xml
    assert "<f " not in hoja_xml
    encabezado, cuerpo = _filas_de_la_tabla(contenido)
    assert "=Nivel sintético" in encabezado
    assert {clave[0] for clave in cuerpo} == {"=Intervención sintética"}
