"""Plan 003, historia 1 (T-003-12): las rutas del tablero y de la lista de una cifra.

P-003-16 · US-003-1.2, US-003-1.5, SC-000-02. Prueba la ruta `GET /tablero` y la ruta por
posición `GET /lista/cifra/<posición>` con las plantillas reales de `app/plantillas/` (el
tablero y el margen de la lista, de `disenador-front`), de modo que también comprueba que
renderizan. Los esperados están escritos a mano a partir del apéndice A del contrato, del
docstring de FX-A (`tests/constructor.py`) y de `flujos.md` §5 (F-003-1).
"""

import re
from typing import Any

from tests import ayudas_web as web

FXA = "instancia_ejemplo.xlsx"

# (número, rótulo), en el orden del boceto y de F-003-1.
CIFRAS_FXA = [
    ("27", "documentos"),
    ("7", "estudios empíricos registrados"),
    ("1", "estudio en el mapa"),
    ("6", "celdas con estudios, de 48"),
    ("42", "celdas sin ningún estudio registrado, de 48"),
    ("6", "estudios empíricos que aún no entran al mapa"),
]
BOTON = re.compile(
    r'<button type="button"[^>]*hx-get="(?P<destino>[^"]*)"[^>]*>'
    r'<span class="numero">(?P<numero>[^<]*)</span><span class="rotulo">(?P<rotulo>[^<]*)</span>'
)
NUMEROS_EN_LA_LISTA = re.compile(r"<li>N\.º (?P<n>\d+)\.")


def _abrir() -> tuple[Any, str]:
    cliente = web.cliente_de(web.crear_app())
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(FXA), FXA))
    assert ficha
    return cliente, ficha


def _pedir(cliente: Any, ficha: str, ruta: str) -> Any:
    return cliente.get(ruta, headers={web.CAB_SESION: ficha})


def test_p_003_16_el_tablero_muestra_las_seis_cifras_como_botones() -> None:
    """P-003-16 · US-003-1.1, 1.2: seis botones con su número y rótulo, sin matriz en la URL."""
    cliente, ficha = _abrir()
    respuesta = _pedir(cliente, ficha, "/tablero")
    assert respuesta.status_code == 200
    botones = [m.groupdict() for m in BOTON.finditer(respuesta.text)]
    assert [(b["numero"], b["rotulo"]) for b in botones] == CIFRAS_FXA
    # La URL de cada lista es por posición: nunca lleva texto de la matriz.
    assert [b["destino"] for b in botones] == [f"/lista/cifra/{k}" for k in range(6)]
    assert "Cifras clave" in web.texto_visible(respuesta.text)


def test_p_003_16_la_lista_de_los_empiricos_trae_sus_n_y_su_referencia() -> None:
    """P-003-16 · US-003-1.2, SC-000-02: N.º 7, 10, 11, 13, 15, 16 y 24 con su referencia."""
    cliente, ficha = _abrir()
    respuesta = _pedir(cliente, ficha, "/lista/cifra/1")
    assert respuesta.status_code == 200
    texto = web.texto_visible(respuesta.text)
    assert "7 estudios empíricos registrados" in texto
    assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(respuesta.text)] == [
        "7", "10", "11", "13", "15", "16", "24",
    ]  # fmt: skip
    assert "Autor 7 (2019). Documento sintético 7." in texto
    assert "Autor 24 (2025). Documento sintético 24." in texto
    assert "La lista tiene 7 N.º, igual que la cifra." in texto


def test_p_003_16_la_lista_de_los_que_aun_no_entran_al_mapa() -> None:
    """P-003-16 · US-003-1.5: N.º 10, 11, 13, 15, 16 y 24 y la frase de igualdad con 6."""
    cliente, ficha = _abrir()
    respuesta = _pedir(cliente, ficha, "/lista/cifra/5")
    assert respuesta.status_code == 200
    texto = web.texto_visible(respuesta.text)
    assert "6 estudios empíricos que aún no entran al mapa" in texto
    assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(respuesta.text)] == [
        "10", "11", "13", "15", "16", "24",
    ]  # fmt: skip
    assert "La lista tiene 6 N.º, igual que la cifra." in texto


