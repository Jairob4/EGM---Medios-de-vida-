"""Plan 003, historia 2 parte A (T-003-20): las conclusiones 1 a 3 como datos y su texto (M09, M10).

Pruebas P-003-20 a P-003-26. Los esperados están escritos a mano a partir del apéndice A del
contrato, del spec 003 y de los docstrings de los fixtures en `tests/constructor.py` (FX-A,
FX-003-02, FX-003-04, FX-003-09 y FX-003-10); ninguno sale de ejecutar `egm.conclusiones`.
Ninguna cifra viene de la lámina 7 de la presentación del equipo.
"""

import functools
from datetime import datetime

from egm import textos
from egm.conclusiones import Conclusion, cifras_clave, conclusiones
from egm.modelo import Conteo, Enfoque, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 30, 9, 0)
FXA = "instancia_ejemplo.xlsx"

INTERVENCIONES_FXA = (
    "Transferencia de activos",
    "Acompañamiento técnico",
    "Intervención sintética 1",
    "Intervención sintética 2",
    "Intervención sintética 3",
    "Intervención sintética 4",
)
DIMENSIONES_FXA = (
    "Vulnerabilidad",
    "Humano",
    "Social",
    "Natural",
    "Físico",
    "Financiero",
    "Estructuras y procesos",
    "Sostenibilidad",
)


@functools.cache
def _leer(nombre: str) -> ResultadoLectura:
    contenido = (c.carpeta_de_fixtures() / nombre).read_bytes()
    resultado = procesar(contenido, nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


@functools.cache
def _tres(nombre: str) -> tuple[Conclusion, Conclusion, Conclusion]:
    r = _leer(nombre)
    todas = conclusiones(r.esquema, r.corpus)
    assert [x.numero for x in todas[:3]] == [1, 2, 3]
    return todas[0], todas[1], todas[2]


def _n(conteo: Conteo) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]


def _texto(conclusion: Conclusion, nombre: str) -> textos.TextoConclusion:
    r = _leer(nombre)
    total = cifras_clave(r.esquema, r.corpus).total_celdas
    return textos.conclusion(
        conclusion,
        False,
        fecha_lectura=r.identificacion.fecha_lectura,
        total_cruces=total,
    )


def test_p_003_20_conclusion_1_con_casos_42_de_48_cruces_en_el_orden_del_archivo() -> None:
    """P-003-20 · US-003-2.1, FR-003-05: 42 cruces sin estudio, en el orden de la matriz."""
    c1 = _tres(FXA)[0]
    ocupados = {
        (i, d)
        for i in ("Transferencia de activos", "Acompañamiento técnico")
        for d in ("Vulnerabilidad", "Humano", "Financiero")
    }
    esperado = [
        (i, d) for i in INTERVENCIONES_FXA for d in DIMENSIONES_FXA if (i, d) not in ocupados
    ]
    assert c1.caso == "con_casos"
    assert len(c1.detalle) == 42
    assert [item.cruce for item in c1.detalle] == esperado
    assert all(item.conteo.valor == 0 for item in c1.detalle)


def test_p_003_20_conclusion_1_los_revisados_son_el_n_7_y_tambien_el_sosten() -> None:
    """P-003-20 · COR-032: el número de cruces (42) no es la longitud de la lista (1)."""
    c1 = _tres(FXA)[0]
    assert _n(c1.revisados) == [7]
    assert _n(c1.sosten) == [7]
    assert len(c1.detalle) != c1.sosten.valor


def test_p_003_20_el_texto_lleva_la_fecha_inyectada_y_la_brecha_provisional() -> None:
    """P-003-20 · FR-003-05: «42 de 48 cruces», la fecha de lectura y la brecha provisional."""
    texto = _texto(_tres(FXA)[0], FXA)
    unido = " ".join(texto.parrafos)
    assert "42 de 48 cruces no tienen ningún estudio registrado" in unido
    assert "30 de noviembre de 2026" in unido
    assert "brechas provisionales" in unido
    assert texto.cruces_titulo == "Ver los 42 cruces"
    assert len(texto.cruces) == 42
    assert texto.cruces[0] == "Transferencia de activos por Social"
    assert texto.nota == "Se revisó 1 estudio del mapa: N.º 7."


