"""Plan 002, Fase 6, historia 3 (T-002-33): M12 `egm.definiciones` (P-002-49 y P-002-50).

Los esperados están escritos a mano a partir de los docstrings de FX-17 y FX-19
(`tests/constructor.py`), de ADR-004 (punto 4) y de NC-P002-3 (cada encabezado es una línea que
empieza por «# » seguida del nombre exacto; el texto va hasta el siguiente encabezado); ninguno sale
de ejecutar el código bajo prueba. Además de FX-17 y FX-19 se prueban los casos borde del archivo:
ausente, vacío, con espacios en los extremos, con encabezados repetidos y con saltos de línea CRLF.
"""

from datetime import datetime

from app import presentacion
from app.configuracion import cargar_configuracion
from app.sesiones import Sesion
from egm.definiciones import Definiciones, cargar
from egm.filtros import SIN_FILTRO
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar
from tests import ayudas_web as web
from tests.constructor import carpeta_de_fixtures

FECHA = datetime(2026, 11, 25, 9, 30)

A = "Intervención A"
D1 = "Dimensión 1"
DEFINICION_A = (
    "Definición sintética de la intervención A, escrita solo para la prueba.\n"
    "Segunda línea de la definición."
)
DEFINICION_D1 = "Definición sintética de la dimensión 1.\n\nSegundo párrafo, con tilde: acción."

INTERVENCION_UNO = (
    "Programa sintético de acompañamiento integral a hogares rurales del territorio uno"
)
DIMENSION_NUEVE = "Capital sintético nueve de los medios de vida del hogar y de la comunidad"
DEFINICION_UNO = (
    "Definición sintética, texto de prueba que no es del equipo, de la primera intervención."
)
DEFINICION_NUEVE = (
    "Definición sintética, texto de prueba que no es del equipo, de la novena dimensión.\n"
    "Segunda línea de la definición sintética."
)


def _texto(nombre: str) -> str:
    with open(carpeta_de_fixtures() / nombre, "rb") as archivo:
        return archivo.read().decode("utf-8")


# ---- P-002-49 -----------------------------------------------------------------------------------


def test_p_002_49_devuelve_la_definicion_de_una_intervencion_y_de_una_dimension_tal_cual() -> None:
    """P-002-49 · US-002-3.1, FR-002-08: FX-17; el nombre se empareja sin espacios en extremos."""
    definiciones = cargar(_texto("002_definiciones.txt"))

    assert definiciones.de(A) == DEFINICION_A
    # El encabezado trae «#   Dimensión 1   »: se empareja tras quitar los espacios.
    assert definiciones.de(D1) == DEFINICION_D1
    # El nombre que se busca también se empareja sin espacios en los extremos.
    assert definiciones.de(f"  {A}  ") == DEFINICION_A


def test_p_002_49_los_nombres_sin_encabezado_no_tienen_definicion() -> None:
    """P-002-49 · US-002-3.2: B a F y las dimensiones 2 a 8 de FX-17 devuelven `None`."""
    definiciones = cargar(_texto("002_definiciones.txt"))

    for nombre in ("Intervención B", "Intervención F", "Dimensión 2", "Dimensión 8", ""):
        assert definiciones.de(nombre) is None


def test_p_002_49_el_emparejamiento_es_exacto_y_distingue_mayusculas() -> None:
    """P-002-49 · ADR-004, punto 4: «exacta tras quitar espacios»; no corrige escritura."""
    definiciones = cargar("# Intervención A\nTexto.\n")

    assert definiciones.de("intervención a") is None
    assert definiciones.de("Intervencion A") is None
    assert definiciones.de("Intervención") is None
    assert definiciones.de("Intervención A") == "Texto."


# ---- Casos borde del archivo --------------------------------------------------------------------


def test_sin_archivo_todo_es_no_disponible_y_no_falla() -> None:
    """US-002-3.3, ADR-004 punto 4: `cargar(None)` no define nada."""
    definiciones = cargar(None)

    assert isinstance(definiciones, Definiciones)
    assert definiciones.de(A) is None
    assert definiciones.de("") is None


def test_un_archivo_vacio_o_solo_de_espacios_no_define_nada() -> None:
    """FR-002-08, NC-P002-3 (ADR-004, punto 4): archivo vacío, sin encabezado ni definición."""
    for texto in ("", "\n", "   \n\n  \n"):
        assert cargar(texto).de(A) is None


def test_el_texto_antes_del_primer_encabezado_se_ignora() -> None:
    """FR-002-08, NC-P002-3 (ADR-004, punto 4): lo que precede al primer «# » no es de ningún
    nombre."""
    definiciones = cargar("Nota del equipo sin encabezado.\n\n# Intervención A\nTexto.\n")

    assert definiciones.de(A) == "Texto."
    assert definiciones.de("Nota del equipo sin encabezado.") is None


