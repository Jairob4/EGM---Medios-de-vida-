"""Plan 003, Fase 2 (T-003-05): política de porcentajes (M11) y su configuración (M22).

Pruebas P-003-01 (SC-000-07, NFR-000-07: por defecto apagada y $n_{min} = 100$), P-003-02
(SC-000-07, FR-003-17: el umbral del denominador) y P-003-03 (NFR-000-07: la configuración local
trae los valores por defecto y toma los escritos). Los esperados salen de la arquitectura §6.1 M11 y
de la decisión del 1-nov-2026 (apagado y 100), no del código. P-003-03 escribe su propio archivo de
configuración en la carpeta temporal de la prueba; no usa `data/fixtures/`.
"""

import dataclasses
from pathlib import Path

import pytest

from app.configuracion import ErrorDeConfiguracion, cargar_configuracion
from egm.modelo import Conteo, RefFila
from egm.porcentajes import PoliticaPorcentajes, permitido


def _conteo(n: int) -> Conteo:
    return Conteo(tuple(RefFila(str(i), i + 1) for i in range(1, n + 1)))


def _escribir(carpeta: Path, texto: str) -> Path:
    ruta = carpeta / "egm.toml"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


# ---- P-003-01: valores por defecto ---------------------------------------------------------------


def test_p_003_01_por_defecto_apagada_y_cien() -> None:
    """P-003-01 · SC-000-07, NFR-000-07: `PoliticaPorcentajes()` está apagada y $n_{min}$ es 100."""
    politica = PoliticaPorcentajes()
    assert politica.activo is False
    assert politica.n_min == 100


@pytest.mark.parametrize("n", [0, 1, 99, 100, 5000])
def test_p_003_01_apagada_nunca_permite(n: int) -> None:
    """P-003-01 · SC-000-07, FR-003-17: apagada, ningún denominador permite un porcentaje."""
    assert permitido(PoliticaPorcentajes(), _conteo(n)) is False


def test_p_003_01_es_inmutable() -> None:
    """P-003-01 · NFR-000-07: la política no cambia después de creada."""
    with pytest.raises(dataclasses.FrozenInstanceError):
        PoliticaPorcentajes().activo = True  # type: ignore[misc]


# ---- P-003-02: umbral ----------------------------------------------------------------------------


def test_p_003_02_umbral_de_cien() -> None:
    """P-003-02 · SC-000-07: encendida, 99 filas se rechazan y 100 se aceptan."""
    politica = PoliticaPorcentajes(activo=True)
    assert permitido(politica, _conteo(99)) is False
    assert permitido(politica, _conteo(100)) is True


def test_p_003_02_umbral_configurable() -> None:
    """P-003-02 · NFR-000-07: $n_{min}$ es configurable; vale $n \\ge n_{min}$."""
    politica = PoliticaPorcentajes(activo=True, n_min=3)
    assert permitido(politica, _conteo(2)) is False
    assert permitido(politica, _conteo(3)) is True


# ---- P-003-03: configuración ---------------------------------------------------------------------


def test_p_003_03_sin_clave_apagado_y_cien(tmp_path: Path) -> None:
    """P-003-03 · NFR-000-07: sin la clave (o sin archivo) la configuración deja apagado y 100."""
    for config in (
        cargar_configuracion(None),
        cargar_configuracion(tmp_path / "no_existe.toml"),
        cargar_configuracion(_escribir(tmp_path, "puerto = 8001\n")),
    ):
        assert config.porcentajes == PoliticaPorcentajes(activo=False, n_min=100)


def test_p_003_03_toma_los_valores_escritos(tmp_path: Path) -> None:
    """P-003-03 · NFR-000-07: con valores escritos en la clave `porcentajes`, los toma."""
    ruta = _escribir(tmp_path, "[porcentajes]\nactivo = true\nn_min = 250\n")
    assert cargar_configuracion(ruta).porcentajes == PoliticaPorcentajes(activo=True, n_min=250)


def test_p_003_03_clave_parcial_conserva_lo_demas(tmp_path: Path) -> None:
    """P-003-03 · NFR-000-07: una clave sola cambia solo esa; la otra queda por defecto."""
    solo_activo = _escribir(tmp_path, "[porcentajes]\nactivo = true\n")
    assert cargar_configuracion(solo_activo).porcentajes == PoliticaPorcentajes(True, 100)
    solo_umbral = _escribir(tmp_path, "[porcentajes]\nn_min = 10\n")
    assert cargar_configuracion(solo_umbral).porcentajes == PoliticaPorcentajes(False, 10)


@pytest.mark.parametrize(
    "texto",
    [
        'porcentajes = "talvez"\n',
        '[porcentajes]\nactivo = "talvez"\n',
        '[porcentajes]\nn_min = "cienmil"\n',
        "[porcentajes]\nn_min = true\n",
        "[porcentajes]\nn_min = 0\n",
        "[porcentajes]\nn_min = 2.5\n",
        "[porcentajes]\notra = 1\n",
    ],
)
def test_p_003_03_valor_equivocado_es_error_sin_repetir_el_valor(
    tmp_path: Path, texto: str
) -> None:
    """P-003-03 · NFR-000-07: un tipo equivocado o una clave desconocida es un error."""
    with pytest.raises(ErrorDeConfiguracion) as error:
        cargar_configuracion(_escribir(tmp_path, texto))
    for valor in ("talvez", "cienmil", "2.5"):
        assert valor not in str(error.value)