def test_p_003_21_la_celda_de_tres_estudios_sin_evaluacion_de_impacto() -> None:
    """P-003-21 · US-003-2.2, FR-003-06: 3 estudios, 0 de impacto, 2 de caso y 1 de informe."""
    c2 = _tres("003-celda-sin-ie.xlsx")[1]
    assert c2.caso == "con_casos"
    assert len(c2.detalle) == 1
    item = c2.detalle[0]
    assert item.cruce == ("Intervención A", "Dimensión 1")
    assert _n(item.conteo) == [1, 2, 3]
    niveles = {nivel: _n(conteo) for nivel, conteo in item.por_nivel}
    assert niveles["Evaluación de impacto"] == []
    assert niveles["Estudio de caso"] == [1, 2]
    assert niveles["Informe de proyecto"] == [3]
    assert _n(c2.sosten) == [1, 2, 3]
    assert _n(c2.revisados) == [1, 2, 3]


def test_p_003_21_el_texto_de_la_celda() -> None:
    """P-003-21 · US-003-2.2: la frase de la celda con sus niveles."""
    texto = _texto(_tres("003-celda-sin-ie.xlsx")[1], "003-celda-sin-ie.xlsx")
    assert texto.cruces == (
        "Intervención A por Dimensión 1: 3 estudios (N.º 1, 2 y 3), ninguno es evaluación de "
        "impacto; 2 de estudio de caso (N.º 1 y 2) y 1 de informe de proyecto (N.º 3).",
    )


def test_p_003_22_conclusion_2_sin_casos_con_un_estudio_revisado() -> None:
    """P-003-22 · US-003-2.3, FR-003-11: en FX-A el único estudio es de impacto: sin casos."""
    c2 = _tres(FXA)[1]
    assert c2.caso == "sin_casos"
    assert c2.detalle == ()
    assert _n(c2.revisados) == [7]
    texto = _texto(c2, FXA)
    unido = " ".join(texto.parrafos)
    assert "Ningún cruce está en esa situación" in unido
    assert "Se revisó 1 estudio del mapa." in unido


def test_p_003_23_sin_ancla_la_conclusion_2_no_esta_disponible_y_las_demas_se_muestran() -> None:
    """P-003-23 · US-003-2.10, FR-003-22: «no disponible» solo en la conclusión 2."""
    c1, c2, c3 = _tres("003-sin-ancla-ie.xlsx")
    assert c2.caso == "no_disponible"
    assert c1.caso != "no_disponible"
    assert c3.caso != "no_disponible"
    r = _leer("003-sin-ancla-ie.xlsx")
    seis = conclusiones(r.esquema, r.corpus)
    assert [x.numero for x in seis] == [1, 2, 3, 4, 5, 6]
    assert [x.caso for x in seis if x.numero != 2].count("no_disponible") == 0
    texto = _texto(c2, "003-sin-ancla-ie.xlsx")
    assert texto.parrafos == (
        "No disponible con esta matriz: esta conclusión necesita el nivel «Evaluación de impacto».",
    )
    assert texto.nota is None


def test_p_003_24_enfoque_de_acompanamiento_tecnico_un_estudio_sin_clasificar() -> None:
    """P-003-24 · US-003-2.4: de 1 estudio, 0 sí, 0 parcial, 0 no, 1 sin clasificar (N.º 7)."""
    c3 = _tres(FXA)[2]
    por_intervencion = {item.rotulo: item for item in c3.detalle}
    assert tuple(por_intervencion) == INTERVENCIONES_FXA
    for nombre in ("Acompañamiento técnico", "Transferencia de activos"):
        item = por_intervencion[nombre]
        assert _n(item.conteo) == [7]
        enfoque = {e: _n(conteo) for e, conteo in item.por_enfoque}
        assert enfoque == {
            Enfoque.SI: [],
            Enfoque.PARCIAL: [],
            Enfoque.NO: [],
            Enfoque.SIN_CLASIFICAR: [7],
            Enfoque.SIN_DILIGENCIAR: [],
        }
    for nombre in INTERVENCIONES_FXA[2:]:
        assert por_intervencion[nombre].conteo.valor == 0


