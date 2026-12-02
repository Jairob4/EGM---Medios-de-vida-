"""Plan 003, historia 2 parte B (T-003-40): conclusiones 4 a 6 y su texto (M07, M09, M10).

Pruebas P-003-40, P-003-41, P-003-43, P-003-44 y P-003-46. Los esperados están escritos a mano a
partir del apéndice A del contrato, del spec 003 y de los docstrings de los fixtures en
`tests/constructor.py` (FX-A, FX-003-03, FX-003-11 y FX-003-13); ninguno sale de ejecutar el código
bajo prueba. Ninguna cifra viene de la lámina 7 de la presentación del equipo.
"""

import functools
from datetime import datetime

from egm import textos
from egm.conclusiones import (
    ANIO_NO_RECONOCIDO_FILA,
    C4_DIMENSIONES_JUNTAS,
    C4_DIMENSIONES_NUNCA,
    C4_DIMENSIONES_SIN_ESTUDIOS,
    C4_INTERVENCIONES_JUNTAS,
    C5_ANIO,
    C5_METODOLOGIA,
    C5_TIPO_DOCUMENTO,
    C5_TIPO_FUENTE,
    SIN_DILIGENCIAR_FILA,
    SIN_TIPO_VALIDO_FILA,
    Conclusion,
    ItemConclusion,
    cifras_clave,
    conclusiones,
)
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import Conteo, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 30, 9, 0)
FXA = "instancia_ejemplo.xlsx"
NUNCA = "003-dimensiones-nunca-juntas.xlsx"
COMPOSICION = "003-composicion.xlsx"
TEXTOS = "003-textos-por-celda.xlsx"
SIN_ESTUDIOS = "003-sin-estudios-en-mapa.xlsx"


@functools.cache
def _leer(nombre: str) -> ResultadoLectura:
    contenido = (c.carpeta_de_fixtures() / nombre).read_bytes()
    resultado = procesar(contenido, nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


@functools.cache
def _seis(nombre: str) -> tuple[Conclusion, ...]:
    r = _leer(nombre)
    todas = conclusiones(r.esquema, r.corpus)
    assert [x.numero for x in todas] == [1, 2, 3, 4, 5, 6]
    return todas


def _n(conteo: Conteo) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]


def _texto(conclusion: Conclusion, nombre: str) -> textos.TextoConclusion:
    r = _leer(nombre)
    total = cifras_clave(r.esquema, r.corpus).total_celdas
    return textos.conclusion(
        conclusion, False, fecha_lectura=r.identificacion.fecha_lectura, total_cruces=total
    )


def _de_tipo(conclusion: Conclusion, rotulo: str) -> list[ItemConclusion]:
    return [item for item in conclusion.detalle if item.rotulo == rotulo]


def _reparto(conclusion: Conclusion, rotulo: str) -> dict[str, list[int]]:
    (item,) = _de_tipo(conclusion, rotulo)
    return {valor: _n(conteo) for valor, conteo in item.composicion}


# --- P-003-40 · US-003-2.5, FR-003-08 -----------------------------------------------------------


def test_p_003_40_un_estudio_analiza_dos_intervenciones_juntas() -> None:
    """P-003-40 · US-003-2.5: el N.º 7 analiza Acompañamiento técnico con Transferencia."""
    c4 = _seis(FXA)[3]
    assert c4.caso == "con_casos"
    assert _n(c4.sosten) == [7]
    assert _n(c4.revisados) == [7]
    (par,) = _de_tipo(c4, C4_INTERVENCIONES_JUNTAS)
    assert par.par == ("Transferencia de activos", "Acompañamiento técnico")
    assert _n(par.conteo) == [7]


