"""M20 `app.exportacion`: el mapa como imagen y los conteos como tabla (plan 002, historia 5).

Descarga lo que la persona ve: el mismo `VistaMapa` del mapa visible (M17), con los filtros
activos, el nombre del archivo y la fecha de lectura (FR-002-16). Todo se genera en memoria y se
entrega como bytes; nunca se escribe en disco ni se toca la matriz cargada (NFR-000-01,
NFR-000-17). Dos exportaciones de la misma vista son idénticas (NFR-000-09): ni el reloj ni la hora
de los archivos del contenedor entran al resultado; la fecha de los metadatos es la de lectura.

- `imagen_mapa(vista)`: un SVG en UTF-8. Es el formato adicional de descarga y la fuente única de la
  imagen: el PNG, formato principal, lo dibuja M19 en el navegador a partir de este mismo SVG
  (ADR-003, punto 7); este módulo no genera PNG. El estilo va dentro del SVG, con los colores de los
  tokens «Fichero» en modo claro, para que la imagen se vea igual fuera de la herramienta.
- `tabla_conteos(vista)`: un libro `.xlsx` nuevo con la cabecera (filtros, archivo y fecha de
  lectura) encima de una fila por cajón: su conteo, su desglose por nivel y los N.º de sus estudios
  (cada número es trazable a la matriz, regla 4).

Conteos, no porcentajes (regla 6); un cajón en 0 dice «ningún estudio registrado» (regla 5). La
geometría que se calcula aquí (dónde va cada texto y cada burbuja) no cambia ningún dato: los
radios, los números y los textos vienen del modelo de vista. Este módulo no importa nada de la web
(sin FastAPI ni Starlette); lo usa M14.
"""

import io
import re
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Final
from xml.sax.saxutils import escape

import openpyxl
from openpyxl.cell import Cell
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from app.presentacion import (
    CLASE_NIVEL_DERIVADO,
    CLASE_SIN_NIVEL,
    VARIANTES_DERIVADAS,
    VistaBurbuja,
    VistaCelda,
    VistaMapa,
)
from egm import textos

__all__ = [
    "NOMBRE_DE_LA_IMAGEN",
    "NOMBRE_DE_LA_TABLA",
    "RUTA_IMAGEN",
    "RUTA_TABLA",
    "TIPO_DE_LA_IMAGEN",
    "TIPO_DE_LA_TABLA",
    "imagen_mapa",
    "tabla_conteos",
]

RUTA_IMAGEN: Final = "/exportar/mapa.svg"
"""`GET` de la imagen SVG del mapa visible (M14; también la fuente del PNG de M19)."""
RUTA_TABLA: Final = "/exportar/conteos.xlsx"
"""`GET` de la tabla de conteos del mapa visible (M14)."""
NOMBRE_DE_LA_IMAGEN: Final = "mapa-de-evidencias.svg"
NOMBRE_DE_LA_TABLA: Final = "conteos-del-mapa.xlsx"
TIPO_DE_LA_IMAGEN: Final = "image/svg+xml"
TIPO_DE_LA_TABLA: Final = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

# --- Colores: los tokens «Fichero» en modo claro (`app/estaticos/tokens.css`) --------------------
_PAPEL: Final = "#FCFCFA"
_TINTA: Final = "#1E2A44"
_TINTA_MEDIA: Final = "#45628F"
_CAJON: Final = "#F2F5F9"
_CONTORNO_VACIO: Final = "#6F8BB0"
_NIVEL_3: Final = "#8AA3C4"

_FUENTE: Final = '"Alegreya Sans", "Segoe UI", "Helvetica Neue", Arial, sans-serif'

# --- Geometría, en px (los lados del cajón son los de `tokens.css`) -------------------------------
_MARGEN: Final = 16
_ANCHO_ROTULOS: Final = 176
_ANCHO_COLUMNA: Final = 104
_ALTO_CAJON: Final = 80
_SEPARACION: Final = 4
_RELLENO: Final = 4
_ANCHO_MINIMO: Final = 640
_ANCHO_DE_LETRA: Final = 0.56
"""Ancho medio de una letra, en tamaños de texto: sirve para partir las líneas, no mide datos."""
_TAM_TITULO: Final = 22
_TAM_DATO: Final = 13
_TAM_ENCABEZADO: Final = 12
_TAM_ROTULO_VACIO: Final = 11
_TAM_CIFRA: Final = 14
_ANCHO_DE_DIGITO: Final = 8
_RADIO_DE_LA_MUESTRA: Final = 9

