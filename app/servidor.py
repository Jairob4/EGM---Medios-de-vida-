"""M14 `app.servidor`: la aplicación ASGI (arquitectura §6.2, M14; ADR-003).

FastAPI sobre Starlette, servida por Uvicorn en un solo proceso, por defecto solo en `127.0.0.1`
(el host y el puerto se pueden fijar con `EGM_HOST` y `PORT`). Este módulo solo orquesta: llama a
`app.carga` (M16), a `app.sesiones` (M15) y a `app.presentacion` (M17) y
dibuja con las plantillas (M18). Ningún cálculo vive aquí.

Rutas del plan 001: `GET /`, `GET /vista/inicio`, `POST /carga`, `GET /vista/resultado` (desde el
plan 002, la página del mapa: carga aceptada, recarga y «Volver al mapa» llevan a ella),
`GET /estaticos/...` y las de la sesión (Fase 8): `POST /sesion/descartar`, `POST /sesion/latido` y
`POST /sesion/cierre`. Plan 002, historia 4 (T-002-23): `POST /filtros/actualizar` («Actualizar
vista») y `POST /filtros/restablecer` («Restablecer»), por envío de formulario y comunes al mapa y
al tablero. Historias 2 y 3 (T-002-30 y T-002-36), todas `GET`, por posición y con el filtro de la
sesión: `GET /cajon/<fila>/<columna>` (fragmento del margen con las fichas), `GET
/estudio/<posición>` (página de la ficha; `?fila=&columna=` es el cajón de origen) y `GET
/definicion/columna/<posición>` (fragmento del margen con la definición); además, `GET
/vista/resultado?fila=&columna=` dibuja el mapa con ese cajón seleccionado. Las de los planes 002
y 003 que falten se agregan con `ampliaciones` de `crear_app`,
que reciben la aplicación y los servicios.

Toda petición con una ficha vigente cuenta como actividad (ADR-003, punto 5) y anula un aviso de
cierre pendiente (la ficha volvió; punto 9). Una tarea periódica, atada al ciclo de vida de la
aplicación, purga las sesiones vencidas con el reloj inyectado.

Las URL nunca llevan texto de la matriz. La ficha de sesión viaja en `X-EGM-Sesion`, nunca en una
cookie.

Política de registros (NFR-000-17, arquitectura M14): sin registro de accesos; nunca el cuerpo ni
las cabeceras de una petición; un error interno se registra solo por su tipo y el módulo donde
ocurrió, sin su mensaje (puede contener el valor de una celda) ni su traza. La persona recibe un
texto fijo.

Cabeceras de seguridad: la política de contenido solo admite recursos de la propia aplicación y
ningún estilo ni guion en línea (ADR-003, punto 6; NFR-000-15).
"""

import asyncio
import contextlib
import logging
import os
from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Final
from urllib.parse import parse_qs

import uvicorn
from fastapi import FastAPI
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from starlette.datastructures import MutableHeaders
from starlette.middleware import Middleware
from starlette.requests import ClientDisconnect, Request
from starlette.responses import HTMLResponse, Response
from starlette.staticfiles import StaticFiles
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app import carga, exportacion, presentacion
from app.carga import Aceptada, EstructuraInesperada, Rechazada
from app.configuracion import RUTA_DE_CONFIGURACION, Configuracion, cargar_configuracion
from app.sesiones import CABECERA_SESION, AlmacenSesiones, CausaFin, Sesion
from egm import textos
from egm.filtros import SIN_FILTRO, OpcionesFiltro, Seleccion, normalizar, opciones

__all__ = [
    "CABECERA_DESTINO",
    "INTERVALO_DE_PURGA",
    "Servicios",
    "crear_app",
    "main",
    "renderizar",
]

_registro = logging.getLogger(__name__)

_RAIZ: Final = Path(__file__).resolve().parent
CARPETA_DE_PLANTILLAS: Final = _RAIZ / "plantillas"
CARPETA_DE_ESTATICOS: Final = _RAIZ / "estaticos"
CARPETA_DEL_CLIENTE: Final = _RAIZ / "cliente"

CABECERA_DESTINO: Final = "X-EGM-Destino"
"""Dónde coloca el guion el fragmento que responde `POST /carga`: `contenido` (reemplaza la vista) o
`mensajes` (un rechazo que no cambia de vista)."""