def test_p_003_40_tres_dimensiones_se_miden_juntas_en_un_estudio() -> None:
    """P-003-40 · US-003-2.5: Vulnerabilidad, Humano y Financiero, en 1 estudio (N.º 7)."""
    c4 = _seis(FXA)[3]
    (grupo,) = _de_tipo(c4, C4_DIMENSIONES_JUNTAS)
    assert [d for d, _ in grupo.composicion] == ["Vulnerabilidad", "Humano", "Financiero"]
    assert _n(grupo.conteo) == [7]
    assert _de_tipo(c4, C4_DIMENSIONES_NUNCA) == []
    (sin,) = _de_tipo(c4, C4_DIMENSIONES_SIN_ESTUDIOS)
    assert [d for d, _ in sin.composicion] == [
        "Social",
        "Natural",
        "Físico",
        "Estructuras y procesos",
        "Sostenibilidad",
    ]
    assert sin.conteo.valor == 0


def test_p_003_40_el_texto_de_la_conclusion_4() -> None:
    """P-003-40 · US-003-2.5: las frases de lo que aparece junto."""
    t = _texto(_seis(FXA)[3], FXA)
    assert t.titulo == "Qué aparece junto"
    assert t.parrafos == (
        "1 estudio (N.º 7) analiza Acompañamiento técnico junto con Transferencia de activos.",
        "Vulnerabilidad, Humano y Financiero se miden juntas en 1 estudio (N.º 7).",
        "Social, Natural, Físico, Estructuras y procesos y Sostenibilidad no se miden en ningún "
        "estudio registrado del mapa, ni solas ni junto con otras. Esto se refiere solo a los "
        "estudios registrados en la matriz.",
    )
    assert t.nota == "Se revisó 1 estudio del mapa: N.º 7."


# --- P-003-41 · US-003-2.9, FR-003-08 ------------------------------------------------------------


def test_p_003_41_dos_dimensiones_en_estudios_distintos_nunca_se_miden_juntas() -> None:
    """P-003-41 · US-003-2.9: Dimensión 1 y Dimensión 2, cada una en 1 estudio y ninguna junta."""
    c4 = _seis(NUNCA)[3]
    assert c4.caso == "con_casos"
    assert _de_tipo(c4, C4_INTERVENCIONES_JUNTAS) == []
    assert _de_tipo(c4, C4_DIMENSIONES_JUNTAS) == []
    (nunca,) = _de_tipo(c4, C4_DIMENSIONES_NUNCA)
    assert nunca.par == ("Dimensión 1", "Dimensión 2")
    assert nunca.conteo.valor == 0
    (sin,) = _de_tipo(c4, C4_DIMENSIONES_SIN_ESTUDIOS)
    assert [d for d, _ in sin.composicion] == [f"Dimensión {k}" for k in range(3, 9)]


def test_p_003_41_el_texto_aclara_que_es_sobre_los_estudios_registrados() -> None:
    """P-003-41 · US-003-2.9: «ningún estudio registrado mide juntas»."""
    t = _texto(_seis(NUNCA)[3], NUNCA)
    unido = " ".join(t.parrafos)
    assert "Dimensión 1 con Dimensión 2" in unido
    assert "Ningún estudio registrado mide juntas estas dimensiones:" in unido
    nunca = next(p for p in t.parrafos if "mide juntas estas dimensiones" in p)
    assert nunca.startswith("Ningún estudio registrado mide juntas estas dimensiones: ")
    assert nunca.endswith(".")
    assert t.parrafos[0] == "Ningún estudio registrado analiza dos intervenciones a la vez."
    assert t.parrafos[1] == "Ningún estudio registrado marca dos o más dimensiones a la vez."


def test_p_003_41_sin_estudios_en_el_mapa_la_conclusion_4_no_tiene_casos() -> None:
    """P-003-41 · FR-003-11: sin estudios en el mapa, «sin casos» y 0 revisados."""
    c4 = _seis(SIN_ESTUDIOS)[3]
    assert c4.caso == "sin_casos"
    assert c4.detalle == ()
    assert c4.revisados.valor == 0
    t = _texto(c4, SIN_ESTUDIOS)
    assert "no hay estudios registrados en el mapa" in " ".join(t.parrafos)


# --- P-003-43 · US-003-2.6, FR-003-09 ------------------------------------------------------------


