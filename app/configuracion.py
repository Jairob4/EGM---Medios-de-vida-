"""M22 `app.configuracion`: la configuración local de la herramienta (arquitectura §6.2, M22).

Un archivo de texto opcional junto a la instalación, en TOML y leído con la biblioteca estándar.
Sin archivo, o con el archivo vacío, rigen los valores por defecto, que son los seguros: los nueve
bloques configurables del colofón apagados (ADR-005) y el puerto 8000. El límite de tamaño y la
inactividad no se configuran: son fijos en el código (`egm.archivo` y `app.sesiones`).

Forma del archivo (todo es opcional)::

    puerto = 8000

    [colofon.proyecto]          # una tabla por bloque; claves: activo, texto
    activo = true
    texto = "..."

    [colofon.logo_minciencias]  # los logos: activo, archivo, alt, placa_clara
    activo = true
    archivo = "minciencias.svg"
    alt = "..."
    placa_clara = false

    definiciones = "definiciones.txt"   # opcional: el archivo de definiciones del equipo

    [porcentajes]               # opcional: la política de porcentajes (plan 003)
    activo = false              # el interruptor; apagado por defecto
    n_min = 100                 # el denominador mínimo para permitir un porcentaje

La ruta de las definiciones (plan 002, T-002-35; FR-002-08, ADR-004 punto 4) es opcional. Una ruta
relativa se toma desde la carpeta del archivo de configuración. El archivo se lee UNA vez, al
arrancar (`cargar_configuracion`), en UTF-8 y solo en modo lectura; el texto se entrega a
`egm.definiciones.cargar` y queda en `Configuracion.definiciones`. Sin la clave, o si el archivo no
existe, está vacío o no se puede leer, no hay definiciones: la herramienta funciona igual y muestra
«definición no disponible». Nunca falla por esto.

La política de porcentajes (plan 003, T-003-07; NFR-000-07, FR-003-17) es la tabla opcional
`[porcentajes]`, con las claves `activo` (verdadero o falso) y `n_min` (entero positivo). Sin la
tabla, o sin una de sus claves, rigen los valores por defecto seguros de `egm.porcentajes`: apagado
y $n_{min} = 100$. Una clave desconocida de la tabla o un valor de tipo equivocado es un
`ErrorDeConfiguracion` (el mensaje nunca repite el valor). Quedan en `Configuracion.porcentajes`;
ninguna vista de esta versión pide porcentajes.

[NEEDS CLARIFICATION: el nombre del archivo de configuración (`egm.toml` junto a `pyproject.toml`)
y los nombres de archivo de los logos (`minciencias.svg`, `unimagdalena.svg`) son propuestas; la
arquitectura no los fija.]
"""

import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Final

from app.colofon import BloqueColofon, ConfiguracionColofon, Logo
from egm.definiciones import Definiciones
from egm.definiciones import cargar as cargar_definiciones
from egm.porcentajes import PoliticaPorcentajes

__all__ = [
    "PUERTO_POR_DEFECTO",
    "RUTA_DE_CONFIGURACION",
    "Configuracion",
    "ErrorDeConfiguracion",
    "cargar_configuracion",
]

PUERTO_POR_DEFECTO: Final = 8000
RUTA_DE_CONFIGURACION: Final[Path] = Path(__file__).resolve().parent.parent / "egm.toml"
"""Dónde busca `python -m app.servidor` el archivo de configuración (junto a la instalación)."""


class ErrorDeConfiguracion(ValueError):
    """El archivo de configuración no se puede usar. El mensaje nunca repite sus valores."""


@dataclass(frozen=True, slots=True)
class Configuracion:
    """La configuración leída al arrancar."""

    colofon: ConfiguracionColofon
    puerto: int = PUERTO_POR_DEFECTO
    ruta_definiciones: Path | None = None
    """La ruta del archivo de definiciones que dice la configuración; `None` si no dice ninguna."""
    definiciones: Definiciones = field(default_factory=Definiciones)
    """Las definiciones leídas al arrancar; sin archivo, ninguna (todo es «no disponible»)."""
    porcentajes: PoliticaPorcentajes = field(default_factory=PoliticaPorcentajes)
    """La política de porcentajes; por defecto, apagada y $n_{min} = 100$ (NFR-000-07)."""