_ANGULOS_DE_TRAMA: Final = (45, -45, 0, 90)
"""Giro de la trama de cada variante derivada (COR-025): una por posición, `VARIANTES_DERIVADAS` en
total. Rayas a 45°, a -45°, verticales y horizontales: se distinguen en gris y sin color."""

_ESTILO_DERIVADOS: Final = "".join(
    f".{CLASE_NIVEL_DERIVADO}-{k}{{fill:url(#trama-derivada-{k});stroke:{_TINTA_MEDIA};stroke-width:2}}"
    for k in range(1, VARIANTES_DERIVADAS + 1)
)
_TRAMAS: Final = "".join(
    f'<pattern id="trama-derivada-{k}" width="5" height="5" patternUnits="userSpaceOnUse" '
    f'patternTransform="rotate({angulo})"><line class="trama-linea" x1="1" y1="0" x2="1" y2="5"/>'
    "</pattern>"
    for k, angulo in enumerate(_ANGULOS_DE_TRAMA[:VARIANTES_DERIVADAS], start=1)
)

_ESTILO: Final = (
    f"text{{font-family:{_FUENTE};fill:{_TINTA}}}"
    ".fondo{fill:" + _PAPEL + "}"
    f".titulo{{font-size:{_TAM_TITULO}px;font-weight:700}}"
    f".dato{{font-size:{_TAM_DATO}px}}"
    f".seccion{{font-size:{_TAM_CIFRA}px;font-weight:700}}"
    f".encabezado{{font-size:{_TAM_ENCABEZADO}px;font-weight:700}}"
    f".rotulo-fila{{font-size:{_TAM_DATO}px;font-weight:700}}"
    f".cifra{{font-size:{_TAM_CIFRA}px;font-weight:700;"
    "font-variant-numeric:lining-nums tabular-nums}"
    f".rotulo-vacio{{font-size:{_TAM_ROTULO_VACIO}px;fill:{_TINTA_MEDIA}}}"
    f".tenue{{font-size:{_TAM_ENCABEZADO}px;fill:{_TINTA_MEDIA}}}"
    f".cajon-fondo{{fill:{_CAJON}}}"
    f".cajon-vacio{{fill:{_CAJON};stroke:{_CONTORNO_VACIO};stroke-width:2;stroke-dasharray:6 4}}"
    f".nivel-1{{fill:{_TINTA};stroke:{_TINTA};stroke-width:2}}"
    f".nivel-2{{fill:{_TINTA_MEDIA};stroke:{_TINTA_MEDIA};stroke-width:2}}"
    f".nivel-3{{fill:{_NIVEL_3};stroke:{_TINTA_MEDIA};stroke-width:2}}"
    f".nivel-4{{fill:none;stroke:{_TINTA_MEDIA};stroke-width:2;stroke-dasharray:2 3}}"
    f".sin-nivel{{fill:none;stroke:{_TINTA_MEDIA};stroke-width:5}}"
    f".sin-nivel-medio{{fill:none;stroke:{_CAJON};stroke-width:1.5}}"
    + _ESTILO_DERIVADOS
    + f".trama-linea{{stroke:{_TINTA_MEDIA};stroke-width:2}}"
)


# --------------------------------------------------------------------------------------------
# La imagen (SVG)
# --------------------------------------------------------------------------------------------


def _numero(valor: float) -> str:
    """Un número de un atributo del SVG: sin ceros ni punto sobrantes, igual en toda plataforma."""
    texto = f"{valor:.2f}".rstrip("0").rstrip(".")
    return texto or "0"


def _envolver(texto: str, ancho: float, tamano: int) -> list[str]:
    """Parte `texto` en líneas que caben en `ancho` px; una palabra más larga se corta."""
    por_linea = max(4, int(ancho / (tamano * _ANCHO_DE_LETRA)))
    lineas: list[str] = []
    actual = ""
    for palabra in texto.split():
        while len(palabra) > por_linea:
            if actual:
                lineas.append(actual)
                actual = ""
            lineas.append(palabra[:por_linea])
            palabra = palabra[por_linea:]
        candidata = f"{actual} {palabra}" if actual else palabra
        if len(candidata) <= por_linea:
            actual = candidata
        else:
            lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas or [""]


def _texto(x: float, y: float, clase: str, contenido: str, *, centrado: bool = False) -> str:
    ancla = ' text-anchor="middle"' if centrado else ""
    return (
        f'<text class="{clase}" x="{_numero(x)}" y="{_numero(y)}"{ancla}>{escape(contenido)}</text>'
    )