def test_p_003_43_la_composicion_de_fx_a() -> None:
    """P-003-43 · US-003-2.6: 27 documentos; fuente y metodología del apéndice A."""
    c5 = _seis(FXA)[4]
    assert c5.caso == "con_casos"
    assert c5.sosten.valor == c5.revisados.valor == 27
    fuente = {v: len(x) for v, x in _reparto(c5, C5_TIPO_FUENTE).items()}
    assert fuente == {
        "Académica": 6,
        "Institucional": 1,
        "Territorial": 0,
        SIN_DILIGENCIAR_FILA: 20,
    }
    metodologia = {v: len(x) for v, x in _reparto(c5, C5_METODOLOGIA).items()}
    assert metodologia["Conceptual/teórica"] == 6
    assert metodologia["Evaluación de impacto"] == 1
    assert metodologia[SIN_DILIGENCIAR_FILA] == 20
    assert sum(metodologia.values()) == 27


def test_p_003_43_tipo_de_documento_y_anios_de_fx_a() -> None:
    """P-003-43 · US-003-2.6: tipos del apéndice A y años de 1992 a 2026."""
    c5 = _seis(FXA)[4]
    tipos = {v: len(x) for v, x in _reparto(c5, C5_TIPO_DOCUMENTO).items()}
    assert tipos["Estudio empírico (evaluación/caso)"] == 7
    assert tipos[SIN_TIPO_VALIDO_FILA] == 0
    assert sum(tipos.values()) == 27
    assert sorted(tipos.values()) == [0, 1, 3, 3, 4, 7, 9]
    anios = _reparto(c5, C5_ANIO)
    reconocidos = [
        int(a) for a in anios if a not in (SIN_DILIGENCIAR_FILA, ANIO_NO_RECONOCIDO_FILA)
    ]
    assert min(reconocidos) == 1992
    assert max(reconocidos) == 2026
    assert sum(len(x) for x in anios.values()) == 27


def test_p_003_43_el_texto_de_la_conclusion_5() -> None:
    """P-003-43 · US-003-2.6: 27 documentos, 20 sin tipo de fuente, el más reciente de 2026."""
    t = _texto(_seis(FXA)[4], FXA)
    (primero, *_) = t.parrafos
    sin_fuente = ", ".join(str(n) for n in range(8, 27)) + " y 27"  # N.º 8 a 27 (FX-A)
    assert primero == (
        "La matriz tiene 27 documentos. "
        f"20 no tienen el tipo de fuente diligenciado (N.º {sin_fuente}). "
        "Los años van de 1992 a 2026; el más reciente es de 2026."
    )
    leyendas = [x.leyenda for x in t.tablas]
    assert leyendas == ["Tipo de documento", "Tipo de fuente", "Metodología", "Año"]
    fuente = {f.rotulo: f.celdas for f in t.tablas[1].filas}
    assert fuente["Académica"] == ("6 (N.º 1, 2, 3, 4, 5 y 6)",)
    assert fuente["Institucional"] == ("1 (N.º 7)",)
    assert fuente["Territorial"] == ("0",)
    assert fuente["Sin diligenciar"] == (f"20 (N.º {sin_fuente})",)
    assert t.tablas[1].columnas == ()
    assert t.titulo_lista == "27 documentos"


# --- P-003-44 · FR-003-09, casos borde de año ----------------------------------------------------


def test_p_003_44_los_repartos_de_fx_003_11() -> None:
    """P-003-44 · FR-003-09: «sin diligenciar» en cada reparto; tipo fuera de lista aparte."""
    c5 = _seis(COMPOSICION)[4]
    assert c5.sosten.valor == 7
    tipos = _reparto(c5, C5_TIPO_DOCUMENTO)
    assert tipos["Estudio empírico (evaluación/caso)"] == [1]
    assert tipos["Documento teórico"] == [2, 3]
    assert tipos["Documento normativo"] == [4, 5]
    assert tipos[SIN_TIPO_VALIDO_FILA] == [6, 7]
    fuente = _reparto(c5, C5_TIPO_FUENTE)
    assert fuente["Académica"] == [1, 4, 6]
    assert fuente["Institucional"] == [5, 7]
    assert fuente["Territorial"] == [3]
    assert fuente[SIN_DILIGENCIAR_FILA] == [2]
    metodologia = _reparto(c5, C5_METODOLOGIA)
    assert metodologia["Metodología A"] == [1, 4, 6]
    assert metodologia["Metodología B"] == [2, 5]
    assert metodologia["Metodología C"] == [7]
    assert metodologia[SIN_DILIGENCIAR_FILA] == [3]


