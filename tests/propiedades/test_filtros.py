"""Plan 002, Fase 4, historia 4 (T-002-17): P-002-37, «n de N» y celdas contra un recálculo propio.

Sobre matrices sintéticas al azar (`tests.constructor.matrices_para_filtros`: tipos de fuente y
metodologías con valor o vacíos, niveles con y sin «Sin nivel», años con extremos, no reconocidos y
vacíos) y selecciones al azar sobre las opciones de cada control (`selecciones_de_filtro`), en todas
las combinaciones se comprueba que el código y un ORÁCULO escrito aquí dan lo mismo:

- las opciones de cada control (`egm.filtros.opciones`);
- qué controles quedan activos (`normalizar` y `activos`, regla del contrato §5);
- $S_\\varphi(i,j) = |\\{ r \\in E : \\varphi(r),\\ i \\in I_r,\\ j \\in J_r \\}|$ en cada
  celda, $n = |\\{ r \\in M : \\varphi(r) \\}|$ y $N = |M|$ (SC-002-01, SC-002-03), tanto en
  `egm.conteo.mapa` como en el modelo de vista del mapa (`vista_mapa`), con su «n de N» solo si hay
  filtros activos;
- la leyenda: una entrada por opción de nivel, marcada según lo aplicado y con su cuenta.

El oráculo se escribe desde las fórmulas del contrato §5 y §9 y desde lo que escribió la estrategia
en la matriz (encabezado → valor); no llama a `egm.conteo`, `egm.filtros` ni `app.presentacion`.
"""

import re
from datetime import datetime
from typing import Any

from hypothesis import given, settings
from hypothesis import strategies as st

from app import presentacion
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm.conteo import mapa
from egm.filtros import Seleccion, activos, normalizar, opciones
from egm.modelo import SIN_NIVEL, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 25, 9, 30)
TIPO = "Tipo de documento"
FUENTE = "Tipo de fuente"
PRINCIPAL = "Tipo de intervención (EGM)"
SECUNDARIA = "Intervención secundaria (opcional)"
METODOLOGIA = "Metodología"
NIVEL = "Nivel de evidencia"
ANIO = "Año"
NO_APLICA = "No aplica"
EMPIRICO = "Estudio empírico"


