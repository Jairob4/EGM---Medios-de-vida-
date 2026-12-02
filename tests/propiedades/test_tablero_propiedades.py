"""Plan 003, propiedades del tablero (T-003-11: P-003-14; las demás llegan con sus historias).

P-003-14 · SC-003-01, NFR-000-02: sobre matrices sintéticas al azar dentro del contrato
(`tests.constructor.matrices_validas`), las cifras clave cumplen lo que se escribe aquí a partir del
contrato de datos §5, sin llamar a `egm.conteo`:

- cada cifra de documentos o estudios vale la longitud de su lista de N.º;
- $|M| + |P| = |E|$ y $|E| \\le |R|$;
- celdas con estudios + celdas sin estudios = total $= |\\mathcal{I}| \\cdot |\\mathcal{J}|$;
- las listas no repiten filas y van en el orden del archivo.
"""

import itertools
from datetime import datetime

import pytest
from hypothesis import HealthCheck, assume, given, settings
from hypothesis import strategies as st

from egm.conclusiones import cifras_clave, conclusiones
from egm.conteo import coocurrencias
from egm.filtros import Filtro
from egm.modelo import SIN_NIVEL, Documento, EstadoDocumento, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 30, 9, 0)


@settings(max_examples=40, deadline=None, suppress_health_check=list(HealthCheck))
@given(matriz=c.matrices_validas(max_documentos=40))
def test_p_003_14_las_cifras_valen_la_longitud_de_su_lista(matriz: c.MatrizSintetica) -> None:
    """P-003-14 · SC-003-01, NFR-000-02: cifras, listas y total de celdas son coherentes."""
    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    esquema = resultado.esquema
    cifras = cifras_clave(esquema, resultado.corpus)

    for cifra in (cifras.documentos, cifras.empiricos, cifras.mapa, cifras.pendientes):
        assert cifra.n.valor == len(cifra.n.filas)
        filas = [ref.fila for ref in cifra.n.filas]
        assert filas == sorted(set(filas))  # en el orden del archivo y sin repetidos

    # Una fila vacía es un diccionario vacío y no es un documento (contrato §4).
    assert cifras.documentos.n.valor == sum(1 for d in matriz.documentos() if d)
    assert cifras.mapa.n.valor + cifras.pendientes.n.valor == cifras.empiricos.n.valor
    assert cifras.empiricos.n.valor <= cifras.documentos.n.valor

    total = len(esquema.intervenciones) * len(esquema.dimensiones)
    assert cifras.total_celdas == total
    assert cifras.celdas_con_estudios.n + cifras.celdas_sin_estudios.n == total
    con = {(x.intervencion, x.dimension) for x in cifras.celdas_con_estudios.cruces}
    sin = {(x.intervencion, x.dimension) for x in cifras.celdas_sin_estudios.cruces}
    assert not con & sin
    assert all(x.estudios.valor > 0 for x in cifras.celdas_con_estudios.cruces)
    assert all(x.estudios.valor == 0 for x in cifras.celdas_sin_estudios.cruces)


@settings(max_examples=40, deadline=None, suppress_health_check=list(HealthCheck))
@given(matriz=c.matrices_validas(max_documentos=40))
def test_p_003_14_las_listas_de_las_cifras_de_celdas(matriz: c.MatrizSintetica) -> None:
    """P-003-14 · FR-003-18: con = unión de los estudios de sus cruces; sin = M, en orden."""
    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    cifras = cifras_clave(resultado.esquema, resultado.corpus)

    union = {ref for x in cifras.celdas_con_estudios.cruces for ref in x.estudios.filas}
    filas = [ref.fila for ref in cifras.celdas_con_estudios.estudios.filas]
    assert set(cifras.celdas_con_estudios.estudios.filas) == union
    assert filas == sorted(set(filas))  # sin repetidos y en el orden del archivo
    assert cifras.celdas_sin_estudios.estudios == cifras.mapa.n