def test_p_003_44_el_anio_no_reconocido_va_aparte_de_sin_diligenciar() -> None:
    """P-003-44 · contrato §4 regla 12: N.º 4 sin diligenciar y N.º 5 «s. f.» no reconocido."""
    anios = _reparto(_seis(COMPOSICION)[4], C5_ANIO)
    assert anios[SIN_DILIGENCIAR_FILA] == [4]
    assert anios[ANIO_NO_RECONOCIDO_FILA] == [5]
    esperado = {"2010": [1], "2015": [2], "2020": [3], "2012": [6], "2018": [7]}
    assert {a: x for a, x in anios.items() if a in esperado} == esperado
    assert list(anios)[:5] == ["2010", "2012", "2015", "2018", "2020"]


def test_p_003_44_el_texto_muestra_las_filas_visibles() -> None:
    """P-003-44 · FR-003-09: «Sin diligenciar» y «Sin dato» (año no reconocido o tipo no válido)."""
    t = _texto(_seis(COMPOSICION)[4], COMPOSICION)
    assert t.parrafos[0] == (
        "La matriz tiene 7 documentos. 1 no tiene el tipo de fuente diligenciado (N.º 2). "
        "Los años van de 2010 a 2020; el más reciente es de 2020."
    )
    por_leyenda = {x.leyenda: {f.rotulo: f.celdas for f in x.filas} for x in t.tablas}
    assert por_leyenda["Tipo de documento"]["Sin dato"] == ("2 (N.º 6 y 7)",)
    assert por_leyenda["Tipo de fuente"]["Sin diligenciar"] == ("1 (N.º 2)",)
    assert por_leyenda["Metodología"]["Sin diligenciar"] == ("1 (N.º 3)",)
    assert por_leyenda["Año"]["Sin diligenciar"] == ("1 (N.º 4)",)
    assert por_leyenda["Año"]["Sin dato"] == ("1 (N.º 5)",)
    assert por_leyenda["Año"]["2010"] == ("1 (N.º 1)",)
    assert t.notas_de_lectura  # la aclaración del reparto por año


def _filas_de_texto(t: textos.TextoConclusion) -> dict[str, dict[str, int]]:
    """Por tabla del texto: rótulo de fila → su conteo (cada fila trae un solo número)."""
    return {x.leyenda: {f.rotulo: int(f.celdas[0].split()[0]) for f in x.filas} for x in t.tablas}


def _cuadra_por_tabla(
    nombre: str,
    filtro: Filtro,
    filas_de_la_conclusion: list[int],
    esperado: dict[str, dict[str, list[int]]],
) -> None:
    """COR-035 · P-003-44: en cada una de las cuatro tablas las filas son disjuntas, su unión es la
    lista de la conclusión y su suma, el número de documentos. Esperados a mano (FX-003-11)."""
    r = _leer(nombre)
    c5 = conclusiones(r.esquema, r.corpus, filtro)[4]
    assert _n(c5.sosten) == filas_de_la_conclusion
    assert c5.sosten.valor == len(filas_de_la_conclusion)
    for leyenda, reparto in esperado.items():
        (item,) = _de_tipo(c5, leyenda)
        por_valor = {valor: _n(conteo) for valor, conteo in item.composicion}
        assert {k: sorted(v) for k, v in por_valor.items() if v} == {
            k: sorted(v) for k, v in reparto.items()
        }, leyenda
        todos = [n for v in por_valor.values() for n in v]
        assert len(todos) == len(set(todos)), leyenda  # disjuntas
        assert sorted(todos) == filas_de_la_conclusion, leyenda  # su unión es la lista
    texto = textos.conclusion(
        c5,
        filtro != SIN_FILTRO,
        fecha_lectura=r.identificacion.fecha_lectura,
        total_cruces=cifras_clave(r.esquema, r.corpus).total_celdas,
    )
    tablas = _filas_de_texto(texto)
    assert len(tablas) == 4
    for leyenda, filas in tablas.items():
        assert sum(filas.values()) == len(filas_de_la_conclusion), (
            leyenda
        )  # su suma, los documentos