# Los textos son los de `pie-de-pagina.md`. Todos los bloques vienen apagados (ADR-005, punto 2).
_PROYECTO: Final = (
    "Marco de evaluación de las medidas de reparación orientadas al restablecimiento de los "
    "medios de vida de la población víctima en Colombia."
)
_GRUPO: Final = (
    "Organización y Empresa (GIOE), Universidad del Magdalena, Santa Marta. Director del grupo: "
    "Óscar García Vargas."
)
_HERRAMIENTA: Final = (
    "[POR CONFIRMAR si se incluye y con qué rol] Jairo de Jesús Blanco Pérez, semillerista."
)


def _bloques_por_defecto() -> tuple[BloqueColofon, ...]:
    return (
        BloqueColofon("proyecto", False, _PROYECTO, None),
        BloqueColofon("grupo", False, _GRUPO, None),
        BloqueColofon("codigo_minciencias", False, "Código Minciencias: COL0016423.", None),
        BloqueColofon("semillero", False, "Desarrollo Rural y Economía Solidaria.", None),
        BloqueColofon(
            "equipo",
            False,
            "Amanda Vargas Prieto, investigadora principal. Lina Martínez, coinvestigadora.",
            None,
        ),
        BloqueColofon("herramienta", False, _HERRAMIENTA, None),
        BloqueColofon("contacto", False, "ogarciav@unimagdalena.edu.co", None),
        BloqueColofon(
            "logo_minciencias",
            False,
            None,
            Logo(Path("minciencias.svg"), "Logotipo de Minciencias", False),
        ),
        BloqueColofon(
            "logo_unimagdalena",
            False,
            None,
            Logo(Path("unimagdalena.svg"), "Logotipo de la Universidad del Magdalena", False),
        ),
    )


def _como_tabla(dato: object) -> Mapping[str, Any]:
    if not isinstance(dato, dict):
        raise ErrorDeConfiguracion("Una sección de la configuración debe ser una tabla.")
    return dato


def _texto(tabla: Mapping[str, Any], clave: str) -> str:
    valor = tabla[clave]
    if not isinstance(valor, str):
        raise ErrorDeConfiguracion(f"El valor de «{clave}» debe ser un texto.")
    return valor


def _booleano(tabla: Mapping[str, Any], clave: str) -> bool:
    valor = tabla[clave]
    if not isinstance(valor, bool):
        raise ErrorDeConfiguracion(f"El valor de «{clave}» debe ser verdadero o falso.")
    return valor


def _ajustar_bloque(bloque: BloqueColofon, ajustes: Mapping[str, Any]) -> BloqueColofon:
    """El bloque con los ajustes del archivo: `activo`, `texto` y, en los logos, el archivo."""
    conocidas = {"activo", "texto"} | ({"archivo", "alt", "placa_clara"} if bloque.logo else set())
    desconocidas = sorted(set(ajustes) - conocidas)
    if desconocidas:
        raise ErrorDeConfiguracion(
            f"El bloque «{bloque.clave}» no admite la clave «{desconocidas[0]}»."
        )
    nuevo = bloque
    if "activo" in ajustes:
        nuevo = replace(nuevo, activo=_booleano(ajustes, "activo"))
    if "texto" in ajustes:
        nuevo = replace(nuevo, texto=_texto(ajustes, "texto"))
    if nuevo.logo is not None:
        logo = nuevo.logo
        if "archivo" in ajustes:
            logo = replace(logo, ruta=Path(_texto(ajustes, "archivo")))
        if "alt" in ajustes:
            logo = replace(logo, alt=_texto(ajustes, "alt"))
        if "placa_clara" in ajustes:
            logo = replace(logo, placa_clara=_booleano(ajustes, "placa_clara"))
        nuevo = replace(nuevo, logo=logo)
    return nuevo