def test_p_003_16_la_lista_de_los_documentos_tiene_los_27() -> None:
    """P-003-16 · US-003-1.1: los 27 documentos, del N.º 1 al 27, en el orden del archivo."""
    cliente, ficha = _abrir()
    respuesta = _pedir(cliente, ficha, "/lista/cifra/0")
    numeros = [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(respuesta.text)]
    assert numeros == [str(n) for n in range(1, 28)]
    assert "La lista tiene 27 N.º, igual que la cifra." in web.texto_visible(respuesta.text)


def test_p_003_16_las_listas_de_las_celdas_son_los_estudios_que_las_ocupan() -> None:
    """P-003-16 · FR-003-18: 6 celdas con estudios (lista: N.º 7); 42 sin (lo revisado: N.º 7)."""
    cliente, ficha = _abrir()
    for posicion, titulo in ((3, "6 celdas con estudios, de 48"), (4, "42 celdas sin ningún")):
        respuesta = _pedir(cliente, ficha, f"/lista/cifra/{posicion}")
        assert respuesta.status_code == 200
        assert titulo in web.texto_visible(respuesta.text)
        assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(respuesta.text)] == ["7"]


ACLARACION = "La cifra cuenta celdas, no estudios: un mismo estudio puede ocupar varias celdas."


def test_p_003_16_las_cifras_de_celdas_dicen_que_cuentan_celdas_y_no_estudios() -> None:
    """P-003-16 · FR-003-18: frase aclaratoria en las cifras 3 y 4, en singular con n = 1."""
    cliente, ficha = _abrir()
    esperado = {
        3: f"{ACLARACION} Todas estas celdas las ocupa 1 estudio, el de la lista.",
        4: (
            f"{ACLARACION} Se revisó 1 estudio del mapa, el de la lista, "
            "y no ocupa ninguna de estas celdas."
        ),
    }
    for posicion, frase in esperado.items():
        texto = web.texto_visible(_pedir(cliente, ficha, f"/lista/cifra/{posicion}").text)
        assert frase in texto


def test_p_003_16_sin_estudios_en_el_mapa_las_celdas_lo_dicen_y_la_lista_vacia_dice_estudio() -> (
    None
):
    """P-003-16 · FR-003-18: n = 0 en las cifras de celdas y lista vacía de estudios."""
    cliente = web.cliente_de(web.crear_app())
    nombre = "003-sin-estudios-en-mapa.xlsx"
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(nombre), nombre))
    assert ficha
    con = web.texto_visible(_pedir(cliente, ficha, "/lista/cifra/3").text)
    sin = web.texto_visible(_pedir(cliente, ficha, "/lista/cifra/4").text)
    assert "La cifra cuenta celdas, no estudios. Ninguna celda tiene un estudio registrado." in con
    assert (
        "La cifra cuenta celdas, no estudios. Todavía no hay estudios registrados en el mapa."
        in sin
    )
    assert "Ningún estudio en esta cifra." in con
    mapa = web.texto_visible(_pedir(cliente, ficha, "/lista/cifra/2").text)
    assert "Ningún estudio en esta cifra." in mapa


def test_p_003_16_la_lista_vacia_de_documentos_dice_documento() -> None:
    """P-003-16 · FR-003-18: la cifra de documentos vacía dice «documento»; las demás, «estudio»."""
    from egm import textos

    assert textos.lista_vacia("documentos") == "Ningún documento en esta cifra."
    for cifra in ("empiricos", "mapa", "con", "sin", "pendientes"):
        assert textos.lista_vacia(cifra) == "Ningún estudio en esta cifra."


