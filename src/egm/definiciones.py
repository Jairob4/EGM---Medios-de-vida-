"""M12 `egm.definiciones`: las definiciones del archivo del equipo (arquitectura §6.1, M12).

Lee el TEXTO de un archivo aparte que suministra el equipo (ADR-004, punto 4; FR-002-08) y devuelve
la definición de un nombre tal cual, o `None` si no la hay. Es genérico: lee cualquier encabezado
y no distingue ejes; qué nombres se consultan lo decide M17, que solo pregunta por dimensiones
(columnas), de modo que el texto de un encabezado con el nombre de una intervención nunca se
muestra (COR-034). No abre
archivos: recibe el texto ya leído (la capa web lo lee al arrancar, `app.configuracion`, M22), de
modo que el núcleo sigue sin E/S. Sin archivo, o sin un nombre en él, la respuesta es `None` y
quien dibuja muestra «definición no disponible»; nada falla.

Formato del archivo (NC-P002-3, decisión de Jairo del 22-nov-2026), en UTF-8::

    # Nombre exacto de la dimensión
    Texto de la definición, en las líneas que haga falta.

    # Otro nombre
    Otra definición.

- Cada encabezado es una línea que empieza por «# » (almohadilla y espacio) seguida del nombre. El
  nombre se empareja con el de la matriz de forma exacta tras quitar los espacios de los extremos,
  en ambos lados, como el resto del contrato; no distingue nada más ni corrige escritura.
- El texto de una definición va desde el encabezado hasta el siguiente encabezado. Se le quitan las
  líneas en blanco de los extremos y nada más: el interior, sus saltos y sus espacios, queda igual.
  No se escapa ni se interpreta: el escape es de la plantilla.
- Lo que precede al primer encabezado se ignora. Un encabezado sin texto debajo no define nada.
- Si un nombre aparece en varios encabezados, vale el primero.
- Los saltos de línea del archivo pueden ser LF, CRLF o CR, y un BOM al inicio se descarta.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

__all__ = ["Definiciones", "cargar"]

_MARCA_DE_ENCABEZADO = "# "
_BOM = "﻿"


@dataclass(frozen=True, slots=True)
class Definiciones:
    """Las definiciones leídas del archivo del equipo: nombre → texto tal cual."""

    por_nombre: Mapping[str, str] = field(default_factory=dict, hash=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "por_nombre", MappingProxyType(dict(self.por_nombre)))

    def de(self, nombre: str) -> str | None:
        """La definición de `nombre` (sin espacios en los extremos), o `None` si no hay."""
        return self.por_nombre.get(nombre.strip())


def _sin_lineas_en_blanco_en_los_extremos(lineas: list[str]) -> str:
    """El texto de las líneas sin las líneas en blanco del inicio y del final."""
    inicio = 0
    fin = len(lineas)
    while inicio < fin and not lineas[inicio].strip():
        inicio += 1
    while fin > inicio and not lineas[fin - 1].strip():
        fin -= 1
    return "\n".join(lineas[inicio:fin])


def cargar(texto: str | None) -> Definiciones:
    """Las definiciones del `texto` del archivo; con `None` (sin archivo), ninguna.

    Nunca falla: un texto sin encabezados, vacío o con cualquier contenido da, como mucho, un
    `Definiciones` sin nombres.
    """
    if texto is None:
        return Definiciones()
    lineas = texto.removeprefix(_BOM).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    definiciones: dict[str, str] = {}
    nombre: str | None = None
    cuerpo: list[str] = []

    def cerrar() -> None:
        if nombre:
            definicion = _sin_lineas_en_blanco_en_los_extremos(cuerpo)
            if definicion and nombre not in definiciones:
                definiciones[nombre] = definicion

    for linea in lineas:
        if linea.startswith(_MARCA_DE_ENCABEZADO):
            cerrar()
            nombre = linea[len(_MARCA_DE_ENCABEZADO) :].strip()
            cuerpo = []
        else:
            cuerpo.append(linea)
    cerrar()
    return Definiciones(definiciones)
