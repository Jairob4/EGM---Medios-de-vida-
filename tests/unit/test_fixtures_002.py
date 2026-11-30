"""Plan 002, Fase 1 (T-002-02): los fixtures FX-01 a FX-19 del mapa interactivo.

Comprueba que cada fixture de `data/fixtures/002_*` se lee y trae lo que su docstring en
`tests/constructor.py` promete (NFR-000-06 soporte, SC-002-01 y SC-002-03 soporte). Cada fixture se
lee con `egm.procesamiento.procesar` y se compara con una tabla de esperados **escrita a mano** a
partir del contrato de datos (§4 y §5) y de la tabla de fixtures del plan 002; ningún esperado sale
de ejecutar el código bajo prueba. Ninguna cifra viene de la lámina 7 de la presentación del equipo.

Lectura de las tablas: `CELDAS` son las celdas del mapa con al menos un estudio, como
`{(intervención, dimensión): [N.º…]}`; todas las demás valen 0 («ningún estudio registrado»).
"""

import builtins
import functools
import hashlib
import io
from datetime import datetime
from pathlib import Path

import pytest

from egm.conteo import conjuntos, mapa
from egm.modelo import (
    SIN_NIVEL,
    AnioNoReconocido,
    Conteo,
    Documento,
    ResultadoLectura,
    Rol,
)
from egm.procesamiento import procesar
from tests import constructor as c

FECHA = datetime(2026, 11, 25, 9, 30)

A, B, C = "Intervención A", "Intervención B", "Intervención C"
D1, D2, D3 = "Dimensión 1", "Dimensión 2", "Dimensión 3"
IE = "Evaluación de impacto"
CASO = "Estudio de caso"
INFORME = "Informe de proyecto"
NIVELES_BASE = (IE, CASO, INFORME)

NOMBRES = (
    "002_burbujas.xlsx",
    "002_niveles_celda.xlsx",
    "002_7x9.xlsx",
    "002_orden.xlsx",
    "002_sin_estudios.xlsx",
    "002_fuentes.xlsx",
    "002_fuentes_metodologias.xlsx",
    "002_anios.xlsx",
    "002_niveles_sin_nivel.xlsx",
    "002_no_aplica.xlsx",
    "002_fuente_vacia.xlsx",
    "002_no_empiricos.xlsx",
    "002_fuente_sin_lista.xlsx",
    "002_referencias.xlsx",
    "002_dos_intervenciones.xlsx",
    "002_nivel_nuevo.xlsx",
    "002_definiciones.txt",
    "002_burbujas_grandes.xlsx",
    "002_definiciones_7x9.txt",
)


@functools.cache
def _bytes(nombre: str) -> bytes:
    return c.CATALOGO_002[nombre]()


@functools.cache
def _leer(nombre: str) -> ResultadoLectura:
    resultado = procesar(_bytes(nombre), nombre, FECHA)
    assert isinstance(resultado, ResultadoLectura), nombre
    return resultado


def _numeros(conteo: Conteo) -> list[int]:
    return [int(ref.numero or 0) for ref in conteo.filas]


def _celdas(nombre: str) -> dict[tuple[str, str], list[int]]:
    """Las celdas con estudios del mapa sin filtro, con sus N.º en el orden del archivo."""
    r = _leer(nombre)
    return {
        clave: _numeros(celda.conteo)
        for clave, celda in mapa(r.esquema, r.corpus).celdas.items()
        if celda.conteo.valor > 0
    }


def _n_del_mapa(nombre: str) -> list[int]:
    r = _leer(nombre)
    return _numeros(mapa(r.esquema, r.corpus).estudios)


def _documento(nombre: str, numero: int) -> Documento:
    return next(d for d in _leer(nombre).corpus.documentos if d.ref.numero == str(numero))


# ---- Catálogo ---------------------------------------------------------------------------------


