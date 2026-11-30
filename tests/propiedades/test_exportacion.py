"""Plan 002, Fase 7, historia 5 (T-002-38): P-002-60, la tabla exportada es el mapa visible.

Sobre las mismas matrices y selecciones al azar de `test_filtros.py` (las estrategias de T-002-03:
`matrices_para_filtros` y `selecciones_de_filtro`), con y sin filtros, se comprueba que cada fila de
la tabla exportada trae, para su cajón, el mismo número, el mismo desglose por nivel y los mismos
N.º que un ORÁCULO escrito desde el contrato (§5 y §9): el de `Esperado`, que no llama a
`egm.conteo`, `egm.filtros`, `app.presentacion` ni `app.exportacion`. Además, esa tabla coincide
celda a celda con el modelo de vista del mapa (el mapa visible) y la imagen trae el mismo número
escrito en cada cajón (SC-002-05).
"""

import io
from datetime import datetime
from typing import Any
from xml.etree import ElementTree

import openpyxl
from hypothesis import given, settings

from app import exportacion, presentacion
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm.filtros import normalizar, opciones
from egm.modelo import SIN_NIVEL, ResultadoLectura
from tests import constructor as c
from tests.propiedades.test_filtros import Esperado, _caso, _como_seleccion

FECHA = datetime(2026, 11, 25, 9, 30)
NUMERO = "N°"
SVG = "{http://www.w3.org/2000/svg}"


def _tabla(
    contenido: bytes,
) -> tuple[list[Any], dict[tuple[Any, Any], list[Any]]]:
    hoja = openpyxl.load_workbook(io.BytesIO(contenido)).active
    assert hoja is not None
    filas = [list(f) for f in hoja.iter_rows(values_only=True)]
    donde = next(k for k, f in enumerate(filas) if f[0] == "Intervención")
    return filas[donde], {(f[0], f[1]): f for f in filas[donde + 1 :] if f[0] is not None}


def _vista(r: ResultadoLectura, seleccion: c.SeleccionDeFiltro) -> presentacion.VistaMapa:
    filtro = normalizar(_como_seleccion(seleccion), opciones(r.esquema, r.corpus))
    return presentacion.vista_mapa(Sesion(r, FECHA, filtro), cargar_configuracion(None).colofon)


@settings(max_examples=60)
@given(_caso())
def test_p_002_60_la_tabla_exportada_coincide_con_el_recalculo_independiente(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Esperado, c.SeleccionDeFiltro],
) -> None:
    """P-002-60 · SC-002-05, FR-002-16: por cajón, el número, el desglose por nivel y los N.º de la
    tabla son los del oráculo $S_\\varphi(i,j)$, con y sin filtros."""
    _, r, esperado, seleccion = caso
    controles = esperado.activos(seleccion)
    s_esperado = esperado.s_phi(controles)
    vista = _vista(r, seleccion)

    encabezado, filas = _tabla(exportacion.tabla_conteos(vista))

    assert set(filas) == set(s_esperado)  # una fila por cajón, ni una más ni una menos
    assert len(filas) == len(esperado.intervenciones) * len(esperado.dimensiones)
    columna = {nombre: k for k, nombre in enumerate(encabezado)}
    for (i, j), referencias in s_esperado.items():
        fila = filas[(i, j)]
        assert fila[columna["Estudios"]] == len(referencias), (i, j)
        por_nivel: dict[str, int] = {}
        for numero_de_fila in referencias:
            nivel = esperado.nivel_de(esperado.filas[numero_de_fila])
            por_nivel[nivel] = por_nivel.get(nivel, 0) + 1
        for nivel in (*esperado.niveles, SIN_NIVEL):
            if nivel in columna:
                assert fila[columna[nivel]] == por_nivel.get(nivel, 0), (i, j, nivel)
            else:  # un nivel que el control no ofrece no puede tener estudios en el mapa
                assert por_nivel.get(nivel, 0) == 0, (i, j, nivel)
        escritos = fila[columna["N.º de los estudios"]]
        numeros = set(escritos.split(", ")) if escritos else set()
        esperados = {str(esperado.filas[f][NUMERO]) for f in referencias}
        assert numeros == esperados, (i, j)
        assert (fila[columna["Nota"]] is not None) == (len(referencias) == 0), (i, j)


@settings(max_examples=60)
@given(_caso())
def test_p_002_60_la_tabla_exportada_es_celda_a_celda_el_mapa_visible(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Esperado, c.SeleccionDeFiltro],
) -> None:
    """P-002-60 · SC-002-05: el mismo número por cajón y por nivel que el modelo de vista, y el
    mismo número escrito en cada cajón de la imagen."""
    _, r, _, seleccion = caso
    vista = _vista(r, seleccion)

    encabezado, filas = _tabla(exportacion.tabla_conteos(vista))
    columna = {nombre: k for k, nombre in enumerate(encabezado)}
    raiz = ElementTree.fromstring(exportacion.imagen_mapa(vista))
    cajones = {
        (int(g.attrib["data-fila"]), int(g.attrib["data-columna"])): g
        for g in raiz.iter(f"{SVG}g")
        if g.attrib.get("class") == "cajon"
    }

    assert len(cajones) == vista.numero_de_intervenciones * vista.numero_de_dimensiones
    for fila_de_vista in vista.filas:
        for celda in fila_de_vista.celdas:
            fila = filas[(celda.intervencion, celda.dimension)]
            assert fila[columna["Estudios"]] == celda.numero
            por_nivel = {b.nivel: b.numero for b in celda.burbujas}
            for nivel in vista.niveles:
                assert fila[columna[nivel.nombre]] == por_nivel.get(nivel.nombre, 0)
            numeros_escritos = [
                "".join(t.itertext())
                for t in cajones[(celda.fila, celda.columna)].iter(f"{SVG}text")
                if t.attrib["class"] == "cifra"
            ]
            assert numeros_escritos == [str(b.numero) for b in celda.burbujas]
            assert len(list(cajones[(celda.fila, celda.columna)].iter(f"{SVG}circle"))) >= len(
                celda.burbujas
            )
            assert (celda.rotulo is not None) == (fila[columna["Nota"]] is not None)
