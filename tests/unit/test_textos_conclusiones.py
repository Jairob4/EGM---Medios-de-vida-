"""Plan 003, historia 4 (T-003-30): las aclaraciones del tablero y la revisión de sus textos.

P-003-31 (US-003-4.2, FR-003-18), P-003-32 (US-003-4.3, FR-003-19) y P-003-35 (SC-003-04,
NFR-000-03, NFR-000-08, SC-000-08). Los esperados están escritos a mano a partir del spec 003 y
del apéndice A del contrato (FX-A: las 6 celdas con estudios las ocupa el N.º 7).

P-003-27 (T-003-21; SC-003-06, conclusiones 1 a 3): para el mismo caso, el texto de cada
conclusión es idéntico al reemplazar los datos calculados por marcas.
"""

import re
from datetime import datetime

from egm import conclusiones, textos
from egm.modelo import RefFila, ResultadoLectura
from egm.procesamiento import procesar
from tests import constructor as c

FXA = "instancia_ejemplo.xlsx"
MARCA = re.compile(r"%\(\w+\)s")


def _ref(numero: int, fila: int) -> RefFila:
    return RefFila(fila=fila, numero=str(numero))


def test_p_003_31_seis_celdas_provienen_de_un_estudio() -> None:
    """P-003-31 · US-003-4.2, FR-003-18: 6 celdas con estudios, de 1 estudio (N.º 7)."""
    frase = textos.aclaracion_estudios_distintos(6, (_ref(7, 8),))
    assert frase == (
        "Las 6 celdas con estudios provienen de 1 estudio (N.º 7). "
        "Un mismo estudio puede ocupar varias celdas."
    )


def test_p_003_31_singular_y_plural_de_celdas_y_estudios() -> None:
    """P-003-31 · FR-003-18: una celda, varios estudios; y sin celdas no hay aclaración."""
    frase = textos.aclaracion_estudios_distintos(1, (_ref(3, 4), _ref(9, 10)))
    assert frase is not None
    assert frase.startswith(
        "La celda con estudios proviene de 2 estudios distintos (N.º 3 y N.º 9)."
    )
    assert textos.aclaracion_estudios_distintos(0, ()) is None


def test_p_003_31_la_cifra_de_estudios_distintos_de_fx_a_es_el_n_7() -> None:
    """P-003-31 · US-003-4.2: con FX-A, `CifrasClave` trae el estudio de las celdas."""
    contenido = (c.carpeta_de_fixtures() / FXA).read_bytes()
    resultado = procesar(contenido, FXA, datetime(2026, 11, 30, 9, 0))
    assert isinstance(resultado, ResultadoLectura)
    cifras = conclusiones.cifras_clave(resultado.esquema, resultado.corpus)
    assert cifras.celdas_con_estudios.n == 6
    assert [r.numero for r in cifras.estudios_distintos.filas] == ["7"]
    assert cifras.estudios_distintos.valor == 1


def test_p_003_32_el_mapa_indica_donde_hay_evidencia_no_que_ayuda_funciona() -> None:
    """P-003-32 · US-003-4.3, FR-003-19: la aclaración de lo que el mapa no dice."""
    assert textos.aclaracion_lo_que_el_mapa_no_dice() == (
        "El mapa indica dónde hay evidencia y dónde falta; no indica qué ayuda funciona."
    )


def _plantillas_del_tablero() -> dict[str, str]:
    return {k: v for k, v in textos.CATALOGO.items() if k.startswith("tablero.")}


def test_p_003_35_ninguna_plantilla_del_tablero_tiene_porcentaje_ni_pregunta_ni_formula() -> None:
    """P-003-35 · SC-003-04, NFR-000-03, SC-000-08: sin porcentaje, pregunta ni fórmula."""
    plantillas = _plantillas_del_tablero()
    assert plantillas
    for clave, texto in plantillas.items():
        sin_marcas = MARCA.sub("", texto)
        assert "%" not in sin_marcas, clave
        assert "por ciento" not in texto.lower(), clave
        assert "no investigado" not in texto.lower(), clave
        assert "?" not in texto, clave
        assert "¿" not in texto, clave
        assert "$" not in texto, clave
        assert "\\" not in texto, clave


def test_p_003_35_las_variantes_con_filtro_no_dicen_brecha() -> None:
    """P-003-35 · NFR-000-08: ninguna variante con filtro del tablero contiene «brecha»."""
    con_filtro = {k: v for k, v in _plantillas_del_tablero().items() if ".filtro" in k}
    for clave, texto in con_filtro.items():
        assert "brecha" not in texto.lower(), clave