def test_p_003_44_cada_tabla_suma_los_documentos_y_sus_filas_son_disjuntas_sin_filtro() -> None:
    """P-003-44 · COR-035, regla 4: FX-003-11 sin filtro, 7 documentos; «Sin dato» es una fila."""
    _cuadra_por_tabla(
        COMPOSICION,
        SIN_FILTRO,
        [1, 2, 3, 4, 5, 6, 7],
        {
            C5_TIPO_DOCUMENTO: {
                "Estudio empírico (evaluación/caso)": [1],
                "Documento teórico": [2, 3],
                "Documento normativo": [4, 5],
                SIN_TIPO_VALIDO_FILA: [6, 7],
            },
            C5_TIPO_FUENTE: {
                "Académica": [1, 4, 6],
                "Institucional": [5, 7],
                "Territorial": [3],
                SIN_DILIGENCIAR_FILA: [2],
            },
            C5_METODOLOGIA: {
                "Metodología A": [1, 4, 6],
                "Metodología B": [2, 5],
                "Metodología C": [7],
                SIN_DILIGENCIAR_FILA: [3],
            },
            C5_ANIO: {
                "2010": [1],
                "2015": [2],
                "2020": [3],
                "2012": [6],
                "2018": [7],
                SIN_DILIGENCIAR_FILA: [4],
                ANIO_NO_RECONOCIDO_FILA: [5],
            },
        },
    )


def test_p_003_44_cada_tabla_suma_los_documentos_con_filtro_de_fuente() -> None:
    """P-003-44 · COR-035, regla 4: FX-003-11 con solo «Académica» (N.º 1, 4 y 6) y con solo
    «Institucional» (N.º 5 y 7); en el segundo, el año no reconocido es la fila «Sin dato»."""
    _cuadra_por_tabla(
        COMPOSICION,
        Filtro(tipos_fuente=frozenset({"Académica"})),
        [1, 4, 6],
        {
            C5_TIPO_DOCUMENTO: {
                "Estudio empírico (evaluación/caso)": [1],
                "Documento normativo": [4],
                SIN_TIPO_VALIDO_FILA: [6],
            },
            C5_TIPO_FUENTE: {"Académica": [1, 4, 6]},
            C5_METODOLOGIA: {"Metodología A": [1, 4, 6]},
            C5_ANIO: {"2010": [1], "2012": [6], SIN_DILIGENCIAR_FILA: [4]},
        },
    )
    _cuadra_por_tabla(
        COMPOSICION,
        Filtro(tipos_fuente=frozenset({"Institucional"})),
        [5, 7],
        {
            C5_TIPO_DOCUMENTO: {"Documento normativo": [5], SIN_TIPO_VALIDO_FILA: [7]},
            C5_TIPO_FUENTE: {"Institucional": [5, 7]},
            C5_METODOLOGIA: {"Metodología B": [5], "Metodología C": [7]},
            C5_ANIO: {"2018": [7], ANIO_NO_RECONOCIDO_FILA: [5]},
        },
    )


# --- P-003-46 · FR-003-10, NC-P003-4 -------------------------------------------------------------


