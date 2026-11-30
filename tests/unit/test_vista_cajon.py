"""Plan 002, Fase 5, historia 2 (T-002-26): el modelo de vista del cajón y de la ficha (M17).

Pruebas P-002-40, P-002-41 y P-002-43 sobre `app.presentacion.vista_cajon`, `vista_ficha` y
`enlace_de_referencia` (T-002-29). Los esperados están escritos a mano a partir del docstring de
FX-14 (`tests/constructor.py`: tres estudios en Intervención A por Dimensión 1, con referencias con
DOI, con URL y sin ninguno, y los textos del N.º 2 con marcadores y caracteres que exigen escape),
de `flujos.md` (F-002-2) y de NC-P002-4 (una referencia con DOI y sin URL enlaza a
https://doi.org/ seguido del DOI; una URL escrita se enlaza tal cual); ninguno sale de ejecutar el
código bajo prueba.

Contrato que fija M17 para `disenador-front` (campos de `VistaCajon`, `VistaEstudio`, `VistaFicha`):
ver los docstrings de esas clases en `app/presentacion.py`.
"""

import html
from datetime import datetime

from app import presentacion
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm.filtros import SIN_FILTRO, Filtro
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web

FECHA = datetime(2026, 11, 25, 9, 30)
A, B = "Intervención A", "Intervención B"
D1, D2 = "Dimensión 1", "Dimensión 2"
IE = "Evaluación de impacto"
CASO = "Estudio de caso"
INFORME = "Informe de proyecto"

REF_1 = (
    "Autor Uno (2018). Título sintético uno. Revista Ficticia, 3(2), 10-20. "
    "DOI: 10.9999/ficticio.001"
)
REF_2 = (
    "Autor Dos (2020). Título sintético dos. Disponible en https://ejemplo.invalid/documento/dos"
)
REF_3 = "Autor Tres (2021). Título sintético tres. Informe interno sin enlace."

TEXTOS_N2 = (
    ("País y población", 'País <sintético> & población "ficticia"'),
    ("Dimensiones evaluadas / propuestas", "Línea uno\nLínea dos"),
    ("Indicadores o categorías analíticas", "N/A"),
    (
        "Principales hallazgos / tesis central",
        "Hallazgo con <script>alert(1)</script> y comillas 'simples' y \"dobles\" y & ampersand",
    ),
    ("Vacío de conocimiento identificado", "—"),
    (
        "Limitaciones",
        "Primera limitación.\nSegunda limitación.\n\nTercera tras una línea en blanco.",
    ),
    ("Aporte al proyecto", "Aporte con {{ llaves }}, {% marca %}, %s, [ref. 1] y 100% propio"),
)