def test_el_catalogo_del_plan_002_tiene_los_19_fixtures_con_los_nombres_del_plan() -> None:
    """SC-002-01 (soporte): FX-01 a FX-19, con los nombres de la tabla de T-002-02."""
    assert set(c.CATALOGO_002) == set(NOMBRES)
    assert len(c.CATALOGO_002) == 19


def test_dos_generaciones_dan_los_mismos_bytes_y_lo_guardado_es_lo_generado() -> None:
    """SC-002-01 (soporte): generar es determinista y `data/fixtures/` guarda lo generado."""
    carpeta = c.carpeta_de_fixtures()
    for nombre in NOMBRES:
        primera = c.CATALOGO_002[nombre]()
        assert primera == c.CATALOGO_002[nombre](), nombre
        guardado = (carpeta / nombre).read_bytes()
        if nombre.endswith(".txt"):
            # Git puede entregar el texto con CRLF (core.autocrlf); el contenido es el mismo.
            guardado = guardado.replace(b"\r\n", b"\n")
        assert guardado == primera, nombre
        assert hashlib.sha256(primera).hexdigest() == hashlib.sha256(_bytes(nombre)).hexdigest()


def test_escribir_el_catalogo_002_escribe_solo_los_archivos_002(tmp_path: Path) -> None:
    """SC-002-01 (soporte): `escribir_catalogo_002` y `--catalogo 002` escriben los 19 archivos."""
    tamanos = c.escribir_catalogo_002(tmp_path / "directo")
    assert set(tamanos) == set(NOMBRES)
    assert {p.name for p in (tmp_path / "directo").iterdir()} == set(NOMBRES)
    assert c.main(["--catalogo", "002", "--destino", str(tmp_path / "comando")]) == 0
    assert {p.name for p in (tmp_path / "comando").iterdir()} == set(NOMBRES)


def test_el_catalogo_por_defecto_sigue_siendo_el_del_plan_001(tmp_path: Path) -> None:
    """Sin `--catalogo`, `main` escribe solo el catálogo del plan 001 (P-001-01 no cambia)."""
    assert c.main(["--destino", str(tmp_path)]) == 0
    assert not [p for p in tmp_path.iterdir() if p.name.startswith("002_")]


def test_ningun_fixture_002_pesa_mas_de_200_kb() -> None:
    """SC-002-01 (soporte): los fixtures se guardan en el repositorio y pesan poco."""
    assert max(len(_bytes(n)) for n in NOMBRES) < 200_000


# ---- FX-01 a FX-05 ----------------------------------------------------------------------------


def test_fx01_burbujas_una_celda_con_1_estudio_y_otra_con_5() -> None:
    """US-002-1.2 · FX-01: (A, Dim. 1) tiene el N.º 1 y (B, Dim. 2) los N.º 2 a 6; n = 6."""
    assert _celdas("002_burbujas.xlsx") == {(A, D1): [1], (B, D2): [2, 3, 4, 5, 6]}
    assert _n_del_mapa("002_burbujas.xlsx") == [1, 2, 3, 4, 5, 6]


def test_fx02_niveles_de_la_celda_dos_de_impacto_y_uno_de_caso() -> None:
    """US-002-1.3 · FX-02: (A, Dim. 1) = N.º 1, 2 y 3; los N.º 1 y 2, de impacto; el 3, de caso."""
    assert _celdas("002_niveles_celda.xlsx") == {(A, D1): [1, 2, 3]}
    r = _leer("002_niveles_celda.xlsx")
    assert [(_documento("002_niveles_celda.xlsx", n).nivel) for n in (1, 2, 3)] == [IE, IE, CASO]
    assert r.esquema.niveles == NIVELES_BASE