# --- Fase 6 (T-003-41): P-003-42 y P-003-47 ---------------------------------------------------


def _estudios_del_mapa(resultado: ResultadoLectura) -> list[Documento]:
    """Los estudios del mapa, tomados del lector y no del código bajo prueba (contrato §4)."""
    return [d for d in resultado.corpus.documentos if d.estado is EstadoDocumento.EN_EL_MAPA]


@settings(max_examples=30, deadline=None, suppress_health_check=list(HealthCheck))
@given(matriz=c.matrices_validas(max_documentos=30))
def test_p_003_42_las_coocurrencias_son_simetricas_y_estan_contenidas(
    matriz: c.MatrizSintetica,
) -> None:
    """P-003-42 · FR-003-08, PE-4: simetría, lista contenida en la de cada miembro, sin autopar."""
    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    esquema = resultado.esquema
    cooc = coocurrencias(esquema, resultado.corpus)
    estudios = _estudios_del_mapa(resultado)

    for nombres, juntas, propios, de in (
        (
            esquema.intervenciones,
            cooc.intervenciones_juntas,
            cooc.por_intervencion,
            lambda d: d.intervenciones,
        ),
        (
            esquema.dimensiones,
            cooc.dimensiones_juntas,
            cooc.por_dimension,
            lambda d: d.dimensiones,
        ),
    ):
        pares = 0
        for a, b in itertools.combinations(nombres, 2):
            pares += 1
            conteo = juntas(a, b)
            assert conteo == juntas(b, a)
            esperado = [d.ref for d in estudios if a in de(d) and b in de(d)]
            assert list(conteo.filas) == esperado
            assert set(conteo.filas) <= set(propios[a].filas)
            assert set(conteo.filas) <= set(propios[b].filas)
        assert pares == len(nombres) * (len(nombres) - 1) // 2
        for a in nombres:
            with pytest.raises(ValueError, match="dos elementos distintos"):
                juntas(a, a)
    assert (
        len(cooc.intervenciones)
        == len(esquema.intervenciones) * (len(esquema.intervenciones) - 1) // 2
    )
    assert all(p.a != p.b for p in (*cooc.intervenciones, *cooc.dimensiones))


@settings(max_examples=30, deadline=None, suppress_health_check=list(HealthCheck))
@given(matriz=c.matrices_validas(max_documentos=30))
def test_p_003_47_seis_conclusiones_con_su_sosten_y_su_lista(matriz: c.MatrizSintetica) -> None:
    """P-003-47 · SC-003-01, US-003-2.8: seis en orden; cruces y celdas, por el detalle."""
    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    todas = conclusiones(resultado.esquema, resultado.corpus)
    assert [x.numero for x in todas] == [1, 2, 3, 4, 5, 6]
    for x in todas:
        assert x.sosten.valor == len(x.sosten.filas)
        assert x.revisados.valor == len(x.revisados.filas)
        filas = [ref.fila for ref in x.sosten.filas]
        assert filas == sorted(set(filas))

    estudios = _estudios_del_mapa(resultado)
    # Conclusión 1: el sostén son los revisados.
    assert todas[0].sosten == todas[0].revisados
    # Conclusión 6: una celda por cada (i, j) con estudios; sostén = unión de sus estudios.
    celdas = {(i, j) for d in estudios for i in d.intervenciones for j in d.dimensiones}
    c6 = todas[5]
    assert {item.cruce for item in c6.detalle} == celdas
    assert len(c6.detalle) == len(celdas)
    union = sorted({ref for item in c6.detalle for ref in item.conteo.filas}, key=lambda r: r.fila)
    assert list(c6.sosten.filas) == union
    # Conclusión 2 (con ancla): sostén = unión de los estudios de sus cruces.
    c2 = todas[1]
    if c2.caso == "con_casos":
        union2 = sorted(
            {ref for item in c2.detalle for ref in item.conteo.filas}, key=lambda r: r.fila
        )
        assert list(c2.sosten.filas) == union2
    # Conclusiones 4 y 5: el sostén son los estudios del mapa y los documentos.
    assert [d.ref for d in estudios] == list(todas[3].sosten.filas)
    assert len(resultado.corpus.documentos) == todas[4].sosten.valor


