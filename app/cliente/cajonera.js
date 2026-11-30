/*
 * M19 `app.cliente`: el teclado de la cajonera del mapa (plan 002, T-002-15). Cubre: NFR-000-04,
 * SC-002-04; flujos.md F-002-1 («Teclado»); patrón «grid» de WAI-ARIA.
 *
 * Sin dependencias, sin código en línea y sin evaluación de texto (ADR-003, punto 6). No calcula ni
 * escribe textos: mueve el foco entre cajones, marca el cajón elegido y avisa con un evento. Atiende
 * al documento (delegación de eventos), de modo que sigue funcionando cuando htmx reemplaza la
 * cajonera por una respuesta nueva.
 *
 * Ganchos que usa (plantillas M18, `_cajonera.html`):
 *   table[data-egm-cajonera]   la cajonera
 *   button[data-egm-cajon]     un cajón; el que tiene tabindex="0" es el punto de entrada con Tab
 *   data-egm-fila, data-egm-columna   posición del cajón (desde 0), para los planes siguientes
 *
 * Foco itinerante (roving tabindex): un solo cajón lleva tabindex="0"; los demás, "-1". Con el
 * teclado se mueve el foco así, y siempre dentro de los cajones:
 *   flechas        al cajón vecino (en el borde de la tabla el foco no se sale)
 *   Inicio / Fin   al primer y al último cajón de la fila
 *   Ctrl+Inicio / Ctrl+Fin   al primer cajón de la primera fila y al último de la última fila
 *   Intro / Espacio   los activa el propio botón (evento «click»): eligen el cajón
 *
 * Los nombres de filas y columnas son botones que abren su definición en el margen (T-002-37). No
 * están en el orden de Tab (tabindex="-1"): la cajonera conserva un solo punto de entrada (P-002-17).
 * Se llega a ellos desde un cajón con Ctrl+flecha arriba (el nombre de su columna) y Ctrl+flecha
 * izquierda (el de su fila). Ya en ellos:
 *   nombre de columna   flecha izquierda/derecha entre columnas; flecha abajo, al primer cajón de la columna
 *   nombre de fila      flecha arriba/abajo entre filas; flecha derecha, al primer cajón de la fila
 *   Esc                 vuelve al cajón que es el punto de entrada
 *   Intro / Espacio     los activa el propio botón (htmx pide la definición)
 * Las flechas sin Ctrl siguen recorriendo solo los cajones.
 *
 * Elegir un cajón (clic, Intro o Espacio) marca aria-selected="true" en su celda (y "false" en las
 * demás) y emite el evento «egm:cajon» en el cajón, con detail { fila, columna }: htmx escucha ese
 * evento (hx-trigger en _cajonera.html) y pide las fichas del margen. Abrir una definición quita la
 * marca del cajón: el margen ya no muestra sus fichas.
 */
