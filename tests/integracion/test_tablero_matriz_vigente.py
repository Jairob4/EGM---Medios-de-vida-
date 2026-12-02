"""Plan 003, historia 1 (T-003-11): las cifras clave con la matriz vigente en `data/raw/`.

P-003-15 · SC-003-02: las seis cifras coinciden con el apéndice A del contrato de datos (27
documentos, 7 estudios empíricos registrados, 1 estudio en el mapa, 6 celdas con estudios, 42 sin
ningún estudio registrado, de 48, y 6 empíricos que aún no entran al mapa) y el archivo se abre
solo en modo lectura. Los esperados están escritos a mano desde el apéndice A.
"""

import builtins
import hashlib
import io
from datetime import datetime
from pathlib import Path

import pytest

from egm.conclusiones import cifras_clave
from egm.modelo import ResultadoLectura
from egm.procesamiento import procesar

NOMBRE_V4 = "matriz_bibliografica_estado_del_arte_v4.xlsx"
RUTA_V4 = Path(__file__).resolve().parents[2] / "data" / "raw" / NOMBRE_V4
SHA256_V4 = "7E1714DE871883818532BF6307C0E4093FB3B62F9B54662C3AC17A7C1952C3A1".lower()
FECHA = datetime(2026, 11, 30, 9, 0)

omitir_sin_v4 = pytest.mark.skipif(
    not RUTA_V4.is_file(), reason="no está la matriz v4 en data/raw/"
)


@pytest.mark.raw
@omitir_sin_v4
def test_p_003_15_las_seis_cifras_de_la_v4_son_las_del_apendice_a(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """P-003-15 · SC-003-02: la v4 da las cifras del apéndice A; nunca se abre para escribir."""
    modos: list[str] = []
    abrir_real = builtins.open

    def espia(archivo: object, mode: str = "r", *args: object, **kwargs: object) -> object:
        if "raw" in (p.lower() for p in Path(str(archivo)).parts):
            modos.append(mode)
        return abrir_real(archivo, mode, *args, **kwargs)  # type: ignore[call-overload]

    monkeypatch.setattr(builtins, "open", espia)
    monkeypatch.setattr(io, "open", espia)

    with open(RUTA_V4, "rb") as archivo:
        contenido = archivo.read()
    assert hashlib.sha256(contenido).hexdigest().lower() == SHA256_V4
    resultado = procesar(contenido, NOMBRE_V4, FECHA)
    assert isinstance(resultado, ResultadoLectura)
    cifras = cifras_clave(resultado.esquema, resultado.corpus)

    assert cifras.documentos.n.valor == 27
    assert cifras.empiricos.n.valor == 7
    assert cifras.mapa.n.valor == 1
    assert cifras.celdas_con_estudios.n == 6
    assert cifras.celdas_sin_estudios.n == 42
    assert cifras.total_celdas == 48
    assert cifras.pendientes.n.valor == 6
    assert [ref.numero for ref in cifras.empiricos.n.filas] == [
        "7", "10", "11", "13", "15", "16", "24",
    ]  # fmt: skip
    assert modos
    assert all(set(m) <= set("rb") for m in modos), modos
    assert hashlib.sha256(RUTA_V4.read_bytes()).hexdigest().lower() == SHA256_V4
