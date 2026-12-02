"""Plan 002, Fase 6, historia 3 (T-002-33): consultar definiciones (rutas y configuración).

Pruebas P-002-51 (US-002-3.3, FR-002-08: sin archivo de definiciones todo nombre de columna dice
«definición no disponible», el mapa sigue funcionando y la configuración sin ruta no falla) y
P-002-52 (US-002-3.1 y 3.4, FR-002-08: seleccionar el nombre de una columna muestra su texto sin
alteraciones; el de una fila no ofrece definición, aunque el archivo la traiga; COR-034), más la
configuración de la ruta opcional (T-002-35) y la ruta
`GET /definicion/columna/<posición>` (T-002-36; `fila` responde 404), cuyo modelo de vista se lee
con las plantillas de prueba de `tests/ayudas_margen.py` (no dependen de las de `disenador-front`).

Decisión de Jairo: el equipo no ha suministrado el archivo de definiciones; la herramienta debe
funcionar sin él (caso actual, F-002-3). Los esperados están escritos a mano a partir del docstring
de FX-17 y de `flujos.md` (F-002-3): «<Nombre>. <texto del equipo, sin alteraciones>» o
«Definición no disponible.».
"""

import html
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest
from jinja2 import ChoiceLoader, DictLoader

from app import presentacion, servidor
from app.configuracion import ErrorDeConfiguracion, cargar_configuracion
from app.sesiones import Sesion
from egm.definiciones import cargar
from egm.filtros import SIN_FILTRO
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_margen as margen
from tests import ayudas_web as web
from tests.constructor import carpeta_de_fixtures

FECHA = datetime(2026, 11, 25, 9, 30)
FX14 = "002_referencias.xlsx"  # Intervención A..F, Dimensión 1..8, como la base válida
FX03 = "002_7x9.xlsx"
NO_DISPONIBLE = "Definición no disponible."

DEFINICION_A = (
    "Definición sintética de la intervención A, escrita solo para la prueba.\n"
    "Segunda línea de la definición."
)
DEFINICION_D1 = "Definición sintética de la dimensión 1.\n\nSegundo párrafo, con tilde: acción."


def _config_con_definiciones(carpeta: Path, definiciones: bytes | None, clave: str = "") -> Any:
    """Una configuración en `carpeta` cuyo archivo de definiciones tiene ese contenido."""
    if definiciones is not None:
        (carpeta / "definiciones.txt").write_bytes(definiciones)
    (carpeta / "egm.toml").write_text(f'definiciones = "{clave or "definiciones.txt"}"\n', "utf-8")
    return cargar_configuracion(carpeta / "egm.toml")


def _app_con(config: Any) -> Any:
    """Una aplicación con esa configuración y las plantillas de prueba del margen."""
    app = servidor.crear_app(config, reloj=web.Reloj())
    entorno = app.state.servicios.plantillas
    entorno.globals["volcar"] = margen.volcar
    entorno.loader = ChoiceLoader(
        [
            DictLoader(dict.fromkeys(margen.PLANTILLAS_DEL_MARGEN, "{{ volcar(vista) | safe }}")),
            entorno.loader,
        ]
    )
    return app


# ---- P-002-51: sin archivo de definiciones ------------------------------------------------------


def test_p_002_51_la_configuracion_sin_ruta_de_definiciones_no_falla() -> None:
    """P-002-51 · US-002-3.3, ADR-004 punto 4: sin archivo de configuración, o sin la clave, rige
    «sin definiciones» y nada falla."""
    for config in (cargar_configuracion(None),):
        assert config.ruta_definiciones is None
        assert config.definiciones.de("Intervención A") is None


def test_p_002_51_un_archivo_de_configuracion_sin_la_clave_tampoco_define_nada(
    tmp_path: Path,
) -> None:
    """P-002-51 · la ruta de las definiciones es opcional: `puerto` solo, o un archivo vacío."""
    for contenido in ("", "puerto = 8123\n"):
        (tmp_path / "egm.toml").write_text(contenido, "utf-8")

        config = cargar_configuracion(tmp_path / "egm.toml")

        assert config.ruta_definiciones is None
        assert config.definiciones.de("Intervención A") is None