# --- Fase 7 (T-003-51): P-003-55 -----------------------------------------------------------------


def _filtro_de_la_seleccion(seleccion: c.SeleccionDeFiltro) -> Filtro:
    return Filtro(
        tipos_fuente=seleccion.tipos_fuente,
        metodologias=seleccion.metodologias,
        niveles=seleccion.niveles,
        anios=seleccion.anios,
    )


@st.composite
def _matriz_y_filtro(draw: st.DrawFn) -> tuple[ResultadoLectura, Filtro]:
    matriz = draw(c.matrices_para_filtros(max_documentos=20))
    r = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(r, ResultadoLectura)
    anios = [d.anio for d in r.corpus.documentos if isinstance(d.anio, int)]
    seleccion = draw(
        c.selecciones_de_filtro(
            tipos_fuente=list(r.esquema.tipos_fuente.valores),
            metodologias=list(r.esquema.metodologias.valores),
            niveles=[*r.esquema.niveles, SIN_NIVEL],
            anios=(min(anios), max(anios)) if anios else None,
        )
    )
    return r, _filtro_de_la_seleccion(seleccion)


def _cumple_del_contrato(d: Documento, f: Filtro, *, como_documento: bool) -> bool:
    """El predicado $\varphi$ del contrato §5, escrito aquí sin llamar a `egm.filtros`.

    Un control no activo (`None`) deja pasar. Un valor vacío no cumple un control activo. Un
    empírico pendiente sin nivel no cumple el de nivel (NC-INT-2); en las cifras de documentos, un
    no empírico cuenta como «Sin nivel» (FR-003-14).
    """
    if f.tipos_fuente is not None and d.tipo_fuente not in f.tipos_fuente:
        return False
    if f.metodologias is not None and d.metodologia not in f.metodologias:
        return False
    if f.niveles is not None:
        nivel = SIN_NIVEL if como_documento and d.estado is EstadoDocumento.NO_EMPIRICO else d.nivel
        if nivel == SIN_NIVEL and d.estado is EstadoDocumento.EMPIRICO_PENDIENTE:
            return False
        if nivel not in f.niveles:
            return False
    return f.anios is None or (isinstance(d.anio, int) and f.anios[0] <= d.anio <= f.anios[1])


def _filas(conteo: object) -> list[int]:
    return [ref.fila for ref in conteo.filas]  # type: ignore[attr-defined]