def test_p_003_35_las_aclaraciones_nuevas_estan_en_el_catalogo_revisado() -> None:
    """P-003-35 · NFR-000-03: las frases de la historia 4 también cumplen la revisión."""
    for texto in (
        textos.aclaracion_estudios_distintos(6, (_ref(7, 8),)),
        textos.aclaracion_lo_que_el_mapa_no_dice(),
    ):
        assert texto is not None
        assert "%" not in texto
        assert "?" not in texto
        assert "no investigado" not in texto.lower()


# --- P-003-27 · SC-003-06 (conclusiones 1 a 3) ---------------------------------------------------

FECHA = datetime(2026, 11, 30, 9, 0)
A = "003-plantillas-a.xlsx"
B = "003-plantillas-b.xlsx"
NUMEROS = re.compile(r"\d+")
LISTA_DE_N = re.compile(r"N\.º #(?:(?:, | y )#)*")


def _leer(nombre: str) -> ResultadoLectura:
    contenido = (c.carpeta_de_fixtures() / nombre).read_bytes()
    resultado = procesar(contenido, nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


def _nombres_de_la_matriz(r: ResultadoLectura) -> list[str]:
    """Los nombres que lee la herramienta de la matriz (datos, no texto de plantilla)."""
    esquema = r.esquema
    nombres = [*esquema.intervenciones, *esquema.dimensiones, *esquema.niveles]
    # Los niveles aparecen también con su inicial en minúscula («de estudio de caso»).
    nombres += [n[0].lower() + n[1:] for n in esquema.niveles]
    return sorted(set(nombres), key=len, reverse=True)


def _con_marcas(texto: str, nombres: list[str]) -> str:
    for nombre in nombres:
        texto = texto.replace(nombre, "§")
    texto = NUMEROS.sub("#", texto)
    return LISTA_DE_N.sub("N.º LISTA", texto)


def _campos(t: textos.TextoConclusion, nombres: list[str]) -> dict[str, object]:
    """Todos los textos de una conclusión, con los datos reemplazados por marcas."""

    def marcar(valor: str) -> str:
        return _con_marcas(valor, nombres)

    tabla = None
    if t.tabla is not None:
        tabla = (
            marcar(t.tabla.leyenda),
            tuple(t.tabla.columnas),
            frozenset(
                (marcar(f.rotulo), tuple(marcar(x) for x in f.celdas), f.vacia)
                for f in t.tabla.filas
            ),
        )
    return {
        "titulo": marcar(t.titulo),
        "parrafos": tuple(marcar(p) for p in t.parrafos),
        "cruces_titulo": t.cruces_titulo and marcar(t.cruces_titulo),
        "cruces": frozenset(marcar(x) for x in t.cruces),
        "tabla": tabla,
        "notas_de_lectura": tuple(marcar(n) for n in t.notas_de_lectura),
        "nota": t.nota and marcar(t.nota),
        "titulo_lista": marcar(t.titulo_lista),
        "frase_lista": marcar(t.frase_lista),
        "lista_vacia": t.lista_vacia,
    }


def _textos(nombre: str) -> list[dict[str, object]]:
    r = _leer(nombre)
    total = conclusiones.cifras_clave(r.esquema, r.corpus).total_celdas
    nombres = _nombres_de_la_matriz(r)
    return [
        _campos(
            textos.conclusion(
                x, False, fecha_lectura=r.identificacion.fecha_lectura, total_cruces=total
            ),
            nombres,
        )
        for x in conclusiones.conclusiones(r.esquema, r.corpus)[:3]
    ]


def test_p_003_27_las_dos_matrices_dan_el_mismo_caso_en_las_conclusiones_1_a_3() -> None:
    """P-003-27 · SC-003-06: FX-003-12a y 12b dan «con casos» en 1, 2 y 3, con datos distintos."""
    for nombre, estudios in ((A, 2), (B, 3)):
        r = _leer(nombre)
        todas = conclusiones.conclusiones(r.esquema, r.corpus)[:3]
        assert [x.caso for x in todas] == ["con_casos"] * 3
        assert [x.revisados.valor for x in todas] == [estudios] * 3
    ra, rb = _leer(A), _leer(B)
    assert len(conclusiones.conclusiones(ra.esquema, ra.corpus)[0].detalle) == 46
    assert len(conclusiones.conclusiones(rb.esquema, rb.corpus)[0].detalle) == 45


def test_p_003_27_el_texto_es_el_mismo_al_reemplazar_los_datos_por_marcas() -> None:
    """P-003-27 · SC-003-06: cada conclusión, idéntica salvo sus datos calculados."""
    a, b = _textos(A), _textos(B)
    for k, (ta, tb) in enumerate(zip(a, b, strict=True), start=1):
        assert ta == tb, f"conclusión {k}"


def test_p_003_27_dos_matrices_sin_casos_comparten_la_frase() -> None:
    """P-003-27 · SC-003-06: la conclusión 2 «sin casos» de dos matrices armadas en memoria."""

    def sin_casos(cantidad: int) -> list[str]:
        matriz = c._vacia()
        for numero in range(1, cantidad + 1):
            matriz.agregar_fila(
                c._estudio(
                    numero, nivel=c.VALOR_IMPACTO, principal=f"Intervención {'ABCDEF'[numero - 1]}"
                )
            )
        r = procesar(matriz.a_bytes(), "sintetica.xlsx", FECHA)
        assert isinstance(r, ResultadoLectura)
        nombres = _nombres_de_la_matriz(r)
        c2 = conclusiones.conclusiones(r.esquema, r.corpus)[1]
        assert c2.caso == "sin_casos"
        t = textos.conclusion(
            c2, False, fecha_lectura=r.identificacion.fecha_lectura, total_cruces=48
        )
        return [_con_marcas(p, nombres) for p in (*t.parrafos, t.frase_lista)]

    assert sin_casos(2) == sin_casos(3)


def test_p_003_27_dos_matrices_sin_casos_comparten_la_frase_de_la_conclusion_1() -> None:
    """P-003-27 · SC-003-06, COR-033: la conclusión 1 «sin casos» (los 48 cruces con estudios)."""

    def sin_casos(repeticiones: int) -> list[str]:
        matriz = c._vacia()
        numero = 0
        for _ in range(repeticiones):
            for letra in "ABCDEF":
                numero += 1
                matriz.agregar_fila(
                    c._estudio(
                        numero,
                        principal=f"Intervención {letra}",
                        dimensiones=tuple(range(1, 9)),
                        nivel=c.VALOR_IMPACTO,
                    )
                )
        r = procesar(matriz.a_bytes(), "sintetica.xlsx", FECHA)
        assert isinstance(r, ResultadoLectura)
        nombres = _nombres_de_la_matriz(r)
        c1 = conclusiones.conclusiones(r.esquema, r.corpus)[0]
        assert c1.caso == "sin_casos"
        t = textos.conclusion(
            c1, False, fecha_lectura=r.identificacion.fecha_lectura, total_cruces=48
        )
        return [_con_marcas(p, nombres) for p in (*t.parrafos, t.frase_lista)]

    assert sin_casos(1) == sin_casos(2)


def test_p_003_27_otra_fecha_cambia_solo_la_fecha() -> None:
    """P-003-27 · NFR-000-09: la fecha se inyecta; otra fecha cambia solo la fecha."""
    r = _leer(A)
    total = conclusiones.cifras_clave(r.esquema, r.corpus).total_celdas
    c1 = conclusiones.conclusiones(r.esquema, r.corpus)[0]
    uno = textos.conclusion(c1, False, fecha_lectura=datetime(2026, 11, 30), total_cruces=total)
    otro = textos.conclusion(c1, False, fecha_lectura=datetime(2027, 1, 5), total_cruces=total)
    junto_uno = " ".join(uno.parrafos)
    junto_otro = " ".join(otro.parrafos)
    assert "30 de noviembre de 2026" in junto_uno
    assert "5 de enero de 2027" in junto_otro
    assert junto_uno.replace("30 de noviembre de 2026", "F") == junto_otro.replace(
        "5 de enero de 2027", "F"
    )


def test_p_003_35_las_frases_de_las_conclusiones_1_a_3_cumplen_la_revision() -> None:
    """P-003-35 · NFR-000-03, NFR-000-08: sin porcentaje, pregunta, fórmula ni «no investigado»."""
    nombres = (
        A,
        B,
        "003-celda-sin-ie.xlsx",
        "003-sin-ancla-ie.xlsx",
        "003-sin-estudios-en-mapa.xlsx",
        FXA,
    )
    for nombre in nombres:
        r = _leer(nombre)
        total = conclusiones.cifras_clave(r.esquema, r.corpus).total_celdas
        for x in conclusiones.conclusiones(r.esquema, r.corpus)[:3]:
            t = textos.conclusion(
                x, False, fecha_lectura=r.identificacion.fecha_lectura, total_cruces=total
            )
            todo = " ".join(
                [
                    t.titulo,
                    *t.parrafos,
                    *t.notas_de_lectura,
                    t.nota or "",
                    t.titulo_lista,
                    t.frase_lista,
                    t.lista_vacia,
                ]
            ).lower()
            for prohibido in ("%", "?", "¿", "$", "\\", "no investigado", "por ciento"):
                assert prohibido not in todo, (nombre, x.numero, prohibido)


def test_p_003_35_las_frases_aclaratorias_de_los_cruces_siguen_el_modelo_aprobado() -> None:
    """P-003-28 · COR-032: las frases de las conclusiones 1 y 2, con un estudio y con varios."""
    r = _leer(FXA)
    c1, c2, _ = conclusiones.conclusiones(r.esquema, r.corpus)[:3]
    uno = textos.conclusion(c1, False, fecha_lectura=FECHA, total_cruces=48)
    assert uno.frase_lista == (
        "El número cuenta cruces, no estudios: un mismo estudio puede ocupar varios cruces. "
        "Se revisó 1 estudio del mapa, el de la lista, y no ocupa ninguno de estos cruces."
    )
    ra = _leer(A)
    a1, a2, _ = conclusiones.conclusiones(ra.esquema, ra.corpus)[:3]
    assert textos.conclusion(a1, False, fecha_lectura=FECHA, total_cruces=48).frase_lista == (
        "El número cuenta cruces, no estudios: un mismo estudio puede ocupar varios cruces. "
        "Se revisaron los 2 estudios del mapa de la lista, y ninguno ocupa estos cruces."
    )
    assert textos.conclusion(a2, False, fecha_lectura=FECHA, total_cruces=48).frase_lista == (
        "El número cuenta cruces, no estudios: un mismo estudio puede ocupar varios cruces. "
        "La lista tiene los N.º de los 2 estudios que ocupan estos cruces."
    )
    assert c2.caso == "sin_casos"
    # Un solo estudio ocupa todos los cruces: la celda de FX-003-02 tiene 3, así que se arma uno.
    matriz = c._vacia().agregar_fila(c._estudio(1, dimensiones=(1, 2)))
    rb = procesar(matriz.a_bytes(), "sintetica.xlsx", FECHA)
    assert isinstance(rb, ResultadoLectura)
    b2 = conclusiones.conclusiones(rb.esquema, rb.corpus)[1]
    assert b2.caso == "con_casos"
    assert textos.conclusion(b2, False, fecha_lectura=FECHA, total_cruces=48).frase_lista == (
        "El número cuenta cruces, no estudios: un mismo estudio puede ocupar varios cruces. "
        "Todos estos cruces los ocupa 1 estudio, el de la lista."
    )


def test_p_003_27_las_variantes_con_filtro_existen_y_no_dicen_brecha() -> None:
    """P-003-27 · T-003-55, FR-003-15: la variante con filtro de la conclusión 1 está escrita."""
    r = _leer(A)
    c1 = conclusiones.conclusiones(r.esquema, r.corpus)[0]
    sin = textos.conclusion(c1, False, fecha_lectura=FECHA, total_cruces=48)
    con = textos.conclusion(c1, True, fecha_lectura=FECHA, total_cruces=48)
    assert "brecha" in sin.parrafos[0]
    assert "con los filtros activos" in con.parrafos[0]
    assert "brecha" not in con.parrafos[0].lower()


# --- P-003-48 · SC-003-06 (conclusiones 4 a 6) -----------------------------------------------

PARES = re.compile(r"§ con §(?:[;,] § con §)*")
FRASES_DE_GRUPO = re.compile(r"§(?:, §)*(?: y §)?")


def _marcar_4_a_6(texto: str, nombres: list[str]) -> str:
    marcado = _con_marcas(texto, nombres)
    marcado = PARES.sub("PARES", marcado)
    return FRASES_DE_GRUPO.sub("NOMBRES", marcado)


def _textos_4_a_6(nombre: str) -> list[dict[str, object]]:
    r = _leer(nombre)
    total = conclusiones.cifras_clave(r.esquema, r.corpus).total_celdas
    nombres = _nombres_de_la_matriz(r)
    salida = []
    for x in conclusiones.conclusiones(r.esquema, r.corpus)[3:]:
        t = textos.conclusion(
            x, False, fecha_lectura=r.identificacion.fecha_lectura, total_cruces=total
        )

        def marcar(valor: str, nombres: list[str] = nombres) -> str:
            return _marcar_4_a_6(valor, nombres)

        salida.append(
            {
                "titulo": marcar(t.titulo),
                # Las frases de la 4 se repiten una por par o grupo: se comparan como conjunto.
                "parrafos": frozenset(marcar(p) for p in t.parrafos),
                "tablas": tuple(
                    (
                        marcar(tb.leyenda),
                        tuple(tb.columnas),
                        tuple(sorted({(marcar(f.rotulo), f.vacia) for f in tb.filas})),
                    )
                    for tb in t.tablas
                ),
                "lectura": tuple(marcar(n) for n in t.notas_de_lectura),
                "celdas": frozenset(
                    (
                        marcar(ce.resumen),
                        tuple((marcar(tx.rotulo), tx.texto is None, tx.vacio) for tx in ce.textos),
                    )
                    for ce in t.celdas
                ),
                "nota": t.nota and marcar(t.nota),
                "titulo_lista": marcar(t.titulo_lista),
                "frase_lista": marcar(t.frase_lista),
                "lista_vacia": t.lista_vacia,
            }
        )
    return salida


def test_p_003_48_las_dos_matrices_dan_el_mismo_caso_en_las_conclusiones_4_a_6() -> None:
    """P-003-48 · SC-003-06: FX-003-12a y 12b dan «con casos» en 4, 5 y 6, con datos distintos."""
    for nombre in (A, B):
        r = _leer(nombre)
        todas = conclusiones.conclusiones(r.esquema, r.corpus)[3:]
        assert [x.numero for x in todas] == [4, 5, 6]
        assert [x.caso for x in todas] == ["con_casos"] * 3


def test_p_003_48_el_texto_es_el_mismo_al_reemplazar_los_datos_por_marcas() -> None:
    """P-003-48 · SC-003-06: cada conclusión 4 a 6, idéntica salvo sus datos calculados."""
    a, b = _textos_4_a_6(A), _textos_4_a_6(B)
    for k, (ta, tb) in enumerate(zip(a, b, strict=True), start=4):
        assert ta == tb, f"conclusión {k}"


def test_p_003_48_otra_fecha_no_cambia_las_conclusiones_4_a_6() -> None:
    """P-003-48 · NFR-000-09: estas tres conclusiones no llevan fecha."""
    r = _leer(A)
    for x in conclusiones.conclusiones(r.esquema, r.corpus)[3:]:
        uno = textos.conclusion(x, False, fecha_lectura=datetime(2026, 11, 30), total_cruces=48)
        otro = textos.conclusion(x, False, fecha_lectura=datetime(2027, 1, 5), total_cruces=48)
        assert uno == otro


def test_p_003_35_las_frases_de_las_conclusiones_4_a_6_cumplen_la_revision() -> None:
    """P-003-35 · NFR-000-03, NFR-000-08: sin porcentaje, pregunta, fórmula ni «no investigado»."""
    nombres = (
        A,
        B,
        FXA,
        "003-dimensiones-nunca-juntas.xlsx",
        "003-composicion.xlsx",
        "003-textos-por-celda.xlsx",
        "003-sin-estudios-en-mapa.xlsx",
    )
    for nombre in nombres:
        r = _leer(nombre)
        for x in conclusiones.conclusiones(r.esquema, r.corpus)[3:]:
            t = textos.conclusion(
                x, False, fecha_lectura=r.identificacion.fecha_lectura, total_cruces=48
            )
            partes = [
                t.titulo,
                *t.parrafos,
                *t.notas_de_lectura,
                t.nota or "",
                t.titulo_lista,
                t.frase_lista,
                t.lista_vacia,
            ]
            for tabla in t.tablas:
                partes += [tabla.leyenda, *tabla.columnas]
                for fila in tabla.filas:
                    partes += [fila.rotulo, *fila.celdas, fila.vacia or ""]
            for ce in t.celdas:
                partes.append(ce.resumen)
                for tx in ce.textos:
                    partes += [tx.rotulo, tx.vacio]  # el texto tal cual de la matriz no se revisa
            todo = " ".join(partes).lower()
            for prohibido in ("%", "?", "¿", "$", "\\", "no investigado", "por ciento", "brecha"):
                assert prohibido not in todo, (nombre, x.numero, prohibido)


def test_p_003_35_las_claves_nuevas_del_catalogo_cumplen_la_revision() -> None:
    """P-003-35 · NFR-000-08: las claves de las conclusiones 4 a 6 sin «%» ni «brecha»."""
    nuevas = {
        k: v
        for k, v in textos.CATALOGO.items()
        if k.startswith(("tablero.c4.", "tablero.c5.", "tablero.c6."))
    }
    assert nuevas
    for clave, texto in nuevas.items():
        assert "brecha" not in texto.lower(), clave
        assert "%" not in MARCA.sub("", texto), clave
        assert "?" not in texto, clave
        assert "¿" not in texto, clave