def test_p_002_51_una_ruta_a_un_archivo_que_no_existe_no_falla_ni_define_nada(
    tmp_path: Path,
) -> None:
    """P-002-51 · el archivo de definiciones puede faltar: «definición no disponible», sin error."""
    config = _config_con_definiciones(tmp_path, None, clave="no_existe.txt")

    assert config.ruta_definiciones == tmp_path / "no_existe.txt"
    assert config.definiciones.de("Intervención A") is None


def test_p_002_51_un_archivo_de_definiciones_vacio_o_que_no_es_texto_no_falla(
    tmp_path: Path,
) -> None:
    """P-002-51 · vacío, o con bytes que no son UTF-8, o una carpeta en su lugar: nada falla."""
    assert _config_con_definiciones(tmp_path, b"").definiciones.de("Intervención A") is None
    assert (
        _config_con_definiciones(tmp_path, b"\xff\xfe# Intervenci\xf3n A\nTexto").definiciones.de(
            "Intervención A"
        )
        is None
    )
    (tmp_path / "carpeta").mkdir()
    config = _config_con_definiciones(tmp_path, None, clave="carpeta")
    assert config.definiciones.de("Intervención A") is None


def test_p_002_51_una_ruta_que_no_es_un_texto_si_es_un_error_de_configuracion(
    tmp_path: Path,
) -> None:
    """La clave presente con un valor de tipo equivocado se rechaza, como las demás."""
    (tmp_path / "egm.toml").write_text("definiciones = 7\n", "utf-8")

    with pytest.raises(ErrorDeConfiguracion):
        cargar_configuracion(tmp_path / "egm.toml")


def test_p_002_51_sin_definiciones_todo_encabezado_dice_no_disponible_y_el_mapa_funciona() -> None:
    """P-002-51 · US-002-3.3, US-002-3.4: FX-03 (7 × 9), sin archivo; las 9 definiciones de
    columna no están disponibles, las 7 filas no ofrecen definición (404) y el mapa se dibuja
    completo."""
    app = _app_con(cargar_configuracion(None))
    _, cliente, ficha = margen.abrir(FX03, app)

    for posicion in range(9):
        vista = margen.modelo(margen.pedir(cliente, ficha, f"/definicion/columna/{posicion}"))
        assert vista["eje"] == "columna"
        assert vista["posicion"] == posicion
        assert vista["texto"] is None
        assert vista["disponible"] is False
        assert vista["no_disponible"] == NO_DISPONIBLE
        assert vista["titulo"] == vista["nombre"]
    for posicion in range(7):
        assert margen.pedir(cliente, ficha, f"/definicion/fila/{posicion}").status_code == 404
    mapa = margen.modelo(margen.pedir(cliente, ficha, "/vista/resultado"))
    assert len(mapa["filas"]) == 7
    assert sum(len(f["celdas"]) for f in mapa["filas"]) == 63


# ---- P-002-52: seleccionar el nombre muestra su texto -------------------------------------------


def test_p_002_52_la_intervencion_definida_en_el_archivo_no_se_muestra_y_su_ruta_da_404(
    tmp_path: Path,
) -> None:
    """P-002-52 · US-002-3.4, FR-002-08 (COR-034): FX-17 define la intervención A, pero las filas
    no llevan definición: ninguna ruta de fila la entrega y su texto no aparece en ninguna
    respuesta."""
    base = (carpeta_de_fixtures() / "002_definiciones.txt").read_bytes()
    app = _app_con(_config_con_definiciones(tmp_path, base))
    _, cliente, ficha = margen.abrir(FX14, app)

    for posicion in range(6):
        respuesta = margen.pedir(cliente, ficha, f"/definicion/fila/{posicion}")
        assert respuesta.status_code == 404, posicion
        assert "Definición sintética de la intervención A" not in respuesta.text
    for ruta in ("/vista/resultado", "/cajon/0/0", "/definicion/columna/0"):
        respuesta = margen.pedir(cliente, ficha, ruta)
        assert respuesta.status_code == 200, ruta
        assert "Definición sintética de la intervención A" not in respuesta.text, ruta