def test_p_003_16_una_posicion_que_no_existe_es_404_sin_repetir_la_url() -> None:
    """P-003-16 · SC-000-02: posiciones fuera de rango o ilegibles; no se repite la URL."""
    cliente, ficha = _abrir()
    for posicion in ("6", "99", "abc", "-1"):
        respuesta = _pedir(cliente, ficha, f"/lista/cifra/{posicion}")
        assert respuesta.status_code == 404
        assert posicion not in respuesta.text


def test_p_003_16_sin_sesion_no_hay_cifras() -> None:
    """P-003-16 · NFR-000-17: sin ficha vigente, la vista de carga y ninguna cifra."""
    cliente = web.cliente_de(web.crear_app())
    for ruta in ("/tablero", "/lista/cifra/1"):
        respuesta = cliente.get(ruta)
        assert respuesta.status_code == 200
        assert not web.hay_resultados(web.texto_visible(respuesta.text))


# --- Fase 4: conclusiones 1 a 3 (T-003-21, P-003-28) -------------------------------------------

BOTON_DE_NOTA = re.compile(
    r'<button type="button" class="nota-enlace"[^>]*hx-get="(?P<destino>[^"]*)"[^>]*>'
    r"(?P<nota>[^<]*)</button>"
)


def _abrir_con(nombre: str) -> tuple[Any, str]:
    cliente = web.cliente_de(web.crear_app())
    ficha = web.ficha_de(web.cargar(cliente, web.fixture(nombre), nombre))
    assert ficha
    return cliente, ficha


def test_p_003_28_el_tablero_muestra_las_conclusiones_1_a_3_con_su_nota_al_margen() -> None:
    """P-003-28 · US-003-2.8, SC-003-01: sección «Lo que dicen los datos» con las tres notas."""
    cliente, ficha = _abrir()
    respuesta = _pedir(cliente, ficha, "/tablero")
    assert respuesta.status_code == 200
    texto = web.texto_visible(respuesta.text)
    assert "Lo que dicen los datos" in texto
    assert "42 de 48 cruces no tienen ningún estudio registrado en la matriz leída el" in texto
    assert "Son brechas provisionales" in texto
    assert "Ver los 42 cruces" in texto
    assert "Ningún cruce está en esa situación" in texto
    notas = [m.groupdict() for m in BOTON_DE_NOTA.finditer(respuesta.text)]
    assert [n["destino"] for n in notas[:3]] == [f"/lista/conclusion/{k}" for k in range(3)]
    assert notas[0]["nota"] == "Se revisó 1 estudio del mapa: N.º 7."


def test_p_003_28_la_tabla_de_enfoque_trae_las_cinco_categorias() -> None:
    """P-003-28 · US-003-2.4: las cinco categorías y la fila de Acompañamiento técnico."""
    cliente, ficha = _abrir()
    html = _pedir(cliente, ficha, "/tablero").text
    for columna in ("Lo incorporan", "De forma parcial", "No lo incorporan", "Sin clasificar"):
        assert f'<th scope="col">{columna}</th>' in html
    assert '<th scope="col">Sin diligenciar</th>' in html
    assert "1 (N.º 7)" in html
    assert "ningún estudio registrado" in html


def test_p_003_28_la_lista_de_la_conclusion_1_son_los_revisados_y_lleva_la_aclaratoria() -> None:
    """P-003-28 · COR-032: 42 cruces, pero la lista es 1 N.º; la frase lo aclara."""
    cliente, ficha = _abrir()
    respuesta = _pedir(cliente, ficha, "/lista/conclusion/0")
    assert respuesta.status_code == 200
    assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(respuesta.text)] == ["7"]
    texto = web.texto_visible(respuesta.text)
    assert "1 estudio revisado" in texto
    assert (
        "El número cuenta cruces, no estudios: un mismo estudio puede ocupar varios cruces. "
        "Se revisó 1 estudio del mapa, el de la lista, y no ocupa ninguno de estos cruces."
    ) in texto