@settings(max_examples=60, deadline=None, suppress_health_check=list(HealthCheck))
@given(_matriz_y_filtro())
def test_p_003_55_cifras_y_conclusiones_coinciden_con_el_recalculo_independiente(
    caso: tuple[ResultadoLectura, Filtro],
) -> None:
    """P-003-55 · SC-003-03: con cualquier combinación de los cuatro filtros, todo coincide."""
    r, f = caso
    docs = r.corpus.documentos
    esquema = r.esquema
    activo = any(x is not None for x in (f.tipos_fuente, f.metodologias, f.niveles, f.anios))

    # --- el recálculo del contrato §5 ---
    def es_empirico(d: Documento) -> bool:
        return d.estado in (EstadoDocumento.EN_EL_MAPA, EstadoDocumento.EMPIRICO_PENDIENTE)

    r_f = [d for d in docs if _cumple_del_contrato(d, f, como_documento=True)]
    e_f = [d for d in docs if es_empirico(d) and _cumple_del_contrato(d, f, como_documento=False)]
    m_todos = [d for d in docs if d.estado is EstadoDocumento.EN_EL_MAPA]
    m_f = [d for d in m_todos if _cumple_del_contrato(d, f, como_documento=False)]
    p_f = [d for d in e_f if d.estado is EstadoDocumento.EMPIRICO_PENDIENTE]
    e_todos = [d for d in docs if es_empirico(d)]
    p_todos = [d for d in e_todos if d.estado is EstadoDocumento.EMPIRICO_PENDIENTE]

    celdas: dict[tuple[str, str], list[int]] = {
        (i, j): [] for i in esquema.intervenciones for j in esquema.dimensiones
    }
    ancla = esquema.anclas.evaluacion_impacto
    celdas_ie: dict[tuple[str, str], list[int]] = {clave: [] for clave in celdas}
    for d in m_f:
        for i in d.intervenciones:
            for j in d.dimensiones:
                if (i, j) in celdas:
                    celdas[(i, j)].append(d.ref.fila)
                    if ancla is not None and d.nivel == ancla:
                        celdas_ie[(i, j)].append(d.ref.fila)
    con = {clave for clave, filas in celdas.items() if filas}

    # --- cifras clave ---
    cifras = cifras_clave(esquema, r.corpus, f)
    assert _filas(cifras.documentos.n) == [d.ref.fila for d in r_f]
    assert _filas(cifras.documentos.total) == [d.ref.fila for d in docs]
    assert _filas(cifras.empiricos.n) == [d.ref.fila for d in e_f]
    assert _filas(cifras.empiricos.total) == [d.ref.fila for d in e_todos]
    assert _filas(cifras.mapa.n) == [d.ref.fila for d in m_f]
    assert _filas(cifras.mapa.total) == [d.ref.fila for d in m_todos]
    assert _filas(cifras.pendientes.n) == [d.ref.fila for d in p_f]
    assert _filas(cifras.pendientes.total) == [d.ref.fila for d in p_todos]
    assert {(x.intervencion, x.dimension) for x in cifras.celdas_con_estudios.cruces} == con
    assert cifras.celdas_con_estudios.n + cifras.celdas_sin_estudios.n == len(celdas)
    assert _filas(cifras.celdas_sin_estudios.estudios) == [d.ref.fila for d in m_f]
    assert _filas(cifras.celdas_con_estudios.estudios) == sorted(
        {fila for filas in celdas.values() for fila in filas}
    )

    # --- conclusiones ---
    todas = conclusiones(esquema, r.corpus, f)
    assert [x.numero for x in todas] == [1, 2, 3, 4, 5, 6]
    vacio_estudios = "sin_estudios_filtro" if activo and m_todos else "sin_casos"
    vacio_documentos = "sin_estudios_filtro" if activo and docs else "sin_casos"

    c1, c2, c3, c4, c5, c6 = todas
    sin_estudio = [clave for clave, filas in celdas.items() if not filas]
    if not m_f:
        assert c1.caso == vacio_estudios
    else:
        assert c1.caso == ("con_casos" if sin_estudio else "sin_casos")
        assert [x.cruce for x in c1.detalle] == sin_estudio
        assert _filas(c1.revisados) == [d.ref.fila for d in m_f]

    sin_impacto = [clave for clave in celdas if celdas[clave] and not celdas_ie[clave]]
    if ancla is None:
        assert c2.caso == "no_disponible"
    elif not m_f:
        assert c2.caso == vacio_estudios
    else:
        assert c2.caso == ("con_casos" if sin_impacto else "sin_casos")
        assert [x.cruce for x in c2.detalle] == sin_impacto

    for x in (c3, c4):
        assert x.caso == ("con_casos" if m_f else vacio_estudios)
        assert _filas(x.sosten) == [d.ref.fila for d in m_f]
    for item in c3.detalle:
        propios = [d for d in m_f if item.rotulo in d.intervenciones]
        assert _filas(item.conteo) == [d.ref.fila for d in propios]
        assert sum(k.valor for _, k in item.por_enfoque) == item.conteo.valor

    assert c5.caso == ("con_casos" if r_f else vacio_documentos)
    assert _filas(c5.sosten) == [d.ref.fila for d in r_f]

    assert c6.caso == ("con_casos" if m_f else vacio_estudios)
    assert {x.cruce for x in c6.detalle} == (con if m_f else set())