(function () {
  'use strict';

  const CAJON = '[data-egm-cajon]';
  const CAJONERA = '[data-egm-cajonera]';
  const ENCABEZADO = '[data-egm-encabezado]';

  /** Los cajones de la cajonera, fila por fila (las filas sin cajones, como la de encabezados, no cuentan). */
  function filasDeCajones(cajonera) {
    return Array.from(cajonera.rows)
      .map(function (fila) {
        return Array.from(fila.querySelectorAll(CAJON));
      })
      .filter(function (cajones) {
        return cajones.length > 0;
      });
  }

  /** Deja a `cajon` como único punto de entrada con Tab de su cajonera. */
  function hacerItinerante(cajonera, cajon) {
    cajonera.querySelectorAll(CAJON).forEach(function (otro) {
      otro.setAttribute('tabindex', otro === cajon ? '0' : '-1');
    });
  }

  function moverFoco(cajonera, cajon) {
    hacerItinerante(cajonera, cajon);
    cajon.focus();
  }

  /** El cajón de la columna `j` de una fila (el último, si la fila fuera más corta). */
  function enColumna(fila, j) {
    return fila[Math.min(j, fila.length - 1)];
  }

  /** El cajón al que lleva la tecla desde la posición (i, j), o null si no es una tecla de la cajonera. */
  function destino(filas, i, j, evento) {
    const ultimaFila = filas.length - 1;
    const ultimaColumna = filas[i].length - 1;
    const conCtrl = evento.ctrlKey;
    switch (evento.key) {
      case 'ArrowRight':
        return filas[i][Math.min(j + 1, ultimaColumna)];
      case 'ArrowLeft':
        return filas[i][Math.max(j - 1, 0)];
      case 'ArrowDown':
        return enColumna(filas[Math.min(i + 1, ultimaFila)], j);
      case 'ArrowUp':
        return enColumna(filas[Math.max(i - 1, 0)], j);
      case 'Home':
        return conCtrl ? filas[0][0] : filas[i][0];
      case 'End':
        return conCtrl ? filas[ultimaFila][filas[ultimaFila].length - 1] : filas[i][ultimaColumna];
      default:
        return null;
    }
  }

  /** Los nombres de una cajonera de un mismo eje («fila» o «columna»), en el orden de la matriz. */
  function encabezados(cajonera, eje) {
    return Array.from(cajonera.querySelectorAll(ENCABEZADO + '[data-egm-eje="' + eje + '"]'));
  }

  /** El nombre de la posición `k` del eje, o null. */
  function encabezadoEn(cajonera, eje, k) {
    return encabezados(cajonera, eje)[k] || null;
  }

  /** El cajón de la posición (i, j) de la cajonera, o null. */
  function cajonEn(cajonera, i, j) {
    return cajonera.querySelector(
      CAJON + '[data-egm-fila="' + i + '"][data-egm-columna="' + j + '"]'
    );
  }

  /** Con Ctrl+flecha arriba o izquierda en un cajón: el nombre de su columna o de su fila. */
  function encabezadoDeCajon(cajonera, cajon, evento) {
    if (!evento.ctrlKey) {
      return null;
    }
    if (evento.key === 'ArrowUp') {
      return encabezadoEn(cajonera, 'columna', Number(cajon.getAttribute('data-egm-columna')));
    }
    if (evento.key === 'ArrowLeft') {
      return encabezadoEn(cajonera, 'fila', Number(cajon.getAttribute('data-egm-fila')));
    }
    return null;
  }

  /** A dónde lleva la tecla desde un nombre de fila o columna, o null si no es una tecla suya. */
  function destinoDeEncabezado(cajonera, encabezado, evento) {
    const eje = encabezado.getAttribute('data-egm-eje');
    const k = Number(encabezado.getAttribute('data-egm-posicion'));
    const mismos = encabezados(cajonera, eje);
    const antes = eje === 'columna' ? 'ArrowLeft' : 'ArrowUp';
    const despues = eje === 'columna' ? 'ArrowRight' : 'ArrowDown';
    switch (evento.key) {
      case antes:
        return mismos[Math.max(k - 1, 0)];
      case despues:
        return mismos[Math.min(k + 1, mismos.length - 1)];
      case eje === 'columna' ? 'ArrowDown' : 'ArrowRight':
        return eje === 'columna' ? cajonEn(cajonera, 0, k) : cajonEn(cajonera, k, 0);
      case 'Escape':
        return cajonera.querySelector(CAJON + '[tabindex="0"]');
      default:
        return null;
    }
  }

  document.addEventListener('keydown', function (evento) {
    const origen = evento.target;
    if (!(origen instanceof Element) || evento.altKey || evento.metaKey || evento.shiftKey) {
      return;
    }
    const encabezado = origen.closest(ENCABEZADO);
    const cajoneraDeEncabezado = encabezado ? encabezado.closest(CAJONERA) : null;
    if (encabezado && cajoneraDeEncabezado) {
      const siguiente = destinoDeEncabezado(cajoneraDeEncabezado, encabezado, evento);
      if (siguiente) {
        evento.preventDefault();
        siguiente.focus();
      }
    }
  });

  document.addEventListener('keydown', function (evento) {
    const origen = evento.target;
    if (!(origen instanceof Element) || evento.altKey || evento.metaKey || evento.shiftKey) {
      return;
    }
    const cajon = origen.closest(CAJON);
    const cajonera = cajon ? cajon.closest(CAJONERA) : null;
    if (!cajon || !cajonera) {
      return;
    }
    const aEncabezado = encabezadoDeCajon(cajonera, cajon, evento);
    if (aEncabezado) {
      evento.preventDefault();
      aEncabezado.focus();
      return;
    }
    const filas = filasDeCajones(cajonera);
    const i = filas.findIndex(function (cajones) {
      return cajones.includes(cajon);
    });
    if (i < 0) {
      return;
    }
    const siguiente = destino(filas, i, filas[i].indexOf(cajon), evento);
    if (siguiente) {
      evento.preventDefault();
      moverFoco(cajonera, siguiente);
    }
  });

  // Un cajón que recibe el foco (con el clic, por ejemplo) pasa a ser el punto de entrada con Tab.
  document.addEventListener('focusin', function (evento) {
    const origen = evento.target;
    const cajon = origen instanceof Element ? origen.closest(CAJON) : null;
    const cajonera = cajon ? cajon.closest(CAJONERA) : null;
    if (cajon && cajonera) {
      hacerItinerante(cajonera, cajon);
    }
  });

  // Abrir una definición: el margen deja de mostrar las fichas del cajón, y la marca de selección se quita.
  document.addEventListener('click', function (evento) {
    const origen = evento.target;
    const encabezado = origen instanceof Element ? origen.closest(ENCABEZADO) : null;
    const cajonera = encabezado ? encabezado.closest(CAJONERA) : null;
    if (!cajonera) {
      return;
    }
    cajonera.querySelectorAll('[aria-selected="true"]').forEach(function (celda) {
      celda.setAttribute('aria-selected', 'false');
    });
  });

  // Elegir un cajón: clic, Intro o Espacio (el botón convierte las dos teclas en «click»).
  document.addEventListener('click', function (evento) {
    const origen = evento.target;
    const cajon = origen instanceof Element ? origen.closest(CAJON) : null;
    const cajonera = cajon ? cajon.closest(CAJONERA) : null;
    if (!cajon || !cajonera) {
      return;
    }
    cajonera.querySelectorAll('[aria-selected="true"]').forEach(function (celda) {
      celda.setAttribute('aria-selected', 'false');
    });
    const celda = cajon.closest('[role="gridcell"]');
    if (celda) {
      celda.setAttribute('aria-selected', 'true');
    }
    cajon.dispatchEvent(
      new CustomEvent('egm:cajon', {
        bubbles: true,
        detail: {
          fila: Number(cajon.getAttribute('data-egm-fila')),
          columna: Number(cajon.getAttribute('data-egm-columna')),
        },
      })
    );
  });
})();
