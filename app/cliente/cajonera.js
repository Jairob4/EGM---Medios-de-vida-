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
 * Elegir un cajón (clic, Intro o Espacio) marca aria-selected="true" en su celda (y "false" en las
 * demás) y emite el evento «egm:cajon» en el cajón, con detail { fila, columna }. Las fichas del
 * margen las colocan los planes siguientes escuchando ese evento.
 */
(function () {
  'use strict';

  const CAJON = '[data-egm-cajon]';
  const CAJONERA = '[data-egm-cajonera]';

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