# --- COR-037 (T-003-99): P-003-92, los N.º en línea de las conclusiones 2, 4 y 5 -----------------


def _quienes_a_mano(conteo: object) -> str:
    """«N.º 7», «N.º 1 y 2» o «N.º 1, 2 y 3», escrito aquí a mano desde los N.º del conteo."""
    numeros = [str(ref.numero) for ref in conteo.filas]  # type: ignore[attr-defined]
    if len(numeros) == 1:
        return f"N.º {numeros[0]}"
    return f"N.º {', '.join(numeros[:-1])} y {numeros[-1]}"


def _con_n(conteo: object) -> str:
    """«3 (N.º 1, 2 y 3)»; una fila en 0 sigue siendo «0»."""
    n = conteo.valor  # type: ignore[attr-defined]
    return "0" if n == 0 else f"{n} ({_quienes_a_mano(conteo)})"


@settings(max_examples=40, deadline=None, suppress_health_check=list(HealthCheck))
@given(matriz=c.matrices_validas(max_documentos=30))
def test_p_003_92_el_texto_trae_la_lista_de_n_de_cada_numero_de_las_conclusiones_2_4_y_5(
    matriz: c.MatrizSintetica,
) -> None:
    """P-003-92 · NFR-000-02, SC-000-02: cada renglón con conteo trae su lista, de longitud n."""
    from egm import textos
    from egm.conclusiones import (
        C4_DIMENSIONES_JUNTAS,
        C4_INTERVENCIONES_JUNTAS,
        C5_TIPO_FUENTE,
        SIN_DILIGENCIAR_FILA,
    )

    resultado = procesar(matriz.a_bytes(), "azar.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    todas = conclusiones(resultado.esquema, resultado.corpus)
    assume(all(d.ref.numero is not None for d in resultado.corpus.documentos))
    total = cifras_clave(resultado.esquema, resultado.corpus).total_celdas

    def texto(k: int) -> textos.TextoConclusion:
        return textos.conclusion(
            todas[k],
            False,
            fecha_lectura=resultado.identificacion.fecha_lectura,
            total_cruces=total,
        )

    # Conclusión 2: el cruce y cada nivel con estudios.
    if todas[1].caso == "con_casos":
        t2 = texto(1)
        assert len(t2.cruces) == len(todas[1].detalle)
        for linea, item in zip(t2.cruces, todas[1].detalle, strict=True):
            assert f" ({_quienes_a_mano(item.conteo)})" in linea
            assert len(item.conteo.filas) == item.conteo.valor
            for _, por in item.por_nivel:
                if por.valor:
                    assert f"{por.valor} " in linea
                    assert f" ({_quienes_a_mano(por)})" in linea

    # Conclusión 4: pares de intervenciones y grupos de dimensiones.
    if todas[3].caso == "con_casos":
        unido = " ".join(texto(3).parrafos)
        for item in todas[3].detalle:
            if item.rotulo in (C4_INTERVENCIONES_JUNTAS, C4_DIMENSIONES_JUNTAS):
                estudios = "estudio" if item.conteo.valor == 1 else "estudios"
                assert f"{item.conteo.valor} {estudios} ({_quienes_a_mano(item.conteo)})" in unido

    # Conclusión 5: las celdas de las cuatro tablas y el párrafo del tipo de fuente.
    if todas[4].caso == "con_casos":
        t5 = texto(4)
        for tabla, item in zip(t5.tablas, todas[4].detalle, strict=True):
            for fila, (_, conteo) in zip(tabla.filas, item.composicion, strict=True):
                assert fila.celdas == (_con_n(conteo),)
            if item.rotulo == C5_TIPO_FUENTE:
                sin = dict(item.composicion)[SIN_DILIGENCIAR_FILA]
                if sin.valor:
                    assert f"({_quienes_a_mano(sin)})." in t5.parrafos[0]
                    assert len(sin.filas) == sin.valor