@dataclass(frozen=True, slots=True)
class _Grupo:
    """Una burbuja y su número escrito, como un solo bloque que se acomoda en el cajón."""

    burbuja: VistaBurbuja
    ancho: int


def _grupos_de(celda: VistaCelda) -> list[_Grupo]:
    return [
        _Grupo(b, b.tamano + _RELLENO + len(str(b.numero)) * _ANCHO_DE_DIGITO + _RELLENO)
        for b in celda.burbujas
    ]


def _lineas_de_grupos(grupos: list[_Grupo], ancho: int) -> list[list[_Grupo]]:
    """Acomoda los grupos de izquierda a derecha, pasando a otra línea cuando ya no caben."""
    lineas: list[list[_Grupo]] = []
    actual: list[_Grupo] = []
    usado = 0
    for grupo in grupos:
        if actual and usado + grupo.ancho > ancho:
            lineas.append(actual)
            actual, usado = [], 0
        actual.append(grupo)
        usado += grupo.ancho
    if actual:
        lineas.append(actual)
    return lineas


def _alto_de_lineas(lineas: list[list[_Grupo]]) -> int:
    return sum(max(g.burbuja.tamano for g in linea) for linea in lineas) + _RELLENO * (
        len(lineas) + 1
    )


def _burbuja_svg(b: VistaBurbuja, cx: float, cy: float) -> str:
    circulo = (
        f'<circle class="{b.clase_nivel}" cx="{_numero(cx)}" cy="{_numero(cy)}" '
        f'r="{_numero(b.radio)}"/>'
    )
    if b.clase_nivel == CLASE_SIN_NIVEL:  # el doble borde de «Sin nivel»: la elipse interior
        circulo += (
            f'<ellipse class="sin-nivel-medio" cx="{_numero(cx)}" cy="{_numero(cy)}" '
            f'rx="{_numero(b.radio)}" ry="{_numero(b.radio)}"/>'
        )
    return circulo


def _cajon_svg(celda: VistaCelda, x: int, y: int, alto: int) -> str:
    """El cajón: su fondo y, por nivel con estudios, la burbuja con su número; vacío, su rótulo."""
    ancho = _ANCHO_COLUMNA - _SEPARACION
    partes = [
        f'<g class="cajon" data-fila="{celda.fila}" data-columna="{celda.columna}">',
        f"<title>{escape(celda.etiqueta)}</title>",
    ]
    if celda.vacia:
        partes.append(
            f'<rect class="cajon-vacio" x="{x + 1}" y="{y + 1}" '
            f'width="{ancho - 2}" height="{alto - 2}"/>'
        )
        rotulo = _envolver(celda.rotulo or "", ancho - 2 * _RELLENO - 4, _TAM_ROTULO_VACIO)
        paso = _TAM_ROTULO_VACIO + 3
        primera = y + (alto - paso * len(rotulo)) / 2 + _TAM_ROTULO_VACIO
        partes.extend(
            _texto(x + ancho / 2, primera + k * paso, "rotulo-vacio", linea, centrado=True)
            for k, linea in enumerate(rotulo)
        )
    else:
        partes.append(
            f'<rect class="cajon-fondo" x="{x}" y="{y}" width="{ancho}" height="{alto}"/>'
        )
        lineas = _lineas_de_grupos(_grupos_de(celda), ancho - 2 * _RELLENO)
        cursor = y + (alto - _alto_de_lineas(lineas)) / 2 + _RELLENO
        for linea in lineas:
            alto_linea = max(g.burbuja.tamano for g in linea)
            izquierda = x + (ancho - sum(g.ancho for g in linea)) / 2
            for grupo in linea:
                b = grupo.burbuja
                cy = cursor + alto_linea / 2
                partes.append(_burbuja_svg(b, izquierda + b.tamano / 2, cy))
                partes.append(
                    _texto(
                        izquierda + b.tamano + _RELLENO, cy + _TAM_CIFRA / 3, "cifra", str(b.numero)
                    )
                )
                izquierda += grupo.ancho
            cursor += alto_linea + _RELLENO
    partes.append("</g>")
    return "".join(partes)