def test_fx03_siete_intervenciones_por_nueve_dimensiones_con_nombres_largos() -> None:
    """US-002-1.4, NFR-000-05, NFR-000-06 · FX-03: 7 filas, 9 columnas y 5 celdas con estudios."""
    ordinales = ("uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve")
    filas = tuple(
        f"Programa sintético de acompañamiento integral a hogares rurales del territorio {o}"
        for o in ordinales[:7]
    )
    columnas = tuple(
        f"Capital sintético {o} de los medios de vida del hogar y de la comunidad"
        for o in ordinales
    )
    r = _leer("002_7x9.xlsx")
    assert r.esquema.intervenciones == filas
    assert r.esquema.dimensiones == columnas
    assert all(len(nombre) > 60 for nombre in (*filas, *columnas))
    assert _celdas("002_7x9.xlsx") == {
        (filas[0], columnas[0]): [1],
        (filas[0], columnas[8]): [1],
        (filas[6], columnas[4]): [2],
        (filas[1], columnas[4]): [2],
        (filas[3], columnas[8]): [3],
    }
    assert _n_del_mapa("002_7x9.xlsx") == [1, 2, 3]
    assert len(mapa(r.esquema, r.corpus).celdas) == 7 * 9


def test_fx04_orden_no_alfabetico_de_filas_y_columnas() -> None:
    """US-002-1.7 · FX-04: el orden de la lista y de las columnas no es el alfabético."""
    filas = (
        "Tercera intervención de prueba",
        "Primera intervención de prueba",
        "Cuarta intervención de prueba",
        "Segunda intervención de prueba",
    )
    columnas = (
        "Dimensión de prueba tercera",
        "Dimensión de prueba primera",
        "Dimensión de prueba cuarta",
        "Dimensión de prueba segunda",
    )
    r = _leer("002_orden.xlsx")
    assert r.esquema.intervenciones == filas
    assert r.esquema.dimensiones == columnas
    assert list(filas) != sorted(filas)
    assert list(columnas) != sorted(columnas)
    assert _celdas("002_orden.xlsx") == {
        (filas[3], columnas[0]): [1],
        (filas[3], columnas[3]): [1],
        (filas[0], columnas[1]): [2],
    }


def test_fx05_matriz_aceptada_sin_ningun_estudio_en_el_mapa() -> None:
    """Caso borde «ningún estudio en el mapa» · FX-05: dos no empíricos; e = m = p = 0."""
    r = _leer("002_sin_estudios.xlsx")
    k = conjuntos(r.corpus)
    assert (k.r.valor, k.e.valor, k.m.valor, k.p.valor) == (2, 0, 0, 0)
    assert _celdas("002_sin_estudios.xlsx") == {}
    assert len(r.esquema.intervenciones) == 6
    assert len(r.esquema.dimensiones) == 8


# ---- FX-06 a FX-13 ----------------------------------------------------------------------------


def test_fx06_tres_estudios_dos_territorial_y_uno_academica_sin_pendientes() -> None:
    """US-002-4.1, 4.2, 4.6 y «0 de N» · FX-06: N = 3, sin empíricos pendientes."""
    nombre = "002_fuentes.xlsx"
    r = _leer(nombre)
    assert r.esquema.tipos_fuente.valores == ("Académica", "Institucional", "Territorial")
    assert r.esquema.tipos_fuente.origen == "validacion"
    assert [_documento(nombre, n).tipo_fuente for n in (1, 2, 3)] == [
        "Académica",
        "Territorial",
        "Territorial",
    ]
    assert _celdas(nombre) == {(A, D1): [1], (B, D2): [2], (C, D3): [3]}
    k = conjuntos(r.corpus)
    assert (_numeros(k.m), _numeros(k.p), _numeros(k.e)) == ([1, 2, 3], [], [1, 2, 3])


def test_fx07_combinaciones_conocidas_de_fuente_y_metodologia() -> None:
    """US-002-4.3 y 4.8 · FX-07: 6 estudios de la intervención A, cada uno con fuente y método."""
    nombre = "002_fuentes_metodologias.xlsx"
    esperado = {
        1: ("Académica", "Metodología A"),
        2: ("Académica", "Metodología B"),
        3: ("Institucional", "Metodología A"),
        4: ("Institucional", "Metodología C"),
        5: ("Territorial", "Metodología B"),
        6: ("Territorial", "Metodología C"),
    }
    assert {
        n: (_documento(nombre, n).tipo_fuente, _documento(nombre, n).metodologia) for n in esperado
    } == esperado
    assert _celdas(nombre) == {(A, D1): [1, 3, 6], (A, D2): [2, 4], (A, D3): [5]}
    assert _n_del_mapa(nombre) == [1, 2, 3, 4, 5, 6]


