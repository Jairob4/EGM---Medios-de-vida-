"""Plan 002, Fase 1 (T-002-03): estrategias de hypothesis de matrices y de filtros al azar.

Comprueba `tests.constructor.matrices_para_filtros` y `selecciones_de_filtro` (SC-002-01 y
SC-002-03, soporte de P-002-02 y P-002-37). Las propiedades de conteo que las usan están en
`tests/propiedades/`; aquí solo se comprueba que las estrategias:

- generan matrices que el núcleo lee sin error de contrato;
- cubren las variantes que piden los filtros: tipos de fuente y metodologías, niveles con y sin
  «Sin nivel» (celda vacía y valor «No aplica…»), años con extremos y no reconocidos, y campos
  vacíos;
- generan selecciones de filtro que salen de las opciones de cada control, con todos los valores,
  con un subconjunto o sin tocar el control.

La cobertura de variantes se mide sobre los ejemplos que genera hypothesis con el perfil
determinista de `tests/conftest.py`: la misma corrida da siempre los mismos ejemplos.
"""

from collections.abc import Callable
from datetime import datetime
from typing import Any

from hypothesis import find, given, settings
from hypothesis import strategies as st

from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 25, 9, 30)
ANIO = "Año"
TIPO = "Tipo de documento"
FUENTE = "Tipo de fuente"
METODOLOGIA = "Metodología"
NIVEL = "Nivel de evidencia"
PRINCIPAL = "Tipo de intervención (EGM)"


def _recoger(estrategia: st.SearchStrategy[Any], mirar: Callable[[Any], set[str]]) -> set[str]:
    """Las marcas de variante que `mirar` detecta en los ejemplos de la estrategia."""
    vistas: set[str] = set()

    @given(estrategia)
    def corre(ejemplo: Any) -> None:
        vistas.update(mirar(ejemplo))

    corre()
    return vistas


def _buscar_cada_marca(
    estrategia: st.SearchStrategy[Any], mirar: Callable[[Any], set[str]], esperadas: set[str]
) -> None:
    """Para cada marca esperada, busca a propósito un ejemplo que la traiga: no depende de la
    muestra que produzca `hypothesis` en esta corrida (misma técnica que los extremos de tamaño)."""
    for marca in sorted(esperadas):
        buscada = find(
            estrategia,
            lambda e, marca=marca: marca in mirar(e),
            settings=settings(max_examples=2000, database=None, derandomize=True, deadline=None),
        )
        assert marca in mirar(buscada)


# ---- matrices_para_filtros --------------------------------------------------------------------


@given(c.matrices_para_filtros(max_documentos=15))
def test_las_matrices_para_filtros_se_leen_sin_error_de_contrato(matriz: c.MatrizSintetica) -> None:
    """SC-002-01 (soporte): cada matriz generada cumple el contrato; la lectura no la rechaza."""
    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    # Todo documento escrito es una fila leída: ninguna se pierde ni se inventa.
    assert len(resultado.corpus.documentos) == len(matriz.documentos())


def test_las_matrices_para_filtros_respetan_el_maximo_de_documentos() -> None:
    """SC-002-01 (soporte): `max_documentos` acota el número de documentos."""
    estrategia = c.matrices_para_filtros(max_documentos=4)
    tamanos = _recoger(estrategia, lambda m: {f"n{len(m.documentos())}"})
    assert tamanos <= {"n0", "n1", "n2", "n3", "n4"}
    # Los extremos se buscan a propósito y no se esperan de una muestra fija: qué ejemplos produce
    # `hypothesis` cambia con lo que el proceso ya importó (por ejemplo, la capa web cuando antes
    # corren las pruebas de integración), y esta prueba no debe depender de esa suerte.
    for extremo in (0, 4):
        buscada = find(
            estrategia,
            lambda m, extremo=extremo: len(m.documentos()) == extremo,
            settings=settings(max_examples=2000, database=None, derandomize=True, deadline=None),
        )
        assert len(buscada.documentos()) == extremo


def _variantes(matriz: c.MatrizSintetica) -> set[str]:
    """Qué variantes de filtro trae una matriz, según lo escrito en sus documentos."""
    marcas: set[str] = set()
    listas_niveles = matriz.valores_de_lista(NIVEL) or []
    no_aplica = next((v for v in listas_niveles if v.startswith("No aplica")), None)
    for documento in matriz.documentos():
        empirico = str(documento.get(TIPO, "")).startswith("Estudio empírico")
        anio = documento.get(ANIO)
        if isinstance(anio, str):
            marcas.add("anio_texto")
        elif anio in (1980, 2026):
            marcas.add("anio_extremo")
        elif anio is None:
            marcas.add("anio_vacio")
        else:
            marcas.add("anio_entero")
        if FUENTE not in documento:
            marcas.add("fuente_vacia")
        else:
            marcas.add("fuente_con_valor")
        if METODOLOGIA not in documento:
            marcas.add("metodologia_vacia")
        else:
            marcas.add("metodologia_con_valor")
        if empirico and NIVEL not in documento:
            marcas.add("empirico_sin_nivel_vacio")
        elif empirico and documento[NIVEL] == no_aplica:
            marcas.add("empirico_sin_nivel_no_aplica")
        elif empirico:
            marcas.add("empirico_con_nivel")
        if not empirico:
            marcas.add("no_empirico")
    return marcas


