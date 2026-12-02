"""Plan 003, historia 3 (T-003-50): cifras y conclusiones con filtro (M09, M10).

P-003-52 (US-003-3.1, FR-003-14), P-003-53 (US-003-3.2, FR-003-16) y P-003-54 (US-003-3.3,
FR-003-15). Los esperados están escritos a mano a partir del docstring de FX-003-06 en
`tests/constructor.py` (4 estudios del mapa, el N.º 4 de fuente Territorial, en
(Intervención D, Dimensión 4)) y del spec 003; ninguno sale de ejecutar el código bajo prueba.
"""

import functools
from datetime import datetime

from egm import textos
from egm.conclusiones import CifrasClave, Conclusion, cifras_clave, conclusiones
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import Conteo, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 30, 9, 0)
FX06 = "003-territorial-uno-de-cuatro.xlsx"
SOLO_TERRITORIAL = Filtro(tipos_fuente=frozenset({"Territorial"}))
SOLO_INSTITUCIONAL = Filtro(tipos_fuente=frozenset({"Institucional"}))


@functools.cache
def _leer(nombre: str) -> ResultadoLectura:
    contenido = (c.carpeta_de_fixtures() / nombre).read_bytes()
    resultado = procesar(contenido, nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


def _numeros(conteo: Conteo) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]


def _cifras(filtro: Filtro) -> CifrasClave:
    r = _leer(FX06)
    return cifras_clave(r.esquema, r.corpus, filtro)


def _seis(filtro: Filtro) -> tuple[Conclusion, ...]:
    r = _leer(FX06)
    return conclusiones(r.esquema, r.corpus, filtro)


def _texto(conclusion: Conclusion, *, filtro_activo: bool) -> textos.TextoConclusion:
    r = _leer(FX06)
    return textos.conclusion(
        conclusion, filtro_activo, fecha_lectura=r.identificacion.fecha_lectura, total_cruces=48
    )


# --- P-003-52 · US-003-3.1, FR-003-14 -----------------------------------------------------------


def test_p_003_52_solo_territorial_deja_un_estudio_del_mapa_de_cuatro() -> None:
    """P-003-52 · US-003-3.1: estudios del mapa «1 de 4»; cada cifra con su n y su N."""
    cifras = _cifras(SOLO_TERRITORIAL)
    assert _numeros(cifras.mapa.n) == [4]
    assert _numeros(cifras.mapa.total) == [1, 2, 3, 4]
    assert _numeros(cifras.documentos.n) == [4]
    assert _numeros(cifras.documentos.total) == [1, 2, 3, 4]
    assert _numeros(cifras.empiricos.n) == [4]
    assert _numeros(cifras.empiricos.total) == [1, 2, 3, 4]
    assert cifras.pendientes.n.valor == 0
    assert cifras.pendientes.total.valor == 0


def test_p_003_52_las_listas_de_las_celdas_se_recalculan_con_el_filtro() -> None:
    """P-003-52 · US-003-3.1: una celda con estudios (D, Dim. 4) y 47 sin; revisado el N.º 4."""
    cifras = _cifras(SOLO_TERRITORIAL)
    assert cifras.celdas_con_estudios.n == 1
    (cruce,) = cifras.celdas_con_estudios.cruces
    assert (cruce.intervencion, cruce.dimension) == ("Intervención D", "Dimensión 4")
    assert _numeros(cruce.estudios) == [4]
    assert _numeros(cifras.celdas_con_estudios.estudios) == [4]
    assert cifras.celdas_sin_estudios.n == 47
    assert _numeros(cifras.celdas_sin_estudios.estudios) == [4]  # M_φ (COR-031)
    assert cifras.total_celdas == 48


def test_p_003_52_sin_filtro_es_igual_a_no_pasar_filtro() -> None:
    """P-003-52 · FR-003-14: `SIN_FILTRO` no cambia ninguna cifra ni conclusión."""
    r = _leer(FX06)
    assert cifras_clave(r.esquema, r.corpus, SIN_FILTRO) == cifras_clave(r.esquema, r.corpus)
    assert conclusiones(r.esquema, r.corpus, SIN_FILTRO) == conclusiones(r.esquema, r.corpus)


def test_p_003_52_las_conclusiones_se_recalculan_con_el_filtro() -> None:
    """P-003-52 · US-003-3.1: con solo Territorial, las conclusiones parten del N.º 4."""
    c1, c2, c3, c4, c5, c6 = _seis(SOLO_TERRITORIAL)
    assert [x.caso for x in (c1, c2, c3, c4, c5, c6)] == ["con_casos"] * 6
    assert _numeros(c1.revisados) == [4]
    assert len(c1.detalle) == 47
    assert [i.cruce for i in c2.detalle] == [("Intervención D", "Dimensión 4")]
    assert _numeros(c3.sosten) == [4]
    assert _numeros(c5.sosten) == [4]
    assert [i.cruce for i in c6.detalle] == [("Intervención D", "Dimensión 4")]