def _alto_del_cajon(celda: VistaCelda) -> int:
    if celda.vacia:
        lineas = _envolver(
            celda.rotulo or "", _ANCHO_COLUMNA - _SEPARACION - 2 * _RELLENO - 4, _TAM_ROTULO_VACIO
        )
        return (_TAM_ROTULO_VACIO + 3) * len(lineas) + 2 * _RELLENO
    lineas_de_grupos = _lineas_de_grupos(
        _grupos_de(celda), _ANCHO_COLUMNA - _SEPARACION - 2 * _RELLENO
    )
    return _alto_de_lineas(lineas_de_grupos)


def imagen_mapa(vista: VistaMapa) -> bytes:
    """El mapa visible como un SVG en UTF-8 (FR-002-16, NFR-000-09).

    Lleva el título, una cabecera con los filtros activos, el nombre del archivo y la fecha de
    lectura, la cajonera (filas, columnas, burbujas, números y rótulos de cajón vacío) y la leyenda
    de niveles con la muestra del cajón vacío. Es la misma imagen para la descarga SVG y para el
    PNG que dibuja M19. Sin atributos `style`: el estilo es una hoja dentro del SVG.
    """
    n_columnas = len(vista.columnas)
    ancho = max(
        _ANCHO_MINIMO,
        2 * _MARGEN + _ANCHO_ROTULOS + n_columnas * _ANCHO_COLUMNA,
    )
    ancho_de_texto = ancho - 2 * _MARGEN
    cuerpo: list[str] = []

    # Cabecera: título, filtros, archivo y fecha de lectura.
    y = _MARGEN + _TAM_TITULO
    cuerpo.append(_texto(_MARGEN, y, "titulo", vista.titulo))
    y += 8
    for rotulo, valor in (
        (textos.fijo("exportacion.rotulo.filtros"), vista.filtros.resumen),
        (textos.fijo("exportacion.rotulo.archivo"), vista.archivo),
        (textos.fijo("exportacion.rotulo.fecha"), textos.fecha(vista.fecha_lectura)),
    ):
        for linea in _envolver(f"{rotulo}: {valor}", ancho_de_texto, _TAM_DATO):
            y += _TAM_DATO + 5
            cuerpo.append(_texto(_MARGEN, y, "dato", linea))
    y += 16

    # Encabezados de columna.
    x_columna = [_MARGEN + _ANCHO_ROTULOS + j * _ANCHO_COLUMNA for j in range(n_columnas)]
    encabezados = [
        _envolver(c.nombre, _ANCHO_COLUMNA - _SEPARACION - 2 * _RELLENO, _TAM_ENCABEZADO)
        for c in vista.columnas
    ]
    alto_encabezado = (max((len(e) for e in encabezados), default=1)) * (_TAM_ENCABEZADO + 3) + 8
    for j, lineas in enumerate(encabezados):
        centro = x_columna[j] + (_ANCHO_COLUMNA - _SEPARACION) / 2
        for k, linea in enumerate(lineas):
            cuerpo.append(
                _texto(
                    centro,
                    y + 4 + _TAM_ENCABEZADO + k * (_TAM_ENCABEZADO + 3),
                    "encabezado",
                    linea,
                    centrado=True,
                )
            )
    y += alto_encabezado

    # Filas: el nombre de la intervención y sus cajones.
    for fila in vista.filas:
        alto = max([_ALTO_CAJON, *(_alto_del_cajon(c) for c in fila.celdas)])
        nombre = _envolver(fila.nombre, _ANCHO_ROTULOS - 2 * _RELLENO, _TAM_DATO)
        primera = y + (alto - (_TAM_DATO + 3) * len(nombre)) / 2 + _TAM_DATO
        for k, linea in enumerate(nombre):
            cuerpo.append(_texto(_MARGEN, primera + k * (_TAM_DATO + 3), "rotulo-fila", linea))
        for celda in fila.celdas:
            cuerpo.append(_cajon_svg(celda, x_columna[celda.columna], y, alto))
        y += alto + _SEPARACION
    y += 16

    # Leyenda: un nivel por línea, con la muestra del cajón vacío y, si existe, la nota de tamaño.
    cuerpo.append('<g class="leyenda">')
    cuerpo.append(_texto(_MARGEN, y + _TAM_CIFRA, "seccion", vista.filtros.titulo_niveles))
    y += _TAM_CIFRA + 12
    for nivel in vista.niveles:
        cy = y + _RADIO_DE_LA_MUESTRA
        muestra = VistaBurbuja(
            nivel=nivel.nombre,
            clase_nivel=nivel.clase,
            estudios=nivel.estudios,
            numero=nivel.numero,
            radio=_RADIO_DE_LA_MUESTRA - 2,
            tamano=2 * _RADIO_DE_LA_MUESTRA,
            centro=_RADIO_DE_LA_MUESTRA,
            caja="",
            saturada=False,
        )
        cuerpo.append(_burbuja_svg(muestra, _MARGEN + _RADIO_DE_LA_MUESTRA, cy))
        cuerpo.append(
            _texto(
                _MARGEN + 2 * _RADIO_DE_LA_MUESTRA + 8,
                cy + 5,
                "dato",
                f"{nivel.nombre} ({nivel.cuenta})",
            )
        )
        y += 2 * _RADIO_DE_LA_MUESTRA + 6
    sangria = _MARGEN + 2 * _RADIO_DE_LA_MUESTRA + 8
    cuerpo.append(
        f'<rect class="cajon-vacio" x="{_MARGEN}" y="{y + 1}" '
        f'width="{2 * _RADIO_DE_LA_MUESTRA + 8}" '
        f'height="{2 * _RADIO_DE_LA_MUESTRA - 2}"/>'
    )
    for linea in _envolver(vista.muestra_vacio, ancho - sangria - _MARGEN, _TAM_DATO):
        cuerpo.append(_texto(sangria + 8, y + 5 + _RADIO_DE_LA_MUESTRA, "dato", linea))
        y += _TAM_DATO + 3
    y += 2 * _RADIO_DE_LA_MUESTRA - _TAM_DATO
    if vista.nota_tamano:
        for linea in _envolver(vista.nota_tamano, ancho_de_texto, _TAM_ENCABEZADO):
            y += _TAM_ENCABEZADO + 4
            cuerpo.append(_texto(_MARGEN, y, "tenue", linea))
    cuerpo.append("</g>")
    alto_total = y + _MARGEN + 4

    descripcion = f"{vista.filtros.resumen} {vista.cabecera.corte}"
    cabecera_svg = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto_total}" '
        f'viewBox="0 0 {ancho} {alto_total}" role="img" '
        f'aria-labelledby="titulo-svg descripcion-svg" lang="es">'
        f'<title id="titulo-svg">{escape(vista.titulo)}</title>'
        f'<desc id="descripcion-svg">{escape(descripcion)}</desc>'
        f"<style>{_ESTILO}</style>"
        f"<defs>{_TRAMAS}</defs>"
        f'<rect class="fondo" x="0" y="0" width="{ancho}" height="{alto_total}"/>'
    )
    return (cabecera_svg + "".join(cuerpo) + "</svg>\n").encode("utf-8")