def test_las_matrices_para_filtros_cubren_las_variantes_de_los_filtros() -> None:
    """SC-002-03 (soporte): años con extremos y no reconocidos, campos vacíos y «Sin nivel»."""
    _buscar_cada_marca(
        c.matrices_para_filtros(),
        _variantes,
        {
            "anio_entero",
            "anio_extremo",
            "anio_texto",
            "anio_vacio",
            "fuente_con_valor",
            "fuente_vacia",
            "metodologia_con_valor",
            "metodologia_vacia",
            "empirico_con_nivel",
            "empirico_sin_nivel_vacio",
            "empirico_sin_nivel_no_aplica",
            "no_empirico",
        },
    )


def test_los_anios_no_reconocidos_son_texto_que_la_lectura_no_reconoce() -> None:
    """SC-002-03 (soporte): un año de texto llega al corpus como año no reconocido, no como 0."""
    from egm.modelo import AnioNoReconocido

    encontrado: list[bool] = []

    @given(c.matrices_para_filtros(max_documentos=10))
    def corre(matriz: c.MatrizSintetica) -> None:
        escritos = [d.get(ANIO) for d in matriz.documentos()]
        resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
        assert isinstance(resultado, ResultadoLectura)
        leidos = [d.anio for d in resultado.corpus.documentos]
        for escrito, leido in zip(escritos, leidos, strict=True):
            if isinstance(escrito, str):
                assert isinstance(leido, AnioNoReconocido)
                encontrado.append(True)
            elif escrito is None:
                assert leido is None
            else:
                assert leido == escrito

    corre()
    # Una matriz con algún año de texto se busca a propósito y se comprueba aparte.
    con_texto = find(
        c.matrices_para_filtros(max_documentos=10),
        lambda m: any(isinstance(d.get(ANIO), str) for d in m.documentos()),
        settings=settings(max_examples=2000, database=None, derandomize=True, deadline=None),
    )
    resultado = procesar(con_texto.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    for escrito, leido in zip(
        [d.get(ANIO) for d in con_texto.documentos()],
        [d.anio for d in resultado.corpus.documentos],
        strict=True,
    ):
        if isinstance(escrito, str):
            assert isinstance(leido, AnioNoReconocido)
            encontrado.append(True)
    assert encontrado


# ---- selecciones_de_filtro --------------------------------------------------------------------

FUENTES = ["Académica", "Institucional", "Territorial"]
METODOLOGIAS = ["Metodología A", "Metodología B"]
NIVELES = ["Evaluación de impacto", "Estudio de caso", "Sin nivel"]


def _selecciones(anios: tuple[int, int] | None) -> st.SearchStrategy[c.SeleccionDeFiltro]:
    return c.selecciones_de_filtro(
        tipos_fuente=FUENTES, metodologias=METODOLOGIAS, niveles=NIVELES, anios=anios
    )


@given(_selecciones((2010, 2020)))
def test_cada_seleccion_sale_de_las_opciones_de_su_control(seleccion: c.SeleccionDeFiltro) -> None:
    """SC-002-03 (soporte): valores de la lista de cada control y un rango dentro de los años."""
    for elegidos, opciones in (
        (seleccion.tipos_fuente, FUENTES),
        (seleccion.metodologias, METODOLOGIAS),
        (seleccion.niveles, NIVELES),
    ):
        assert elegidos is None or (elegidos and elegidos <= set(opciones))
    assert seleccion.anios is None or 2010 <= seleccion.anios[0] <= seleccion.anios[1] <= 2020


def _de_seleccion(seleccion: c.SeleccionDeFiltro) -> set[str]:
    marcas: set[str] = set()
    for nombre, elegidos, total in (
        ("fuente", seleccion.tipos_fuente, len(FUENTES)),
        ("metodologia", seleccion.metodologias, len(METODOLOGIAS)),
        ("nivel", seleccion.niveles, len(NIVELES)),
    ):
        if elegidos is None:
            marcas.add(f"{nombre}_sin_tocar")
        elif len(elegidos) == total:
            marcas.add(f"{nombre}_todos")
        elif len(elegidos) == 1:
            marcas.add(f"{nombre}_uno")
        else:
            marcas.add(f"{nombre}_varios")
    if seleccion.anios is None:
        marcas.add("anios_sin_tocar")
    elif seleccion.anios == (2010, 2020):
        marcas.add("anios_completo")
    elif seleccion.anios[0] == seleccion.anios[1]:
        marcas.add("anios_un_anio")
    else:
        marcas.add("anios_rango")
    return marcas


def test_las_selecciones_cubren_sin_tocar_todos_uno_y_varios_valores() -> None:
    """SC-002-03 (soporte): los tres casos de cada control y los de la regla de «activo»."""
    _buscar_cada_marca(
        _selecciones((2010, 2020)),
        _de_seleccion,
        {
            "fuente_sin_tocar",
            "fuente_todos",
            "fuente_uno",
            "fuente_varios",
            "metodologia_sin_tocar",
            "metodologia_todos",
            "metodologia_uno",
            "nivel_sin_tocar",
            "nivel_todos",
            "nivel_varios",
            "anios_sin_tocar",
            "anios_completo",
            "anios_un_anio",
            "anios_rango",
        },
    )


def test_sin_anios_reconocidos_el_control_de_anio_nunca_se_selecciona() -> None:
    """SC-002-03 (soporte): si la matriz no trae años reconocidos, no hay rango que elegir."""
    vistas = _recoger(_selecciones(None), lambda s: {repr(s.anios)})
    assert vistas == {"None"}


def test_un_control_sin_opciones_no_se_selecciona() -> None:
    """SC-002-03 (soporte): sin opciones en un control, su selección queda sin tocar."""
    vistas = _recoger(
        c.selecciones_de_filtro(tipos_fuente=[], metodologias=[], niveles=[], anios=None),
        lambda s: {repr((s.tipos_fuente, s.metodologias, s.niveles, s.anios))},
    )
    assert vistas == {"(None, None, None, None)"}