def test_p_003_46_los_textos_de_cada_estudio_salen_tal_cual_y_en_orden() -> None:
    """P-003-46 · FR-003-10: FX-003-13, una celda con los N.º 1 y 2, textos tal cual."""
    c6 = _seis(TEXTOS)[5]
    assert c6.caso == "con_casos"
    assert len(c6.detalle) == 1
    assert _n(c6.sosten) == [1, 2]
    (item,) = c6.detalle
    assert item.cruce == ("Intervención A", "Dimensión 1")
    assert [(ref.numero, [campo for campo, _ in campos]) for ref, campos in item.textos] == [
        ("1", ["indicadores", "vacio", "limitaciones"]),
        ("2", ["indicadores", "vacio", "limitaciones"]),
    ]
    uno, dos = (dict(campos) for _, campos in item.textos)
    assert uno == {
        "indicadores": "Indicador sintético uno; indicador sintético dos.",
        "vacio": "Vacío sintético del estudio uno.",
        "limitaciones": "Limitación sintética del estudio uno.",
    }
    assert dos == {
        "indicadores": "Indicador sintético del estudio dos.",
        "vacio": None,
        "limitaciones": "Limitación sintética del estudio dos.",
    }


def test_p_003_46_el_campo_vacio_dice_solo_sin_diligenciar() -> None:
    """P-003-46 · NC-P003-4: un campo vacío muestra el rótulo «sin diligenciar» y ningún texto."""
    t = _texto(_seis(TEXTOS)[5], TEXTOS)
    assert t.titulo == "Indicadores, vacíos y limitaciones, reunidos por celda"
    (celda,) = t.celdas
    assert celda.resumen == "Intervención A por Dimensión 1: 2 estudios (N.º 1 y 2)"
    assert [(x.rotulo, x.texto, x.vacio) for x in celda.textos] == [
        (
            "Indicadores o categorías analíticas, N.º 1",
            "Indicador sintético uno; indicador sintético dos.",
            "sin diligenciar",
        ),
        (
            "Vacío de conocimiento identificado, N.º 1",
            "Vacío sintético del estudio uno.",
            "sin diligenciar",
        ),
        (
            "Limitaciones, N.º 1",
            "Limitación sintética del estudio uno.",
            "sin diligenciar",
        ),
        (
            "Indicadores o categorías analíticas, N.º 2",
            "Indicador sintético del estudio dos.",
            "sin diligenciar",
        ),
        ("Vacío de conocimiento identificado, N.º 2", None, "sin diligenciar"),
        ("Limitaciones, N.º 2", "Limitación sintética del estudio dos.", "sin diligenciar"),
    ]


def test_p_003_46_el_numero_de_celdas_es_la_longitud_del_detalle() -> None:
    """P-003-46 · COR-032: FX-A tiene 6 celdas con estudios y 1 estudio que las ocupa."""
    c6 = _seis(FXA)[5]
    assert len(c6.detalle) == 6
    assert _n(c6.sosten) == [7]
    assert c6.revisados.valor == 1
    assert [item.cruce for item in c6.detalle] == [
        (i, d)
        for i in ("Transferencia de activos", "Acompañamiento técnico")
        for d in ("Vulnerabilidad", "Humano", "Financiero")
    ]
    t = _texto(c6, FXA)
    assert t.parrafos[0] == "6 celdas tienen al menos un estudio registrado."
    assert len(t.celdas) == 6
    assert t.nota == "Estas celdas las ocupa 1 estudio: N.º 7."
    assert t.frase_lista == (
        "El número cuenta celdas, no estudios: un mismo estudio puede ocupar varias celdas. "
        "Todas estas celdas las ocupa 1 estudio, el de la lista."
    )


def test_p_003_46_sin_estudios_en_el_mapa_no_hay_celdas() -> None:
    """P-003-46 · FR-003-11: sin estudios, «sin casos» y ningún desplegable."""
    c6 = _seis(SIN_ESTUDIOS)[5]
    assert c6.caso == "sin_casos"
    assert c6.detalle == ()
    t = _texto(c6, SIN_ESTUDIOS)
    assert t.celdas == ()
    assert "Todavía no hay estudios registrados en el mapa" in " ".join(t.parrafos)
