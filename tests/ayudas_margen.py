"""Ayudas de las pruebas del margen del mapa (plan 002, historias 2 y 3: cajón, ficha, definición).

Las plantillas del margen, de la ficha y de la definición son de `disenador-front` (T-002-31 y
T-002-37) y pueden no existir todavía. Para probar las RUTAS y el MODELO DE VISTA que entregan a la
plantilla sin depender de ellas, estas ayudas anteponen al cargador de plantillas de la aplicación
unas plantillas de prueba que vuelcan el modelo de vista a JSON. Una plantilla real del mismo nombre
queda tapada solo dentro de la prueba que usa la ayuda.

Nombres de plantilla que M14 dibuja (contrato con `disenador-front`):

- `margen_cajon.html`: fragmento del margen con las fichas de un cajón; contexto `vista`
  (`VistaCajon`).
- `margen_definicion.html`: fragmento del margen con una definición; contexto `vista`
  (`VistaDefinicion`).
- `estudio.html`: página de la ficha completa de un estudio; contexto `vista` (`VistaFicha`), más
  `cabecera` y `colofon` (los de la vista, para la base y el intercambio fuera de banda).
- `mapa.html`: la del mapa; con `?fila=&columna=` el contexto `vista` trae el cajón seleccionado y
  su margen (`VistaMapa.margen`).
"""

import dataclasses
import json
from collections.abc import Callable
from typing import Any

from jinja2 import ChoiceLoader, DictLoader

from tests import ayudas_web as web

PLANTILLAS_DEL_MARGEN = (
    "margen_cajon.html",
    "margen_definicion.html",
    "estudio.html",
    "mapa.html",
)


def volcar(vista: Any) -> str:
    """El modelo de vista como JSON (dataclasses recursivas; lo demás, como texto)."""
    return json.dumps(dataclasses.asdict(vista), default=str, ensure_ascii=False)


def app_con_volcado(reloj: Callable[[], Any] | None = None) -> Any:
    """Una aplicación cuyas plantillas del margen y del mapa vuelcan el modelo de vista en JSON."""
    app = web.crear_app(reloj=reloj)
    entorno = app.state.servicios.plantillas
    entorno.globals["volcar"] = volcar
    entorno.loader = ChoiceLoader(
        [
            DictLoader(dict.fromkeys(PLANTILLAS_DEL_MARGEN, "{{ volcar(vista) | safe }}")),
            entorno.loader,
        ]
    )
    return app


def abrir(fixture: str, app: Any | None = None) -> tuple[Any, Any, str]:
    """Una aplicación y un cliente con `fixture` cargado: (app, cliente, ficha de sesión)."""
    app = app if app is not None else app_con_volcado()
    cliente = web.cliente_de(app)
    respuesta = web.cargar(cliente, web.fixture(fixture), fixture)
    ficha = web.ficha_de(respuesta)
    assert ficha, f"{fixture}: la carga no entregó ficha ({respuesta.status_code})"
    return app, cliente, ficha


def abrir_bytes(contenido: bytes, nombre: str, app: Any | None = None) -> tuple[Any, Any, str]:
    """Lo mismo con bytes en memoria (la matriz vigente, abierta por la prueba en modo lectura)."""
    app = app if app is not None else app_con_volcado()
    cliente = web.cliente_de(app)
    ficha = web.ficha_de(web.cargar(cliente, contenido, nombre))
    assert ficha
    return app, cliente, ficha


def pedir(cliente: Any, ficha: str, ruta: str) -> Any:
    """`GET` de una ruta con la ficha de la sesión."""
    return cliente.get(ruta, headers={web.CAB_SESION: ficha})


def modelo(respuesta: Any) -> dict[str, Any]:
    """El modelo volcado por la plantilla de prueba (la respuesta debe ser 200)."""
    assert respuesta.status_code == 200, respuesta.status_code
    datos = json.loads(respuesta.text)
    assert isinstance(datos, dict)
    return datos
