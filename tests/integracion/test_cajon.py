"""Plan 002, Fase 5, historia 2 (T-002-27): abrir un cajón y la ficha de un estudio, por las rutas.

Pruebas P-002-39, P-002-42, P-002-44, P-002-45 y P-002-47 (más la actividad de la sesión de
P-002-48 en su parte del servidor, que el navegador repite con el reloj real). Cada una prueba la
RUTA y el MODELO DE VISTA que ésta entrega a la plantilla, leídos con las plantillas de prueba de
`tests/ayudas_margen.py` (vuelcan el modelo a JSON), de modo que no dependen de las plantillas
de `disenador-front` (T-002-31).

Rutas (contrato de M14, `app.presentacion.ruta_*`), todas `GET`, con la ficha de sesión en la
cabecera `X-EGM-Sesion` y solo posiciones numéricas en la URL:

- `/cajon/<fila>/<columna>`: el fragmento del margen con las fichas del cajón (`margen_cajon.html`);
- `/estudio/<posición>?fila=<f>&columna=<c>`: la página de la ficha completa (`estudio.html`);
  `fila` y `columna` son opcionales y nombran el cajón de origen para «Volver al mapa»;
- `/vista/resultado?fila=<f>&columna=<c>`: la página del mapa con ese cajón seleccionado.

Los esperados están escritos a mano a partir del apéndice A del contrato de datos, de los
docstrings de FX-06, FX-14 y FX-A (`tests/constructor.py`) y de `flujos.md` (F-002-2).
"""

import hashlib
import re
from pathlib import Path
from typing import Any

import pytest

from egm.filtros import Filtro
from tests import ayudas_margen as margen
from tests import ayudas_web as web

RUTA_V4 = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "raw"
    / "matriz_bibliografica_estado_del_arte_v4.xlsx"
)
NOMBRE_V4 = "matriz_bibliografica_estado_del_arte_v4.xlsx"
SHA256_V4 = "7E1714DE871883818532BF6307C0E4093FB3B62F9B54662C3AC17A7C1952C3A1".lower()
omitir_sin_v4 = pytest.mark.skipif(
    not RUTA_V4.is_file(), reason="no está la matriz v4 en data/raw/"
)

FX06 = "002_fuentes.xlsx"
FX14 = "002_referencias.xlsx"
FXA = "instancia_ejemplo.xlsx"
RUTA_ACTUALIZAR = "/filtros/actualizar"
# FX-06: tipo de fuente = Académica (0), Institucional (1), Territorial (2); metodologías A, B y C
# (0, 1, 2); niveles impacto, caso e informe (0, 1, 2); todos los estudios son de 2020. Solo
# Territorial: lo demás marcado por completo, como lo envía el formulario.
SOLO_TERRITORIAL = {
    "fuente": ["2"],
    "metodologia": ["0", "1", "2"],
    "nivel": ["0", "1", "2"],
    "desde": ["2020"],
    "hasta": ["2020"],
}

# Los siete textos del N.º 7, tal cual (docstring de FX-A, escritos a mano).
TEXTOS_N7 = [
    ("País y población", "País sintético A; hogares rurales sintéticos de una región ficticia."),
    (
        "Dimensiones evaluadas / propuestas",
        "Ingresos del hogar, acceso a asesoría técnica y capacidades productivas, evaluados a "
        "los doce meses.",
    ),
    (
        "Indicadores o categorías analíticas",
        "Ingreso mensual del hogar; número de activos productivos; asistencia a visitas técnicas.",
    ),
    (
        "Principales hallazgos / tesis central",
        "Los hogares con transferencia y acompañamiento aumentaron sus activos productivos "
        "frente al grupo de comparación.",
    ),
    (
        "Vacío de conocimiento identificado",
        "No se midió la permanencia de los efectos después de los doce meses.",
    ),
    ("Limitaciones", "Muestra pequeña y una sola región; sin seguimiento posterior."),
    (
        "Aporte al proyecto",
        "Ofrece un ejemplo de diseño de evaluación con grupo de comparación para el marco del "
        "proyecto.",
    ),
]


def _sha256(contenido: bytes) -> str:
    return hashlib.sha256(contenido).hexdigest().lower()