def test_p_002_52_seleccionar_el_nombre_de_una_columna_muestra_su_texto_y_las_demas_no(
    tmp_path: Path,
) -> None:
    """P-002-52 · US-002-3.1 y 3.2: la dimensión 1 tiene definición; la dimensión 2 no, y el mapa
    sigue funcionando."""
    base = (carpeta_de_fixtures() / "002_definiciones.txt").read_bytes()
    app = _app_con(_config_con_definiciones(tmp_path, base))
    _, cliente, ficha = margen.abrir(FX14, app)

    d1 = margen.modelo(margen.pedir(cliente, ficha, "/definicion/columna/0"))
    d2 = margen.modelo(margen.pedir(cliente, ficha, "/definicion/columna/1"))

    assert (d1["nombre"], d1["texto"]) == ("Dimensión 1", DEFINICION_D1)
    assert (d2["nombre"], d2["texto"], d2["disponible"]) == ("Dimensión 2", None, False)
    assert margen.pedir(cliente, ficha, "/vista/resultado").status_code == 200


def test_p_002_52_el_texto_con_caracteres_especiales_llega_sin_alterar_y_se_escapa_al_dibujar(
    tmp_path: Path,
) -> None:
    """P-002-52 · FR-002-08: el modelo trae el texto del equipo tal cual; la plantilla lo escapa."""
    texto = "<b>Negrita</b> & «comillas» {{ llaves }} {% marca %} 100% propio\n\nSegundo párrafo."
    contenido = f"# Dimensión 1\n{texto}\n".encode()
    config = _config_con_definiciones(tmp_path, contenido)
    app = _app_con(config)
    _, cliente, ficha = margen.abrir(FX14, app)

    vista = margen.modelo(margen.pedir(cliente, ficha, "/definicion/columna/0"))

    assert vista["texto"] == texto
    dibujo = app.state.servicios.plantillas.from_string("{{ texto }}").render(
        texto=vista["texto"]
    )  # autoescape de la aplicación
    assert "<b>" not in dibujo
    assert html.unescape(dibujo) == texto


def test_p_002_52_la_ruta_de_la_configuracion_puede_ser_absoluta(tmp_path: Path) -> None:
    """T-002-35 · una ruta absoluta se usa tal cual; una relativa parte de la carpeta del TOML."""
    (tmp_path / "otra").mkdir()
    archivo = tmp_path / "otra" / "d.txt"
    archivo.write_bytes("# Dimensión 1\nTexto.\n".encode())
    (tmp_path / "egm.toml").write_text(f'definiciones = "{archivo.as_posix()}"\n', "utf-8")

    config = cargar_configuracion(tmp_path / "egm.toml")

    assert config.ruta_definiciones == archivo
    assert config.definiciones.de("Dimensión 1") == "Texto."


def test_la_configuracion_lee_el_archivo_de_definiciones_en_modo_lectura(tmp_path: Path) -> None:
    """NFR-000-17: leer las definiciones no cambia el archivo (solo modo lectura)."""
    contenido = (carpeta_de_fixtures() / "002_definiciones.txt").read_bytes()
    _config_con_definiciones(tmp_path, contenido)
    antes = (tmp_path / "definiciones.txt").stat().st_mtime_ns

    config = cargar_configuracion(tmp_path / "egm.toml")

    assert config.definiciones.de("Intervención A") == DEFINICION_A
    assert (tmp_path / "definiciones.txt").read_bytes() == contenido
    assert (tmp_path / "definiciones.txt").stat().st_mtime_ns == antes


def test_el_nombre_del_encabezado_del_archivo_se_empareja_con_los_nombres_de_la_vista() -> None:
    """P-002-52 · ADR-004 punto 4: `vista_definicion` usa el mismo nombre que `Definiciones.de`,
    solo para dimensiones (COR-034): el esquema de FX-14 tiene 8 columnas."""
    resultado = procesar(web.fixture(FX14), FX14, FECHA)
    assert isinstance(resultado, ResultadoLectura)
    sesion = Sesion(resultado, FECHA, SIN_FILTRO)
    definiciones = cargar((carpeta_de_fixtures() / "002_definiciones.txt").read_text("utf-8"))

    vista = presentacion.vista_definicion(sesion, definiciones, 0)
    sin_texto = presentacion.vista_definicion(sesion, definiciones, 1)
    fuera = presentacion.vista_definicion(sesion, definiciones, 8)
    negativa = presentacion.vista_definicion(sesion, definiciones, -1)

    assert vista is not None
    assert (vista.nombre, vista.eje, vista.texto) == ("Dimensión 1", "columna", DEFINICION_D1)
    assert sin_texto is not None
    assert (sin_texto.nombre, sin_texto.texto, sin_texto.disponible) == (
        "Dimensión 2",
        None,
        False,
    )
    assert fuera is None
    assert negativa is None