class Esperado:
    """Lo que el contrato dice de una matriz y una selección, recalculado desde lo escrito."""

    def __init__(self, matriz: c.MatrizSintetica) -> None:
        self.documentos = matriz.documentos()
        lista_i = matriz.valores_de_lista(PRINCIPAL) or []
        lista_n = matriz.valores_de_lista(NIVEL) or []
        lista_t = matriz.valores_de_lista(TIPO) or []
        self.intervenciones = [v for v in lista_i if not v.startswith(NO_APLICA)]
        self.niveles = [v for v in lista_n if not v.startswith(NO_APLICA)]
        self.fuentes = list(matriz.valores_de_lista(FUENTE) or [])
        self.metodologias = list(matriz.valores_de_lista(METODOLOGIA) or [])
        self.dimensiones = matriz.dimensiones()
        self.ancla = next(v for v in lista_t if v.startswith(EMPIRICO))
        # Filas del archivo (el encabezado es la fila 1).
        self.filas = {posicion + 2: d for posicion, d in enumerate(self.documentos)}

    # -- Conjuntos del contrato §5 -------------------------------------------------------------

    def i_r(self, d: dict[str, Any]) -> set[str]:
        presentes = {d.get(PRINCIPAL), d.get(SECUNDARIA)}
        return {i for i in self.intervenciones if i in presentes}

    def j_r(self, d: dict[str, Any]) -> list[str]:
        return [j for j in self.dimensiones if d.get(j) == 1]

    def en_el_mapa(self) -> dict[int, dict[str, Any]]:
        """$M$: empíricos con intervención y al menos una dimensión en 1."""
        return {
            fila: d
            for fila, d in self.filas.items()
            if d.get(TIPO) == self.ancla and self.i_r(d) and self.j_r(d)
        }

    def nivel_de(self, d: dict[str, Any]) -> str:
        """El nivel de un estudio: el de la lista o «Sin nivel» (vacío, «No aplica…» o ajeno)."""
        nivel = d.get(NIVEL)
        return nivel if nivel in self.niveles else SIN_NIVEL

    # -- Opciones de cada control (contrato §4.2, §9; FR-002-09, FR-002-12) ------------------------

    def opciones_de_nivel(self) -> list[str]:
        sin_nivel_en_el_mapa = any(
            self.nivel_de(d) == SIN_NIVEL for d in self.en_el_mapa().values()
        )
        hay_no_empiricos = any(
            d.get(TIPO) is not None and d.get(TIPO) != self.ancla for d in self.documentos
        )
        extra = [SIN_NIVEL] if sin_nivel_en_el_mapa or hay_no_empiricos else []
        return [*self.niveles, *extra]

    def opciones_de_anio(self) -> tuple[int, int] | None:
        anios = [d[ANIO] for d in self.documentos if isinstance(d.get(ANIO), int)]
        return (min(anios), max(anios)) if anios else None

    # -- Regla de «activo» y predicado φ (contrato §5) --------------------------------------------

    def activos(self, s: c.SeleccionDeFiltro) -> dict[str, Any]:
        """Los controles que la selección deja activos y lo que cada uno deja pasar."""
        resultado: dict[str, Any] = {}
        for nombre, marcado, ofrecidas in (
            ("tipos_fuente", s.tipos_fuente, self.fuentes),
            ("metodologias", s.metodologias, self.metodologias),
            ("niveles", s.niveles, self.opciones_de_nivel()),
        ):
            if marcado is not None and not set(ofrecidas) <= marcado:
                resultado[nombre] = marcado & set(ofrecidas)
        limites = self.opciones_de_anio()
        if s.anios is not None and limites is not None:
            desde, hasta = s.anios
            if desde > limites[0] or hasta < limites[1]:
                resultado["anios"] = (max(desde, limites[0]), min(hasta, limites[1]))
        return resultado

    def cumple(self, d: dict[str, Any], controles: dict[str, Any]) -> bool:
        """φ(r): conjunción de los controles activos; una celda vacía no cumple, salvo el nivel."""
        if "tipos_fuente" in controles and d.get(FUENTE) not in controles["tipos_fuente"]:
            return False
        if "metodologias" in controles and d.get(METODOLOGIA) not in controles["metodologias"]:
            return False
        if "niveles" in controles and self.nivel_de(d) not in controles["niveles"]:
            return False
        if "anios" in controles:
            anio = d.get(ANIO)
            desde, hasta = controles["anios"]
            if not (isinstance(anio, int) and desde <= anio <= hasta):
                return False
        return True

    def s_phi(self, controles: dict[str, Any]) -> dict[tuple[str, str], set[int]]:
        """$S_\\varphi(i,j)$ por fila del archivo."""
        celdas: dict[tuple[str, str], set[int]] = {
            (i, j): set() for i in self.intervenciones for j in self.dimensiones
        }
        for fila, d in self.filas.items():
            if d.get(TIPO) != self.ancla or not self.cumple(d, controles):
                continue
            for i in self.i_r(d):
                for j in self.j_r(d):
                    celdas[(i, j)].add(fila)
        return celdas


def _leer(matriz: c.MatrizSintetica) -> ResultadoLectura:
    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    return resultado


def _filas(conteo: object) -> set[int]:
    return {ref.fila for ref in conteo.filas}  # type: ignore[attr-defined]


@st.composite
def _caso(
    draw: st.DrawFn,
) -> tuple[c.MatrizSintetica, ResultadoLectura, Esperado, c.SeleccionDeFiltro]:
    matriz = draw(c.matrices_para_filtros(max_documentos=25))
    esperado = Esperado(matriz)
    seleccion = draw(
        c.selecciones_de_filtro(
            tipos_fuente=esperado.fuentes,
            metodologias=esperado.metodologias,
            niveles=esperado.opciones_de_nivel(),
            anios=esperado.opciones_de_anio(),
        )
    )
    return matriz, _leer(matriz), esperado, seleccion


def _como_seleccion(s: c.SeleccionDeFiltro) -> Seleccion:
    return Seleccion(
        tipos_fuente=s.tipos_fuente,
        metodologias=s.metodologias,
        niveles=s.niveles,
        anios=s.anios,
    )