def _colofon(datos: Mapping[str, Any]) -> ConfiguracionColofon:
    bloques = _bloques_por_defecto()
    ajustes = {clave: _como_tabla(v) for clave, v in _como_tabla(datos).items()}
    conocidos = {b.clave for b in bloques}
    desconocidos = sorted(set(ajustes) - conocidos)
    if desconocidos:
        raise ErrorDeConfiguracion(f"El colofón no tiene un bloque «{desconocidos[0]}».")
    return ConfiguracionColofon(
        tuple(_ajustar_bloque(b, ajustes.get(b.clave, {})) for b in bloques)
    )


def _puerto(datos: Mapping[str, Any]) -> int:
    if "puerto" not in datos:
        return PUERTO_POR_DEFECTO
    puerto = datos["puerto"]
    if isinstance(puerto, bool) or not isinstance(puerto, int) or not 1 <= puerto <= 65535:
        raise ErrorDeConfiguracion("El puerto debe ser un número entero entre 1 y 65535.")
    return puerto


def _porcentajes(datos: Mapping[str, Any]) -> PoliticaPorcentajes:
    """La política de porcentajes de la tabla `[porcentajes]`; sin ella, la de por defecto."""
    if "porcentajes" not in datos:
        return PoliticaPorcentajes()
    ajustes = _como_tabla(datos["porcentajes"])
    desconocidas = sorted(set(ajustes) - {"activo", "n_min"})
    if desconocidas:
        raise ErrorDeConfiguracion(
            f"La política de porcentajes no admite la clave «{desconocidas[0]}»."
        )
    politica = PoliticaPorcentajes()
    if "activo" in ajustes:
        politica = replace(politica, activo=_booleano(ajustes, "activo"))
    if "n_min" in ajustes:
        n_min = ajustes["n_min"]
        if isinstance(n_min, bool) or not isinstance(n_min, int) or n_min < 1:
            raise ErrorDeConfiguracion("El valor de «n_min» debe ser un número entero positivo.")
        politica = replace(politica, n_min=n_min)
    return politica


def _ruta_de_definiciones(datos: Mapping[str, Any], base: Path | None) -> Path | None:
    """La ruta del archivo de definiciones; una relativa parte de la carpeta de la configuración.

    Es opcional: sin la clave, `None`. Una clave que no es un texto sí es un error de configuración.
    """
    if "definiciones" not in datos:
        return None
    ruta = Path(_texto(datos, "definiciones"))
    return ruta if ruta.is_absolute() or base is None else base / ruta


def _leer_definiciones(ruta: Path | None) -> Definiciones:
    """Lee el archivo de definiciones (UTF-8, solo lectura); sin archivo o ilegible, ninguna."""
    if ruta is None:
        return cargar_definiciones(None)
    try:
        with open(ruta, "rb") as archivo:
            texto = archivo.read().decode("utf-8")
    except (OSError, UnicodeDecodeError):  # falta, es una carpeta o no es texto UTF-8
        return cargar_definiciones(None)
    return cargar_definiciones(texto)


def cargar_configuracion(ruta: Path | None) -> Configuracion:
    """Lee la configuración de `ruta`; con `None` o si el archivo no existe, la de por defecto.

    Un archivo que no es TOML válido, una clave desconocida o un valor de tipo equivocado levantan
    `ErrorDeConfiguracion` (sin repetir los valores). El archivo solo se abre en modo lectura.
    """
    datos: dict[str, Any] = {}
    if ruta is not None and ruta.is_file():
        try:
            with open(ruta, "rb") as archivo:
                datos = tomllib.load(archivo)
        except tomllib.TOMLDecodeError as error:
            mensaje = "El archivo de configuración no es un TOML válido."
            raise ErrorDeConfiguracion(mensaje) from error
    desconocidas = sorted(set(datos) - {"puerto", "colofon", "definiciones", "porcentajes"})
    if desconocidas:
        raise ErrorDeConfiguracion(f"La configuración no admite la clave «{desconocidas[0]}».")
    ruta_definiciones = _ruta_de_definiciones(datos, None if ruta is None else ruta.parent)
    return Configuracion(
        colofon=_colofon(datos.get("colofon", {})),
        puerto=_puerto(datos),
        ruta_definiciones=ruta_definiciones,
        definiciones=_leer_definiciones(ruta_definiciones),
        porcentajes=_porcentajes(datos),
    )