def test_fx08_anios_2010_2015_2020_y_uno_no_reconocido() -> None:
    """US-002-4.4 y caso borde de año · FX-08: 4 estudios en (A, Dim. 1); el N.º 4, «s. f.»."""
    nombre = "002_anios.xlsx"
    assert [_documento(nombre, n).anio for n in (1, 2, 3)] == [2010, 2015, 2020]
    no_reconocido = _documento(nombre, 4).anio
    assert isinstance(no_reconocido, AnioNoReconocido)
    assert no_reconocido.texto == "s. f."
    assert _celdas(nombre) == {(A, D1): [1, 2, 3, 4]}


def test_fx09_dos_niveles_y_un_estudio_sin_nivel() -> None:
    """US-002-4.5 y 4.11 · FX-09: N.º 1 de impacto, N.º 2 de caso y N.º 3 sin nivel."""
    nombre = "002_niveles_sin_nivel.xlsx"
    assert [_documento(nombre, n).nivel for n in (1, 2, 3)] == [IE, CASO, SIN_NIVEL]
    assert _celdas(nombre) == {(A, D1): [1, 2, 3]}


def test_fx10_estudio_del_mapa_con_nivel_no_aplica() -> None:
    """US-002-4.12 · FX-10: un estudio con nivel «No aplica…» queda como «Sin nivel»."""
    nombre = "002_no_aplica.xlsx"
    assert _documento(nombre, 1).nivel == SIN_NIVEL
    assert _celdas(nombre) == {(A, D1): [1]}
    assert _n_del_mapa(nombre) == [1]


def test_fx11_tres_estudios_dos_con_fuente_y_uno_con_la_celda_vacia() -> None:
    """US-002-4.13 y campo vacío · FX-11: N.º 1 Académica, N.º 2 Territorial, N.º 3 sin fuente."""
    nombre = "002_fuente_vacia.xlsx"
    assert [_documento(nombre, n).tipo_fuente for n in (1, 2, 3)] == [
        "Académica",
        "Territorial",
        None,
    ]
    assert _celdas(nombre) == {(A, D1): [1, 2, 3]}


def test_fx12_dos_estudios_de_caso_y_un_documento_no_empirico() -> None:
    """US-002-4.14 · FX-12: N.º 1 y 2 en el mapa, de caso; el N.º 3 es un documento teórico."""
    nombre = "002_no_empiricos.xlsx"
    r = _leer(nombre)
    k = conjuntos(r.corpus)
    assert (_numeros(k.r), _numeros(k.e), _numeros(k.m), _numeros(k.p)) == (
        [1, 2, 3],
        [1, 2],
        [1, 2],
        [],
    )
    assert [_documento(nombre, n).nivel for n in (1, 2)] == [CASO, CASO]
    assert _documento(nombre, 3).tipo_documento == "Documento teórico"
    assert _documento(nombre, 3).nivel == SIN_NIVEL
    assert _celdas(nombre) == {(A, D1): [1, 2]}


def test_fx13_tipo_de_fuente_sin_lista_usa_los_valores_presentes_en_orden_de_aparicion() -> None:
    """US-002-4.9 · FX-13: Territorial, Académica y Comunitaria, en el orden de su primera fila."""
    nombre = "002_fuente_sin_lista.xlsx"
    r = _leer(nombre)
    assert r.esquema.tipos_fuente.origen == "presentes"
    assert r.esquema.tipos_fuente.valores == ("Territorial", "Académica", "Comunitaria")
    assert [_documento(nombre, n).tipo_fuente for n in (1, 2, 3, 4, 5)] == [
        "Territorial",
        "Académica",
        "Territorial",
        "Comunitaria",
        None,
    ]
    assert _celdas(nombre) == {(A, D1): [1, 2, 3, 4, 5]}