def _filtro_de_la_sesion(app: Any, ficha: str) -> Filtro:
    sesion = app.state.servicios.almacen.obtener(ficha)
    assert sesion is not None
    return sesion.filtro  # type: ignore[no-any-return]


# ---- P-002-39: la matriz vigente ----------------------------------------------------------------


@pytest.mark.raw
@omitir_sin_v4
def test_p_002_39_acompanamiento_tecnico_por_humano_es_el_n_7_de_evaluacion_de_impacto() -> None:
    """P-002-39 · US-002-2.1, FR-002-05: la v4, (Acompañamiento técnico, Humano) = N.º 7."""
    with open(RUTA_V4, "rb") as archivo:
        contenido = archivo.read()
    assert _sha256(contenido) == SHA256_V4
    _, cliente, ficha = margen.abrir_bytes(contenido, NOMBRE_V4)

    # Posiciones del archivo: Acompañamiento técnico es la 3.ª fila (2) y Humano la 2.ª columna (1).
    vista = margen.modelo(margen.pedir(cliente, ficha, "/cajon/2/1"))

    assert (vista["intervencion"], vista["dimension"]) == ("Acompañamiento técnico", "Humano")
    assert vista["numero"] == 1
    (estudio,) = vista["fichas"]
    assert estudio["titulo"] == "N.º 7"
    assert estudio["nivel"] == "Evaluación de impacto"
    assert str(estudio["referencia"]).strip()
    assert str(estudio["anio"]).strip()
    assert vista["resumen"] == "1 estudio: N.º 7."
    with open(RUTA_V4, "rb") as archivo:
        assert _sha256(archivo.read()) == SHA256_V4


# ---- P-002-42: cajón sin estudios ---------------------------------------------------------------


def test_p_002_42_un_cajon_vacio_dice_ningun_estudio_registrado_con_la_nota_de_brecha() -> None:
    """P-002-42 · US-002-2.3, FR-002-04: FX-06, (B, Dimensión 1) no tiene estudios."""
    _, cliente, ficha = margen.abrir(FX06)

    vista = margen.modelo(margen.pedir(cliente, ficha, "/cajon/1/0"))

    assert vista["vacio"] is True
    assert vista["numero"] == 0
    assert vista["fichas"] == []
    assert vista["resumen"] == (
        "Ningún estudio registrado. Nadie ha estudiado ese cruce o no se ha encontrado. "
        "Es una brecha provisional."
    )


def test_p_002_42_con_un_filtro_activo_el_cajon_dice_con_los_filtros_activos_y_nunca_brecha() -> (
    None
):
    """P-002-42 · FR-002-14: solo Territorial deja en 0 a (A, Dimensión 1), que tenía el N.º 1."""
    app, cliente, ficha = margen.abrir(FX06)
    antes = margen.modelo(margen.pedir(cliente, ficha, "/cajon/0/0"))
    assert antes["resumen"] == "1 estudio: N.º 1."

    cliente.post(RUTA_ACTUALIZAR, data=SOLO_TERRITORIAL, headers={web.CAB_SESION: ficha})
    vista = margen.modelo(margen.pedir(cliente, ficha, "/cajon/0/0"))

    assert vista["vacio"] is True
    assert vista["con_filtros"] is True
    assert vista["resumen"] == "Ningún estudio registrado con los filtros activos."
    assert "brecha" not in vista["resumen"].lower()
    assert _filtro_de_la_sesion(app, ficha) == Filtro(tipos_fuente=frozenset({"Territorial"}))


# ---- P-002-44: los textos del N.º 7 -------------------------------------------------------------