@settings(max_examples=80)
@given(_caso())
def test_p_002_37_las_opciones_y_los_controles_activos_son_los_del_contrato(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Esperado, c.SeleccionDeFiltro],
) -> None:
    """P-002-37 · FR-002-09, FR-002-12, FR-002-19: opciones y regla de «activo» del contrato."""
    _, r, esperado, seleccion = caso

    o = opciones(r.esquema, r.corpus)
    assert list(o.tipos_fuente) == esperado.fuentes
    assert list(o.metodologias) == esperado.metodologias
    assert list(o.niveles) == esperado.opciones_de_nivel()
    assert o.anios == esperado.opciones_de_anio()

    filtro = normalizar(_como_seleccion(seleccion), o)
    controles = esperado.activos(seleccion)
    assert set(activos(filtro)) == set(controles)
    assert filtro.tipos_fuente == controles.get("tipos_fuente")
    assert filtro.metodologias == controles.get("metodologias")
    assert filtro.niveles == controles.get("niveles")
    assert filtro.anios == controles.get("anios")


@settings(max_examples=80)
@given(_caso())
def test_p_002_37_n_de_n_y_cada_celda_coinciden_con_el_recalculo_independiente(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Esperado, c.SeleccionDeFiltro],
) -> None:
    """P-002-37 · SC-002-03, SC-002-01: $n$, $N$ y $S_\\varphi(i,j)$ del núcleo y de la vista."""
    _, r, esperado, seleccion = caso
    filtro = normalizar(_como_seleccion(seleccion), opciones(r.esquema, r.corpus))
    controles = esperado.activos(seleccion)

    del_mapa = esperado.en_el_mapa()
    n_esperado = {fila for fila, d in del_mapa.items() if esperado.cumple(d, controles)}
    s_esperado = esperado.s_phi(controles)

    m = mapa(r.esquema, r.corpus, filtro)
    assert _filas(m.total) == set(del_mapa)  # N = |M|, sin filtrar
    assert _filas(m.estudios) == n_esperado  # n = |{r ∈ M : φ(r)}|
    assert {clave: _filas(celda.conteo) for clave, celda in m.celdas.items()} == s_esperado
    for celda in m.celdas.values():
        assert celda.conteo.valor == len(celda.conteo.filas)

    vista = presentacion.vista_mapa(Sesion(r, FECHA, filtro), cargar_configuracion(None).colofon)
    assert vista.total.valor == len(del_mapa)
    assert vista.estudios.valor == len(n_esperado)
    escritas = {(c_.intervencion, c_.dimension): c_.numero for f in vista.filas for c_ in f.celdas}
    assert escritas == {clave: len(filas) for clave, filas in s_esperado.items()}

    # «n de N» solo con filtros activos (FR-002-13, US-002-4.13).
    assert vista.con_filtros == bool(controles)
    assert vista.filtros.numero_de_activos == len(controles)
    de_n = re.findall(r"(\d+) de (\d+) estudios", vista.filtros.resumen)
    if controles:
        assert de_n == [(str(len(n_esperado)), str(len(del_mapa)))]
    else:
        assert de_n == []


@settings(max_examples=60)
@given(_caso())
def test_p_002_37_la_leyenda_es_el_control_de_nivel_con_su_cuenta_en_el_mapa(
    caso: tuple[c.MatrizSintetica, ResultadoLectura, Esperado, c.SeleccionDeFiltro],
) -> None:
    """P-002-37 · FR-002-12: una entrada por opción de nivel, marcada según lo aplicado y con la
    cuenta de los estudios del mapa que cumplen el filtro en ese nivel."""
    _, r, esperado, seleccion = caso
    filtro = normalizar(_como_seleccion(seleccion), opciones(r.esquema, r.corpus))
    controles = esperado.activos(seleccion)
    vista = presentacion.vista_mapa(Sesion(r, FECHA, filtro), cargar_configuracion(None).colofon)

    ofrecidos = esperado.opciones_de_nivel()
    assert [n.nombre for n in vista.niveles] == ofrecidos
    assert [n.posicion for n in vista.niveles] == list(range(len(ofrecidos)))
    assert [n.valor for n in vista.niveles] == [str(p) for p in range(len(ofrecidos))]
    for entrada in vista.niveles:
        cuenta = {
            fila
            for fila, d in esperado.en_el_mapa().items()
            if esperado.cumple(d, controles) and esperado.nivel_de(d) == entrada.nombre
        }
        assert _filas(entrada.estudios) == cuenta
        assert entrada.numero == len(cuenta)
        marcada = ("niveles" not in controles) or entrada.nombre in controles["niveles"]
        assert entrada.marcado == marcada
    assert [n.nombre for n in vista.filtros.niveles] == ofrecidos