LIMITE_DEL_FORMULARIO: Final = 65_536
"""Bytes máximos del formulario de «Actualizar vista»: son casillas y dos años, nunca un archivo.
Uno mayor se lee como un formulario sin nada marcado."""
_MAXIMO_DE_CAMPOS: Final = 2_000
_MAXIMO_DE_CIFRAS: Final = 9

INTERVALO_DE_PURGA: Final = timedelta(seconds=5)
"""Cada cuánto corre la purga de sesiones vencidas. Una sesión vencida no se sirve de todos modos
(M15 la termina al mirarla); la purga solo suelta la memoria."""

HOST: Final = "127.0.0.1"
"""Host por defecto: solo el equipo local (NFR-000-15). `EGM_HOST` lo reemplaza."""
VARIABLE_DE_HOST: Final = "EGM_HOST"
VARIABLE_DE_PUERTO: Final = "PORT"

POLITICA_DE_CONTENIDO: Final = (
    "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; "
    "form-action 'self'; frame-ancestors 'none'"
)
_CABECERAS_DE_SEGURIDAD: Final = {
    "Content-Security-Policy": POLITICA_DE_CONTENIDO,
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
}


@dataclass(frozen=True, slots=True)
class Servicios:
    """Lo que las rutas comparten: configuración, almacén de sesiones, reloj y plantillas."""

    config: Configuracion
    almacen: AlmacenSesiones
    reloj: Callable[[], datetime]
    plantillas: Environment


Ampliacion = Callable[[FastAPI, Servicios], None]
"""Cómo los planes 002 y 003 agregan sus rutas sobre `crear_app`."""


def _entorno_de_plantillas() -> Environment:
    """Jinja2 con autoescape y sin variables sin definir en silencio."""
    return Environment(
        loader=FileSystemLoader(CARPETA_DE_PLANTILLAS),
        autoescape=True,
        undefined=StrictUndefined,
        auto_reload=False,
    )


def renderizar(
    servicios: Servicios,
    plantilla: str,
    contexto: dict[str, Any],
    estado: int = 200,
    cabeceras: dict[str, str] | None = None,
) -> HTMLResponse:
    """Dibuja una plantilla con su contexto (modelos de vista) en una respuesta HTML."""
    texto = servicios.plantillas.get_template(plantilla).render(**contexto)
    return HTMLResponse(texto, status_code=estado, headers=cabeceras)


# --- Registros y cabeceras ----------------------------------------------------------------------


def _modulo_del_error(error: BaseException) -> str:
    """El módulo donde ocurrió el error: el más profundo de la aplicación o del núcleo."""
    modulo = "desconocido"
    propio = None
    traza = error.__traceback__
    while traza is not None:
        nombre = str(traza.tb_frame.f_globals.get("__name__", modulo))
        modulo = nombre
        if nombre.startswith(("app.", "egm.")):
            propio = nombre
        traza = traza.tb_next
    return propio or modulo