def test_p_002_44_al_abrir_el_n_7_se_ven_tal_cual_los_siete_textos() -> None:
    """P-002-44 · US-002-2.4, FR-002-07: FX-A; del cajón a la ficha completa por posición."""
    _, cliente, ficha = margen.abrir(FXA)
    # Orden de FX-A: Transferencia de activos (0), Acompañamiento técnico (1); Humano es la 2.ª.
    cajon = margen.modelo(margen.pedir(cliente, ficha, "/cajon/1/1"))
    (estudio,) = cajon["fichas"]
    assert estudio["titulo"] == "N.º 7"

    pagina = margen.modelo(margen.pedir(cliente, ficha, estudio["ficha"]["destino"]))

    assert pagina["titulo"] == "N.º 7"
    assert [(t["rotulo"], t["texto"]) for t in pagina["textos"]] == TEXTOS_N7
    assert pagina["enfoque"]["texto"] == (
        "Si bien el estudio menciona a las mujeres, no desarrolla el enfoque."
    )
    assert pagina["enfoque"]["categoria"].startswith("Sin clasificar")


# ---- P-002-45: el filtro y el cajón se conservan ------------------------------------------------


def test_p_002_45_con_un_filtro_abrir_el_cajon_la_ficha_y_volver_conserva_filtro_y_cajon() -> None:
    """P-002-45 · US-002-4.7, FR-002-15: FX-06 con solo Territorial; (B, Dimensión 2) = N.º 2."""
    app, cliente, ficha = margen.abrir(FX06)
    cliente.post(RUTA_ACTUALIZAR, data=SOLO_TERRITORIAL, headers={web.CAB_SESION: ficha})
    filtro = _filtro_de_la_sesion(app, ficha)

    cajon = margen.modelo(margen.pedir(cliente, ficha, "/cajon/1/1"))
    assert cajon["con_filtros"] is True
    (estudio,) = cajon["fichas"]
    assert estudio["titulo"] == "N.º 2"

    pagina = margen.modelo(margen.pedir(cliente, ficha, estudio["ficha"]["destino"]))
    assert pagina["titulo"] == "N.º 2"
    assert pagina["volver"]["rotulo"] == "Volver al mapa: Intervención B por Dimensión 2"
    assert pagina["filtros"].startswith("Mostrando solo tipo de fuente «Territorial»")

    mapa = margen.modelo(margen.pedir(cliente, ficha, pagina["volver"]["destino"]))
    assert mapa["con_filtros"] is True
    assert len(mapa["estudios"]["filas"]) == 2
    assert mapa["filtros"]["resumen"].endswith("2 de 3 estudios del mapa.")
    seleccionadas = [
        (c["intervencion"], c["dimension"])
        for fila in mapa["filas"]
        for c in fila["celdas"]
        if c["seleccionada"]
    ]
    assert seleccionadas == [("Intervención B", "Dimensión 2")]
    assert mapa["margen"]["fila"] == 1
    assert mapa["margen"]["columna"] == 1
    assert [f["titulo"] for f in mapa["margen"]["fichas"]] == ["N.º 2"]
    assert _filtro_de_la_sesion(app, ficha) == filtro


def test_p_002_45_el_mapa_sin_cajon_de_origen_no_marca_ninguno() -> None:
    """P-002-45 · «Volver al mapa» sin cajón: ninguna celda seleccionada y sin margen."""
    _, cliente, ficha = margen.abrir(FX06)

    mapa = margen.modelo(margen.pedir(cliente, ficha, "/vista/resultado"))

    assert mapa["margen"] is None
    assert not any(c["seleccionada"] for fila in mapa["filas"] for c in fila["celdas"])


def test_p_002_45_un_cajon_de_origen_que_no_existe_se_ignora() -> None:
    """Posiciones fuera del mapa o ilegibles en el mapa: el mapa sin selección, no un error."""
    _, cliente, ficha = margen.abrir(FX06)

    for consulta in ("fila=99&columna=0", "fila=x&columna=0", "fila=1", "fila=-1&columna=-1"):
        mapa = margen.modelo(margen.pedir(cliente, ficha, f"/vista/resultado?{consulta}"))
        assert mapa["margen"] is None


# ---- P-002-47: las URL llevan solo posiciones ---------------------------------------------------