# ---- FX-14 a FX-18 ----------------------------------------------------------------------------


def test_fx14_referencias_con_doi_con_url_y_sin_ninguno_en_un_mismo_cajon() -> None:
    """US-002-2.1, 2.2 y 2.4 · FX-14: tres estudios en (A, Dim. 1) con sus datos de ficha."""
    nombre = "002_referencias.xlsx"
    assert _celdas(nombre) == {(A, D1): [1, 2, 3]}
    esperado = {
        1: (
            "Autor Uno (2018). Título sintético uno. Revista Ficticia, 3(2), 10-20. "
            "DOI: 10.9999/ficticio.001",
            2018,
            IE,
        ),
        2: (
            "Autor Dos (2020). Título sintético dos. "
            "Disponible en https://ejemplo.invalid/documento/dos",
            2020,
            CASO,
        ),
        3: (
            "Autor Tres (2021). Título sintético tres. Informe interno sin enlace.",
            2021,
            INFORME,
        ),
    }
    assert {
        n: (
            _documento(nombre, n).textos[Rol.REFERENCIA],
            _documento(nombre, n).anio,
            _documento(nombre, n).nivel,
        )
        for n in esperado
    } == esperado


def test_fx14_textos_del_n2_con_marcadores_saltos_de_linea_y_caracteres_de_escape() -> None:
    """US-002-2.4 · FX-14: los siete textos del N.º 2, tal como están escritos a mano."""
    textos = _documento("002_referencias.xlsx", 2).textos
    assert textos[Rol.PAIS_POBLACION] == 'País <sintético> & población "ficticia"'
    assert textos[Rol.DELIMITADOR_INICIAL] == "Línea uno\nLínea dos"
    assert textos[Rol.DELIMITADOR_FINAL] == "N/A"
    assert textos[Rol.HALLAZGOS] == (
        "Hallazgo con <script>alert(1)</script> y comillas 'simples' y \"dobles\" y & ampersand"
    )
    assert textos[Rol.VACIO] == "—"
    assert textos[Rol.LIMITACIONES] == (
        "Primera limitación.\nSegunda limitación.\n\nTercera tras una línea en blanco."
    )
    assert textos[Rol.APORTE] == "Aporte con {{ llaves }}, {% marca %}, %s, [ref. 1] y 100% propio"


def test_fx15_un_estudio_con_dos_intervenciones_distintas() -> None:
    """Caso borde «estudio con dos intervenciones» · FX-15: 4 celdas con el N.º 1; n = 1."""
    nombre = "002_dos_intervenciones.xlsx"
    assert _celdas(nombre) == {(A, D1): [1], (A, D2): [1], (B, D1): [1], (B, D2): [1]}
    assert _n_del_mapa(nombre) == [1]
    assert _documento(nombre, 1).intervenciones == (A, B)


def test_fx16_un_quinto_nivel_agregado_a_la_lista() -> None:
    """Caso borde «nivel nuevo», NFR-000-06 · FX-16: la lista trae cinco niveles y uno es nuevo."""
    nombre = "002_nivel_nuevo.xlsx"
    r = _leer(nombre)
    assert r.esquema.niveles == (
        IE,
        CASO,
        INFORME,
        "Informe descriptivo/opinión",
        "Evaluación cualitativa sintética",
    )
    assert [_documento(nombre, n).nivel for n in (1, 2, 3)] == [
        IE,
        "Evaluación cualitativa sintética",
        CASO,
    ]
    assert _celdas(nombre) == {(A, D1): [1, 2], (B, D2): [3]}