def test_p_003_28_las_listas_de_las_conclusiones_2_y_3_tienen_tantos_n_como_estudios() -> None:
    """P-003-28 · SC-003-01: sin casos y enfoque; la lista es el conjunto de estudios revisados."""
    cliente, ficha = _abrir()
    for k in (1, 2):
        respuesta = _pedir(cliente, ficha, f"/lista/conclusion/{k}")
        assert respuesta.status_code == 200
        assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(respuesta.text)] == ["7"]
        assert "La lista tiene 1 N.º" in web.texto_visible(respuesta.text)


def test_p_003_28_la_lista_de_la_conclusion_2_con_casos_son_los_estudios_de_los_cruces() -> None:
    """P-003-28 · COR-032: FX-003-02, 1 cruce y 3 estudios; la frase dice que cuenta cruces."""
    cliente, ficha = _abrir_con("003-celda-sin-ie.xlsx")
    respuesta = _pedir(cliente, ficha, "/lista/conclusion/1")
    assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(respuesta.text)] == ["1", "2", "3"]
    texto = web.texto_visible(respuesta.text)
    assert "3 estudios en estos cruces" in texto
    assert (
        "El número cuenta cruces, no estudios: un mismo estudio puede ocupar varios cruces. "
        "La lista tiene los N.º de los 3 estudios que ocupan estos cruces."
    ) in texto
    tablero = web.texto_visible(_pedir(cliente, ficha, "/tablero").text)
    assert (
        "Intervención A por Dimensión 1: 3 estudios (N.º 1, 2 y 3), ninguno es evaluación de "
        "impacto; 2 de estudio de caso (N.º 1 y 2) y 1 de informe de proyecto (N.º 3)." in tablero
    )


def test_p_003_28_sin_ancla_la_conclusion_2_no_esta_disponible_y_no_tiene_nota() -> None:
    """P-003-28 · US-003-2.10: «No disponible» en el tablero; las otras dos con su nota."""
    cliente, ficha = _abrir_con("003-sin-ancla-ie.xlsx")
    html = _pedir(cliente, ficha, "/tablero").text
    assert "No disponible con esta matriz: esta conclusión necesita el nivel" in web.texto_visible(
        html
    )
    destinos = [m["destino"] for m in BOTON_DE_NOTA.finditer(html)]
    assert "/lista/conclusion/1" not in destinos
    assert "/lista/conclusion/0" in destinos
    lista = _pedir(cliente, ficha, "/lista/conclusion/1")
    assert lista.status_code == 200
    assert "Ningún estudio registrado en esta conclusión." in web.texto_visible(lista.text)


def test_p_003_28_posiciones_que_no_existen_son_404_sin_repetir_la_url() -> None:
    """P-003-28 · SC-000-02: posición fuera de rango o ilegible."""
    cliente, ficha = _abrir()
    for posicion in ("6", "99", "abc", "-1"):
        respuesta = _pedir(cliente, ficha, f"/lista/conclusion/{posicion}")
        assert respuesta.status_code == 404
        assert posicion not in respuesta.text


def test_p_003_28_sin_sesion_no_hay_lista_de_conclusion() -> None:
    """P-003-28 · NFR-000-17: sin ficha vigente, la vista de carga."""
    cliente = web.cliente_de(web.crear_app())
    respuesta = cliente.get("/lista/conclusion/0")
    assert respuesta.status_code == 200
    assert not web.hay_resultados(web.texto_visible(respuesta.text))


def test_p_003_28_sin_estudios_en_el_mapa_las_conclusiones_dicen_que_no_hay_estudios() -> None:
    """P-003-28 · FR-003-11: matriz sin estudios en el mapa, lista vacía sin «no investigado»."""
    cliente, ficha = _abrir_con("003-sin-estudios-en-mapa.xlsx")
    texto = web.texto_visible(_pedir(cliente, ficha, "/tablero").text)
    assert "no hay estudios registrados en el mapa" in texto
    lista = web.texto_visible(_pedir(cliente, ficha, "/lista/conclusion/0").text)
    assert "Ningún estudio registrado en esta conclusión." in lista
    assert "no investigado" not in (texto + lista).lower()