def test_p_003_24_las_cinco_categorias_en_el_orden_de_la_tabla() -> None:
    """P-003-24 · NC-P003-1: lo incorporan, parcial, no, sin clasificar y sin diligenciar."""
    item = _tres(FXA)[2].detalle[0]
    assert [e for e, _ in item.por_enfoque] == [
        Enfoque.SI,
        Enfoque.PARCIAL,
        Enfoque.NO,
        Enfoque.SIN_CLASIFICAR,
        Enfoque.SIN_DILIGENCIAR,
    ]


def test_p_003_24_el_texto_de_la_tabla_de_la_instancia() -> None:
    """P-003-24 · US-003-2.4: «1 (N.º 7)» sin clasificar; el resto, sin estudios."""
    texto = _texto(_tres(FXA)[2], FXA)
    assert texto.tabla is not None
    assert texto.tabla.columnas == (
        "Intervención",
        "Estudios",
        "Lo incorporan",
        "De forma parcial",
        "No lo incorporan",
        "Sin clasificar",
        "Sin diligenciar",
    )
    filas = {f.rotulo: f for f in texto.tabla.filas}
    assert filas["Acompañamiento técnico"].celdas == ("1 (N.º 7)", "0", "0", "0", "1 (N.º 7)", "0")
    assert filas["Acompañamiento técnico"].vacia is None
    assert filas["Intervención sintética 4"].vacia == "ningún estudio registrado"
    assert "Sin clasificar" in " ".join(texto.notas_de_lectura)


def test_p_003_25_cada_estudio_en_una_sola_categoria_y_la_suma_da_los_estudios() -> None:
    """P-003-25 · FR-003-07, contrato §6: «Si bien…» y «Nota:…» quedan sin clasificar."""
    c3 = _tres("003-enfoque-mixto.xlsx")[2]
    por = {item.rotulo: item for item in c3.detalle}
    a, b = por["Intervención A"], por["Intervención B"]
    assert _n(a.conteo) == [1, 2, 3, 4]
    assert {e: _n(x) for e, x in a.por_enfoque} == {
        Enfoque.SI: [1],
        Enfoque.NO: [2],
        Enfoque.PARCIAL: [3],
        Enfoque.SIN_CLASIFICAR: [4],
        Enfoque.SIN_DILIGENCIAR: [],
    }
    assert _n(b.conteo) == [5, 6, 7]
    assert {e: _n(x) for e, x in b.por_enfoque} == {
        Enfoque.SI: [7],
        Enfoque.NO: [],
        Enfoque.PARCIAL: [],
        Enfoque.SIN_CLASIFICAR: [5],
        Enfoque.SIN_DILIGENCIAR: [6],
    }
    for item in (a, b):
        union = [r for _, x in item.por_enfoque for r in x.filas]
        assert len(union) == len(set(union)) == item.conteo.valor
    assert all(
        i.conteo.valor == 0 for n, i in por.items() if n not in ("Intervención A", "Intervención B")
    )


def test_p_003_26_sin_estudios_en_el_mapa_las_tres_conclusiones_son_sin_casos() -> None:
    """P-003-26 · FR-003-11: cifras del mapa en 0; conclusiones 1 a 3 «sin casos», 0 revisados."""
    nombre = "003-sin-estudios-en-mapa.xlsx"
    r = _leer(nombre)
    cifras = cifras_clave(r.esquema, r.corpus)
    assert cifras.mapa.n.valor == 0
    assert cifras.celdas_con_estudios.n == 0
    for conclusion in _tres(nombre):
        assert conclusion.caso == "sin_casos"
        assert conclusion.revisados.valor == 0
        assert conclusion.sosten.valor == 0
    assert _tres(nombre)[0].detalle == ()
    texto = _texto(_tres(nombre)[0], nombre)
    assert "no hay estudios registrados en el mapa" in " ".join(texto.parrafos)