# --------------------------------------------------------------------------------------------
# La tabla (.xlsx)
# --------------------------------------------------------------------------------------------

_FECHA_ZIP: Final = (1980, 1, 1, 0, 0, 0)
"""Hora fija de los archivos del contenedor: el libro no depende del momento en que se genera."""
_CREADOR: Final = "EGM · Medios de vida"
_FILA_DEL_ENCABEZADO: Final = 6
"""Primera fila de la tabla: encima van el título y las tres líneas de cabecera y una en blanco."""


def _numeros_de(celda: VistaCelda) -> str | None:
    """Los N.º de los estudios del cajón, en el orden del archivo; `None` si no tiene ninguno."""
    if not celda.estudios.filas:
        return None
    return ", ".join(textos.numero_o_fila(ref) for ref in celda.estudios.filas)


def _nota_de(celda: VistaCelda) -> str | None:
    """«Ningún estudio registrado» (con filtros, «… con los filtros activos») en un cajón en 0."""
    if celda.rotulo is None:
        return None
    return celda.rotulo[:1].upper() + celda.rotulo[1:]


def _en_utc(fecha: datetime) -> datetime:
    """La fecha en UTC y sin zona, como la serializa `openpyxl` con su sufijo «Z»; una fecha sin
    zona es hora local (NFR-000-09)."""
    return fecha.astimezone(UTC).replace(tzinfo=None)


def _escribir(hoja: Worksheet, fila: int, columna: int, valor: object) -> Cell:
    """Escribe una celda; un texto que empieza por «=» queda como texto y no como fórmula
    (FR-002-16)."""
    celda = hoja.cell(row=fila, column=columna, value=valor)
    if isinstance(valor, str) and valor.startswith("="):
        celda.data_type = "s"
    return celda


_MODIFICADO: Final = re.compile(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)")