def test_fx17_archivo_de_definiciones_en_el_formato_de_adr_004_punto_4() -> None:
    """US-002-3.1 y 3.2 · FX-17: define la intervención A y la dimensión 1; las demás, no."""
    texto = c.CATALOGO_002["002_definiciones.txt"]().decode("utf-8")
    assert texto == (
        "# Intervención A\n"
        "Definición sintética de la intervención A, escrita solo para la prueba.\n"
        "Segunda línea de la definición.\n"
        "\n"
        "#   Dimensión 1   \n"
        "Definición sintética de la dimensión 1.\n"
        "\n"
        "Segundo párrafo, con tilde: acción.\n"
    )
    encabezados = [linea[2:].strip() for linea in texto.splitlines() if linea.startswith("# ")]
    assert encabezados == ["Intervención A", "Dimensión 1"]


def test_fx18_celda_de_1_000_de_impacto_y_12_de_caso_y_otras_dos_de_1_y_5() -> None:
    """FR-002-02 (tope), NFR-000-05 · FX-18: celdas de 1 012, 1 y 5 estudios."""
    nombre = "002_burbujas_grandes.xlsx"
    celdas = _celdas(nombre)
    assert celdas == {
        (A, D1): list(range(1, 1013)),
        (B, D2): [1013],
        (C, D3): [1014, 1015, 1016, 1017, 1018],
    }
    assert [_documento(nombre, n).nivel for n in (1, 1000)] == [IE, IE]
    assert [_documento(nombre, n).nivel for n in (1001, 1012)] == [CASO, CASO]
    assert _n_del_mapa(nombre) == list(range(1, 1019))
    r = _leer(nombre)
    assert r.corpus.fila_final_leida == 1019
    assert not any(a.codigo == "valor_fuera_de_lista" for a in r.corpus.advertencias)


def test_fx19_definiciones_parciales_para_fx03_una_intervencion_y_una_dimension() -> None:
    """US-002-3.2 (COR-023) · FX-19: define una intervención y una dimensión de FX-03, y nada
    más."""
    texto = c.CATALOGO_002["002_definiciones_7x9.txt"]().decode("utf-8")
    fila = "Programa sintético de acompañamiento integral a hogares rurales del territorio uno"
    columna = "Capital sintético nueve de los medios de vida del hogar y de la comunidad"
    assert texto == (
        f"# {fila}\n"
        "Definición sintética, texto de prueba que no es del equipo, de la primera intervención.\n"
        "\n"
        f"# {columna}\n"
        "Definición sintética, texto de prueba que no es del equipo, de la novena dimensión.\n"
        "Segunda línea de la definición sintética.\n"
    )
    encabezados = [linea[2:].strip() for linea in texto.splitlines() if linea.startswith("# ")]
    assert encabezados == [fila, columna]
    # Los dos nombres son categorías de FX-03; las otras 6 filas y 8 columnas quedan sin definir.
    esquema = _leer("002_7x9.xlsx").esquema
    assert fila in esquema.intervenciones
    assert columna in esquema.dimensiones
    assert len(esquema.intervenciones) - 1 == 6
    assert len(esquema.dimensiones) - 1 == 8
    # El nombre del archivo no choca con ninguno de los otros 18 fixtures.
    assert len(set(NOMBRES)) == len(NOMBRES) == 19
    # Es texto sintético: ningún texto del equipo.
    assert "sintética" in texto


# ---- Ninguno trae una cifra de la lámina 7 ni toca `data/raw/` ---------------------------------


def test_generar_el_catalogo_002_no_abre_ninguna_ruta_de_la_matriz_real(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Regla 1 de `CLAUDE.md`: generar los fixtures del plan 002 no lee `data/raw/`."""
    abiertos: list[str] = []
    abrir_real = builtins.open

    def espia(archivo: object, *args: object, **kwargs: object) -> object:
        abiertos.append(str(archivo))
        return abrir_real(archivo, *args, **kwargs)  # type: ignore[call-overload]

    monkeypatch.setattr(builtins, "open", espia)
    monkeypatch.setattr(io, "open", espia)
    c.generar_catalogo_002()
    assert [r for r in abiertos if "raw" in (p.lower() for p in Path(r).parts)] == []
