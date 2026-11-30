"""Plan 002, Fase 3, historia 1 (T-002-10): P-002-14, el número escrito de cada celda.

Sobre matrices sintéticas al azar (`tests.constructor.matrices_para_filtros`) y filtros al azar
(`selecciones_de_filtro`), en el 100 % de las celdas del modelo de vista (`vista_mapa`) el número
escrito es igual a $S(i,j)$ recalculado AQUÍ desde la fórmula del contrato §5 sobre lo que escribió
la estrategia, y a la longitud de su lista de N.º (SC-002-01, SC-000-02, NFR-000-02). Además:

- el número de cada burbuja es la longitud de su lista de N.º y las burbujas de una celda suman el
  número de la celda (cada estudio está en un solo nivel);
- cada radio es $\\min(10\\sqrt{n},\\ 28)$ y la saturación marca solo $10\\sqrt{n} \\ge 28$;
- con un filtro cualquiera, cada celda es un subconjunto de su $S(i,j)$ sin filtro y el número de
  estudios del mapa ($n$) no pasa de $N$.

El oráculo de $S$ está escrito con las fórmulas del contrato y no llama a `egm.conteo`.
"""

import math
from datetime import datetime

from hypothesis import given, settings
from hypothesis import strategies as st

from app import presentacion
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import SIN_NIVEL, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 25, 9, 30)
TIPO = "Tipo de documento"
PRINCIPAL = "Tipo de intervención (EGM)"
SECUNDARIA = "Intervención secundaria (opcional)"


def _leer(matriz: c.MatrizSintetica) -> ResultadoLectura:
    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    return resultado


def _filtro_de(seleccion: c.SeleccionDeFiltro) -> Filtro:
    return Filtro(
        tipos_fuente=seleccion.tipos_fuente,
        metodologias=seleccion.metodologias,
        niveles=seleccion.niveles,
        anios=seleccion.anios,
    )


def _s_del_contrato(matriz: c.MatrizSintetica) -> dict[tuple[str, str], set[int]]:
    """$S(i,j)$ por fila del archivo, desde el contrato §5 y lo que escribió la estrategia."""
    intervenciones = [
        v for v in matriz.valores_de_lista(PRINCIPAL) or [] if not v.startswith("No aplica")
    ]
    dimensiones = matriz.dimensiones()
    ancla = next(v for v in matriz.valores_de_lista(TIPO) or [] if v.startswith("Estudio empírico"))
    s: dict[tuple[str, str], set[int]] = {
        (i, j): set() for i in intervenciones for j in dimensiones
    }
    for posicion, documento in enumerate(matriz.documentos()):
        if documento.get(TIPO) != ancla:
            continue
        i_r = {documento.get(PRINCIPAL), documento.get(SECUNDARIA)} & set(intervenciones)
        j_r = [j for j in dimensiones if documento.get(j) == 1]
        for i in i_r:
            for j in j_r:
                s[(i, j)].add(posicion + 2)  # la fila del archivo
    return s


def _filas(conteo: object) -> set[int]:
    return {ref.fila for ref in conteo.filas}  # type: ignore[attr-defined]


@st.composite
def _matriz_y_filtro(draw: st.DrawFn) -> tuple[c.MatrizSintetica, ResultadoLectura, Filtro]:
    matriz = draw(c.matrices_para_filtros(max_documentos=25))
    r = _leer(matriz)
    anios = [d.anio for d in r.corpus.documentos if isinstance(d.anio, int)]
    seleccion = draw(
        c.selecciones_de_filtro(
            tipos_fuente=list(r.esquema.tipos_fuente.valores),
            metodologias=list(r.esquema.metodologias.valores),
            niveles=[*r.esquema.niveles, SIN_NIVEL],
            anios=(min(anios), max(anios)) if anios else None,
        )
    )
    return matriz, r, _filtro_de(seleccion)


def _vista(r: ResultadoLectura, filtro: Filtro) -> presentacion.VistaMapa:
    return presentacion.vista_mapa(Sesion(r, FECHA, filtro), cargar_configuracion(None).colofon)


@settings(max_examples=60)
@given(_matriz_y_filtro())
def test_p_002_14_el_numero_escrito_es_s_ij_y_la_longitud_de_su_lista(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Filtro],
) -> None:
    """P-002-14 · SC-002-01, SC-000-02: todas las celdas, sin filtro, igual a $S(i,j)$ del
    contrato."""
    matriz, r, _ = caso
    esperado = _s_del_contrato(matriz)
    vista = _vista(r, SIN_FILTRO)

    escritas = {(c_.intervencion, c_.dimension): c_ for f in vista.filas for c_ in f.celdas}
    assert set(escritas) == set(esperado)
    for clave, celda in escritas.items():
        assert celda.numero == len(esperado[clave])
        assert celda.numero == len(celda.estudios.filas) == celda.estudios.valor
        assert _filas(celda.estudios) == esperado[clave]
        assert celda.vacia == (not esperado[clave])
        assert sum(b.numero for b in celda.burbujas) == celda.numero
        for burbuja in celda.burbujas:
            assert burbuja.numero == len(burbuja.estudios.filas) == burbuja.estudios.valor
            assert _filas(burbuja.estudios) <= esperado[clave]
    # Las celdas siguen el orden del archivo: filas por intervención, columnas por dimensión.
    assert [(f.nombre, [c_.dimension for c_ in f.celdas]) for f in vista.filas] == [
        (f.nombre, [d.nombre for d in vista.columnas]) for f in vista.filas
    ]


@settings(max_examples=60)
@given(_matriz_y_filtro())
def test_p_002_14_con_filtro_cada_celda_es_parte_de_su_s_ij_y_n_no_pasa_de_n_total(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Filtro],
) -> None:
    """P-002-14 · SC-002-01: con un filtro, el número sigue siendo la longitud de su lista."""
    matriz, r, filtro = caso
    esperado = _s_del_contrato(matriz)
    vista = _vista(r, filtro)

    for f in vista.filas:
        for celda in f.celdas:
            assert celda.numero == len(celda.estudios.filas)
            assert _filas(celda.estudios) <= esperado[(celda.intervencion, celda.dimension)]
            assert sum(b.numero for b in celda.burbujas) == celda.numero
    assert vista.estudios.valor <= vista.total.valor
    assert vista.con_filtros == (filtro != SIN_FILTRO)


@settings(max_examples=60)
@given(_matriz_y_filtro())
def test_p_002_14_el_radio_y_la_saturacion_siguen_la_formula(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Filtro],
) -> None:
    """P-002-69/70 en propiedades: $r = \\min(10\\sqrt{n}, 28)$; saturada si $10\\sqrt{n} \\ge
    28$."""
    _, r, filtro = caso
    vista = _vista(r, filtro)
    quedan = [b for f in vista.filas for c_ in f.celdas for b in c_.burbujas]
    for burbuja in quedan:
        bruto = 10 * math.sqrt(burbuja.numero)
        assert abs(burbuja.radio - min(bruto, 28.0)) <= 0.005 + 1e-9
        assert burbuja.saturada == (bruto >= 28.0)
        assert burbuja.tamano >= 2 * burbuja.radio
        assert burbuja.tamano == 2 * burbuja.centro
    assert vista.hay_burbuja_saturada == any(b.saturada for b in quedan)
    assert (vista.nota_tamano is not None) == vista.hay_burbuja_saturada