def _fijar_la_hora_del_contenedor(contenido: bytes, fecha: datetime) -> bytes:
    """Reescribe el `.zip` del libro con una hora fija en cada archivo y la fecha de lectura como
    fecha de modificación (NFR-000-09): `openpyxl` escribe la hora del reloj al guardar y esa hora
    no debe entrar al resultado."""
    iso = _en_utc(fecha).strftime("%Y-%m-%dT%H:%M:%SZ").encode("ascii")
    salida = io.BytesIO()
    with (
        zipfile.ZipFile(io.BytesIO(contenido)) as origen,
        zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as destino,
    ):
        for info in origen.infolist():
            nuevo = zipfile.ZipInfo(info.filename, date_time=_FECHA_ZIP)
            nuevo.compress_type = zipfile.ZIP_DEFLATED
            nuevo.create_system = 3
            nuevo.external_attr = 0o600 << 16
            datos = origen.read(info.filename)
            if info.filename == "docProps/core.xml":
                datos = _MODIFICADO.sub(rb"\g<1>" + iso + rb"\g<2>", datos)
            destino.writestr(nuevo, datos)
    return salida.getvalue()


def tabla_conteos(vista: VistaMapa) -> bytes:
    """Los conteos del mapa visible como un libro `.xlsx` nuevo (FR-002-16, SC-002-05, NFR-000-09).

    Encima de la tabla: el título, los filtros activos, el nombre del archivo y la fecha de lectura.
    La tabla tiene una fila por cajón, en el orden del mapa (intervención por dimensión): su
    número de estudios, un número por nivel de la leyenda, los N.º de sus estudios y, en un cajón en
    0, «ningún estudio registrado». Los metadatos del libro llevan la fecha de lectura; el reloj no
    interviene. Es un libro nuevo con una sola hoja: nunca la matriz cargada.
    """
    libro = openpyxl.Workbook()
    hoja = libro.active
    assert hoja is not None
    hoja.title = textos.fijo("exportacion.hoja")
    libro.properties.creator = _CREADOR
    libro.properties.lastModifiedBy = _CREADOR
    libro.properties.created = _en_utc(vista.fecha_lectura)
    libro.properties.modified = _en_utc(vista.fecha_lectura)

    cabecera = (
        vista.titulo,
        f"{textos.fijo('exportacion.rotulo.filtros')}: {vista.filtros.resumen}",
        f"{textos.fijo('exportacion.rotulo.archivo')}: {vista.archivo}",
        f"{textos.fijo('exportacion.rotulo.fecha')}: {textos.fecha(vista.fecha_lectura)}",
    )
    for k, linea in enumerate(cabecera, start=1):
        _escribir(hoja, k, 1, linea)
    hoja.cell(row=1, column=1).font = Font(bold=True, size=14)

    niveles = [n.nombre for n in vista.niveles]
    encabezado = [
        textos.fijo("exportacion.col.intervencion"),
        textos.fijo("exportacion.col.dimension"),
        textos.fijo("exportacion.col.estudios"),
        *niveles,
        textos.fijo("exportacion.col.numeros"),
        textos.fijo("exportacion.col.nota"),
    ]
    for columna, texto in enumerate(encabezado, start=1):
        celda = _escribir(hoja, _FILA_DEL_ENCABEZADO, columna, texto)
        celda.font = Font(bold=True)
        celda.alignment = Alignment(wrap_text=True, vertical="top")
    fila_actual = _FILA_DEL_ENCABEZADO
    for fila in vista.filas:
        for celda in fila.celdas:
            fila_actual += 1
            por_nivel = {b.nivel: b.numero for b in celda.burbujas}
            valores = [
                celda.intervencion,
                celda.dimension,
                celda.numero,
                *(por_nivel.get(nivel, 0) for nivel in niveles),
                _numeros_de(celda),
                _nota_de(celda),
            ]
            for columna, valor in enumerate(valores, start=1):
                _escribir(hoja, fila_actual, columna, valor)

    hoja.column_dimensions["A"].width = 42
    hoja.column_dimensions["B"].width = 42
    for columna in range(3, len(encabezado) + 1):
        hoja.column_dimensions[get_column_letter(columna)].width = 20
    hoja.column_dimensions[get_column_letter(len(encabezado) - 1)].width = 26
    hoja.column_dimensions[get_column_letter(len(encabezado))].width = 46
    hoja.freeze_panes = hoja.cell(row=_FILA_DEL_ENCABEZADO + 1, column=3)

    memoria = io.BytesIO()
    libro.save(memoria)
    return _fijar_la_hora_del_contenedor(memoria.getvalue(), vista.fecha_lectura)