# --- Fase 6: conclusiones 4 a 6 (T-003-42, P-003-45 y P-003-49) --------------------------------

TEXTO_N7_INDICADORES = (
    "Ingreso mensual del hogar; número de activos productivos; asistencia a visitas técnicas."
)
TEXTO_N7_VACIO = "No se midió la permanencia de los efectos después de los doce meses."
TEXTO_N7_LIMITACIONES = "Muestra pequeña y una sola región; sin seguimiento posterior."


def _celda_html(html: str, resumen: str) -> str:
    """El bloque `<details class="celda-textos">` cuyo resumen es exactamente `resumen`."""
    patron = re.compile(
        r'<details class="celda-textos"[^>]*><summary>'
        + re.escape(resumen)
        + r"</summary>(.*?)</details>",
        re.DOTALL,
    )
    encontrado = patron.search(html)
    assert encontrado, resumen
    return encontrado.group(1)


def test_p_003_45_los_textos_de_acompanamiento_tecnico_por_humano_salen_tal_cual() -> None:
    """P-003-45 · US-003-2.7, FR-003-10: indicadores, vacío y limitaciones del N.º 7, tal cual."""
    cliente, ficha = _abrir()
    html = _pedir(cliente, ficha, "/tablero").text
    bloque = _celda_html(html, "Acompañamiento técnico por Humano: 1 estudio (N.º 7)")
    for texto in (TEXTO_N7_INDICADORES, TEXTO_N7_VACIO, TEXTO_N7_LIMITACIONES):
        assert f'<span class="texto-tal-cual">{texto}</span>' in bloque
    assert "Indicadores o categorías analíticas, N.º 7" in bloque
    assert "Vacío de conocimiento identificado, N.º 7" in bloque
    assert "Limitaciones, N.º 7" in bloque
    assert "sin diligenciar" not in bloque


def test_p_003_45_un_campo_vacio_muestra_solo_sin_diligenciar() -> None:
    """P-003-45 · NC-P003-4: FX-003-13, el vacío del N.º 2 dice «sin diligenciar» y nada más."""
    cliente, ficha = _abrir_con("003-textos-por-celda.xlsx")
    html = _pedir(cliente, ficha, "/tablero").text
    bloque = _celda_html(html, "Intervención A por Dimensión 1: 2 estudios (N.º 1 y 2)")
    assert '<span class="sin-diligenciar">sin diligenciar</span>' in bloque
    assert bloque.count("sin diligenciar") == 1
    assert "Vacío sintético del estudio uno." in bloque
    assert "Limitación sintética del estudio dos." in bloque


def test_p_003_49_el_tablero_muestra_juntas_las_cifras_y_las_seis_conclusiones() -> None:
    """P-003-49 · US-003-1.4, FR-003-03: cifras clave y seis conclusiones, cada una con su nota."""
    cliente, ficha = _abrir()
    html = _pedir(cliente, ficha, "/tablero").text
    texto = web.texto_visible(html)
    assert "Cifras clave" in texto
    for titulo in (
        "Cruces sin ningún estudio registrado",
        "Cruces con estudios y sin evaluación de impacto",
        "Enfoque de género o diferencial por intervención",
        "Qué aparece junto",
        "Composición de las fuentes",
        "Indicadores, vacíos y limitaciones, reunidos por celda",
    ):
        assert titulo in texto
    destinos = [m["destino"] for m in BOTON_DE_NOTA.finditer(html)]
    assert destinos == [f"/lista/conclusion/{k}" for k in range(6)]
    assert (
        "1 estudio (N.º 7) analiza Acompañamiento técnico junto con Transferencia de activos."
        in texto
    )
    assert "La matriz tiene 27 documentos." in texto
    assert "6 celdas tienen al menos un estudio registrado." in texto