class Resguardo:
    """Middleware ASGI: cabeceras de seguridad en toda respuesta y errores sin filtraciones."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        estatico = scope["path"].startswith("/estaticos/")
        iniciada = False

        async def enviar(mensaje: Message) -> None:
            nonlocal iniciada
            if mensaje["type"] == "http.response.start":
                iniciada = True
                cabeceras = MutableHeaders(scope=mensaje)
                for nombre, valor in _CABECERAS_DE_SEGURIDAD.items():
                    cabeceras[nombre] = valor
                if not estatico:
                    cabeceras["Cache-Control"] = "no-store"
            await send(mensaje)

        try:
            await self.app(scope, receive, enviar)
        except Exception as error:
            # Solo el tipo y el módulo: el mensaje y la traza pueden traer valores de celdas.
            _registro.error(
                "Error interno: tipo %s, módulo %s", type(error).__name__, _modulo_del_error(error)
            )
            if not iniciada:
                respuesta = Response(
                    textos.fijo("mensaje.problema"),
                    status_code=500,
                    media_type="text/plain",
                )
                await respuesta(scope, receive, enviar)


# --- Rutas --------------------------------------------------------------------------------------


def _ficha_de(request: Request) -> str:
    return request.headers.get(CABECERA_SESION, "")


def _sesion_de(request: Request, servicios: Servicios) -> Sesion | None:
    """La sesión de la ficha de la petición, o `None` (sin ficha o con una que no abre nada).

    La petición cuenta como actividad (ADR-003, punto 5) y, si había un aviso de cierre pendiente,
    lo anula: la ficha volvió (punto 9).
    """
    ficha = _ficha_de(request)
    if not ficha or not servicios.almacen.registrar_actividad(ficha):
        return None
    return servicios.almacen.obtener(ficha)


def _fin_por_inactividad(
    request: Request, servicios: Servicios
) -> presentacion.VistaMensaje | None:
    """E8 de inactividad, si la ficha de la petición es de una sesión terminada por inactividad."""
    ficha = _ficha_de(request)
    if ficha and servicios.almacen.consumir_fin_por_inactividad(ficha):
        return presentacion.vista_mensaje_fin_de_sesion(CausaFin.INACTIVIDAD)
    return None


def _responder_inicio(
    servicios: Servicios,
    sesion: Sesion | None,
    mensaje: presentacion.VistaMensaje | None = None,
    estado: int = 200,
    cabeceras: dict[str, str] | None = None,
) -> HTMLResponse:
    vista = presentacion.vista_inicio(
        servicios.config.colofon, mensaje, sesion.resultado if sesion else None
    )
    return renderizar(
        servicios,
        "inicio.html",
        {
            "mensaje": vista.mensaje,
            "limite": vista.limite,
            "volver": vista.volver,
            "cabecera": vista.cabecera,
            "colofon": vista.colofon,
        },
        estado,
        cabeceras,
    )


def _responder_mapa(
    servicios: Servicios,
    sesion: Sesion,
    cabeceras: dict[str, str] | None = None,
    seleccion: tuple[int, int] | None = None,
) -> HTMLResponse:
    """La página del mapa de la sesión, con el filtro aplicado (FR-002-01, FR-002-15).

    `vista` es el `VistaMapa`; `cabecera` y `colofon` repiten los de la vista para la base y el
    intercambio fuera de banda (`oob.html`), que los leen del contexto. `seleccion` es el cajón
    (fila, columna) que se abre en el margen al volver de la ficha.
    """
    vista = presentacion.vista_mapa(sesion, servicios.config.colofon, seleccion)
    return renderizar(
        servicios,
        "mapa.html",
        {"vista": vista, "cabecera": vista.cabecera, "colofon": vista.colofon},
        cabeceras=cabeceras,
    )


def _responder_tablero(
    servicios: Servicios, sesion: Sesion, cabeceras: dict[str, str] | None = None
) -> HTMLResponse:
    """El tablero de la sesión, con el filtro aplicado (FR-003-01, FR-003-13, FR-003-14).

    `vista` es el `VistaTablero`; `cabecera` y `colofon` repiten los de la vista para el
    intercambio fuera de banda (`oob.html`).
    """
    vista = presentacion.vista_tablero(
        sesion, servicios.config.colofon, servicios.config.porcentajes
    )
    return renderizar(
        servicios,
        "tablero.html",
        {"vista": vista, "cabecera": vista.cabecera, "colofon": vista.colofon},
        cabeceras=cabeceras,
    )


async def _campos_del_formulario(request: Request) -> Mapping[str, list[str]]:
    """Los campos del formulario `application/x-www-form-urlencoded` de «Actualizar vista».

    Sin dependencias de lectura de formularios y con tope de tamaño: un cuerpo demasiado grande, o
    ilegible, es un formulario sin nada marcado. `ClientDisconnect` sube a quien llama.
    """
    partes: list[bytes] = []
    total = 0
    async for trozo in request.stream():
        total += len(trozo)
        if total > LIMITE_DEL_FORMULARIO:
            return {}
        partes.append(trozo)
    try:
        return parse_qs(
            b"".join(partes).decode("utf-8"),
            keep_blank_values=True,
            max_num_fields=_MAXIMO_DE_CAMPOS,
        )
    except (UnicodeDecodeError, ValueError):
        return {}


def _entero(texto: str) -> int | None:
    """Un entero no negativo escrito con cifras ASCII (sin signo ni espacios), o `None`."""
    if texto.isascii() and texto.isdigit() and len(texto) <= _MAXIMO_DE_CIFRAS:
        return int(texto)
    return None


def _posiciones(fila: str | None, columna: str | None) -> tuple[int, int] | None:
    """La posición (fila, columna) de un cajón, o `None` si falta alguna o no es un número."""
    i = None if fila is None else _entero(fila)
    j = None if columna is None else _entero(columna)
    return None if i is None or j is None else (i, j)


def _marcadas(
    campos: Mapping[str, list[str]], campo: str, ofrecidas: tuple[str, ...]
) -> frozenset[str]:
    """Los valores que `campo` marca, por POSICIÓN en `ofrecidas` (nunca por su texto).

    Una posición repetida, fuera de rango o ilegible no marca nada. Un control sin ninguna casilla
    marcada no manda el campo: lo que no llega, no está marcado.
    """
    elegidas: set[str] = set()
    for texto in campos.get(campo, []):
        posicion = _entero(texto)
        if posicion is not None and posicion < len(ofrecidas):
            elegidas.add(ofrecidas[posicion])
    return frozenset(elegidas)


def _rango_de_anios(
    campos: Mapping[str, list[str]], limites: tuple[int, int] | None
) -> tuple[int, int] | None:
    """El rango de «Desde» y «Hasta»; el extremo que falta o no se lee es el límite de la matriz."""
    if limites is None:
        return None
    desde = _entero(campos.get(presentacion.CAMPO_DESDE, [""])[0].strip())
    hasta = _entero(campos.get(presentacion.CAMPO_HASTA, [""])[0].strip())
    if desde is None and hasta is None:
        return None
    return (limites[0] if desde is None else desde, limites[1] if hasta is None else hasta)


def _seleccion_de(campos: Mapping[str, list[str]], ofrecidas: OpcionesFiltro) -> Seleccion:
    """Lo que la persona marcó, traducido de posiciones a los valores de cada control."""
    return Seleccion(
        tipos_fuente=_marcadas(campos, presentacion.CAMPO_TIPO_FUENTE, ofrecidas.tipos_fuente),
        metodologias=_marcadas(campos, presentacion.CAMPO_METODOLOGIA, ofrecidas.metodologias),
        niveles=_marcadas(campos, presentacion.CAMPO_NIVEL, ofrecidas.niveles),
        anios=_rango_de_anios(campos, ofrecidas.anios),
    )


def _responder_carga(servicios: Servicios, respuesta: carga.RespuestaCarga) -> Response:
    """Convierte la decisión de M16 en el fragmento que corresponde (plan 001, tabla de rutas)."""
    if isinstance(respuesta, Aceptada):
        sesion = servicios.almacen.obtener(respuesta.ficha)
        if sesion is None:  # terminó entre la carga y la respuesta; no hay nada que mostrar
            return _responder_inicio(servicios, None, cabeceras={CABECERA_DESTINO: "contenido"})
        cabeceras = {CABECERA_DESTINO: "contenido"}
        if respuesta.ficha_nueva:
            cabeceras[CABECERA_SESION] = respuesta.ficha
        return _responder_mapa(servicios, sesion, cabeceras)
    if isinstance(respuesta, Rechazada):
        mensaje = presentacion.vista_mensaje_rechazo(respuesta.rechazo, respuesta.conservada)
        estado = 413 if respuesta.rechazo.motivo == "tamano" else 422
        return renderizar(
            servicios, "mensaje.html", {"mensaje": mensaje}, estado, {CABECERA_DESTINO: "mensajes"}
        )
    assert isinstance(respuesta, EstructuraInesperada)
    mensaje = presentacion.vista_mensaje_error_contrato(respuesta.fallo, respuesta.sesion_terminada)
    if respuesta.sesion_terminada:  # la matriz previa ya no está: se vuelve a la carga
        return _responder_inicio(servicios, None, mensaje, 422, {CABECERA_DESTINO: "contenido"})
    return renderizar(
        servicios, "mensaje.html", {"mensaje": mensaje}, 422, {CABECERA_DESTINO: "mensajes"}
    )


def _registrar_rutas(app: FastAPI, servicios: Servicios) -> None:
    async def pagina(request: Request) -> Response:
        vista = presentacion.vista_pagina(servicios.config.colofon)
        return renderizar(
            servicios, "base.html", {"cabecera": vista.cabecera, "colofon": vista.colofon}
        )

    async def inicio(request: Request) -> Response:
        sesion = _sesion_de(request, servicios)
        mensaje = None if sesion else _fin_por_inactividad(request, servicios)
        return _responder_inicio(servicios, sesion, mensaje)

    async def mapa(request: Request) -> Response:
        """El mapa de la sesión; es también la recuperación al recargar (E9)."""
        sesion = _sesion_de(request, servicios)
        if sesion is None:  # sin sesión: la vista de carga, sin cifras (E9; E8 si fue inactividad)
            return _responder_inicio(servicios, None, _fin_por_inactividad(request, servicios))
        # `?fila=&columna=`: el cajón de origen al volver de una ficha; si no existe, se ignora.
        seleccion = _posiciones(
            request.query_params.get("fila"), request.query_params.get("columna")
        )
        return _responder_mapa(servicios, sesion, seleccion=seleccion)

    def _sin_sesion(request: Request) -> Response:
        """Sin sesión vigente, como el mapa: la vista de carga, sin cifras (E9; E8 si fue
        inactividad)."""
        return _responder_inicio(
            servicios,
            None,
            _fin_por_inactividad(request, servicios),
            cabeceras={CABECERA_DESTINO: "contenido"},
        )

    def _no_existe() -> Response:
        """Una posición que no existe: 404 sin cuerpo (nunca repite lo que vino en la URL)."""
        return Response(status_code=404)

    async def cajon(request: Request, fila: str, columna: str) -> Response:
        """FR-002-05: el margen con las fichas de un cajón, por posición, con el filtro aplicado.

        Cuenta como actividad de la sesión (ADR-003, punto 5; US-001-5.6). Devuelve el fragmento
        `margen_cajon.html` (contexto `vista`: `VistaCajon`).
        """
        sesion = _sesion_de(request, servicios)
        if sesion is None:
            return _sin_sesion(request)
        posiciones = _posiciones(fila, columna)
        vista = None if posiciones is None else presentacion.vista_cajon(sesion, *posiciones)
        if vista is None:
            return _no_existe()
        return renderizar(servicios, "margen_cajon.html", {"vista": vista})

    async def ficha(request: Request, posicion: str) -> Response:
        """FR-002-05 y FR-002-07: la página de la ficha completa de un estudio, por posición.

        `?fila=&columna=` (opcionales) nombran el cajón de origen para «Volver al mapa». Devuelve
        `estudio.html` (contexto `vista`: `VistaFicha`, más `cabecera` y `colofon`).
        """
        sesion = _sesion_de(request, servicios)
        if sesion is None:
            return _sin_sesion(request)
        k = _entero(posicion)
        origen = _posiciones(request.query_params.get("fila"), request.query_params.get("columna"))
        vista = (
            None
            if k is None
            else presentacion.vista_ficha(sesion, k, servicios.config.colofon, origen)
        )
        if vista is None:
            return _no_existe()
        return renderizar(
            servicios,
            "estudio.html",
            {"vista": vista, "cabecera": vista.cabecera, "colofon": vista.colofon},
        )

    async def definicion(request: Request, eje: str, posicion: str) -> Response:
        """FR-002-08: la definición del nombre de una dimensión (columna), por posición.

        Sin archivo de definiciones, o sin ese nombre en él, «Definición no disponible.». Las
        intervenciones (eje `fila`) no llevan definición: 404 (COR-034). Devuelve el fragmento
        `margen_definicion.html` (contexto `vista`: `VistaDefinicion`).
        """
        sesion = _sesion_de(request, servicios)
        if sesion is None:
            return _sin_sesion(request)
        k = _entero(posicion)
        vista = None
        if k is not None and eje == presentacion.EJE_COLUMNA:
            vista = presentacion.vista_definicion(sesion, servicios.config.definiciones, k)
        if vista is None:
            return _no_existe()
        return renderizar(servicios, "margen_definicion.html", {"vista": vista})

    async def tablero(request: Request) -> Response:
        """FR-003-01: el tablero de la sesión (cifras clave), como fragmento para `#contenido`.

        Cuenta como actividad de la sesión (ADR-003, punto 5). Sin sesión vigente, la vista de
        carga, como el mapa (E9). Devuelve `tablero.html` (contexto `vista`: `VistaTablero`).
        """
        sesion = _sesion_de(request, servicios)
        if sesion is None:
            return _sin_sesion(request)
        return _responder_tablero(servicios, sesion)

    async def lista_de_cifra(request: Request, posicion: str) -> Response:
        """FR-003-04: el margen con la lista de N.º de una cifra clave, por posición.

        Devuelve el fragmento `margen_lista.html` (contexto `vista`: `VistaLista`); una posición
        que no existe es 404 sin cuerpo, sin repetir lo que vino en la URL.
        """
        sesion = _sesion_de(request, servicios)
        if sesion is None:
            return _sin_sesion(request)
        k = _entero(posicion)
        vista = None if k is None else presentacion.vista_lista(sesion, k)
        if vista is None:
            return _no_existe()
        return renderizar(servicios, "margen_lista.html", {"vista": vista})

    async def lista_de_conclusion(request: Request, posicion: str) -> Response:
        """FR-003-04: el margen con la lista de N.º de una conclusión, por posición.

        Devuelve `margen_lista.html` (contexto `vista`: `VistaLista`); una posición que no existe
        es 404 sin cuerpo, sin repetir lo que vino en la URL.
        """
        sesion = _sesion_de(request, servicios)
        if sesion is None:
            return _sin_sesion(request)
        k = _entero(posicion)
        vista = None if k is None else presentacion.vista_lista_conclusion(sesion, k)
        if vista is None:
            return _no_existe()
        return renderizar(servicios, "margen_lista.html", {"vista": vista})

    def _descarga(
        request: Request,
        generar: Callable[[presentacion.VistaMapa], bytes],
        tipo: str,
        nombre: str,
    ) -> Response:
        """FR-002-16: la exportación del mapa visible como descarga, con el filtro aplicado.

        Se genera en memoria desde el mismo `VistaMapa` de la página del mapa (M20), con lo ÚLTIMO
        APLICADO en la sesión (E6); nada se escribe en disco. Cuenta como actividad de la sesión
        (ADR-003, punto 5). Sin sesión vigente, la vista de carga, como el resto de las rutas.
        """
        sesion = _sesion_de(request, servicios)
        if sesion is None:
            return _sin_sesion(request)
        vista = presentacion.vista_mapa(sesion, servicios.config.colofon)
        return Response(
            generar(vista),
            media_type=tipo,
            headers={"Content-Disposition": f'attachment; filename="{nombre}"'},
        )

    async def descargar_imagen(request: Request) -> Response:
        """`GET /exportar/mapa.svg`: el SVG del mapa visible (también la fuente del PNG de M19)."""
        return _descarga(
            request,
            exportacion.imagen_mapa,
            exportacion.TIPO_DE_LA_IMAGEN,
            exportacion.NOMBRE_DE_LA_IMAGEN,
        )

    async def descargar_tabla(request: Request) -> Response:
        """`GET /exportar/conteos.xlsx`: los conteos del mapa visible en un libro nuevo."""
        return _descarga(
            request,
            exportacion.tabla_conteos,
            exportacion.TIPO_DE_LA_TABLA,
            exportacion.NOMBRE_DE_LA_TABLA,
        )

    async def _responder_con_filtro(
        request: Request, sesion: Sesion, solo_restablecer: bool, en_el_tablero: bool
    ) -> Response:
        """Guarda el filtro (el que sale del formulario, o `SIN_FILTRO`) y devuelve la vista.

        El estado aplicado es uno solo por sesión: lo que cambia es la vista que se devuelve, el
        mapa o el tablero, según desde dónde se envió el formulario (FR-002-15, T-003-56).
        """
        ficha = _ficha_de(request)
        if solo_restablecer:
            filtro = SIN_FILTRO
        else:
            ofrecidas = opciones(sesion.resultado.esquema, sesion.resultado.corpus)
            campos = await _campos_del_formulario(request)
            filtro = normalizar(_seleccion_de(campos, ofrecidas), ofrecidas)
        servicios.almacen.aplicar_filtro(ficha, filtro)
        vigente = servicios.almacen.obtener(ficha)
        if vigente is None:  # terminó mientras se leía el formulario
            return _responder_inicio(servicios, None, cabeceras={CABECERA_DESTINO: "contenido"})
        cabeceras = {CABECERA_DESTINO: "contenido"}
        if en_el_tablero:
            return _responder_tablero(servicios, vigente, cabeceras)
        return _responder_mapa(servicios, vigente, cabeceras)

    async def filtrar(request: Request, solo_restablecer: bool, en_el_tablero: bool) -> Response:
        """FR-002-15, FR-002-18, FR-002-19: la vista con el filtro guardado en la sesión.

        Una sola respuesta con el mapa (o el tablero, si se envió desde el tablero), los avisos,
        el resumen y los filtros, para `#contenido`. Cuenta como actividad de la sesión (ADR-003,
        punto 5). Sin sesión, la vista de carga.
        """
        sesion = _sesion_de(request, servicios)
        if sesion is None:
            return _responder_inicio(
                servicios,
                None,
                _fin_por_inactividad(request, servicios),
                cabeceras={CABECERA_DESTINO: "contenido"},
            )
        try:
            return await _responder_con_filtro(request, sesion, solo_restablecer, en_el_tablero)
        except ClientDisconnect:
            return Response(status_code=400)

    async def actualizar(request: Request) -> Response:
        """«Actualizar vista»: normaliza la selección (M06), la guarda (M15) y devuelve la vista."""
        return await filtrar(request, solo_restablecer=False, en_el_tablero=False)

    async def restablecer(request: Request) -> Response:
        """«Restablecer»: guarda `SIN_FILTRO` y devuelve de inmediato la vista sin filtros."""
        return await filtrar(request, solo_restablecer=True, en_el_tablero=False)

    async def actualizar_en_el_tablero(request: Request) -> Response:
        """«Actualizar vista» enviado desde el tablero: guarda el filtro y devuelve el tablero."""
        return await filtrar(request, solo_restablecer=False, en_el_tablero=True)

    async def restablecer_en_el_tablero(request: Request) -> Response:
        """«Restablecer» enviado desde el tablero: quita los filtros y devuelve el tablero."""
        return await filtrar(request, solo_restablecer=True, en_el_tablero=True)

    async def cargar(request: Request) -> Response:
        servicios.almacen.registrar_actividad(_ficha_de(request))
        try:
            respuesta = await carga.recibir(request, servicios.almacen, servicios.reloj)
        except ClientDisconnect:
            return Response(status_code=400)
        return _responder_carga(servicios, respuesta)

    async def descartar(request: Request) -> Response:
        """FR-001-28: termina la sesión de inmediato y vuelve a la carga con E8 (US-001-5.1)."""
        ficha = _ficha_de(request)
        mensaje: presentacion.VistaMensaje | None
        if ficha and servicios.almacen.obtener(ficha) is not None:
            servicios.almacen.terminar(ficha, CausaFin.DESCARTE)
            mensaje = presentacion.vista_mensaje_fin_de_sesion(CausaFin.DESCARTE)
        else:  # nada que descartar: no se afirma que se descartó algo
            mensaje = _fin_por_inactividad(request, servicios)
        return _responder_inicio(
            servicios, None, mensaje, cabeceras={CABECERA_DESTINO: "contenido"}
        )

    async def latido(request: Request) -> Response:
        """NFR-000-17: registra actividad; 410 si la ficha ya no abre ninguna sesión."""
        ficha = _ficha_de(request)
        vigente = bool(ficha) and servicios.almacen.registrar_actividad(ficha)
        return Response(status_code=204 if vigente else 410)

    async def cierre(request: Request) -> Response:
        """ADR-003, punto 9: aviso de cierre de pestaña. Responde igual con o sin sesión."""
        servicios.almacen.avisar_cierre(_ficha_de(request))
        return Response(status_code=204)

    app.add_api_route("/", pagina, methods=["GET"], include_in_schema=False)
    app.add_api_route("/vista/inicio", inicio, methods=["GET"], include_in_schema=False)
    app.add_api_route("/vista/resultado", mapa, methods=["GET"], include_in_schema=False)
    app.add_api_route(
        presentacion.RUTA_ACTUALIZAR, actualizar, methods=["POST"], include_in_schema=False
    )
    app.add_api_route(
        presentacion.RUTA_RESTABLECER, restablecer, methods=["POST"], include_in_schema=False
    )
    app.add_api_route(
        presentacion.RUTA_TABLERO_ACTUALIZAR,
        actualizar_en_el_tablero,
        methods=["POST"],
        include_in_schema=False,
    )
    app.add_api_route(
        presentacion.RUTA_TABLERO_RESTABLECER,
        restablecer_en_el_tablero,
        methods=["POST"],
        include_in_schema=False,
    )
    app.add_api_route(
        f"{presentacion.RUTA_CAJON}/{{fila}}/{{columna}}",
        cajon,
        methods=["GET"],
        include_in_schema=False,
    )
    app.add_api_route(
        f"{presentacion.RUTA_FICHA}/{{posicion}}", ficha, methods=["GET"], include_in_schema=False
    )
    app.add_api_route(
        f"{presentacion.RUTA_DEFINICION}/{{eje}}/{{posicion}}",
        definicion,
        methods=["GET"],
        include_in_schema=False,
    )
    app.add_api_route(presentacion.RUTA_TABLERO, tablero, methods=["GET"], include_in_schema=False)
    app.add_api_route(
        f"{presentacion.RUTA_LISTA_CIFRA}/{{posicion}}",
        lista_de_cifra,
        methods=["GET"],
        include_in_schema=False,
    )
    app.add_api_route(
        f"{presentacion.RUTA_LISTA_CONCLUSION}/{{posicion}}",
        lista_de_conclusion,
        methods=["GET"],
        include_in_schema=False,
    )
    app.add_api_route(
        exportacion.RUTA_IMAGEN, descargar_imagen, methods=["GET"], include_in_schema=False
    )
    app.add_api_route(
        exportacion.RUTA_TABLA, descargar_tabla, methods=["GET"], include_in_schema=False
    )
    app.add_api_route("/carga", cargar, methods=["POST"], include_in_schema=False)
    app.add_api_route("/sesion/descartar", descartar, methods=["POST"], include_in_schema=False)
    app.add_api_route("/sesion/latido", latido, methods=["POST"], include_in_schema=False)
    app.add_api_route("/sesion/cierre", cierre, methods=["POST"], include_in_schema=False)


async def _purgar_periodicamente(servicios: Servicios) -> None:
    """Purga las sesiones vencidas cada `INTERVALO_DE_PURGA`; un fallo no detiene la tarea."""
    while True:
        await asyncio.sleep(INTERVALO_DE_PURGA.total_seconds())
        try:
            servicios.almacen.purgar_vencidas(servicios.reloj())
        except Exception as error:
            # Como en `Resguardo`: solo el tipo y el módulo, nunca el mensaje ni la traza.
            _registro.error(
                "Error interno: tipo %s, módulo %s", type(error).__name__, _modulo_del_error(error)
            )


@asynccontextmanager
async def _ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
    """La tarea de purga vive mientras viva la aplicación (`app.state.purga`)."""
    tarea = asyncio.create_task(_purgar_periodicamente(app.state.servicios))
    app.state.purga = tarea
    try:
        yield
    finally:
        tarea.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await tarea


def crear_app(
    config: Configuracion,
    reloj: Callable[[], datetime] | None = None,
    ampliaciones: Sequence[Ampliacion] = (),
) -> FastAPI:
    """Arma la aplicación: rutas, estáticos locales, cabeceras de seguridad y registros.

    `reloj` da la fecha de lectura de cada carga (por defecto, la hora local del equipo); las
    pruebas inyectan uno propio. `ampliaciones` agregan rutas: cada una recibe la aplicación y los
    `Servicios` (planes 002 y 003). Los servicios quedan en `app.state.servicios`.
    """
    reloj = reloj if reloj is not None else datetime.now
    servicios = Servicios(config, AlmacenSesiones(reloj), reloj, _entorno_de_plantillas())
    app = FastAPI(
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        lifespan=_ciclo_de_vida,
        middleware=[Middleware(Resguardo)],
    )
    app.state.servicios = servicios
    _registrar_rutas(app, servicios)
    for ampliacion in ampliaciones:
        ampliacion(app, servicios)
    # El cliente (M19) se monta antes: la ruta más específica gana. Las carpetas pueden no existir.
    app.mount(
        "/estaticos/cliente",
        StaticFiles(directory=CARPETA_DEL_CLIENTE, check_dir=False),
        name="cliente",
    )
    app.mount(
        "/estaticos",
        StaticFiles(directory=CARPETA_DE_ESTATICOS, check_dir=False),
        name="estaticos",
    )
    return app


def _puerto_del_entorno(por_defecto: int) -> int:
    """El puerto de `PORT` si existe (entero de 1 a 65535); si no, el de la configuración."""
    crudo = os.environ.get(VARIABLE_DE_PUERTO)
    if crudo is None:
        return por_defecto
    texto = crudo.strip()
    if texto.isascii() and texto.isdigit() and 1 <= int(texto) <= 65_535:
        return int(texto)
    raise SystemExit(
        f"No se pudo iniciar la herramienta: la variable {VARIABLE_DE_PUERTO} debe ser un número "
        "entero entre 1 y 65535."
    )


def main() -> None:
    """`python -m app.servidor`: Uvicorn, un proceso y sin registro de accesos.

    Por defecto escucha solo en 127.0.0.1 y en el puerto de la configuración; `EGM_HOST` y `PORT`
    los reemplazan.
    """
    config = cargar_configuracion(RUTA_DE_CONFIGURACION)
    uvicorn.run(
        crear_app(config),
        host=os.environ.get(VARIABLE_DE_HOST) or HOST,
        port=_puerto_del_entorno(config.puerto),
        access_log=False,
        server_header=False,
    )


if __name__ == "__main__":
    main()