def _sesion(nombre: str, filtro: Filtro = SIN_FILTRO) -> Sesion:
    resultado = procesar(web.fixture(nombre), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return Sesion(resultado, FECHA, filtro)


def _config() -> presentacion.ConfiguracionColofon:
    return cargar_configuracion(None).colofon


def _cajon(nombre: str, i: int, j: int, filtro: Filtro = SIN_FILTRO) -> presentacion.VistaCajon:
    vista = presentacion.vista_cajon(_sesion(nombre, filtro), i, j)
    assert vista is not None
    return vista


def _numeros(conteo: object) -> list[str | None]:
    return [ref.numero for ref in conteo.filas]  # type: ignore[attr-defined]


# ---- P-002-40: los estudios de la celda ---------------------------------------------------------


def test_p_002_40_cada_estudio_trae_n_referencia_anio_y_nivel_en_el_orden_del_archivo() -> None:
    """P-002-40 · US-002-2.1, FR-002-05, SC-000-02: FX-14, (A, Dimensión 1) = N.º 1, 2 y 3."""
    vista = _cajon("002_referencias.xlsx", 0, 0)

    assert (vista.fila, vista.columna) == (0, 0)
    assert (vista.intervencion, vista.dimension) == (A, D1)
    assert _numeros(vista.estudios) == ["1", "2", "3"]
    assert vista.numero == len(vista.estudios.filas) == 3
    assert [e.titulo for e in vista.fichas] == ["N.º 1", "N.º 2", "N.º 3"]
    assert [e.referencia for e in vista.fichas] == [REF_1, REF_2, REF_3]
    assert [e.anio for e in vista.fichas] == ["2018", "2020", "2021"]
    assert [e.nivel for e in vista.fichas] == [IE, CASO, INFORME]
    assert [e.clase_nivel for e in vista.fichas] == ["nivel-1", "nivel-2", "nivel-3"]
    assert [e.tipo_fuente for e in vista.fichas] == ["Académica"] * 3
    assert vista.resumen == "3 estudios: N.º 1, 2 y 3."
    assert vista.titulo == f"{A} por {D1}"
    assert not vista.vacio


def test_p_002_40_cada_ficha_del_cajon_lleva_la_ruta_de_su_ficha_completa_por_posicion() -> None:
    """P-002-40 · NFR-000-17, F-002-2 paso 4: la ruta lleva solo posiciones numéricas."""
    vista = _cajon("002_referencias.xlsx", 0, 0)

    assert [e.posicion for e in vista.fichas] == [0, 1, 2]
    assert [e.ficha.destino for e in vista.fichas] == [
        "/estudio/0?fila=0&columna=0",
        "/estudio/1?fila=0&columna=0",
        "/estudio/2?fila=0&columna=0",
    ]
    assert [e.ficha.rotulo for e in vista.fichas] == [
        "Abrir la ficha completa del N.º 1",
        "Abrir la ficha completa del N.º 2",
        "Abrir la ficha completa del N.º 3",
    ]


def test_p_002_40_el_cajon_respeta_el_filtro_aplicado() -> None:
    """P-002-40 · FR-002-15: la lista de la celda es la de M07 con el filtro de la sesión."""
    vista = _cajon("002_referencias.xlsx", 0, 0, Filtro(niveles=frozenset({IE, INFORME})))

    assert _numeros(vista.estudios) == ["1", "3"]
    assert vista.numero == 2
    assert vista.con_filtros
    assert vista.resumen == "2 estudios: N.º 1 y 3."


def test_p_002_40_un_estudio_con_dos_intervenciones_aparece_en_ambas_filas() -> None:
    """Caso borde «estudio con dos intervenciones» (FX-15): el N.º 1 está en A y en B."""
    en_a = _cajon("002_dos_intervenciones.xlsx", 0, 0)
    en_b = _cajon("002_dos_intervenciones.xlsx", 1, 1)

    assert _numeros(en_a.estudios) == ["1"]
    assert _numeros(en_b.estudios) == ["1"]
    assert [e.posicion for e in en_a.fichas] == [e.posicion for e in en_b.fichas]
    assert en_a.resumen == en_b.resumen == "1 estudio: N.º 1."


def test_p_002_40_una_posicion_fuera_del_mapa_no_tiene_cajon() -> None:
    """Posición negativa o mayor que el número de filas o columnas: `None`."""
    sesion = _sesion("002_referencias.xlsx")

    for i, j in ((-1, 0), (0, -1), (6, 0), (0, 8), (99, 99)):
        assert presentacion.vista_cajon(sesion, i, j) is None


def test_p_002_40_el_cajon_vacio_dice_ningun_estudio_registrado_con_su_nota() -> None:
    """P-002-42 (modelo) · FR-002-04: (B, Dimensión 2) de FX-14 está en 0."""
    vista = _cajon("002_referencias.xlsx", 1, 1)

    assert vista.vacio
    assert vista.numero == 0
    assert vista.fichas == ()
    assert vista.resumen == (
        "Ningún estudio registrado. Nadie ha estudiado ese cruce o no se ha encontrado. "
        "Es una brecha provisional."
    )


def test_p_002_40_el_cajon_vacio_con_filtros_nunca_dice_brecha() -> None:
    """P-002-42 (modelo) · FR-002-14: con un filtro activo, el rótulo con filtros."""
    vista = _cajon("002_referencias.xlsx", 0, 0, Filtro(niveles=frozenset({"Otro nivel"})))

    assert vista.vacio
    assert vista.con_filtros
    assert vista.resumen == "Ningún estudio registrado con los filtros activos."
    assert "brecha" not in vista.resumen.lower()


def test_p_002_40_titulo_y_anuncio_del_margen() -> None:
    """F-002-2 paso 2: el foco pasa al título y se anuncia «Fichas de … abiertas en el margen»."""
    vista = _cajon("002_referencias.xlsx", 0, 0)

    assert vista.titulo == "Intervención A por Dimensión 1"
    assert vista.anuncio == "Fichas de Intervención A por Dimensión 1 abiertas en el margen"


# ---- P-002-41: el enlace a la fuente ------------------------------------------------------------


def test_p_002_41_la_referencia_con_doi_y_la_que_tiene_url_ofrecen_enlace() -> None:
    """P-002-41 · US-002-2.2, FR-002-06: FX-14; destino del DOI según NC-P002-4."""
    vista = _cajon("002_referencias.xlsx", 0, 0)
    con_doi, con_url, sin_enlace = vista.fichas

    assert con_doi.enlace is not None
    assert con_doi.enlace.destino == "https://doi.org/10.9999/ficticio.001"
    assert con_doi.enlace.rotulo == "Abrir la fuente"
    assert con_url.enlace is not None
    assert con_url.enlace.destino == "https://ejemplo.invalid/documento/dos"
    assert con_url.enlace.rotulo == "Abrir la fuente"
    assert sin_enlace.enlace is None


def test_p_002_41_la_ficha_completa_repite_el_enlace_de_la_referencia() -> None:
    """P-002-41 · FR-002-06: el mismo destino en la ficha de cada estudio."""
    sesion = _sesion("002_referencias.xlsx")
    destinos = []
    for k in range(3):
        ficha = presentacion.vista_ficha(sesion, k, _config())
        assert ficha is not None
        destinos.append(None if ficha.enlace is None else ficha.enlace.destino)

    assert destinos == [
        "https://doi.org/10.9999/ficticio.001",
        "https://ejemplo.invalid/documento/dos",
        None,
    ]


def test_p_002_41_reglas_del_enlace_de_una_referencia() -> None:
    """NC-P002-4: URL tal cual; DOI sin URL a https://doi.org/; nada más es un enlace."""
    enlace = presentacion.enlace_de_referencia

    # Una URL escrita se enlaza tal cual, sin la puntuación que cierra la frase.
    assert (
        enlace("Ver https://ejemplo.invalid/a/b?x=1&y=2.") == "https://ejemplo.invalid/a/b?x=1&y=2"
    )
    assert enlace("En http://ejemplo.invalid/x, y más") == "http://ejemplo.invalid/x"
    assert enlace("Fuente (https://ejemplo.invalid/x)") == "https://ejemplo.invalid/x"
    assert enlace("https://ejemplo.invalid/a_(b)") == "https://ejemplo.invalid/a_(b)"
    # Con DOI y con URL, la URL escrita.
    assert enlace("DOI 10.1000/abc https://ejemplo.invalid/x") == "https://ejemplo.invalid/x"
    # Un DOI sin URL, con o sin prefijo, enlaza a doi.org.
    assert enlace("doi:10.1000/abc.def") == "https://doi.org/10.1000/abc.def"
    assert enlace("Revista, 3(2). 10.1000/abc.def.") == "https://doi.org/10.1000/abc.def"
    assert enlace("DOI: 10.12345/ab-cd_(1)x;") == "https://doi.org/10.12345/ab-cd_(1)x"
    # Sin DOI ni URL: ningún enlace, tampoco con esquemas que no son web.
    assert enlace("Autor (2020). Título sin enlace.") is None
    assert enlace("") is None
    assert enlace(None) is None
    assert enlace("javascript:alert(1)") is None
    assert enlace("ftp://ejemplo.invalid/x") is None
    assert enlace("versión 10.5 del documento") is None


# ---- P-002-43: los textos de la ficha -----------------------------------------------------------


def test_p_002_43_la_ficha_muestra_tal_cual_los_siete_textos() -> None:
    """P-002-43 · US-002-2.4, FR-002-07: FX-14, N.º 2; el modelo no altera ni escapa nada."""
    ficha = presentacion.vista_ficha(_sesion("002_referencias.xlsx"), 1, _config())

    assert ficha is not None
    assert [(t.rotulo, t.texto) for t in ficha.textos] == list(TEXTOS_N2)
    assert ficha.titulo == "N.º 2"
    assert ficha.referencia == REF_2
    assert ficha.anio == "2020"
    assert ficha.nivel == CASO


def test_p_002_43_los_caracteres_especiales_llegan_escapados_y_sin_alteracion_visible() -> None:
    """P-002-43 · FR-002-07: al dibujar con la plantilla (autoescape), `&lt;` y lo demás se lee
    igual que el texto original, y no queda ninguna etiqueta escrita por el equipo."""
    app = web.crear_app()
    entorno = app.state.servicios.plantillas
    ficha = presentacion.vista_ficha(_sesion("002_referencias.xlsx"), 1, _config())
    assert ficha is not None

    dibujo = entorno.from_string("{% for t in ficha.textos %}[{{ t.texto }}]{% endfor %}").render(
        ficha=ficha
    )

    assert "<script>" not in dibujo
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in dibujo
    assert "&lt;sintético&gt; &amp; población &#34;ficticia&#34;" in dibujo
    esperado = "".join(f"[{texto}]" for _, texto in TEXTOS_N2)
    assert html.unescape(dibujo) == esperado


def test_p_002_43_un_texto_vacio_en_la_matriz_llega_como_ninguno() -> None:
    """FR-002-07: una celda sin texto no se rellena; la plantilla dice que no hay texto."""
    ficha = presentacion.vista_ficha(_sesion("002_referencias.xlsx"), 0, _config())

    assert ficha is not None
    # N.º 1: la base sintética solo escribe país y población, hallazgos y aporte.
    assert [t.texto for t in ficha.textos] == [
        "País sintético, población sintética",
        None,
        None,
        "Hallazgo sintético 1.",
        None,
        None,
        "Aporte sintético 1.",
    ]
    assert ficha.sin_texto == "Sin texto en la matriz."


def test_p_002_43_la_ficha_trae_los_datos_del_estudio_y_el_enfoque_con_su_categoria() -> None:
    """F-002-2 paso 4: tipo de fuente, metodología, intervenciones, dimensiones y enfoque."""
    ficha = presentacion.vista_ficha(_sesion("002_referencias.xlsx"), 1, _config())

    assert ficha is not None
    datos = {d.rotulo: d.valor for d in ficha.datos}
    assert datos["Tipo de fuente"] == "Académica"
    assert datos["Metodología"] == "Metodología A"
    assert datos["Intervenciones"] == A
    assert datos["Dimensiones marcadas"] == D1
    assert ficha.enfoque.rotulo == "Enfoque de género o diferencial"
    assert ficha.enfoque.categoria == "No"
    assert ficha.enfoque.texto == "No desarrolla el enfoque."


def test_p_002_43_el_enfoque_sin_prefijo_se_muestra_sin_clasificar() -> None:
    """Contrato §6: el N.º 7 de FX-A tiene un texto sin Sí, No ni Parcial: «Sin clasificar»."""
    ficha = presentacion.vista_ficha(_sesion("instancia_ejemplo.xlsx"), 6, _config())

    assert ficha is not None
    assert ficha.titulo == "N.º 7"
    assert ficha.enfoque.categoria.startswith("Sin clasificar")
    assert (
        ficha.enfoque.texto
        == "Si bien el estudio menciona a las mujeres, no desarrolla el enfoque."
    )


def test_p_002_43_una_posicion_inexistente_no_tiene_ficha() -> None:
    """La posición de un documento que no existe: `None`."""
    sesion = _sesion("002_referencias.xlsx")

    assert presentacion.vista_ficha(sesion, 3, _config()) is None
    assert presentacion.vista_ficha(sesion, -1, _config()) is None


def test_p_002_43_volver_al_mapa_lleva_el_cajon_de_origen_y_el_filtro_se_conserva() -> None:
    """F-002-2 paso 5, US-002-4.7: «Volver al mapa: <fila> por <columna>» a la ruta del mapa."""
    sesion = _sesion("002_referencias.xlsx", Filtro(niveles=frozenset({CASO, IE})))
    ficha = presentacion.vista_ficha(sesion, 1, _config(), cajon=(0, 0))

    assert ficha is not None
    assert ficha.volver.rotulo == "Volver al mapa: Intervención A por Dimensión 1"
    assert ficha.volver.destino == "/vista/resultado?fila=0&columna=0"
    assert ficha.filtros.startswith("Mostrando solo nivel de evidencia")
    sin_origen = presentacion.vista_ficha(sesion, 1, _config())
    assert sin_origen is not None
    assert sin_origen.volver.rotulo == "Volver al mapa"
    assert sin_origen.volver.destino == "/vista/resultado"
    # Un cajón de origen que no existe se ignora.
    invalido = presentacion.vista_ficha(sesion, 1, _config(), cajon=(40, 0))
    assert invalido is not None
    assert invalido.volver.destino == "/vista/resultado"