def test_p_003_49_las_listas_de_las_conclusiones_4_y_5_coinciden_con_su_conteo() -> None:
    """P-003-49 · SC-003-01: la 4 trae el N.º 7 y la 5 trae los 27 documentos."""
    cliente, ficha = _abrir()
    cuatro = _pedir(cliente, ficha, "/lista/conclusion/3")
    assert cuatro.status_code == 200
    assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(cuatro.text)] == ["7"]
    cinco = _pedir(cliente, ficha, "/lista/conclusion/4")
    assert cinco.status_code == 200
    assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(cinco.text)] == [
        str(n) for n in range(1, 28)
    ]
    assert "27 documentos" in web.texto_visible(cinco.text)


def test_p_003_49_la_lista_de_la_conclusion_6_trae_los_estudios_de_sus_celdas() -> None:
    """P-003-49 · COR-032: 6 celdas, 1 estudio; la frase aclara que el número cuenta celdas."""
    cliente, ficha = _abrir()
    respuesta = _pedir(cliente, ficha, "/lista/conclusion/5")
    assert respuesta.status_code == 200
    assert [m["n"] for m in NUMEROS_EN_LA_LISTA.finditer(respuesta.text)] == ["7"]
    texto = web.texto_visible(respuesta.text)
    assert (
        "El número cuenta celdas, no estudios: un mismo estudio puede ocupar varias celdas. "
        "Todas estas celdas las ocupa 1 estudio, el de la lista."
    ) in texto


def test_p_003_49_las_tablas_de_composicion_se_dibujan() -> None:
    """P-003-49 · US-003-2.6: las cuatro tablas, con «Sin diligenciar» visible."""
    cliente, ficha = _abrir_con("003-composicion.xlsx")
    html = _pedir(cliente, ficha, "/tablero").text
    for leyenda in ("Tipo de documento", "Tipo de fuente", "Metodología", "Año"):
        assert f"<caption>{leyenda}</caption>" in html
    sin_dato = '<th scope="row">Sin dato</th><td class="n">'
    assert f"{sin_dato}1 (N.º 5)</td>" in html  # año no reconocido
    assert f"{sin_dato}2 (N.º 6 y 7)</td>" in html  # sin tipo válido
    assert "Año no reconocido" not in html
    assert "Sin tipo de documento válido" not in html
    sin_diligenciar = '<th scope="row">Sin diligenciar</th><td class="n">'
    for n in (2, 3, 4):  # tipo de fuente, metodología y año
        assert f"{sin_diligenciar}1 (N.º {n})</td>" in html


# --- COR-037 (T-003-99): los N.º en línea de las conclusiones 2, 4 y 5 (P-003-91) ---------------

FX_CELDA_SIN_IE = "003-celda-sin-ie.xlsx"
FX_COMPOSICION = "003-composicion.xlsx"
# «<n> … (N.º a, b y c)»: el número escrito y, entre paréntesis, la lista de N.º que lo produce.
NUMERO_CON_SUS_N = re.compile(r"(\d+) [^()\d]*?\(N\.º ([^)]*)\)")
RUTA_FILTRAR_TABLERO = "/tablero/filtros/actualizar"