def test_p_002_47_las_url_del_cajon_y_de_la_ficha_solo_llevan_posiciones_numericas() -> None:
    """P-002-47 · NFR-000-17, regla de M14: FX-14; ninguna URL de la aplicación trae texto."""
    _, cliente, ficha = margen.abrir(FX14)
    cajon = margen.modelo(margen.pedir(cliente, ficha, "/cajon/0/0"))
    fichas = cajon["fichas"]
    assert len(fichas) == 3

    rutas = [e["ficha"]["destino"] for e in fichas]
    assert all(re.fullmatch(r"/estudio/\d+\?fila=\d+&columna=\d+", r) for r in rutas)
    paginas = [margen.modelo(margen.pedir(cliente, ficha, r)) for r in rutas]
    volver = [p["volver"]["destino"] for p in paginas]
    assert all(re.fullmatch(r"/vista/resultado\?fila=\d+&columna=\d+", v) for v in volver)
    # Sin texto de la matriz en ninguna de las rutas de la aplicación.
    for ruta in (*rutas, *volver):
        for texto in ("Autor", "Intervención", "Dimensión", "ficticio", "ejemplo", "Académica"):
            assert texto not in ruta


def test_p_002_47_una_posicion_que_no_es_un_numero_no_abre_nada_ni_repite_el_texto() -> None:
    """P-002-47 · NFR-000-17: una URL con texto no abre el cajón y la respuesta no lo devuelve."""
    _, cliente, ficha = margen.abrir(FX14)

    for ruta in (
        "/cajon/Intervención%20A/0",
        "/cajon/0/Dimensión%201",
        "/cajon/-1/0",
        "/cajon/0/99",
        "/cajon/99/0",
        "/estudio/Autor%20Uno",
        "/estudio/-1",
        "/estudio/3",
        "/estudio/99999999999",
        "/definicion/fila/Intervención%20A",
        "/definicion/fila/0",  # las intervenciones no llevan definición (COR-034)
        "/definicion/fila/99",
        "/definicion/columna/99",
        "/definicion/otra/0",
    ):
        respuesta = margen.pedir(cliente, ficha, ruta)
        assert respuesta.status_code == 404, ruta
        for texto in ("Autor", "Intervención", "Dimensión"):
            assert texto not in respuesta.text, ruta


def test_p_002_47_las_rutas_del_margen_solo_responden_a_get() -> None:
    """Las consultas del margen no cambian nada: un POST a ellas no está permitido."""
    _, cliente, ficha = margen.abrir(FX14)

    for ruta in ("/cajon/0/0", "/estudio/0", "/definicion/columna/0"):
        respuesta = cliente.post(ruta, headers={web.CAB_SESION: ficha})
        assert respuesta.status_code == 405, ruta


# ---- Sesión: sin sesión y actividad -------------------------------------------------------------


def test_sin_sesion_las_rutas_del_margen_llevan_a_la_carga_sin_cifras() -> None:
    """NFR-000-17, US-001-5.1 (sin sesión): sin ficha vigente, como el mapa: la vista de carga,
    sin ningún dato de la matriz."""
    app = margen.app_con_volcado()
    cliente = web.cliente_de(app)

    for ruta in ("/cajon/0/0", "/estudio/0", "/definicion/columna/0"):
        respuesta = cliente.get(ruta)
        assert respuesta.status_code == 200, ruta
        assert not web.hay_resultados(web.texto_visible(respuesta.text)), ruta
        assert "Intervención" not in respuesta.text


def test_p_002_48_abrir_cajon_ficha_o_definicion_cuenta_como_actividad_de_la_sesion() -> None:
    """P-002-48 (parte del servidor) · US-001-5.6, NFR-000-17: a los 44 min, cada petición del
    margen reinicia la cuenta y la sesión no termina a los 45."""
    rutas = ("/cajon/0/0", "/estudio/0?fila=0&columna=0", "/definicion/columna/0")
    for ruta in rutas:
        reloj = web.Reloj()
        app, cliente, ficha = margen.abrir(FX14, margen.app_con_volcado(reloj))
        reloj.avanzar(minutes=44)
        assert margen.pedir(cliente, ficha, ruta).status_code == 200, ruta
        reloj.avanzar(minutes=1)  # 45 minutos desde la carga, 1 desde la petición
        assert app.state.servicios.almacen.obtener(ficha) is not None, ruta
        assert margen.pedir(cliente, ficha, "/vista/resultado").status_code == 200, ruta
        reloj.avanzar(minutes=45)
        assert app.state.servicios.almacen.obtener(ficha) is None, ruta