def test_el_texto_va_hasta_el_siguiente_encabezado_sin_los_saltos_de_los_extremos() -> None:
    """US-002-3.1, FR-002-08 (P-002-49), NC-P002-3: se quitan las líneas en blanco de los
    extremos; el interior queda igual."""
    definiciones = cargar(
        "\n\n# Intervención A\n\n\nLínea uno.\n  con sangría y  espacios dobles\n\n\n"
        "# Dimensión 1\nOtra.\n\n"
    )

    assert definiciones.de(A) == "Línea uno.\n  con sangría y  espacios dobles"
    assert definiciones.de(D1) == "Otra."


def test_un_encabezado_sin_texto_no_define_nada() -> None:
    """FR-002-08, NC-P002-3 (ADR-004, punto 4): un encabezado sin texto debajo se muestra como
    «no disponible»."""
    definiciones = cargar("# Intervención A\n\n\n# Dimensión 1\nTexto.\n")

    assert definiciones.de(A) is None
    assert definiciones.de(D1) == "Texto."


def test_una_linea_con_almohadilla_sin_espacio_no_es_un_encabezado() -> None:
    """US-002-3.1, FR-002-08 (P-002-49), NC-P002-3: el encabezado empieza por «# » (almohadilla
    y espacio)."""
    definiciones = cargar("# Intervención A\n#no es encabezado\n## tampoco\nTexto.\n")

    assert definiciones.de(A) == "#no es encabezado\n## tampoco\nTexto."


def test_con_encabezados_repetidos_vale_el_primero() -> None:
    """[NEEDS CLARIFICATION: regla de lectura sin fuente] un nombre repetido conserva la primera
    definición; la segunda no la reemplaza."""
    definiciones = cargar("# Intervención A\nPrimera.\n# Intervención A\nSegunda.\n")

    assert definiciones.de(A) == "Primera."


def test_con_saltos_de_linea_crlf_y_cr_el_resultado_es_el_mismo() -> None:
    """[NEEDS CLARIFICATION: regla de lectura sin fuente] un archivo con CRLF o con CR solo da las
    mismas definiciones."""
    base = _texto("002_definiciones.txt")
    for fin in ("\r\n", "\r"):
        definiciones = cargar(base.replace("\n", fin))
        assert definiciones.de(A) == DEFINICION_A
        assert definiciones.de(D1) == DEFINICION_D1


def test_una_marca_de_orden_de_bytes_al_inicio_no_estorba_al_primer_encabezado() -> None:
    """[NEEDS CLARIFICATION: regla de lectura sin fuente] un archivo UTF-8 con BOM sigue definiendo
    su primer encabezado."""
    assert cargar("﻿# Intervención A\nTexto.\n").de(A) == "Texto."


def test_los_textos_se_entregan_sin_alterar_incluidos_caracteres_especiales() -> None:
    """FR-002-08: sin escapar ni cambiar nada; el escape es de la plantilla."""
    texto = "<b>negrita</b> & «comillas» {{ llaves }} 100% propio"
    assert cargar(f"# Intervención A\n{texto}\n").de(A) == texto


# ---- P-002-50 -----------------------------------------------------------------------------------


def test_p_002_50_dos_categorias_definidas_y_las_demas_no_disponibles() -> None:
    """P-002-50 · US-002-3.2: FX-19 sobre los nombres de FX-03 (7 intervenciones, 9 dimensiones)."""
    resultado = procesar(web.fixture("002_7x9.xlsx"), "002_7x9.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    esquema = resultado.esquema
    assert len(esquema.intervenciones) == 7
    assert len(esquema.dimensiones) == 9
    definiciones = cargar(_texto("002_definiciones_7x9.txt"))

    assert definiciones.de(INTERVENCION_UNO) == DEFINICION_UNO
    assert definiciones.de(DIMENSION_NUEVE) == DEFINICION_NUEVE
    sin_definir = [n for n in esquema.intervenciones if n != INTERVENCION_UNO] + [
        n for n in esquema.dimensiones if n != DIMENSION_NUEVE
    ]
    assert len(sin_definir) == 6 + 8
    assert all(definiciones.de(nombre) is None for nombre in sin_definir)


def test_p_002_50_el_mapa_de_7_por_9_se_dibuja_completo_con_definiciones_parciales() -> None:
    """P-002-50 · US-002-3.2: 63 celdas, y las definiciones no cambian el mapa."""
    resultado = procesar(web.fixture("002_7x9.xlsx"), "002_7x9.xlsx", FECHA)
    assert isinstance(resultado, ResultadoLectura)
    vista = presentacion.vista_mapa(
        Sesion(resultado, FECHA, SIN_FILTRO), cargar_configuracion(None).colofon
    )

    assert len(vista.filas) == 7
    assert len(vista.columnas) == 9
    assert sum(len(fila.celdas) for fila in vista.filas) == 63