def _numeros_de(lista: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", lista)]


def _cada_numero_trae_sus_n(texto: str) -> int:
    """Cada «n (N.º …)» del tablero lleva exactamente n N.º; devuelve cuántos hay."""
    encontrados = NUMERO_CON_SUS_N.findall(texto)
    for n, lista in encontrados:
        assert len(_numeros_de(lista)) == int(n), (n, lista)
    return len(encontrados)


def _solo_fuente(cliente: Any, ficha: str, nombre: str, tipo: str) -> str:
    """El HTML del tablero con solo un tipo de fuente marcado (todas las metodologías y niveles)."""
    from datetime import datetime

    from egm.filtros import opciones
    from egm.modelo import ResultadoLectura
    from egm.procesamiento import procesar

    r = procesar(web.fixture(nombre), nombre, datetime(2026, 11, 30, 9, 0))
    assert isinstance(r, ResultadoLectura)
    o = opciones(r.esquema, r.corpus)
    campos = {
        "fuente": [str(k) for k, v in enumerate(o.tipos_fuente) if v == tipo],
        "metodologia": [str(k) for k in range(len(o.metodologias))],
        "nivel": [str(k) for k in range(len(o.niveles))],
    }
    assert campos["fuente"]
    respuesta = cliente.post(RUTA_FILTRAR_TABLERO, data=campos, headers={web.CAB_SESION: ficha})
    assert respuesta.status_code == 200
    return str(respuesta.text)


def test_p_003_91_fx_a_los_numeros_de_las_conclusiones_4_y_5_traen_sus_n() -> None:
    """P-003-91 · SC-000-02, NFR-000-02, US-003-2.8: FX-A sin filtro, N4, N3 y N5 y N6."""
    cliente, ficha = _abrir()
    html = _pedir(cliente, ficha, "/tablero").text
    texto = web.texto_visible(html)
    sin_fuente = ", ".join(str(n) for n in range(8, 27)) + " y 27"
    assert (
        "1 estudio (N.º 7) analiza Acompañamiento técnico junto con Transferencia de activos."
        in texto
    )
    assert "Vulnerabilidad, Humano y Financiero se miden juntas en 1 estudio (N.º 7)." in texto
    assert f"20 no tienen el tipo de fuente diligenciado (N.º {sin_fuente})." in texto
    fila = '<th scope="row">{}</th><td class="n">{}</td>'
    assert fila.format("Académica", "6 (N.º 1, 2, 3, 4, 5 y 6)") in html
    assert fila.format("Institucional", "1 (N.º 7)") in html
    assert fila.format("Territorial", "0") in html
    assert fila.format("Sin diligenciar", f"20 (N.º {sin_fuente})") in html
    assert _cada_numero_trae_sus_n(texto) >= 8


def test_p_003_91_fx_003_02_la_conclusion_2_trae_los_n_del_cruce_y_de_cada_nivel() -> None:
    """P-003-91 · SC-000-02, NFR-000-02: 3 estudios del cruce y su reparto por nivel."""
    cliente, ficha = _abrir_con(FX_CELDA_SIN_IE)
    texto = web.texto_visible(_pedir(cliente, ficha, "/tablero").text)
    assert (
        "Intervención A por Dimensión 1: 3 estudios (N.º 1, 2 y 3), ninguno es evaluación de "
        "impacto; 2 de estudio de caso (N.º 1 y 2) y 1 de informe de proyecto (N.º 3)." in texto
    )
    assert _cada_numero_trae_sus_n(texto) >= 3


def test_p_003_91_fx_003_11_las_tablas_de_la_5_traen_los_n_sin_y_con_filtro() -> None:
    """P-003-91 · US-003-2.8: FX-003-11 sin filtro y con solo «Académica» (N.º 1, 4 y 6)."""
    cliente, ficha = _abrir_con(FX_COMPOSICION)
    html = _pedir(cliente, ficha, "/tablero").text
    texto = web.texto_visible(html)
    assert "1 no tiene el tipo de fuente diligenciado (N.º 2)." in texto
    fila = '<th scope="row">{}</th><td class="n">{}</td>'
    assert fila.format("Académica", "3 (N.º 1, 4 y 6)") in html
    assert fila.format("Institucional", "2 (N.º 5 y 7)") in html
    assert fila.format("Documento teórico", "2 (N.º 2 y 3)") in html
    assert fila.format("Sin dato", "2 (N.º 6 y 7)") in html
    assert _cada_numero_trae_sus_n(texto) >= 10

    filtrado = _solo_fuente(cliente, ficha, FX_COMPOSICION, "Académica")
    texto_filtrado = web.texto_visible(filtrado)
    assert fila.format("Académica", "3 (N.º 1, 4 y 6)") in filtrado
    assert fila.format("Documento normativo", "1 (N.º 4)") in filtrado
    assert fila.format("Sin dato", "1 (N.º 6)") in filtrado
    assert fila.format("Institucional", "0") in filtrado or "Institucional" not in filtrado
    assert _cada_numero_trae_sus_n(texto_filtrado) >= 6