# --- P-003-53 · US-003-3.2, FR-003-16 -----------------------------------------------------------


def test_p_003_53_un_filtro_sin_estudios_deja_cada_conclusion_sin_estudios_filtro() -> None:
    """P-003-53 · US-003-3.2: ningún documento es Institucional: las seis quedan sin estudios."""
    todas = _seis(SOLO_INSTITUCIONAL)
    assert [x.caso for x in todas] == ["sin_estudios_filtro"] * 6
    for x in todas:
        assert x.sosten.valor == 0
        assert x.revisados.valor == 0
        assert x.detalle == ()


def test_p_003_53_el_texto_de_las_conclusiones_de_estudios_es_ningun_estudio_cumple() -> None:
    """P-003-53 · FR-003-16: «Ningún estudio cumple estos filtros.» (conclusiones de estudios)."""
    todas = _seis(SOLO_INSTITUCIONAL)
    for x in (*todas[:4], todas[5]):
        t = _texto(x, filtro_activo=True)
        assert t.parrafos == ("Ningún estudio cumple estos filtros.",), x.numero
        assert t.lista_vacia == "Ningún estudio cumple estos filtros."
        assert t.frase_lista == "Ningún estudio cumple estos filtros."
        assert t.cruces == ()
        assert t.celdas == ()


def test_p_003_53_la_conclusion_de_documentos_dice_ningun_documento_cumple() -> None:
    """P-003-53 · FR-003-16: la conclusión 5 cuenta documentos y lo dice así."""
    t = _texto(_seis(SOLO_INSTITUCIONAL)[4], filtro_activo=True)
    assert t.parrafos == ("Ningún documento cumple estos filtros.",)
    assert t.tablas == ()


# --- P-003-54 · US-003-3.3, FR-003-15 -----------------------------------------------------------


def test_p_003_54_la_conclusion_1_rotula_los_cruces_en_0_con_los_filtros_activos() -> None:
    """P-003-54 · US-003-3.3: 47 de 48 cruces sin estudios, rotulados con los filtros activos."""
    t = _texto(_seis(SOLO_TERRITORIAL)[0], filtro_activo=True)
    assert t.parrafos == (
        "47 de 48 cruces no tienen ningún estudio registrado con los filtros activos, en la "
        "matriz leída el 30 de noviembre de 2026. Esto describe solo los estudios que cumplen "
        "los filtros.",
    )
    assert t.cruces_titulo == "Ver los 47 cruces"
    assert len(t.cruces) == 47


def test_p_003_54_ningun_texto_con_filtro_dice_brecha() -> None:
    """P-003-54 · FR-003-15, SC-003-04: ningún texto de las seis conclusiones con filtro la usa."""
    for filtro in (SOLO_TERRITORIAL, SOLO_INSTITUCIONAL):
        for x in _seis(filtro):
            t = _texto(x, filtro_activo=True)
            piezas = [
                t.titulo,
                *t.parrafos,
                *t.cruces,
                *t.notas_de_lectura,
                t.nota or "",
                t.titulo_lista,
                t.frase_lista,
                t.lista_vacia,
            ]
            for tabla in (*([t.tabla] if t.tabla else []), *t.tablas):
                piezas += [tabla.leyenda, *tabla.columnas]
                for fila in tabla.filas:
                    piezas += [fila.rotulo, *fila.celdas, fila.vacia or ""]
            for pieza in piezas:
                assert "brecha" not in pieza.lower(), (x.numero, pieza)
                assert "no investigado" not in pieza.lower(), (x.numero, pieza)
                assert "%" not in pieza, (x.numero, pieza)


def test_p_003_54_la_tabla_de_enfoque_rotula_las_filas_vacias_con_los_filtros_activos() -> None:
    """P-003-54 · FR-003-15: una intervención sin estudios con el filtro lo dice así."""
    t = _texto(_seis(SOLO_TERRITORIAL)[2], filtro_activo=True)
    assert t.tabla is not None
    vacias = [f.vacia for f in t.tabla.filas if f.vacia]
    assert vacias
    assert set(vacias) == {"ningún estudio registrado con los filtros activos"}


def test_p_003_54_la_cifra_de_celdas_sin_estudios_dice_con_los_filtros_activos() -> None:
    """P-003-54 · FR-003-15: el rótulo de la cifra de celdas en 0 nombra los filtros activos."""
    assert textos.rotulo_de_cifra("sin", 47, 48, filtro_activo=True) == (
        "celdas sin ningún estudio registrado con los filtros activos, de 48"
    )
    assert textos.rotulo_de_cifra("sin", 47, 48) == "celdas sin ningún estudio registrado, de 48"
    assert textos.rotulo_de_cifra("con", 1, 48, filtro_activo=True) == "celda con estudios, de 48"
